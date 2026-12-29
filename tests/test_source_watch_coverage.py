"""Exercise scanning and issue selection without GitHub credentials or network calls."""
from __future__ import annotations

import argparse
import io
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

TOOLS = Path(__file__).resolve().parents[1] / "tools"
sys.path.insert(0, str(TOOLS))

import source_watch as watch
import weekly_docs_prs as weekly
from review_issues import open_issues


def scan(*flags, release=False, mixed=False):
    parser = argparse.ArgumentParser()
    watch.add_scan_args(parser)
    args = parser.parse_args(list(flags))
    shared = watch.SourceRef("org/project", ["setup.md"], "main", None, "narrow", release, None)
    other = watch.SourceRef("org/other", ["other.md"], "main", None, "narrow", False, None)
    pages = [
        watch.PageWatch(watch.ROOT / "docs" / name, "team", "2026-01-01", refs, [], None, watch.SourceIgnore())
        for name, refs in (("a.md", [shared, other] if mixed else [shared]), ("b.md", [shared]), ("c.md", [other]))
    ]
    with (
        patch.object(watch, "load_watches", return_value=pages),
        patch.object(watch, "validate", return_value=[]),
        patch.object(watch, "github_commits", return_value=[]) as commits,
        patch.object(watch, "github_releases", return_value=[]),
    ):
        result, _ = watch.run_scan(args)
    return result, commits.call_count


def review_issue(number=1, page="docs/a.md", changed="2026-02-02"):
    return {
        "number": number, "title": f"Add info on original setup: {page}",
        "labels": [{"name": name} for name in ("automated", "docs", "source-watch", "triage")],
        "body": (f"{weekly.ISSUE_INTRO}\n\nPage: `{page}`\n\nLikely relevant source changes:\n"
                 f"- `org/project` {changed}T12:00:00Z `change` [medium] Update setup (example)\n"),
        "url": f"https://api.github.test/issues/{number}",
        "html_url": f"https://github.test/issues/{number}",
    }


