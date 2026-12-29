#!/usr/bin/env python3
"""Audit external links in a rendered MkDocs site and maintain one GitHub issue."""

from __future__ import annotations

import argparse
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from html.parser import HTMLParser
import ipaddress
import json
import os
from pathlib import Path
import sys
import threading
import time
from typing import Any, Callable
from urllib.error import HTTPError
from urllib.parse import urldefrag, urlparse
from urllib.request import Request, urlopen

import requests

if __package__:
    from .internal_link_audit import expected_canonical, markdown_sources, source_buttons
    from .review_issues import managed, open_issues
else:
    from internal_link_audit import expected_canonical, markdown_sources, source_buttons
    from review_issues import managed, open_issues

ISSUE_TITLE = "External link audit: actionable failures"
ISSUE_INTRO = "Automated external-link audit found failures that remained actionable after validation and applicable retries."
ISSUE_LABELS = {
    "docs": ("0e8a16", "Documentation work"),
    "automated": ("bfdadc", "Created or updated by automation"),
    "link-check": ("d4c5f9", "External link audit"),
}
USER_AGENT = "ErgoDocs-Link-Audit/1.0 (+https://docs.ergoplatform.com)"
BROWSER_USER_AGENT = (
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/140 Safari/537.36"
)
ACTIONABLE_ERRORS = {"dns", "ssl", "redirect", "invalid-url"}
THREAD_LOCAL = threading.local()


def utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def request_session(browser_headers: bool = False) -> requests.Session:
    key = "browser_session" if browser_headers else "audit_session"
    value = getattr(THREAD_LOCAL, key, None)
    if value is None:
        value = requests.Session()
        value.headers.update(
            {
                "User-Agent": BROWSER_USER_AGENT if browser_headers else USER_AGENT,
                "Accept": "text/html,application/xhtml+xml,application/pdf,*/*;q=0.8",
                "Accept-Language": "en-GB,en;q=0.9",
            }
        )
        setattr(THREAD_LOCAL, key, value)
    return value


def parsed_host(url: str) -> str:
    try:
        parsed = urlparse(url)
        host = parsed.hostname or ""
        _ = parsed.port
    except ValueError:
        return ""
    if parsed.scheme not in {"http", "https"} or not host:
        return ""
    return host.rstrip(".").lower()


def exclusion_reason(url: str, *, preconnect: bool = False) -> str | None:
    if "{" in url or "}" in url:
        return "placeholder URL"

    host = parsed_host(url)
    if not host:
        return None
    if host == "localhost" or host.endswith(".localhost"):
        return "local example host"

    try:
        address = ipaddress.ip_address(host.strip("[]"))
    except ValueError:
        address = None
    if address and (
        address.is_private
        or address.is_loopback
        or address.is_link_local
        or address.is_reserved
        or address.is_unspecified
        or not address.is_global
    ):
        return "private or local example address"

    parsed = urlparse(url)
    if (
        preconnect
        and host == "fonts.gstatic.com"
        and parsed.path in {"", "/"}
        and not parsed.query
    ):
        return "font preconnect"
    return None


class ExternalReferences(HTMLParser):
    """Collect URL attributes without constructing a DOM for the entire page."""

    attributes = {"a": "href", "img": "src", "script": "src", "link": "href", "iframe": "src"}

    def __init__(self):
        super().__init__()
        self.links: list[tuple[str, str, dict]] = []

    def handle_starttag(self, tag, attrs):
        if tag in self.attributes:
            values = dict(attrs)
            raw = (values.get(self.attributes[tag]) or "").strip()
            if raw.lower().startswith(("http://", "https://", "//")):
                self.links.append((tag, raw, values))


