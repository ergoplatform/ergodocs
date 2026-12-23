"""Exercise scanning and issue selection without GitHub credentials or network calls."""
from __future__ import annotations

import argparse
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

TOOLS = Path(__file__).resolve().parents[1] / "tools"
sys.path.insert(0, str(TOOLS))

import source_watch as watch
import weekly_docs_prs as weekly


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


class ScanCoverageTests(unittest.TestCase):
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
        issues = [
            {"title": title, "html_url": "fixture", "labels": [{"name": "automated"}]}
            for title in (
                "Docs review needed: docs/b.md",
                "Add info on new setup: docs/b.md",
                "Add info on a missing change: docs/a.md",
                "Add info on unscanned content: docs/z.md",
                "Docs review needed for new projects",
            )
        ]
        issues.append({"title": "Add info on a manual request: docs/b.md", "labels": []})
        with (
            patch.object(weekly, "source_watch_issues", return_value=issues),
            patch.object(weekly, "github_request", side_effect=AssertionError("Unexpected network")),
        ):
            result = weekly.close_stale_issues(
                "example/docs", {issues[1]["title"]}, "", True, eligible_pages={"docs/b.md"}
            )
        self.assertEqual([r["title"] for r in result], [issues[0]["title"]])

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
