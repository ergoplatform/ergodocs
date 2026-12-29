"""Regression checks for review and publication workflows."""

from pathlib import Path
import subprocess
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
        for key in ("GH_TOKEN", "GITHUB_TOKEN", "DISCORD_TOKEN"):
            self.assertNotIn(key, job["env"])
        self.assertIn("inputs.dry_run || inputs.mode == 'discord-report'", job["env"]["PREVIEW"])
        steps = job["steps"]
        for step in steps:
            script = step.get("run", "")
            self.assertNotIn("gh issue ", script)
            if "gh label " in script:
                self.assertEqual(step["if"], "env.PREVIEW != 'true'")
            if "tools/weekly_" in script:
                self.assertIn("env.PREVIEW != 'true' && github.token || ''", step["env"]["GITHUB_TOKEN"])
                self.assertIn('if [[ "$PREVIEW" == true ]]; then options+=(--dry-run)', script)
                self.assertIn('"${options[@]}"', script)
        has_token = [s["name"] for s in steps if "DISCORD_TOKEN" in s.get("env", {})]
        self.assertEqual(has_token, ["Export Discord discussion leads"])
        export, = (s for s in steps if s["name"] == "Export Discord discussion leads")
        analyze, = (s for s in steps if s["name"] == "Analyze Discord leads")
        self.assertIn("docs ecosystem github-links", analyze["run"])
        self.assertIn("--repo-summary", analyze["run"])
        self.assertIn("--require-complete-export", analyze["run"])
        self.assertIn('--output-dir "$RUNNER_TEMP/discord-exports"', export["run"])
        self.assertNotIn("$REPORT_DIR", export["run"])
        self.assertEqual(export["env"]["GH_TOKEN"], "")
        self.assertEqual(export["env"]["GITHUB_TOKEN"], "")
        upload, = (s for s in steps if s["name"] == "Upload reports")
        self.assertIn("env.PREVIEW == 'true' && 1 || 7", upload["with"]["retention-days"])
        self.assertEqual(upload["with"]["path"].splitlines(), [
            "weekly-discord-docs/*.md", "weekly-discord-docs/*.json",
        ])

    def test_link_previews_validate_reports_without_an_issue_writer(self):
        config = workflow("external-link-audit.yml")
        jobs = config["jobs"]
        self.assertEqual(jobs["audit"]["permissions"], {"contents": "read"})
        self.assertEqual(jobs["sync-issue"]["if"], "github.event_name != 'pull_request' && !inputs.dry_run")
        self.assertTrue(any("sync-issue --dry-run" in step.get("run", "") for step in jobs["audit"]["steps"]))
        self.assertIn("inputs.dry_run", config["concurrency"]["group"])

    def test_release_paths_and_regression_checks(self):
        def triggers(filename):
            config = workflow(filename)
            return config.get("on", config.get(True))

        self.assertEqual(list(triggers("ci-debug.yml")), ["workflow_dispatch"])
        deployment = triggers("ci.yml")
        self.assertIn("workflow_dispatch", deployment)
        self.assertEqual(deployment["push"]["branches"], ["main"])
        self.assertIn("README.md", deployment["push"]["paths-ignore"])
        self.assertIn(".github/workflows/**", triggers("docs-quality.yml")["pull_request"]["paths"])
        for filename in ("ci.yml", "docs-quality.yml"):
            steps = workflow(filename)["jobs"]["build"]["steps"]
            self.assertIn("./.github/actions/test-docs", [step.get("uses") for step in steps])
            self.assertTrue(any("mkdocs build --strict" in step.get("run", "") for step in steps))
        checks = workflow("../actions/test-docs/action.yml")["runs"]["steps"]
        for tool in ("source_watch.py scan --strict", "source_watch_inventory.py --check",
                     "nav_audit.py --strict", "structure_audit.py --strict"):
            self.assertTrue(any(tool in step.get("run", "") for step in checks), tool)

    def test_workflow_dependencies_are_pinned_and_shell_steps_parse(self):
        for path in sorted(WORKFLOWS.glob("*.yml")) + [WORKFLOWS.parent / "actions/test-docs/action.yml"]:
            config = yaml.safe_load(path.read_text(encoding="utf-8"))
            for job in config.get("jobs", {"action": config.get("runs")}).values():
                for step in job["steps"]:
                    with self.subTest(path=path.name, step=step.get("name", step.get("uses"))):
                        uses = step.get("uses", "")
                        if uses and not uses.startswith("./"):
                            self.assertRegex(uses, r"@[a-f0-9]{40}$")
                        if "run" in step:
                            subprocess.run(["bash", "-n"], input=step["run"], text=True, check=True)
