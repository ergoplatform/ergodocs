#!/usr/bin/env python3
"""Open page-specific documentation update issues from Source Watch candidates."""

from __future__ import annotations

import argparse
from datetime import date
import json
import os
from pathlib import Path
import re
import sys
from typing import Any
from urllib.error import HTTPError
from urllib.request import Request, urlopen

if __package__:
    from . import docs_update_candidates as candidates
    from .review_issues import labels_of, managed, open_issues
else:
    import docs_update_candidates as candidates
    from review_issues import labels_of, managed, open_issues


ISSUE_INTRO = "Automated documentation update lead."


def github_request(method: str, url: str, token: str, payload: dict[str, Any] | None = None) -> Any:
    headers = {
        "Accept": "application/vnd.github+json",
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
        "User-Agent": "ergodocs-weekly-docs-prs",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    request = Request(url, data=data, headers=headers, method=method)
    with urlopen(request, timeout=20) as response:
        raw = response.read().decode("utf-8")
        return json.loads(raw) if raw else {}


def github_get(url: str, token: str) -> Any:
    return github_request("GET", url, token)


def format_http_error(exc: HTTPError) -> str:
    try:
        body = json.loads(exc.read().decode("utf-8"))
    except Exception:
        body = {}
    if isinstance(body, dict) and body.get("message"):
        return f"HTTP {exc.code}: {body['message']}"
    return f"HTTP {exc.code}: {exc.reason}"


def safe_login(login: str) -> str:
    if not re.fullmatch(r"[A-Za-z0-9-]{1,39}", login):
        return ""
    if login.endswith("[bot]") or login.lower().endswith("-bot"):
        return ""
    return login


def watched_sources(page: dict[str, Any]) -> list[str]:
    lines: list[str] = []
    for source in page.get("sources", []):
        repo = source.get("repo", "")
        branch = source.get("branch", "")
        for path in source.get("paths", []):
            source_path = path.get("path", "")
            if repo and source_path:
                lines.append(f"{repo}@{branch}/{source_path}")
    return lines


def body_for_candidate(candidate: candidates.Candidate, report: dict[str, Any], artifact_url: str, window: str) -> str:
    changes = candidates.unique_changes(candidate.changes)
    authors = sorted({safe_login(str(change.get("author_login", ""))) for change in changes})
    authors = [author for author in authors if author]
    page = candidate.page

    lines = [
        ISSUE_INTRO,
        "",
        f"Likely update: add or adjust documentation for **{candidate.subject}**.",
        "Please verify the source links, then update the page if the feature or behavior is not already covered.",
        "",
        "Discord is treated as leads only; docs changes must be verified against source repos, releases, issues, EIPs, or maintainer confirmation.",
        "",
        f"Page: `{candidate.page_path}`",
        f"Review window: `{window}`",
        f"Last reviewed: `{page.get('last_reviewed') or 'missing'}`",
        f"Generated: `{report.get('generated', '')}`",
        "",
        "Why this issue exists:",
        candidate.reason,
        "",
    ]

    sources = watched_sources(page)
    if sources:
        lines.extend(["Watched paths for this page:"])
        for source in sources:
            lines.append(f"- `{source}`")
        lines.append("")

    if authors:
        lines.extend(["Possible reviewers from source changes:", ", ".join(authors), ""])

    if artifact_url:
        lines.extend(["Weekly report artifact:", artifact_url, ""])

    lines.extend(["Likely relevant source changes:", ""])
    for change in changes:
        author = safe_login(str(change.get("author_login") or "")) or "unknown"
        paths = ", ".join(f"`{path}`" for path in change.get("paths", [])) or f"`{change.get('path', '')}`"
        lines.append(
            f"- `{change.get('repo', '')}` {change.get('date', '')} `{change.get('sha', '')}` "
            f"[{change.get('severity', 'unknown')}] {change.get('message', '')} ({author})"
        )
        lines.append(f"  Paths: {paths}")
        if change.get("url"):
            lines.append(f"  {change['url']}")

    source_of_truth = page.get("source_of_truth") or []
    if source_of_truth:
        lines.extend(["", "Source of truth:"])
        for source in source_of_truth:
            lines.append(f"- {source}")

    lines.extend(
        [
            "",
            "Before closing:",
            "- Verify source changes against durable upstream sources.",
            "- Add the missing feature, behavior, option, endpoint, or caveat naturally if it is not already covered.",
            "- If the page already covers the change, comment briefly and close as already covered.",
            "- Do not mention Discord scans or internal reports in public docs.",
            "- Run `source_watch.py scan --strict`, `nav_audit.py --strict`, `structure_audit.py --strict`, `git diff --check`, and `mkdocs build`.",
        ]
    )
    return "\n".join(lines) + "\n"


def source_watch_issues(repo: str, token: str) -> list[dict[str, Any]]:
    return open_issues(repo, lambda url: github_get(url, token), "source-watch")


def issue_page(issue: dict[str, Any]) -> str:
    """Match the generated page identity even when the suggested subject changes."""
    if not managed(issue, "source-watch", ISSUE_INTRO):
        return ""
    title = issue.get("title", "")
    page = title.rpartition(": ")[2]
    if not title.startswith(("Docs review needed: ", "Add info on ")) or not page.startswith("docs/"):
        return ""
    return page if f"Page: `{page}`" in issue["body"].splitlines() else ""


def covers_previous_leads(issue: dict[str, Any], page: dict[str, Any]) -> bool:
    """A rolling window cannot retire evidence older than the window unless reviewed."""
    since = max((source.get("since") or "" for source in page["sources"]), default="")
    reviewed = candidates.reviewed_date(page)
    through = reviewed.date().isoformat() if reviewed else ""
    if since <= through:
        return True
    lines = issue["body"].splitlines()
    try:
        start = lines.index("Likely relevant source changes:") + 1
    except ValueError:
        return False
    found = False
    for line in lines[start:]:
        if line in ("Source of truth:", "Before closing:"):
            break
        if not line.strip() or line.startswith("  "):
            continue
        match = re.match(r"^- `[^`]+` (\d{4}-\d\d-\d\d)(?=T|\s|$)", line)
        if not match or through < match[1] < since:
            return False
        try:
            date.fromisoformat(match[1])
        except ValueError:
            return False
        found = True
    return found


def create_or_update_issue(
    repo: str, title: str, body: str, labels: list[str], token: str, dry_run: bool,
    existing: dict[str, Any] | None = None,
) -> dict[str, str]:
    if dry_run:
        return {"title": title, "action": "dry-run", "url": ""}

    if existing:
        updates = {"title": title, "body": body}
        if set(labels) - labels_of(existing):
            updates["labels"] = sorted(labels_of(existing).union(labels))
        issue = github_request("PATCH", existing["url"], token, updates)
        return {"title": title, "action": "updated", "url": issue.get("html_url", "")}

    issue = github_request("POST", f"https://api.github.com/repos/{repo}/issues", token, {"title": title, "body": body, "labels": labels})
    return {"title": title, "action": "created", "url": issue.get("html_url", "")}


def closure_coverage(report: dict[str, Any]) -> tuple[set[str], list[str]]:
    """Only a verified scan of this page can retire its previous review."""
    pages = report.get("pages", [])
    names = [page.get("page", "") for page in pages]
    scope = report.get("scan_scope", {})
    if (
        scope.get("github") is not True
        or scope.get("new_only") is not False
        or scope.get("message_filtered") is not False
        or not pages
        or not all(names)
        or len(set(names)) != len(pages)
        or report.get("pages_watched") != len(pages)
        or report.get("metadata_errors")
        or report.get("path_errors")
    ):
        return set(), ["unverified-scan"]

    eligible = set()
    gaps = []
    for page in pages:
        sources = page.get("sources", [])
        checked = sources and all(
            source.get("paths") and all(isinstance(path.get("commits"), list) for path in source["paths"])
            for source in sources
        )
        if (
            not checked
            or candidates.incomplete_sources(page)
            or not isinstance(page.get("changes"), list)
            or not isinstance(page.get("all_refs_selected"), bool)
        ):
            gaps.append(page["page"])
        elif page["all_refs_selected"]:
            eligible.add(page["page"])
    return eligible, sorted(gaps)


def close_stale_issues(
    issues: list[dict], active_pages: set[str], token: str, eligible_pages: dict[str, dict],
) -> list[dict[str, str]]:
    results: list[dict[str, str]] = []
    for issue in issues:
        page = issue_page(issue)
        if not page or page in active_pages or page not in eligible_pages:
            continue
        title = issue["title"]
        if not covers_previous_leads(issue, eligible_pages[page]):
            results.append({"title": title, "action": "retained", "url": issue.get("html_url", "")})
            continue
        comment_url = str(issue.get("comments_url", ""))
        issue_url = str(issue.get("url", ""))
        if comment_url:
            github_request(
                "POST",
                comment_url,
                token,
                {"body": "Closing because the latest Source Watch candidate pass no longer marks this page change as actionable."},
            )
        github_request("PATCH", issue_url, token, {"state": "closed"})
        results.append({"title": title, "action": "closed-stale", "url": str(issue.get("html_url", ""))})
    return results


def main() -> int:
    parser = argparse.ArgumentParser(description="Create per-page docs update issues from Source Watch JSON.")
    parser.add_argument("--report", required=True, type=Path, help="Source Watch JSON report.")
    parser.add_argument("--repo", default=os.environ.get("GITHUB_REPOSITORY", ""), help="GitHub repo, owner/name.")
    parser.add_argument("--artifact-url", default="", help="Workflow artifact or run URL to include.")
    parser.add_argument("--window", default="", help="Review window label to include in issue bodies.")
    parser.add_argument("--include-reviewed", action="store_true", help="Open issues even when last_reviewed is on/after latest source change.")
    parser.add_argument("--include-low-only", action="store_true", help="Open issues when all matching source changes are low severity.")
    parser.add_argument("--include-not-actionable", action="store_true", help="Open issues even when no doc-relevant signal is found.")
    parser.add_argument("--include-covered", action="store_true", help="Open issues even when the page text already appears to mention the subject.")
    parser.add_argument("--include-open-prs", action="store_true", help="Treat open pull requests as candidate evidence. Use only for explicit roadmap/latest-work reviews.")
    parser.add_argument("--close-stale", action="store_true", help="Close old source-watch issues not present in the current candidate set.")
    parser.add_argument("--require-complete", action="store_true", help="Return failure after writing the summary if source checks are incomplete.")
    parser.add_argument("--output", type=Path, help="Write JSON issue action summary to this path.")
    parser.add_argument("--label", action="append", help="Label to apply to created or updated issues. Repeatable.")
    parser.add_argument("--dry-run", action="store_true", help="Print planned issue actions without writing.")
    args = parser.parse_args()

    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if not token and not args.dry_run:
        print("Missing GITHUB_TOKEN or GH_TOKEN", file=sys.stderr)
        return 2
    if not args.repo:
        print("Missing --repo or GITHUB_REPOSITORY", file=sys.stderr)
        return 2
    if not args.report.exists():
        print(f"Report not found: {args.report}", file=sys.stderr)
        return 2

    report = json.loads(args.report.read_text(encoding="utf-8"))
    labels = args.label or ["docs", "source-watch", "automated"]
    window = args.window or "unspecified"
    built, skipped = candidates.build_candidates(
        report,
        include_reviewed=args.include_reviewed,
        include_low_only=args.include_low_only,
        include_not_actionable=args.include_not_actionable,
        include_open_prs=args.include_open_prs,
        skip_covered=not args.include_covered,
    )

    results: list[dict[str, str]] = [*skipped]
    eligible, gaps = closure_coverage(report)
    active_pages = {candidate.page_path for candidate in built}
    issues = []
    if not args.dry_run and (built or (args.close_stale and eligible)):
        try:
            issues = source_watch_issues(args.repo, token or "")
        except (OSError, ValueError) as exc:
            message = format_http_error(exc) if isinstance(exc, HTTPError) else str(exc)
            results.append({"title": "read open source-watch issues", "action": "error", "url": message})
    by_page = {}
    for issue in issues:
        page = issue_page(issue)
        if page:
            by_page.setdefault(page, issue)
    lookup_failed = any(item["action"] == "error" for item in results)
    for candidate in built:
        if lookup_failed:
            break
        existing = by_page.get(candidate.page_path)
        if existing and (candidate.page_path not in eligible or not covers_previous_leads(existing, candidate.page)):
            results.append({"title": existing["title"], "action": "retained", "url": existing.get("html_url", "")})
            continue
        body = body_for_candidate(candidate, report, args.artifact_url, window)
        try:
            results.append(create_or_update_issue(args.repo, candidate.title, body, labels, token or "", args.dry_run, existing))
        except (OSError, ValueError) as exc:
            message = format_http_error(exc) if isinstance(exc, HTTPError) else str(exc)
            results.append({"title": candidate.title, "action": "error", "url": message})

    if args.close_stale:
        if args.dry_run or not eligible or any(result["action"] == "error" for result in results):
            results.append({"title": "close stale source-watch issues", "action": "skipped-stale-check", "url": ""})
        else:
            try:
                checked = {page["page"]: page for page in report["pages"] if page["page"] in eligible}
                results.extend(close_stale_issues(issues, active_pages, token or "", checked))
            except (OSError, ValueError) as exc:
                message = format_http_error(exc) if isinstance(exc, HTTPError) else str(exc)
                results.append({"title": "close stale source-watch issues", "action": "error", "url": message})

    output = json.dumps({
        "issues": results,
        "candidates": [candidate.as_dict() for candidate in built],
        "coverage": {
            "eligible": len(eligible),
            "gaps": gaps,
            "filtered": sorted(
                page["page"] for page in report["pages"] if page.get("all_refs_selected") is False
            ),
        },
    }, indent=2)
    if args.output:
        args.output.write_text(output + "\n", encoding="utf-8")
    print(output)
    return int(any(result["action"] == "error" for result in results) or bool(args.require_complete and gaps))


if __name__ == "__main__":
    raise SystemExit(main())
