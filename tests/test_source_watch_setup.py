from __future__ import annotations

from contextlib import redirect_stdout
from copy import deepcopy
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))

import evaluate_source_watch as review
from source_watch_setup import deleted_commands, guide_commands


class FrozenReviewTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        self.docs = root / "docs"
        self.docs.mkdir()
        replace_root = patch.object(review.candidates, "ROOT", root)
        replace_root.start()
        self.addCleanup(replace_root.stop)
        self.url = "https://github.com/example/client/commit/" + "b" * 40
        changed = {
            "message": "Retire sample configuration",
            "date": "2026-01-02T00:00:00Z",
            "repo": "example/client",
            "path": "docs/install.md",
            "url": self.url,
            "sha": "b" * 12,
            "severity": "medium",
        }
        self.report = {
            "pages_watched": 2,
            "generated": "2026-01-04",
            "pages": [
                {"page": "docs/setup.md", "changes": [changed]},
                {"page": "docs/dashboard.md", "changes": [deepcopy(changed)]},
            ],
        }
        self.patches = [{
            "url": self.url, "path": "docs/install.md",
            "patch": "@@ -1,2 +1,1 @@\n-cp sample.yml local.yml\n run",
        }]
        self.guide = self.docs / "setup.md"
        self.guide.write_text("Setup\n~~~sh\n$ cp sample.yml local.yml\n~~~\n", encoding="utf-8")
        (self.docs / "dashboard.md").write_text("Example: cp sample.yml local.yml\n", encoding="utf-8")

    def test_offline_worksheet_contains_only_safe_review_inputs(self):
        text = "</script><script>alert('example')</script> & <p>\n"
        self.guide.write_text(text, encoding="utf-8")
        snapshot, sheet = review.freeze(self.report, patches=self.patches)
        html = review.render_worksheet(snapshot, sheet)
        self.assertNotIn(text, html)
        self.assertIn("script-src 'sha256-", html)
        self.assertNotIn("__SCRIPT_HASH__", html)
        self.assertNotIn("setup_hints", html)
        self.assertNotIn('"candidate"', html)
        data = json.loads(html.split('id="input">', 1)[1].split("</script>", 1)[0])
        self.assertEqual(set(data), {"sheet", "guides"})
        self.assertEqual(data["sheet"], sheet)
        self.assertEqual(data["guides"][0], text)
        self.guide.write_text("Edited", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "Guide changed"):
            review.render_worksheet(snapshot, sheet)

    def test_cli_can_score_a_download_without_overwriting_the_original(self):
        root = self.docs.parent
        report, directory, exported = root / "scan.json", root / "batch", root / "reviewed.json"
        report.write_text(json.dumps(self.report), encoding="utf-8")
        with patch.object(sys, "argv", ["tool", "freeze", str(report), str(directory)]):
            with redirect_stdout(io.StringIO()):
                review.main()
        self.assertTrue((directory / "review.html").is_file())
        blank = (directory / "review.json").read_text(encoding="utf-8")
        sheet = json.loads(blank)
        sheet["reviews"][0].update(decision="edit", evidence="Example command removed")
        exported.write_text(json.dumps(sheet), encoding="utf-8")
        with patch.object(sys, "argv", ["tool", "score", str(directory), "--worksheet", str(exported)]):
            with redirect_stdout(io.StringIO()) as output:
                review.main()
        self.assertEqual(json.loads(output.getvalue())["assessed"], 1)
        self.assertEqual((directory / "review.json").read_text(encoding="utf-8"), blank)

    def test_review_hint_stays_out_of_the_blind_worksheet(self):
        snapshot, sheet = review.freeze(self.report, patches=self.patches)
        self.assertNotIn("sample.yml", json.dumps(sheet))
        self.assertNotIn("candidate", json.dumps(sheet))
        setup, dashboard = snapshot["pages"].values()
        self.assertEqual(setup["setup_hints"][0]["line"], 3)
        self.assertEqual(dashboard["setup_hints"], [])
        blank = review.score(snapshot, sheet)
        self.assertIsNone(blank["rules"]["candidate_with_setup"]["recall"])
        self.assertIsNone(blank["rules"]["candidate_with_setup"]["precision"])
        sheet["reviews"][0].update(decision="edit", evidence="obsolete copy step")
        sheet["reviews"][1].update(decision="no-edit", evidence="historical example")
        result = review.score(snapshot, sheet)
        self.assertEqual(result["additional_setup_reviews"], ["docs/setup.md"])
        self.assertEqual(result["rules"]["candidate"]["missed_edits"], ["docs/setup.md"])
        self.assertEqual(result["rules"]["candidate_with_setup"]["edits_found"], 1)
        self.assertEqual(result["rules"]["candidate_with_setup"]["precision"], 1)
        self.assertEqual(result["rules"]["candidate_with_setup"]["recall"], 1)

    def test_reviewed_page_gets_no_extra_request(self):
        self.report["pages"][0]["last_reviewed"] = "2026-01-03"
        snap, form = review.freeze(self.report, patches=self.patches)
        self.assertEqual(review.score(snap, form)["additional_setup_reviews"], [])

    def test_incomplete_page_never_turns_into_a_negative(self):
        self.report["pages"][0]["sources"] = [{"paths": [{"skipped": "limit"}]}]
        snap, form = review.freeze(self.report, patches=self.patches)
        form["reviews"][0].update(decision="edit", evidence="obsolete command")
        form["reviews"][1].update(decision="no-edit", evidence="no setup")
        result = review.score(snap, form)
        self.assertEqual(result["assessed"], 1)
        self.assertEqual(result["rules"]["candidate_with_setup"]["assessed_selected"], 0)
        self.assertIsNone(result["rules"]["candidate_with_setup"]["recall"])
        self.assertIsNone(result["rules"]["candidate_with_setup"]["precision"])

    def test_changed_guide_changes_batch_and_scoring_never_rereads_the_guide(self):
        snapshot, sheet = review.freeze(self.report)
        self.guide.write_text("Same topic, different instructions.", encoding="utf-8")
        replacement, latest = review.freeze(self.report)
        self.assertNotEqual(replacement["batch"], snapshot["batch"])
        with self.assertRaises(ValueError):
            review.score(snapshot, latest)
        self.guide.unlink()
        self.assertEqual(review.score(snapshot, sheet)["changed"], 2)

    def test_modified_worksheet_links_and_coverage_are_rejected(self):
        snapshot, sheet = review.freeze(self.report)
        for updates in [{"sources": []}, {"sources": ["other"]}, {"incomplete": True}, {"incomplete": 0}]:
            edited = deepcopy(sheet)
            edited["reviews"][0].update(updates)
            with self.subTest(updates=updates), self.assertRaisesRegex(ValueError, "sources or coverage"):
                review.score(snapshot, edited)
        snapshot["pages"]["docs/setup.md"]["candidate"] = "changed"
        with self.assertRaisesRegex(ValueError, "Frozen snapshot"):
            review.score(snapshot, sheet)
        del snapshot["version"]
        with self.assertRaisesRegex(ValueError, "version"):
            review.score(snapshot, sheet)

    def test_legacy_snapshot_retains_its_original_shape(self):
        snapshot = {
            "batch": "original", "pages": {"one": {"candidate": "review", "high": True}},
            "incomplete": [], "generated": "2026-01-01",
        }
        form = {"batch": "original", "reviews": [{"page": "one", "decision": "edit", "evidence": "out of date"}]}
        self.assertEqual(review.score(snapshot, form)["rules"]["candidate"], {
            "selected": 1, "assessed_selected": 1, "missed_edits": [], "reviews_without_edit": []
        })

    def test_unmatched_duplicate_or_non_commit_patches_fail_before_review(self):
        item = self.patches[0]
        for patches in [[], [item, item], [dict(item, path="other.md")], [dict(item, url="unknown")],
                        [dict(item, patch="not a patch")]]:
            with self.subTest(patches=patches), self.assertRaises(ValueError):
                review.freeze(self.report, patches=patches)
        for change in [{"sha": "a" * 12}, {"repo": "unrelated/repo"}, {"kind": "pull_request"}]:
            report = deepcopy(self.report)
            for page in report["pages"]:
                page["changes"][0].update(change)
            with self.subTest(change=change), self.assertRaises(ValueError):
                review.freeze(report, patches=self.patches)

    def test_moves_prose_and_non_shell_examples_are_ignored(self):
        self.assertEqual(deleted_commands("@@ -1 +2 @@\n-touch data\n+touch data"), set())
        self.assertEqual(guide_commands("touch data\n~~~python\ntouch data\n~~~\n"), {})
        self.assertEqual(guide_commands("~~~~shell\n~~~\ntouch data\n~~~~\ntouch other"), {"touch data": 3})
        with self.assertRaises(ValueError):
            deleted_commands("@@ -1 +2 @@\n-mkdir a\n--- a/second.txt")