def collect_urls(site: Path, *, docs: Path | None = None) -> tuple[dict[str, list[str]], list[dict[str, Any]], int]:
    if not site.is_dir():
        raise ValueError(f"Site directory not found: {site}")

    found: dict[str, set[str]] = defaultdict(set)
    excluded: dict[tuple[str, str], set[str]] = defaultdict(set)
    pages = sorted(site.rglob("*.html"))
    sources = markdown_sources(docs) if docs else set()
    if not pages:
        raise ValueError(f"No HTML files found under: {site}")

    for page in pages:
        parsed = ExternalReferences()
        parsed.feed(page.read_text(encoding="utf-8", errors="ignore"))
        parsed.close()
        source = page.relative_to(site).as_posix()
        buttons = source_buttons(source, sources)
        for tag, raw, attrs in parsed.links:
            # HTMLParser has already decoded attribute entities.
            url = "https:" + raw if raw.startswith("//") else raw
            scheme, rest = url.split(":", 1)
            url = scheme.lower() + ":" + rest
            try:
                url = urldefrag(url)[0]
            except ValueError:
                url = url.split("#", 1)[0]
            rel = (attrs.get("rel") or "").lower().split()
            reason = exclusion_reason(url, preconnect=tag == "link" and "preconnect" in rel)
            if tag == "a" and raw in buttons and "md-content__button" in (attrs.get("class") or "").split():
                reason = "source button checked against local Markdown"
            elif buttons and tag == "link" and "canonical" in rel and raw == expected_canonical(source):
                reason = "canonical URL checked against local page"
            if reason:
                excluded[(url, reason)].add(source)
            else:
                found[url].add(source)

    excluded_rows = [
        {"url": url, "reason": reason, "pages": sorted(source_pages)}
        for (url, reason), source_pages in sorted(excluded.items())
    ]
    return (
        {url: sorted(source_pages) for url, source_pages in found.items()},
        excluded_rows,
        len(pages),
    )


def connection_error_kind(detail: str) -> str:
    lowered = detail.lower()
    dns_markers = (
        "name resolution",
        "failed to resolve",
        "nodename nor servname",
        "temporary failure in name resolution",
        "no address associated with hostname",
        "getaddrinfo failed",
    )
    return "dns" if any(marker in lowered for marker in dns_markers) else "connection"


def check_url(
    url: str,
    connect_timeout: float,
    read_timeout: float,
    browser_headers: bool = False,
) -> dict[str, Any]:
    if not parsed_host(url):
        return {
            "status": None,
            "final_url": None,
            "error": "invalid-url",
            "detail": "Invalid HTTP(S) URL",
        }

    try:
        with request_session(browser_headers).get(
            url,
            allow_redirects=True,
            stream=True,
            timeout=(connect_timeout, read_timeout),
        ) as response:
            return {
                "status": response.status_code,
                "final_url": response.url,
                "error": None,
                **({"retry_after": response.headers.get("Retry-After")} if response.status_code == 429 else {}),
            }
    except requests.exceptions.SSLError as exc:
        kind = "ssl"
        detail = str(exc)
    except requests.exceptions.TooManyRedirects as exc:
        kind = "redirect"
        detail = str(exc)
    except requests.exceptions.ConnectTimeout as exc:
        kind = "connect-timeout"
        detail = str(exc)
    except requests.exceptions.ReadTimeout as exc:
        kind = "read-timeout"
        detail = str(exc)
    except requests.exceptions.ConnectionError as exc:
        detail = str(exc)
        kind = connection_error_kind(detail)
    except requests.RequestException as exc:
        kind = "request"
        detail = str(exc)
    except Exception as exc:
        kind = "invalid-url"
        detail = str(exc)
    return {"status": None, "final_url": None, "error": kind, "detail": detail[:500]}


def needs_retry(attempt: dict[str, Any]) -> bool:
    if attempt.get("error") in {"invalid-url", "rate-limited"}:
        return False
    status = attempt.get("status")
    return (
        attempt.get("error") is not None
        or status in {404, 408, 410, 425}
        or (isinstance(status, int) and status >= 500)
    )


def homepage_redirect(url: str, final_url: str | None) -> bool:
    """Catch lost deep links and moves to a different site's homepage."""
    if not final_url or url == final_url:
        return False
    before, after = parsed_host(url), parsed_host(final_url)
    if not before or not after:
        return False
    home_paths = {"", "home", "index.html"}
    destination = urlparse(final_url)
    if (
        destination.path.strip("/").lower() not in home_paths
        or destination.params or destination.query or destination.fragment
    ):
        return False
    source = urlparse(url)
    return bool(
        source.path.strip("/").lower() not in home_paths or source.params or source.query
        or before.removeprefix("www.") != after.removeprefix("www.")
    )


