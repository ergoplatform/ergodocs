"""Summarize weekly reports and reconcile the matching tracking issues."""

from __future__ import annotations

import argparse
from collections import Counter
from datetime import date
import json
import os
from pathlib import Path
import re

if __package__:
    from .review_issues import managed, open_issues
    from .weekly_docs_prs import github_request
else:
    from review_issues import managed, open_issues
    from weekly_docs_prs import github_request


INTRO = "Weekly documentation review package."
TITLE = re.compile(r"Weekly Docs Review: (\d{4}-\d\d-\d\d)(?: \((source-only|discord-only)\))?")
LABELS = ["docs", "automated", "weekly-review"]
MODES = ("full", "source-only", "discord-only", "discord-report")
SKIPS = ("reviewed", "low-only", "not-actionable", "covered", "open-pr-only")


def discord_leads(directory: Path, channels: list[str]) -> dict[str, int]:
    counts = Counter()
    for channel in channels:
        data = json.loads((directory / f"{channel}-repos.json").read_text(encoding="utf-8"))
        if not isinstance(data, dict) or data.get("channel") != channel or not isinstance(data.get("missing"), dict):
            raise ValueError(f"Invalid Discord summary for {channel}")
        for repo, count in data["missing"].items():
            if not re.fullmatch(r"[A-Za-z0-9-]+/[A-Za-z0-9_.-]+", repo) or type(count) is not int or count < 1:
                raise ValueError("Invalid Discord repository count")
            counts[repo.lower()] += count
    return dict(counts.most_common())


def summarize(report: dict, leads: dict[str, int], mode: str, *, preview: bool = False) -> tuple[str, bool, bool]:
    coverage = report.get("coverage")
    if (not isinstance(report.get("issues"), list) or not isinstance(coverage, dict)
            or not isinstance(coverage.get("gaps"), list) or not isinstance(coverage.get("filtered", []), list)):
        raise ValueError("Incomplete page review report")
    counts = Counter(item["action"] for item in report["issues"])
    known = {"created", "updated", "retained", "closed-stale", "error", "skipped-stale-check"}
    if preview:
        known.add("dry-run")
    unknown = set(counts) - known - {f"skipped-{key}" for key in SKIPS}
    if unknown:
        raise ValueError("Unrecognized page review outcome")
    gaps = len(coverage["gaps"])
    incomplete = bool(counts["error"] or gaps)
    actionable = sum(counts[key] for key in ("created", "updated", "retained"))
    lines = ["## Source Watch", ""]
    if mode in {"discord-only", "discord-report"}:
        lines.append("Source scan skipped for this mode.")
    else:
        if preview:
            lines.append(f"- Proposed page reviews (preview) — {counts['dry-run']}")
        else:
            lines.extend([
                f"- Page issues created or updated — {counts['created']} created, {counts['updated']} updated",
                f"- Earlier reviews kept open — {counts['retained']}",
                f"- Stale page issues closed — {counts['closed-stale']}",
            ])
        lines.extend([
            f"- Pages protected by filters — {len(coverage.get('filtered', []))}",
            f"- Incomplete checks — {gaps}",
            f"- Issue errors — {counts['error']}",
        ])
        lines.extend(f"- Skipped ({key.replace('-', ' ')}) — {counts['skipped-' + key]}" for key in SKIPS)
        # Only reference local issue numbers. Titles can include upstream commit text.
        repo = os.environ.get("GITHUB_REPOSITORY", "")
        links = []
        for item in report["issues"]:
            if item["action"] in {"created", "updated", "retained"}:
                match = re.fullmatch(rf"https://github\.com/{re.escape(repo)}/issues/([1-9][0-9]*)", item.get("url", ""))
                if match:
                    links.append(f"[#{match[1]}]({match[0]})")
        if links:
            lines.extend(["", "Open page reviews — " + ", ".join(links)])
    lines.extend(["", "## Discord leads", ""])
    if mode == "source-only":
        lines.append("Discord scan skipped for this mode.")
    elif not leads:
        lines.append("No unlisted GitHub repositories found in the scanned channels.")
    else:
        lines.append(f"Verify these {len(leads)} repositories against upstream sources before editing docs.\n")
        lines.extend(f"- `{repo}` ({count} links)" for repo, count in list(leads.items())[:20])
        if len(leads) > 20:
            lines.append(f"- See the reports for {len(leads) - 20} more.")
    return "\n".join(lines), bool(actionable or leads or incomplete), incomplete


