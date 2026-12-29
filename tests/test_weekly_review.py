"""Exercise Discord lead selection and tracking decisions without publishing."""

import io
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from tools import weekly_review as review
from tools.discord_dev_digest import discord_dev_digest as digest


def tracker(number, title):
    return {
        "number": number, "title": f"Weekly Docs Review: {title}",
        "body": review.INTRO + "\n\nEarlier evidence",
        "labels": [{"name": label} for label in review.LABELS],
        "url": f"issue/{number}", "comments_url": f"issue/{number}/comments",
    }


class WeeklyReviewTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.directory = Path(tmp.name)
        self.summary = {"issues": [], "coverage": {"gaps": []}}
        self.prior = tracker(10, "2026-12-11")
        self.current = tracker(11, "2026-12-18")
        self.writes = []

    def sync(self, issues, mode="full", needs_review=False, incomplete=False, fail=False):
        def request(method, url, token, data=None):
            if method == "GET":
                return issues
            if fail:
                raise OSError("offline")
            self.writes.append((method, url, data))
            return self.current

        with patch.object(review, "github_request", side_effect=request):
            return review.sync_tracker(
                "org/repo", "test", "2026-12-18", mode, review.INTRO, "run",
                needs_review=needs_review, incomplete=incomplete,
            )

    def test_only_completed_full_review_supersedes_older_managed_trackers(self):
        others = [{**tracker(12, "2026-12-04"), "body": "Manual report"},
                  {**tracker(13, "2026-12-04"), "labels": []},
                  tracker(14, "2026-12-25"), tracker(15, "Archive")]
        self.assertEqual(self.sync([self.prior, *others]), 11)
        self.assertEqual([url for _, url, _ in self.writes], [
            "https://api.github.com/repos/org/repo/issues",
            "issue/11/comments", "issue/11", "issue/10/comments", "issue/10",
        ])
        self.assertEqual(self.writes[-1][-1], {"state": "closed"})

    def test_failed_replacement_never_closes_prior_tracker(self):
        with self.assertRaises(OSError):
            self.sync([self.prior], fail=True)
        self.assertFalse(self.writes)
        self.sync([self.prior, self.current], incomplete=True)
        self.assertFalse(self.writes)
        self.sync([self.prior], incomplete=True)
        self.assertEqual(len(self.writes), 1)
        self.assertEqual(self.writes[0][0], "POST")

    def test_same_day_update_keeps_labels_and_discussion(self):
        self.assertEqual(self.sync([self.current], needs_review=True), 11)
        self.assertEqual(self.writes, [("PATCH", "issue/11", {"body": review.INTRO})])

    def test_partial_runs_cannot_replace_a_full_review(self):
        for mode in ("source-only", "discord-only"):
            self.writes.clear()
            self.sync([self.prior, self.current], mode, needs_review=True)
            self.assertEqual(len(self.writes), 1)
            self.assertTrue(self.writes[0][2]["title"].endswith(f"({mode})"))
        with self.assertRaises(ValueError):
            self.sync([], "discord-report")

    def test_gaps_errors_and_retained_issues_keep_tracker_open(self):
        for action in ("created", "updated", "retained", "error"):
            report = {**self.summary, "issues": [{"action": action}]}
            self.assertEqual(review.summarize(report, {}, "full")[1:], (True, action == "error"))
        self.assertEqual(review.summarize(self.summary, {"org/sdk": 1}, "full")[1:], (True, False))
        self.summary["coverage"]["gaps"].append("docs/test.md")
        self.assertEqual(review.summarize(self.summary, {}, "full")[1:], (True, True))
        with self.assertRaises(ValueError):
            review.summarize({**self.summary, "issues": [{"action": "unknown"}]}, {}, "full")

    def test_malformed_and_preview_results_cannot_close_a_tracker(self):
        for report in ({"issues": []}, {**self.summary, "coverage": {"gaps": ""}},
                       {**self.summary, "issues": [{"action": "dry-run"}]}):
            with self.subTest(report=report), self.assertRaises(ValueError):
                review.summarize(report, {}, "full")

    def test_summary_only_links_to_reviews_in_this_repository(self):
        self.summary["issues"] = [
            {"action": "retained", "url": "https://github.com/org/docs/issues/32", "title": "@someone"},
            {"action": "updated", "url": "https://github.com/other/docs/issues/33"},
        ]
        with patch.dict(os.environ, {"GITHUB_REPOSITORY": "org/docs"}):
            text, review_needed, incomplete = review.summarize(self.summary, {}, "source-only")
        self.assertTrue(review_needed)
        self.assertFalse(incomplete)
        self.assertIn("[#32](https://github.com/org/docs/issues/32)", text)
        self.assertNotIn("other/docs", text)
        self.assertNotIn("@someone", text)
        self.assertNotIn("preview", text)

    def test_discord_message_count_checked_before_filtering(self):
        path = self.directory / "channel.txt"
        transcript = "[12/18/2026 14:33] Author\nText\n[12/18/2026 14:34] Author\n{Embed}\n"
        footer = "\n=====\nExported 2 message(s)\n=====\n"
        path.write_text(transcript + footer)
        parsed = digest.parse_plaintext(path, require_complete=True)
        self.assertEqual([message.body for message in parsed], ["Text"])
        for bad in ("", transcript, "unrecognized date" + footer, transcript + footer[:-7],
                    transcript + footer.replace("2 message", "3 message")):
            path.write_text(bad)
            with self.assertRaises(ValueError):
                digest.parse_plaintext(path, require_complete=True)
        path.write_text(footer.replace("2 message", "0 message"))
        self.assertEqual(digest.parse_plaintext(path, require_complete=True), [])

    def analyze(self, channel):
        export = self.directory / f"export-{channel}.txt"
        export.write_text(
            "[12/18/2026 14:33] Example author\n"
            "Private sample https://github.com/Other/sdk/issues/1 https://github.com/other/SDK.git\n"
            "https://github.com/Known/SDK https://github.com/known/node https://github.com/topics/ergo\n",
            encoding="utf-8",
        )
        args = ["digest", "analyze", "--input", str(export), "--profile", "github-links",
                "--channel", channel, "--after", "2026-12-11", "--output-dir", str(self.directory),
                "--repo-summary", str(self.directory / f"{channel}-repos.json")]
        with patch.object(sys, "argv", args), patch("builtins.print"), patch.object(
            digest, "docs_index", return_value=(set(), "SDK guide for known/sdk and known/node-api")
        ):
            self.assertEqual(digest.main(), 0)

    def test_repository_match_uses_both_names_and_aggregates_channels_without_chat(self):
        self.analyze("101")
        self.analyze("102")
        leads = review.discord_leads(self.directory, ["101", "102"])
        self.assertEqual(leads, {"other/sdk": 4, "known/node": 2})
        summary = (self.directory / "101-repos.json").read_text()
        self.assertNotIn("Private sample", summary)
        self.assertNotIn("Example author", summary)
        self.assertNotIn("issues/1", summary)

    def test_previews_do_not_read_or_write_issues(self):
        self.analyze("101")
        self.analyze("102")
        self.summary["issues"].append({"action": "dry-run"})
        (self.directory / "per-page-issues.json").write_text(json.dumps(self.summary))
        for mode in review.MODES:
            args = ["weekly", "--date", "2026-12-18", "--mode", mode, "--after", "2026-12-11",
                    "--before", "2026-12-18", "--report-dir", str(self.directory),
                    "--channel", "101", "--channel", "102"]
            if mode != "discord-report":
                args.append("--dry-run")
            with self.subTest(mode=mode), patch.object(sys, "argv", args), patch.dict(os.environ, {}, clear=True), \
                    patch.object(sys, "stdout", new_callable=io.StringIO) as out, \
                    patch.object(review, "github_request", side_effect=AssertionError("Unexpected network")):
                self.assertEqual(review.main(), 0)
                self.assertNotIn("Private sample", out.getvalue())
                self.assertEqual("other/sdk" in out.getvalue(), mode != "source-only")

    def test_missing_or_invalid_channel_cannot_pass_as_zero_leads(self):
        self.analyze("101")
        with self.assertRaises(FileNotFoundError):
            review.discord_leads(self.directory, ["101", "102"])
        path = self.directory / "102-repos.json"
        for data in ({"channel": "102"}, {"channel": "101", "missing": {}},
                     {"channel": "102", "missing": {"bad/@mention": 1}}):
            path.write_text(json.dumps(data))
            with self.assertRaises(ValueError):
                review.discord_leads(self.directory, ["101", "102"])