def classify_attempt(attempt: dict[str, Any], *, url: str = "") -> tuple[str, str]:
    status = attempt.get("status")
    error = attempt.get("error")
    if error == "rate-limited":
        return "warning", "Deferred after host rate limit"
    if isinstance(status, int) and status < 400:
        if homepage_redirect(url, attempt.get("final_url")):
            return "warning", f"HTTP {status} redirected to the homepage of {parsed_host(attempt['final_url'])}"
        return "ok", f"HTTP {status}"
    if status in {404, 410}:
        return "actionable", f"HTTP {status} after retry"
    if error in ACTIONABLE_ERRORS:
        return "actionable", f"Persistent {error} failure"
    if isinstance(status, int):
        return "warning", f"HTTP {status}"
    return "warning", f"Persistent {error or 'request'} failure"


CheckFunction = Callable[[str, float, float, bool], dict[str, Any]]


def run_check_batch(
    urls: list[str],
    *,
    workers: int,
    connect_timeout: float,
    read_timeout: float,
    browser_headers: bool,
    check_fn: CheckFunction,
    progress_every: int,
    limited: set[str] | None = None,
) -> dict[str, dict[str, Any]]:
    # The sorted input can contain thousands of consecutive GitHub links.
    # Run different hosts in parallel, never a burst against a single host.
    groups = defaultdict(list)
    for url in urls:
        groups[parsed_host(url)].append(url)
    if limited is None:
        limited = set()

    def check_host(links: list[str], blocked: bool) -> tuple[dict, bool]:
        results = {}
        paused = False
        for index, url in enumerate(links):
            if blocked:
                results[url] = {"status": None, "final_url": None, "error": "rate-limited"}
                continue
            try:
                results[url] = check_fn(url, connect_timeout, read_timeout, browser_headers)
            except Exception as exc:
                results[url] = {
                    "status": None,
                    "final_url": None,
                    "error": "request",
                    "detail": str(exc)[:500],
                }
            if results[url].get("status") == 429:
                delay = str(results[url].get("retry_after") or "60").strip()
                # Wait at most once per host. Defer long or ambiguous deadlines
                # instead of requesting another URL before the server allows it.
                if paused or index + 1 == len(links) or len(delay) > 2 or not delay.isdecimal() or int(delay) > 60:
                    blocked = True
                else:
                    time.sleep(max(1, int(delay)))
                    paused = True
        return results, blocked

    checked: dict[str, dict[str, Any]] = {}
    with ThreadPoolExecutor(max_workers=workers) as pool:
        futures = {
            pool.submit(check_host, links, host in limited): host
            for host, links in sorted(groups.items(), key=lambda pair: -len(pair[1]))
        }
        for future in as_completed(futures):
            results, blocked = future.result()
            if blocked:
                limited.add(futures[future])
            checked.update(results)
            if progress_every and len(checked) % progress_every < len(results):
                print(f"processed {len(checked)}/{len(urls)}", file=sys.stderr, flush=True)
    return checked


def audit_site(
    site: Path,
    *,
    docs: Path | None = None,
    workers: int = 16,
    retry_workers: int = 6,
    connect_timeout: float = 8,
    read_timeout: float = 20,
    retry_connect_timeout: float = 12,
    retry_read_timeout: float = 35,
    retries: int = 2,
    retry_delay: float = 1,
    progress_every: int = 100,
    check_fn: CheckFunction = check_url,
) -> dict[str, Any]:
    sources, excluded, html_pages = collect_urls(site, docs=docs)
    urls = sorted(sources)
    attempts: dict[str, list[dict[str, Any]]] = {url: [] for url in urls}
    pending = urls
    limited: set[str] = set()

    for round_index in range(retries + 1):
        if not pending:
            break
        if round_index and retry_delay:
            time.sleep(retry_delay)
        batch = run_check_batch(
            pending,
            workers=workers if round_index == 0 else retry_workers,
            connect_timeout=(
                connect_timeout if round_index == 0 else retry_connect_timeout
            ),
            read_timeout=read_timeout if round_index == 0 else retry_read_timeout,
            browser_headers=round_index > 0,
            check_fn=check_fn,
            progress_every=progress_every,
            limited=limited,
        )
        for url, attempt in batch.items():
            attempts[url].append({"attempt": round_index + 1, **attempt})
        pending = [url for url in pending if needs_retry(attempts[url][-1])]

    results: list[dict[str, Any]] = []
    for url in urls:
        final = attempts[url][-1]
        outcome, reason = classify_attempt(final, url=url)
        results.append(
            {
                "url": url,
                "pages": sources[url],
                "outcome": outcome,
                "reason": reason,
                "status": final.get("status"),
                "final_url": final.get("final_url"),
                "error": final.get("error"),
                "detail": final.get("detail"),
                "attempts": attempts[url],
            }
        )

    counts = {
        name: sum(item["outcome"] == name for item in results)
        for name in ("ok", "warning", "actionable")
    }
    return {
        "generated": utc_now(),
        "site": str(site),
        "html_pages": html_pages,
        "unique_external_urls": len(
            set(urls) | {str(item["url"]) for item in excluded}
        ),
        "checked_urls": len(urls),
        "excluded_urls": len(excluded),
        "summary": counts,
        "results": results,
        "excluded": excluded,
    }


