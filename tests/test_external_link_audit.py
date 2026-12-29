from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT / "tools"
sys.path.insert(0, str(TOOLS))

import external_link_audit as audit  # noqa: E402


class ExternalLinkCollectionTests(unittest.TestCase):
    def test_exact_canonical_is_local_but_ordinary_links_and_mismatches_still_get_http(self):
        with tempfile.TemporaryDirectory() as directory:
            docs, site = Path(directory) / "docs", Path(directory) / "site"
            docs.mkdir()
            (docs / "Guide.md").touch()
            (site / "Guide").mkdir(parents=True)
            page = site / "Guide/index.html"
            correct = "https://docs.ergoplatform.com/Guide/"
            wrong = "https://docs.ergoplatform.com/guide/"
            page.write_text(f'<link rel="canonical" href="{correct}"><link rel="canonical" href="{wrong}">')
            self.assertEqual(set(audit.collect_urls(site)[0]), {correct, wrong})
            found, excluded, _ = audit.collect_urls(site, docs=docs)
            self.assertEqual(set(found), {wrong})
            self.assertEqual(excluded[0]["url"], correct)
            page.write_text(page.read_text() + f'<a href="{correct}">Ordinary link</a>')
            self.assertEqual(set(audit.collect_urls(site, docs=docs)[0]), {correct, wrong})

    def test_parses_external_attributes_and_decodes_entities_once(self):
        with tempfile.TemporaryDirectory() as directory:
            site = Path(directory)
            (site / "index.html").write_text("""
                <script src="https://cdn.test/a.js">const text = '<a href="https://fake.test">';</script>
                <img src="//cdn.test/a.png"/>
                <iframe src="https://host.test/demo"></iframe>
                <link rel="stylesheet" href="https://cdn.test/a.css">
                <a href="https://host.test/swap?base=one&amp;quote=two#part">Dexy query</a>
                <!-- <img src="https://fake.test/"> -->
            """)
            self.assertEqual(set(audit.collect_urls(site)[0]), {
                "https://cdn.test/a.js", "https://cdn.test/a.png", "https://host.test/demo",
                "https://cdn.test/a.css", "https://host.test/swap?base=one&quote=two",
            })

    def test_only_locally_matched_source_buttons_skip_http(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            docs, site = Path(directory) / "docs", Path(directory) / "site"
            docs.mkdir()
            (docs / "mutual_credit.md").touch()
            (site / "mutual_credit").mkdir(parents=True)
            base = "https://github.com/ergoplatform/ergodocs"
            edit = base + "/edit/main/docs/mutual_credit.md"
            raw = base + "/raw/main/docs/mutual_credit.md"
            wrong_case = raw.replace("mutual", "Mutual")
            other_page = raw.replace("mutual_credit", "guide")
            other_branch = edit.replace("/main/", "/dev/")
            buttons = (edit, raw, wrong_case, other_page, other_branch)
            (site / "mutual_credit/index.html").write_text(
                "".join(f'<a class="md-content__button md-icon" href="{url}"></a>' for url in buttons)
                + f'<a href="{raw}">Ordinary citation</a>'
            )
            self.assertEqual(set(audit.collect_urls(site)[0]), set(buttons))
            found, excluded, _ = audit.collect_urls(site, docs=docs)
            self.assertEqual(set(found), {raw, wrong_case, other_page, other_branch})
            self.assertEqual({row["url"] for row in excluded}, {edit, raw})
            (docs / "mutual_credit.md").unlink()
            self.assertEqual(set(audit.collect_urls(site, docs=docs)[0]), set(buttons))

    def test_collects_sources_and_excludes_local_examples(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            site = Path(directory)
            (site / "nested").mkdir()
            (site / "index.html").write_text(
                """
                <a href="https://example.com/page#section">Example</a>
                <a href="http://localhost:9053/info">Local</a>
                <a href="http://192.168.0.10:9053/info">LAN</a>
                <a href="https://example.com/{address}">Placeholder</a>
                <link rel="preconnect" href="https://fonts.gstatic.com">
                <a href="https://fonts.gstatic.com">Font host link</a>
                """,
                encoding="utf-8",
            )
            (site / "nested" / "index.html").write_text(
                '<a href="https://example.com/page">Again</a>', encoding="utf-8"
            )

            sources, excluded, page_count = audit.collect_urls(site)

        self.assertEqual(page_count, 2)
        self.assertEqual(
            sources["https://example.com/page"], ["index.html", "nested/index.html"]
        )
        self.assertEqual(sources["https://fonts.gstatic.com"], ["index.html"])
        reasons = {(item["url"], item["reason"]) for item in excluded}
        self.assertIn(("http://localhost:9053/info", "local example host"), reasons)
        self.assertIn(
            ("http://192.168.0.10:9053/info", "private or local example address"),
            reasons,
        )
        self.assertIn(("https://example.com/{address}", "placeholder URL"), reasons)
        self.assertIn(("https://fonts.gstatic.com", "font preconnect"), reasons)

    def test_collects_scheme_relative_urls_and_keeps_exclusions(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            site = Path(directory)
            (site / "index.html").write_text(
                '<a href="//example.com/page#section">External</a>'
                '<a href="HTTPS://example.com/upper">Uppercase</a>'
                '<a href="//localhost/example">Local</a>'
                '<a href="/relative">Relative</a>', encoding="utf-8"
            )
            sources, excluded, _ = audit.collect_urls(site)
        self.assertEqual(set(sources), {
            "https://example.com/page", "https://example.com/upper"
        })
        self.assertEqual(excluded[0]["reason"], "local example host")

    def test_requires_rendered_html(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaisesRegex(ValueError, "No HTML files"):
                audit.collect_urls(Path(directory))


class ExternalLinkClassificationTests(unittest.TestCase):
    def test_rate_limits_pause_the_host_then_defer_without_faking_http_results(self):
        calls = []

        def check(url, *_args):
            calls.append(url)
            if url.startswith("https://busy.example"):
                return {"status": 429, "retry_after": "4"}
            return {"status": 200}

        urls = [f"https://busy.example/{i}" for i in range(3)] + ["https://other.example/"]
        limited = set()
        options = dict(workers=4, connect_timeout=1, read_timeout=1, browser_headers=False,
                       check_fn=check, progress_every=0, limited=limited)
        with patch.object(audit.time, "sleep") as pause:
            batch = audit.run_check_batch(urls, **options)
            retry = audit.run_check_batch([urls[0]], **options)
        pause.assert_called_once_with(4)
        self.assertEqual(limited, {"busy.example"})
        self.assertEqual([url for url in calls if "busy.example" in url], urls[:2])
        self.assertEqual(batch[urls[-1]]["status"], 200)
        for result in (batch[urls[2]], retry[urls[0]]):
            self.assertIsNone(result["status"])
            self.assertFalse(audit.needs_retry(result))
            self.assertEqual(audit.classify_attempt(result), ("warning", "Deferred after host rate limit"))

    def test_long_or_unrecognized_rate_limits_do_not_block_other_sites(self):
        urls = ["https://busy.example/a", "https://busy.example/b"]
        for value in ("3600", "Wed, 29 Dec 2027 12:00:00 GMT", "9" * 5000):
            with self.subTest(value=value[:24]), patch.object(audit.time, "sleep") as pause:
                batch = audit.run_check_batch(
                    urls, workers=2, connect_timeout=1, read_timeout=1, browser_headers=False,
                    check_fn=lambda *_: {"status": 429, "retry_after": value}, progress_every=0,
                )
                pause.assert_not_called()
                self.assertEqual(batch[urls[0]]["status"], 429)
                self.assertEqual(batch[urls[1]]["error"], "rate-limited")

    def test_retries_and_classifies_final_results(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            site = Path(directory)
            site.joinpath("index.html").write_text(
                """
                <a href="https://fixed.example">Fixed</a>
                <a href="https://missing.example">Missing</a>
                <a href="https://timeout.example">Timeout</a>
                <a href="https://blocked.example">Blocked</a>
                <a href="https://z.example/guide">Guide</a>
                """,
                encoding="utf-8",
            )
            calls: dict[str, int] = {}

            def fake_check(
                url: str, _connect: float, _read: float, browser_headers: bool
            ) -> dict:
                calls[url] = calls.get(url, 0) + 1
                if url == "https://fixed.example" and calls[url] > 1:
                    self.assertTrue(browser_headers)
                    return {"status": 200, "final_url": url, "error": None}
                if url == "https://fixed.example" or url == "https://missing.example":
                    return {"status": 404, "final_url": url, "error": None}
                if url == "https://blocked.example":
                    return {"status": 403, "final_url": url, "error": None}
                if url == "https://z.example/guide":
                    return {"status": 200, "final_url": "https://other.example/", "error": None}
                return {
                    "status": None,
                    "final_url": None,
                    "error": "read-timeout",
                    "detail": "slow",
                }

            report = audit.audit_site(
                site,
                workers=1,
                retry_workers=1,
                retries=1,
                retry_delay=0,
                progress_every=0,
                check_fn=fake_check,
            )

        results = {item["url"]: item for item in report["results"]}
        self.assertEqual(results["https://fixed.example"]["outcome"], "ok")
        self.assertEqual(results["https://missing.example"]["outcome"], "actionable")
        self.assertEqual(results["https://timeout.example"]["outcome"], "warning")
        self.assertEqual(results["https://blocked.example"]["outcome"], "warning")
        self.assertEqual(results["https://z.example/guide"]["outcome"], "warning")
        self.assertEqual(report["summary"], {"ok": 1, "warning": 3, "actionable": 1})
        rendered = audit.render_markdown(report)
        self.assertLess(rendered.index("homepage of other.example"), rendered.index("HTTP 403"))
        self.assertEqual(calls["https://z.example/guide"], 1)
        self.assertEqual(calls["https://missing.example"], 2)
        self.assertEqual(calls["https://blocked.example"], 1)

    def test_homepage_redirects_get_review_even_after_http_success(self) -> None:
        for source, target, expected in (
            ("https://old.example/", "https://other.example/", "warning"),
            ("https://old.example/article", "https://old.example/", "warning"),
            ("https://old.example/stats", "https://new.example/home", "warning"),
            ("https://old.example/post", "https://old.example/index.html", "warning"),
            ("https://old.example/?id=42", "https://old.example/", "warning"),
            ("http://old.example", "https://www.old.example/", "ok"),
            ("http://old.example/index.html", "https://old.example/", "ok"),
            ("https://old.example/a", "https://new.example/a", "ok"),
            ("https://old.example/a", "https://new.example/?id=42", "ok"),
            ("https://old.example/a", "https://old.example/#a", "ok"),
        ):
            with self.subTest(source=source, target=target):
                outcome, reason = audit.classify_attempt({"status": 200, "final_url": target}, url=source)
                self.assertEqual(outcome, expected)
                if expected == "warning":
                    self.assertIn("homepage of " + audit.parsed_host(target), reason)

    def test_invalid_url_is_actionable_without_retry(self) -> None:
        attempt = audit.check_url("https://example.com:bad", 1, 1)
        self.assertEqual(attempt["error"], "invalid-url")
        self.assertFalse(audit.needs_retry(attempt))
        self.assertEqual(audit.classify_attempt(attempt)[0], "actionable")

    def test_dns_detection_is_narrower_than_generic_connection_error(self) -> None:
        self.assertEqual(audit.connection_error_kind("Failed to resolve host"), "dns")
        self.assertEqual(
            audit.connection_error_kind("Connection reset by peer"), "connection"
        )


class ExternalLinkReportTests(unittest.TestCase):
    def sample_report(self, actionable: int = 1) -> dict:
        items = [{"url": "https://valid.example", "outcome": "ok"}]
        if actionable:
            items.append(
                {
                    "url": "https://missing.example",
                    "pages": ["guide/index.html"],
                    "outcome": "actionable",
                    "reason": "HTTP 404 after retry",
                }
            )
        return {
            "generated": "2026-09-08T00:00:00+00:00",
            "html_pages": 1,
            "unique_external_urls": len(items),
            "checked_urls": len(items),
            "excluded_urls": 0,
            "summary": {"ok": 1, "warning": 0, "actionable": actionable},
            "results": items,
            "excluded": [],
        }

    def test_markdown_contains_actionable_source(self) -> None:
        markdown = audit.render_markdown(self.sample_report())
        self.assertIn("https://missing.example", markdown)
        self.assertIn("`guide/index.html`", markdown)

    def test_sync_issue_updates_one_and_closes_duplicate(self) -> None:
        calls: list[tuple[str, str, dict | None]] = []
        existing = [
            {
                "number": 10,
                "title": audit.ISSUE_TITLE,
                "url": "https://api.github.test/issues/10",
                "html_url": "https://github.test/issues/10",
                "comments_url": "https://api.github.test/issues/10/comments",
            },
            {
                "number": 11,
                "title": audit.ISSUE_TITLE,
                "url": "https://api.github.test/issues/11",
                "html_url": "https://github.test/issues/11",
                "comments_url": "https://api.github.test/issues/11/comments",
            },
        ]
        for item in existing:
            item["labels"] = [{"name": label} for label in (*audit.ISSUE_LABELS, "maintainer")]
            item["body"] = audit.ISSUE_INTRO
        existing.append({**existing[0], "number": 12, "url": "manual", "body": "A user report"})

        def fake_request(
            method: str, url: str, _token: str, payload: dict | None = None
        ):
            calls.append((method, url, payload))
            if method == "GET":
                return existing
            if method == "PATCH" and url.endswith("/10"):
                return existing[0]
            return {}

        with patch.object(audit, "github_request", side_effect=fake_request):
            result = audit.sync_issue(
                self.sample_report(), "org/repo", "token", "https://run.test"
            )

        self.assertEqual(result["action"], "updated")
        self.assertEqual(result["closed_duplicates"], 1)
        self.assertFalse(any(url == "manual" for _, url, _ in calls))
        self.assertFalse(any("labels" in data for method, _, data in calls if method == "PATCH"))
        self.assertTrue(
            any(
                method == "PATCH"
                and url.endswith("/11")
                and payload == {"state": "closed"}
                for method, url, payload in calls
            )
        )

    def test_warned_link_only_keeps_a_previously_reported_failure_open(self):
        report = self.sample_report()
        original = audit.issue_body(report, "")
        report["results"][-1].update(outcome="warning", reason="HTTP 429")
        report["summary"].update(actionable=0, warning=1)
        with patch.object(audit, "find_open_issues", return_value=[]), \
                patch.object(audit, "github_request") as request:
            self.assertEqual(audit.sync_issue(report, "org/repo", "token", "")["action"], "clean")
            request.assert_not_called()
        issue = {"url": "issue/10", "body": original}
        with patch.object(audit, "find_open_issues", return_value=[issue]), \
                patch.object(audit, "github_request", return_value=issue) as request:
            for _ in range(2):
                self.assertEqual(audit.sync_issue(report, "org/repo", "token", "")["action"], "updated")
                issue["body"] = request.call_args.args[3]["body"]
                self.assertIn("Previously reported links", issue["body"])
                self.assertIn("HTTP 429", issue["body"])

    def test_sync_issue_closes_existing_when_clean(self) -> None:
        issue = {
            "number": 10,
            "labels": [{"name": label} for label in audit.ISSUE_LABELS],
            "body": audit.ISSUE_INTRO,
            "title": audit.ISSUE_TITLE,
            "url": "https://api.github.test/issues/10",
            "html_url": "https://github.test/issues/10",
            "comments_url": "https://api.github.test/issues/10/comments",
        }

        def fake_request(
            method: str, url: str, _token: str, payload: dict | None = None
        ):
            if method == "GET":
                return [issue]
            return {}

        with patch.object(audit, "github_request", side_effect=fake_request) as request:
            result = audit.sync_issue(
                self.sample_report(actionable=0), "org/repo", "token", ""
            )

        self.assertEqual(result["action"], "closed")
        request.assert_any_call("PATCH", issue["url"], "token", {"state": "closed"})

    def test_empty_inconsistent_or_incomplete_audit_cannot_close_issues(self):
        valid = self.sample_report()
        for change in (
            {"html_pages": 0}, {"checked_urls": 3}, {"results": []},
            {"excluded_urls": 1}, {"excluded": [{}]}, {"unique_external_urls": 3},
            {"summary": {"ok": 2, "actionable": 0, "warning": 0}},
            {"results": [valid["results"][0]] * 2}, {"results": [{"outcome": "unknown"}]},
            {"checked_urls": 0, "results": [], "summary": {"ok": 0, "warning": 0, "actionable": 0}},
        ):
            with self.subTest(change=change), patch.object(audit, "github_request") as api:
                with self.assertRaises(ValueError):
                    audit.sync_issue({**valid, **change}, "org/repo", "token", "")
                api.assert_not_called()


if __name__ == "__main__":
    unittest.main()
