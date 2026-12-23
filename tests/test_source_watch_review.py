from __future__ import annotations

import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import evaluate_source_watch as review


class ReviewTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        (self.root / "docs").mkdir()
        patcher = patch.object(review.candidates, "ROOT", self.root)
        patcher.start()
        self.addCleanup(patcher.stop)
        self.report = {"generated": "2026-01-01", "pages_watched": 0, "pages": []}

    def page(self, name, severity, message):
        filename = f"docs/{name}.md"
        (self.root / filename).write_text(f"# {name}\n", encoding="utf-8")
        page = {
            "page": filename,
            "changes": [
                {
                    "severity": severity,
                    "url": f"https://example.org/{name}",
                    "date": "2025-12-01T00:00:00Z",
                    "message": message,
                }
            ],
        }
        self.report["pages"].append(page)
        self.report["pages_watched"] += 1
        return page

    def test_scoring_uses_frozen_predictions_including_skips(self):
        self.page("wallet", "medium", "Add wallet scan endpoint")
        self.page("cache", "low", "Adjust cache")
        self.page("network", "high", "Update network protocol")
        snapshot, worksheet = review.freeze(self.report)
        self.assertNotIn("candidate", json.dumps(worksheet))
        result = review.score(snapshot, worksheet)
        self.assertEqual(result["assessed"], 0)
        self.assertIsNone(result["rules"]["candidate"]["missed_edits"])
        for row, decision in zip(worksheet["reviews"], ("edit", "edit", "no-edit")):
            row.update(decision=decision, evidence="review note")
        (self.root / "docs/wallet.md").write_text("wallet scan endpoint")
        with patch.object(
            review.candidates, "build_candidates", side_effect=AssertionError
        ):
            rules = review.score(snapshot, worksheet)["rules"]
        self.assertEqual(rules["all"]["missed_edits"], [])
        self.assertEqual(
            rules["high_only"]["missed_edits"], ["docs/cache.md", "docs/wallet.md"]
        )
        self.assertEqual(rules["candidate"]["missed_edits"], ["docs/cache.md"])
        self.assertEqual(
            rules["candidate"]["reviews_without_edit"], ["docs/network.md"]
        )

    def test_pending_and_partial_sources_never_become_negative_examples(self):
        self.page("wallet", "medium", "Add wallet scan endpoint")
        self.page("cache", "low", "Adjust cache")["sources"] = [
            {"paths": [{"error": "404"}]}
        ]
        third = self.page("network", "high", "Update network protocol")
        third.update(sources=[{"release_error": "offline"}], changes=[])
        snapshot, worksheet = review.freeze(self.report)
        worksheet["reviews"][1].update(decision="edit", evidence="example")
        result = review.score(snapshot, worksheet)
        self.assertEqual(result["changed"], 2)
        self.assertEqual(result["assessed"], 0)
        self.assertEqual(result["pending"], ["docs/wallet.md"])
        self.assertEqual(result["excluded_changed"], ["docs/cache.md"])
        self.assertEqual(len(result["incomplete_sources"]), 2)

    def test_mismatches_are_rejected(self):
        self.page("wallet", "medium", "Add wallet scan endpoint")
        snapshot, worksheet = review.freeze(self.report)
        row = worksheet["reviews"][0]
        for rows in (
            [],
            [row, row],
            [dict(row, page="other")],
            [dict(row, decision="edit")],
            [dict(row, decision="done", evidence="example")],
        ):
            with self.subTest(rows=rows), self.assertRaises(ValueError):
                review.score(snapshot, dict(worksheet, reviews=rows))
        with self.assertRaises(ValueError):
            review.score(snapshot, dict(worksheet, batch="other"))

    def test_filtered_changes_do_not_count_as_complete_reviews(self):
        self.page("wallet", "medium", "New endpoint")["all_refs_selected"] = False
        snapshot, worksheet = review.freeze(self.report)
        self.assertEqual(review.score(snapshot, worksheet)["excluded_changed"], ["docs/wallet.md"])
        for key in ("new_only", "message_filtered"):
            with self.subTest(key=key), self.assertRaisesRegex(ValueError, "compare filters"):
                review.freeze(dict(self.report, scan_scope={key: True}))

    def test_invalid_scans(self):
        page = self.page("wallet", "medium", "Add wallet scan endpoint")
        for fields in (
            {"pages_watched": 2},
            {"metadata_errors": ["error"]},
            {"pages": [page, page], "pages_watched": 2},
        ):
            with self.assertRaises(ValueError):
                review.freeze(dict(self.report, **fields))
        for name in ("docs/missing.md", "docs/../docs/wallet.md", "../wallet.md"):
            page["page"] = name
            with self.assertRaises(ValueError):
                review.freeze(self.report)

    def test_freeze_will_not_overwrite_decisions(self):
        self.page("wallet", "medium", "Add wallet scan endpoint")
        report = self.root / "report.json"
        report.write_text(json.dumps(self.report))
        directory = self.root / "review"
        with patch.object(
            sys, "argv", ["evaluate", "freeze", str(report), str(directory)]
        ):
            with patch("builtins.print"):
                review.main()
            saved = directory / "review.json"
            saved.write_text("decisions")
            with patch("sys.stderr"), self.assertRaises(SystemExit):
                review.main()
            self.assertEqual(saved.read_text(), "decisions")