def markdown_cell(value: str) -> str:
    return value.replace("|", "\\|").replace("\n", " ")


def source_cell(pages: list[str], limit: int = 3) -> str:
    shown = [f"`{markdown_cell(page)}`" for page in pages[:limit]]
    if len(pages) > limit:
        shown.append(f"+{len(pages) - limit} more")
    return "<br>".join(shown)


def result_table(items: list[dict[str, Any]], limit: int | None = None) -> list[str]:
    selected = items if limit is None else items[:limit]
    lines = ["| URL | Result | Source pages |", "| --- | --- | --- |"]
    for item in selected:
        lines.append(
            f"| `{markdown_cell(str(item['url']))}` | {markdown_cell(str(item['reason']))} | "
            f"{source_cell(item.get('pages', []))} |"
        )
    if limit is not None and len(items) > limit:
        lines.append(f"| _{len(items) - limit} more_ | See JSON artifact | |")
    return lines


def render_markdown(report: dict[str, Any]) -> str:
    summary = report["summary"]
    actionable = [item for item in report["results"] if item["outcome"] == "actionable"]
    warnings = [item for item in report["results"] if item["outcome"] == "warning"]
    # Keep possible lost or repurposed domains above the warning table cutoff.
    warnings.sort(key=lambda item: not homepage_redirect(item["url"], item.get("final_url")))
    lines = [
        "# External Link Audit",
        "",
        f"Generated: `{report['generated']}`",
        "",
        f"- Rendered HTML pages: {report['html_pages']}",
        f"- Unique external URLs: {report['unique_external_urls']}",
        f"- URLs processed: {report['checked_urls']}",
        f"- Deferred after host rate limits: {sum(item.get('error') == 'rate-limited' for item in warnings)}",
        f"- Excluded examples, local links and verified page metadata: {report['excluded_urls']}",
        f"- Passed: {summary['ok']}",
        f"- Warnings: {summary['warning']}",
        f"- Actionable: {summary['actionable']}",
        "",
        "## Actionable Failures",
        "",
    ]
    lines.extend(
        result_table(actionable) if actionable else ["No actionable failures."]
    )
    lines.extend(["", "## Warnings", ""])
    lines.extend(result_table(warnings, limit=100) if warnings else ["No warnings."])
    lines.extend(
        [
            "",
            "Check homepage redirects for lost articles and repurposed domains. Warnings also include access controls, rate limits, server errors, ordinary connection failures, and timeouts. They do not create an issue automatically.",
            "",
        ]
    )
    return "\n".join(lines)


def issue_body(report: dict[str, Any], run_url: str, pending: list[dict] | None = None) -> str:
    actionable = [item for item in report["results"] if item["outcome"] == "actionable"]
    lines = [
        ISSUE_INTRO,
        "",
        f"Generated: `{report['generated']}`",
        f"Actionable failures: {len(actionable)}",
        f"Warnings: {report['summary']['warning']}",
    ]
    if run_url:
        lines.extend([f"Workflow report: {run_url}"])
    if actionable:
        lines.extend(["", *result_table(actionable, limit=25), ""])
    if pending:
        lines.extend(["", "### Previously reported links awaiting a definitive recheck", "",
                      *result_table(pending, limit=25), ""])
    lines.extend(
        [
            "Fix or replace each URL in its listed source page. Warnings remain in the uploaded JSON and Markdown reports for later rechecks.",
            "",
            "This issue closes when no actionable failures or pending rechecks remain.",
        ]
    )
    return "\n".join(lines) + "\n"