class ScanCoverageTests(unittest.TestCase):
    def test_query_pagination_cannot_silently_truncate_a_check(self):
        batch = [{"sha": str(i)} for i in range(100)]
        with patch.object(watch, "github_json", side_effect=[batch] * 3 + [[{"sha": "last"}]]):
            self.assertEqual(len(watch.github_paginated("url", None)), 301)
        with patch.object(watch, "github_json", side_effect=[batch, []]):
            self.assertEqual(len(watch.github_paginated("url", None, limit=100)), 100)
        for response in ({"error": "invalid"}, [{"sha": "one more"}]):
            with patch.object(watch, "github_json", side_effect=[batch, response]):
                with self.assertRaises(watch.URLError):
                    watch.github_paginated("url", None, limit=100)

    def test_issue_pagination_counts_prs_but_excludes_them_from_writes(self):
        first = [{"number": i, "pull_request": {}} for i in range(1, 101)]
        with patch.object(weekly, "github_get", side_effect=[first, [review_issue(101)]]) as get:
            self.assertEqual(weekly.source_watch_issues("org/repo", "token"), [review_issue(101)])
            self.assertIn("page=2", get.call_args.args[0])
        for bad in (first, {}, [None]):
            with patch.object(weekly, "github_get", side_effect=[first, bad]) as get:
                with self.assertRaises(ValueError):
                    open_issues("org/repo", get)

    def test_one_complete_snapshot_precedes_page_writes(self):
        report, _ = scan("--github")
        page = report["pages"][0]
        title = "Add info on new option: docs/a.md"
        candidate = weekly.candidates.Candidate(page, "docs/a.md", "option", title, [], "New option")
        original = review_issue(101)
        manual = {**review_issue(100), "title": title, "body": "Human report"}
        first = [{"number": i, "pull_request": {}} for i in range(1, 100)] + [manual]
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "scan.json"
            path.write_text(json.dumps(report))
            argv = ["weekly", "--repo", "org/docs", "--report", str(path), "--close-stale",
                    "--require-complete", "--label", "new-label"]
            for second in ([original], OSError("lookup failed")):
                with (
                    self.subTest(second=type(second).__name__),
                    patch.object(sys, "argv", argv),
                    patch.dict(os.environ, {"GITHUB_TOKEN": "fake"}),
                    patch.object(sys, "stdout", new_callable=io.StringIO) as out,
                    patch.object(weekly.candidates, "build_candidates", return_value=([candidate], [])),
                    patch.object(weekly, "github_get", side_effect=[first, second]) as get,
                    patch.object(weekly, "github_request", return_value=original) as write,
                ):
                    rc = weekly.main()
                    self.assertEqual(get.call_count, 2)
                    actions = [item["action"] for item in json.loads(out.getvalue())["issues"]]
                    if isinstance(second, OSError):
                        self.assertEqual(rc, 1)
                        self.assertEqual(actions, ["error", "skipped-stale-check"])
                        write.assert_not_called()
                    else:
                        self.assertEqual(rc, 0)
                        self.assertEqual(actions, ["updated"])
                        write.assert_called_once()
                        self.assertEqual(write.call_args.args[:2], ("PATCH", original["url"]))
                        payload = write.call_args.args[3]
                        self.assertEqual(payload["title"], title)
                        self.assertIn("triage", payload["labels"])
                        self.assertIn("new-label", payload["labels"])

    def test_strict_path_validation_fails_even_when_changes_are_allowed(self):
        parser = argparse.ArgumentParser()
        watch.add_scan_args(parser)
        args = parser.parse_args(["--strict", "--validate-paths", "--no-fail-on-changes"])
        with (
            patch.object(watch, "run_scan") as run_scan,
            patch.object(watch, "write_output"),
        ):
            run_scan.return_value = ({"metadata_errors": [], "path_errors": [{"error": "404"}]}, 0)
            self.assertEqual(watch.scan_command(args), 1)
            run_scan.return_value = ({"metadata_errors": [], "path_errors": []}, 1)
            self.assertEqual(watch.scan_command(args), 0)

    def test_query_cap_still_serves_cache_hits(self):
        report, calls = scan("--github", "--max-queries", "1")
        paths = [page["sources"][0]["paths"][0] for page in report["pages"]]
        self.assertEqual(calls, 1)
        self.assertEqual(report["queries_used"], 1)
        self.assertIn("commits", paths[0])
        self.assertEqual(paths[0], paths[1])
        self.assertIn("skipped", paths[2])

    def test_intentional_filters_do_not_authorise_closure_or_count_as_fetch_errors(self):
        report, _ = scan("--github", "--repo", "org/project", mixed=True)
        self.assertEqual(weekly.closure_coverage(report), ({"docs/b.md"}, []))
        report, _ = scan("--github", "--release-owner", "other", release=True)
        self.assertEqual(weekly.closure_coverage(report), ({"docs/c.md"}, []))
        report["pages"][2].pop("all_refs_selected")
        self.assertEqual(weekly.closure_coverage(report), (set(), ["docs/c.md"]))

    def test_unavailable_lookup_cannot_close_a_page_review(self):
        report, _ = scan("--github", "--max-queries", "1")
        report["pages"][0]["sources"][0]["release_error"] = "offline"
        self.assertEqual(weekly.closure_coverage(report), ({"docs/b.md"}, ["docs/a.md", "docs/c.md"]))

    def test_only_verified_pages_in_the_current_scan_are_eligible(self):
        report, _ = scan("--github", "--page", "b.md")
        self.assertEqual(weekly.closure_coverage(report)[0], {"docs/b.md"})
        for flags in [
            (),
            ("--github", "--max-queries", "0"),
            ("--github", "--new-only"),
            ("--github", "--ignore-message", "setup"),
        ]:
            with self.subTest(flags=flags):
                result, _ = scan(*flags)
                self.assertFalse(weekly.closure_coverage(result)[0])
        for bad in [
            dict(report, pages_watched=2),
            dict(report, path_errors=[{"page": "docs/b.md"}]),
            dict(report, metadata_errors=["missing path"]),
            dict(report, pages=[]),
            dict(report, scan_scope={"github": True, "new_only": False}),
        ]:
            self.assertFalse(weekly.closure_coverage(bad)[0])

    def test_only_stale_automated_issues_with_a_matching_page_are_considered(self):
        checked = {"sources": [{"since": "2026-02-01"}], "last_reviewed": "2026-01-01"}
        issues = [
            review_issue(), review_issue(2, "docs/b.md"), review_issue(3, "docs/unscanned.md"),
            {**review_issue(4), "labels": []}, {**review_issue(5), "body": "Human report"},
            {**review_issue(6), "title": "Add info on setup: docs/b.md"},
            {**review_issue(7), "pull_request": {}}, {**review_issue(8), "title": "Renamed manually"},
        ]
        with patch.object(weekly, "github_request") as write:
            result = weekly.close_stale_issues(
                issues, {"docs/b.md"}, "token", {"docs/a.md": checked, "docs/b.md": checked}
            )
        write.assert_called_once_with("PATCH", issues[0]["url"], "token", {"state": "closed"})
        self.assertEqual([r["title"] for r in result], [issues[0]["title"]])

    def test_old_unreviewed_lead_is_not_erased_by_a_shorter_scan(self):
        issue = review_issue(changed="2026-01-25")
        page = {"sources": [{"since": "2026-02-01"}], "last_reviewed": "2026-01-01"}
        with patch.object(weekly, "github_request") as write:
            result = weekly.close_stale_issues([issue], set(), "token", {"docs/a.md": page})
            self.assertEqual(result[0]["action"], "retained")
            write.assert_not_called()
        page["last_reviewed"] = "2026-01-25"
        self.assertTrue(weekly.covers_previous_leads(issue, page))

    def test_dates_in_old_issue_bodies_must_be_unambiguous(self):
        page = {"sources": [{"since": "2026-02-01"}], "last_reviewed": "2026-01-01"}
        issue = review_issue()
        issue["body"] = issue["body"].replace("\n", "\r\n") + "\r\nBefore closing:\r\n- Verify evidence"
        self.assertTrue(weekly.covers_previous_leads(issue, page))
        for changed in ("2026-02-31", "missing", ""):
            self.assertFalse(weekly.covers_previous_leads(review_issue(changed=changed), page))
        issue["body"] = issue["body"].replace("Before closing:", "- `other/repo` 2026-01-05 `sha`\nBefore closing:")
        self.assertFalse(weekly.covers_previous_leads(issue, page))

    def test_legacy_cli_recognizes_its_own_labelled_issues(self):
        report = {"pages": [{"page": "docs/a.md", "changes": [
            {"repo": "org/pkg", "page": "docs/a.md", "path": "src", "severity": "medium", "message": "Change"}
        ]}]}
        with patch.object(watch, "github_json", return_value=[]), \
                patch.object(watch, "github_request", return_value={}) as write:
            watch.create_or_update_issues(report, "org/repo", "token", False)
        payload = write.call_args.args[3]
        issue = {**payload, "url": "issue/2", "number": 2,
                 "labels": [{"name": label} for label in payload["labels"]]}
        manual = {**issue, "url": "issue/3", "number": 3, "labels": []}
        with patch.object(watch, "github_json", return_value=[issue, manual]), \
                patch.object(watch, "github_request", return_value={}) as update:
            watch.create_or_update_issues(report, "org/repo", "token", False)
        update.assert_called_once_with("PATCH", "issue/2", "token", {"body": payload["body"]})

    def test_dry_run_including_stale_check_is_fully_offline(self):
        report, _ = scan("--github")
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "scan.json"
            path.write_text(json.dumps(report), encoding="utf-8")
            argv = ["weekly", "--repo", "example/docs", "--report", str(path), "--dry-run", "--close-stale"]
            with (
                patch.object(sys, "argv", argv),
                patch.object(sys, "stdout", new_callable=io.StringIO) as stream,
                patch.object(weekly, "github_request", side_effect=AssertionError("Unexpected network")),
            ):
                self.assertEqual(weekly.main(), 0)
                summary = json.loads(stream.getvalue())
            self.assertEqual(summary["issues"][-1]["action"], "skipped-stale-check")
            self.assertEqual(summary["coverage"]["eligible"], 3)