def sync_tracker(repo: str, token: str, day: str, mode: str, body: str, run_url: str,
                 *, needs_review: bool, incomplete: bool) -> int:
    if mode not in {"full", "source-only", "discord-only"}:
        raise ValueError("This mode cannot edit issues")
    today = date.fromisoformat(day)
    title = f"Weekly Docs Review: {day}" + ("" if mode == "full" else f" ({mode})")
    existing = None
    older = []
    issues = open_issues(repo, lambda url: github_request("GET", url, token), "weekly-review")
    for issue in issues:
        match = TITLE.fullmatch(issue["title"])
        if not match or not managed(issue, "weekly-review", INTRO):
            continue
        if issue["title"] == title:
            existing = issue
        elif mode == "full" and date.fromisoformat(match[1]) < today:
            older.append(issue)

    if existing:
        current = existing
        # Leave earlier evidence intact when a retry failed partway through.
        if not incomplete:
            github_request("PATCH", existing["url"], token, {"body": body})
    else:
        current = github_request("POST", f"https://api.github.com/repos/{repo}/issues", token,
                                 {"title": title, "body": body, "labels": LABELS})

    def close(issue: dict, reason: str) -> None:
        github_request("POST", issue["comments_url"], token, {"body": f"{reason}\n\n{run_url}"})
        github_request("PATCH", issue["url"], token, {"state": "closed"})

    if not incomplete:
        if not needs_review:
            close(current, "No outstanding review leads for this scan. See the run summary for details.")
        for issue in older:
            close(issue, f"Superseded by the completed weekly review #{current['number']}.")
    return current["number"]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=MODES, required=True)
    parser.add_argument("--report-dir", type=Path, required=True)
    parser.add_argument("--channel", action="append", default=[])
    parser.add_argument("--after", required=True)
    parser.add_argument("--before", required=True)
    parser.add_argument("--date", required=True)
    parser.add_argument("--dry-run", action="store_true", help="Prepare reports without using GitHub.")
    args = parser.parse_args()
    directory = args.report_dir
    repo_url = f"{os.environ.get('GITHUB_SERVER_URL', 'https://github.com')}/{os.environ.get('GITHUB_REPOSITORY', '')}"
    run_url = f"{repo_url}/actions/runs/{os.environ.get('GITHUB_RUN_ID', '')}"
    preview = args.dry_run or args.mode == "discord-report"
    source = args.mode in {"source-only", "full"}
    report = {"issues": [], "coverage": {"gaps": []}}
    if source:
        report = json.loads((directory / "per-page-issues.json").read_text(encoding="utf-8"))
    if args.mode != "source-only" and (len(args.channel) != 2 or len(set(args.channel)) != 2):
        raise ValueError("Expected general and development channel summaries")
    leads = discord_leads(directory, args.channel) if args.mode != "source-only" else {}
    detail, needs_review, incomplete = summarize(report, leads, args.mode, preview=preview)
    window = f"Window: {args.after} to {args.before} UTC."
    if source:
        window += " Source Watch checks through the scan time."
    if preview:
        window += " Preview only. No issues or labels changed."
    body = (
        f"{INTRO}\n\nMode: `{args.mode}`\n\n"
        f"{window}\n\n"
        f"[Reports and run details]({run_url})\n\n{detail}\n"
    )
    (directory / "issue-body.md").write_text(body, encoding="utf-8")
    if not preview:
        number = sync_tracker(os.environ["GITHUB_REPOSITORY"], os.environ["GITHUB_TOKEN"],
                              args.date, args.mode, body, run_url, needs_review=needs_review, incomplete=incomplete)
        body += f"\n[Tracking issue #{number}]({repo_url}/issues/{number})\n"
    if summary := os.environ.get("GITHUB_STEP_SUMMARY"):
        with Path(summary).open("a", encoding="utf-8") as output:
            output.write(body)
    else:
        print(body)
    return int(incomplete)


if __name__ == "__main__":
    raise SystemExit(main())