def github_request(
    method: str, url: str, token: str, payload: dict[str, Any] | None = None
) -> Any:
    headers = {
        "Accept": "application/vnd.github+json",
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
        "User-Agent": "ergodocs-external-link-audit",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    request = Request(url, data=data, headers=headers, method=method)
    with urlopen(request, timeout=20) as response:
        raw = response.read().decode("utf-8")
        return json.loads(raw) if raw else {}


def ensure_labels(repo: str, token: str) -> None:
    endpoint = f"https://api.github.com/repos/{repo}/labels"
    for name, (color, description) in ISSUE_LABELS.items():
        try:
            github_request(
                "POST",
                endpoint,
                token,
                {"name": name, "color": color, "description": description},
            )
        except HTTPError as exc:
            if exc.code != 422:
                raise
            errors = json.loads(exc.read()).get("errors", [])
            if not errors or not all(isinstance(error, dict) and error.get("code") == "already_exists" for error in errors):
                raise


def find_open_issues(repo: str, token: str) -> list[dict[str, Any]]:
    issues = open_issues(repo, lambda url: github_request("GET", url, token), "link-check")
    return [
        issue for issue in issues
        if issue.get("title") == ISSUE_TITLE and managed(issue, "link-check", ISSUE_INTRO)
    ]


def validate_issue_report(report: dict[str, Any]) -> None:
    """Do not mistake missing results or an empty build for a clean audit."""
    if (not isinstance(report, dict) or not isinstance(report.get("results"), list)
            or not isinstance(report.get("excluded"), list)):
        raise ValueError("Missing external link results")
    counts = {"ok": 0, "warning": 0, "actionable": 0}
    seen = set()
    for item in report["results"]:
        if not isinstance(item, dict) or item.get("outcome") not in counts:
            raise ValueError("Invalid external link result")
        url = item.get("url")
        if not isinstance(url, str) or not url or url in seen:
            raise ValueError("Missing or repeated external URL")
        seen.add(url)
        counts[item["outcome"]] += 1
    excluded = report["excluded"]
    if any(not isinstance(item, dict) or not isinstance(item.get("url"), str) or not item["url"] for item in excluded):
        raise ValueError("Invalid excluded URL")
    if (
        type(report.get("html_pages")) is not int or report["html_pages"] < 1
        or not seen or len(seen) != report.get("checked_urls")
        or len(excluded) != report.get("excluded_urls")
        or len(seen | {item["url"] for item in excluded}) != report.get("unique_external_urls")
        or counts != report.get("summary")
    ):
        raise ValueError("Empty or incomplete external link report")


def close_issue(issue: dict[str, Any], token: str, comment: str) -> None:
    comments_url = str(issue.get("comments_url", ""))
    if comments_url:
        github_request("POST", comments_url, token, {"body": comment})
    github_request("PATCH", str(issue["url"]), token, {"state": "closed"})


def sync_issue(
    report: dict[str, Any], repo: str, token: str, run_url: str, dry_run: bool = False
) -> dict[str, Any]:
    validate_issue_report(report)
    actionable = report["summary"]["actionable"]
    if dry_run:
        return {
            "title": ISSUE_TITLE,
            "action": "dry-run-update" if actionable else "dry-run-no-actionable",
            "url": "",
        }

    existing = find_open_issues(repo, token)
    # A 404 followed by a rate limit or timeout is not proof of a fix. Only
    # carry over warnings for URLs already listed in a managed issue table.
    previous = {line.split("` | ", 1)[0] for issue in existing
                for line in issue["body"].splitlines() if line.startswith("| `")}
    pending = [
        item for item in report["results"] if item["outcome"] == "warning"
        and f"| `{markdown_cell(item['url'])}" in previous
    ]
    if not actionable and not pending:
        for issue in existing:
            close_issue(
                issue,
                token,
                "Closing automatically because the latest audit found no actionable external-link failures. Warnings, if any, remain in the workflow report.",
            )
        return {
            "title": ISSUE_TITLE,
            "action": "closed" if existing else "clean",
            "url": str(existing[0].get("html_url", "")) if existing else "",
            "closed_duplicates": max(0, len(existing) - 1),
        }

    body = issue_body(report, run_url, pending)
    if existing:
        issue = github_request(
            "PATCH", str(existing[0]["url"]), token, {"body": body}
        )
        action = "updated"
    else:
        ensure_labels(repo, token)
        issue = github_request(
            "POST",
            f"https://api.github.com/repos/{repo}/issues",
            token,
            {"title": ISSUE_TITLE, "body": body, "labels": list(ISSUE_LABELS)},
        )
        action = "created"

    for duplicate in existing[1:]:
        close_issue(
            duplicate,
            token,
            f"Closing duplicate; tracking continues in {issue.get('html_url', ISSUE_TITLE)}.",
        )
    return {
        "title": ISSUE_TITLE,
        "action": action,
        "url": str(issue.get("html_url", "")),
        "closed_duplicates": max(0, len(existing) - 1),
    }


def positive_int(value: str) -> int:
    parsed = int(value)
    if parsed < 1:
        raise argparse.ArgumentTypeError("must be at least 1")
    return parsed


def nonnegative_int(value: str) -> int:
    parsed = int(value)
    if parsed < 0:
        raise argparse.ArgumentTypeError("must be at least 0")
    return parsed


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)

    scan = subparsers.add_parser(
        "scan", help="Check external URLs found in rendered HTML."
    )
    scan.add_argument("site", type=Path, help="Rendered MkDocs site directory.")
    scan.add_argument("--docs-dir", type=Path, help="Match generated source buttons locally before HTTP checks.")
    scan.add_argument("--json-report", required=True, type=Path)
    scan.add_argument("--markdown-report", required=True, type=Path)
    scan.add_argument("--workers", type=positive_int, default=16)
    scan.add_argument("--retry-workers", type=positive_int, default=6)
    scan.add_argument("--connect-timeout", type=float, default=8)
    scan.add_argument("--read-timeout", type=float, default=20)
    scan.add_argument("--retry-connect-timeout", type=float, default=12)
    scan.add_argument("--retry-read-timeout", type=float, default=35)
    scan.add_argument("--retries", type=nonnegative_int, default=2)
    scan.add_argument("--retry-delay", type=float, default=1)
    scan.add_argument("--progress-every", type=nonnegative_int, default=100)

    issue = subparsers.add_parser(
        "sync-issue", help="Create, update, deduplicate, or close the audit issue."
    )
    issue.add_argument("--report", required=True, type=Path)
    issue.add_argument("--repo", default=os.environ.get("GITHUB_REPOSITORY", ""))
    issue.add_argument("--run-url", default="")
    issue.add_argument("--output", type=Path)
    issue.add_argument("--dry-run", action="store_true")
    return parser


