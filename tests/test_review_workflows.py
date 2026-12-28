"""Regression checks for the two issue-producing workflows."""

from pathlib import Path
import unittest

import yaml


WORKFLOWS = Path(__file__).resolve().parents[1] / ".github" / "workflows"


def workflow(filename):
    return yaml.safe_load((WORKFLOWS / filename).read_text(encoding="utf-8"))


class SourceReviewTests(unittest.TestCase):
    def test_both_runs_filter_candidates_and_keep_the_source_report(self):
        for filename in ("source-watch.yml", "weekly-discord-docs.yml"):
            with self.subTest(workflow=filename):
                config = workflow(filename)
                self.assertEqual(config["concurrency"]["group"], "docs-source-watch")
                steps = config["jobs"]["scan"]["steps"]
                scripts = [step.get("run", "") for step in steps]
                scan, = (s for s in scripts if "tools/source_watch.py scan" in s)
                self.assertNotIn("--create-issues", scan)
                self.assertIn("--release-owner ergoplatform", scan)
                self.assertIn("--release-owner ScorexFoundation", scan)
                review, = (s for s in scripts if "tools/weekly_docs_prs.py" in s)
                self.assertIn("source-watch.json", review)
                self.assertIn("per-page-issues.json", review)
                self.assertEqual("--close-stale" in review, filename == "weekly-discord-docs.yml")
                if filename == "source-watch.yml":
                    upload, = (s for s in steps if s["name"] == "Upload report")
                    self.assertIn("source-watch.json", upload["with"]["path"])
                    self.assertIn("per-page-issues.json", upload["with"]["path"])

    def test_discord_report_cannot_modify_issues_or_labels(self):
        job = workflow("weekly-discord-docs.yml")["jobs"]["scan"]
        self.assertNotIn("DISCORD_TOKEN", job["env"])
        steps = job["steps"]
        for step in steps:
            script = step.get("run", "")
            if "gh label " in script or "gh issue " in script or "tools/weekly_docs_prs.py" in script:
                self.assertIn(step.get("if"), {
                    "env.REVIEW_MODE != 'discord-report'",
                    "env.REVIEW_MODE == 'full' || env.REVIEW_MODE == 'source-only'",
                }, step["name"])
        has_token = [s["name"] for s in steps if "DISCORD_TOKEN" in s.get("env", {})]
        self.assertEqual(has_token, ["Export Discord discussion leads"])
        export, = (s for s in steps if s["name"] == "Export Discord discussion leads")
        self.assertIn("docs ecosystem github-links", export["run"])
        self.assertEqual(export["env"]["GH_TOKEN"], "")
        self.assertEqual(export["env"]["GITHUB_TOKEN"], "")