def main() -> int:
    args = build_parser().parse_args()
    if args.command == "scan":
        try:
            report = audit_site(
                args.site,
                docs=args.docs_dir,
                workers=args.workers,
                retry_workers=args.retry_workers,
                connect_timeout=args.connect_timeout,
                read_timeout=args.read_timeout,
                retry_connect_timeout=args.retry_connect_timeout,
                retry_read_timeout=args.retry_read_timeout,
                retries=args.retries,
                retry_delay=args.retry_delay,
                progress_every=args.progress_every,
            )
        except (OSError, ValueError) as exc:
            print(str(exc), file=sys.stderr)
            return 2
        args.json_report.parent.mkdir(parents=True, exist_ok=True)
        args.markdown_report.parent.mkdir(parents=True, exist_ok=True)
        args.json_report.write_text(
            json.dumps(report, indent=2) + "\n", encoding="utf-8"
        )
        args.markdown_report.write_text(render_markdown(report), encoding="utf-8")
        print(
            json.dumps(
                {
                    "summary": report["summary"],
                    "checked_urls": report["checked_urls"],
                    "excluded_urls": report["excluded_urls"],
                }
            )
        )
        return 0

    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN") or ""
    if not args.repo:
        print("Missing --repo or GITHUB_REPOSITORY", file=sys.stderr)
        return 2
    if not token and not args.dry_run:
        print("Missing GITHUB_TOKEN or GH_TOKEN", file=sys.stderr)
        return 2
    if not args.report.is_file():
        print(f"Report not found: {args.report}", file=sys.stderr)
        return 2
    try:
        report = json.loads(args.report.read_text(encoding="utf-8"))
        result = sync_issue(report, args.repo, token, args.run_url, args.dry_run)
    except (HTTPError, OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"Issue sync failed: {exc}", file=sys.stderr)
        return 1
    output = json.dumps(result, indent=2) + "\n"
    if args.output:
        args.output.write_text(output, encoding="utf-8")
    print(output, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
