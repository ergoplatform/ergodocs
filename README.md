<div align="center">

# ErgoDocs

**The public documentation site for the Ergo Platform.**

[![Docs](https://img.shields.io/badge/docs-docs.ergoplatform.com-red?style=for-the-badge)](https://docs.ergoplatform.com/)
[![Docs quality](https://img.shields.io/github/actions/workflow/status/ergoplatform/ergodocs/docs-quality.yml?branch=main&label=docs%20quality&style=for-the-badge)](https://github.com/ergoplatform/ergodocs/actions/workflows/docs-quality.yml)
[![Deploy](https://img.shields.io/github/actions/workflow/status/ergoplatform/ergodocs/ci.yml?branch=main&label=deploy&style=for-the-badge)](https://github.com/ergoplatform/ergodocs/actions/workflows/ci.yml)
[![Source Watch](https://img.shields.io/github/actions/workflow/status/ergoplatform/ergodocs/source-watch.yml?branch=main&label=source%20watch&style=for-the-badge)](https://github.com/ergoplatform/ergodocs/actions/workflows/source-watch.yml)

[Visit the docs](https://docs.ergoplatform.com/) ·
[Contribute](docs/contribute/docs.md) ·
[Automation](docs/contribute/automation.md) ·
[Source Watch](docs/contribute/source-watch.md) ·
[Maintainer Start Here](docs/start_here.md)

</div>

---

ErgoDocs is built with [MkDocs Material](https://squidfunk.github.io/mkdocs-material/) and maintained as a docs-as-code project. Content, navigation, review tooling, source monitoring, and deployment configuration live together so documentation changes can be reviewed and shipped with the same discipline as product code.

## What Lives Here

| Path | Purpose |
| --- | --- |
| [`docs/`](docs/) | Public Markdown documentation and maintainer guides. |
| [`mkdocs.yml`](mkdocs.yml) | Site configuration, navigation, theme settings, plugins, and hooks. |
| [`tools/`](tools/) | Audits, Source Watch, Discord lead review, prompts, and maintenance helpers. |
| [`overrides/`](overrides/) | MkDocs Material theme overrides used by the live site. |
| [`.github/workflows/`](.github/workflows/) | Quality checks, source scans, weekly docs leads, and deployment. |

## Quick Start

Use Python 3.12 to match deployment. The minimum is 3.11.5. If you used the older requirements, start with a fresh project virtual environment to leave out retired plugins and their dependencies.

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install --only-binary=:all: pip==26.3.1
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m pip check
./run.sh
```

Then open the local MkDocs URL printed by `mkdocs serve`.

Build once without serving:

```bash
.venv/bin/mkdocs build --site-dir /tmp/ergodocs-site-check
```

## Common Tasks

| Task | Start here |
| --- | --- |
| Make a docs edit | [Contributing to the Documentation](docs/contribute/docs.md) |
| Understand docs standards | [Content Standards](docs/contribute/content-standards.md) |
| Add, move, or reorganize pages | [Information Architecture](docs/contribute/information-architecture.md) |
| Keep source-backed pages current | [Source Watch](docs/contribute/source-watch.md) |
| See watched repository coverage | [Watched Repositories](docs/contribute/source-watch-inventory.md) |
| Run the weekly review workflow manually | [Source Watch Playbook](docs/contribute/source-watch-playbook.md) |
| Understand checks and automation | [Documentation Automation](docs/contribute/automation.md) |
| Maintain repo tooling | [Documentation Tools](docs/contribute/tools.md) |

## Quality Checks

For normal docs or tooling changes, run:

```bash
.venv/bin/python tools/source_watch.py scan --strict
.venv/bin/python tools/nav_audit.py --strict
.venv/bin/python tools/structure_audit.py --strict
git diff --check
.venv/bin/mkdocs build --site-dir /tmp/ergodocs-site-check
```

These checks validate source metadata, navigation coverage, section structure, whitespace, and the final MkDocs build.

## Source-Linked Docs

Pages that describe active software, APIs, contracts, configs, EIPs, or ecosystem projects can declare upstream sources in frontmatter. Source Watch compares those pages against watched GitHub commits, releases, and important open pull requests, then helps maintainers decide what needs review.

```bash
GITHUB_TOKEN=... .venv/bin/python tools/source_watch.py scan \
  --github \
  --new-only \
  --repo ergoplatform/ergo \
  --max-queries 120 \
  --no-fail-on-changes \
  --format markdown \
  --output /tmp/source-watch-ergo.md
```

Discord and chat exports are leads only. Public docs should be updated from durable sources such as repositories, issues, releases, EIPs, or maintainer-confirmed references.

### Check which changed pages need edits

A change upstream can affect several guides, or none. To see what the filter misses, review **all changed pages** before looking at which ones it selected.

1. At the commit used for the scan, extract `source-watch.json` from the run. Freeze the guide text and predictions into a new directory outside the checkout.

   ```bash
   .venv/bin/python tools/evaluate_source_watch.py freeze /tmp/source-watch.json /tmp/review-01
   ```

2. Open `review.html` in a browser. The worksheet shows the captured guides and their source links. It works offline until you follow a link. Share only this file with an independent reviewer. Keep `snapshot.json` separate because it contains the predictions.

3. Mark each guide **Needs an edit**, **Still accurate** or **Leave pending**. Add a reason or PR link for each decision. A date change alone counts as still accurate. Download the review to save progress. **Resume from JSON** opens that file again. Alternatively, edit `decision` (`edit`, `no-edit` or blank) and `evidence` in `review.json`.

4. Score the downloaded file with its original batch. Omit `--worksheet` if you edited `review.json`.

   ```bash
   .venv/bin/python tools/evaluate_source_watch.py score /tmp/review-01 \
     --worksheet /path/to/downloaded-review.json
   ```

Compare the missed edits and unnecessary reviews for all pages, high severity only and the current filter. `selected` includes every selection. Precision and recall use only reviewed pages with complete checks. A null rate means there was no denominator. Check `pending` and `excluded_changed` before interpreting results. Scoring uses the frozen inputs even if a guide has since changed.

#### Try a setup change offline

A commit can remove a setup command without mentioning it in its title. Pass `--patches /tmp/patches.json` to `freeze` to compare a fourth rule. Supply a JSON array with one entry per commit and watched path. Replace the example values with a commit from the scan and its single-file patch.

```json
[
  {
    "url": "https://github.com/example/client/commit/0123456789abcdef0123456789abcdef01234567",
    "path": "docs/install.md",
    "patch": "@@ -1,2 +1 @@\n-touch config/legacy.json\n unchanged"
  }
]
```

The extra rule looks for a removed `touch`, `mkdir`, `cp`, `mv` or `install` command still shown in a guide’s shell example. Commands re-added in the same patch are ignored. `setup_hints` records the matched line and source in the snapshot. Only supplied patches are checked. Use a fresh batch to test whether the rule helps. Neither the evaluator nor the worksheet runs commands or changes the weekly queue.

#### Preview weekly issue selection

```bash
.venv/bin/python tools/weekly_docs_prs.py --report /tmp/source-watch.json \
  --repo example/docs --close-stale --dry-run
```

A dry run stays offline and skips stale-issue lookup. The `coverage` summary separates intentional filters from failed checks. A live run can retire automated page issues only for fully checked pages in the scan. Old reports and metadata checks cannot authorise closures. Scans with `--new-only` or `--ignore-message` cannot retire issues or be used for filter comparisons. Pages with only some sources selected are excluded from scoring. Failed lookups keep the weekly tracking issue open for review.

## Automation

ErgoDocs uses GitHub Actions for:

- pull-request builds and audits
- weekly Source Watch scans
- weekly docs review packages combining Discord leads and a full watched-source scan
- optional AI-assisted draft PR creation from Source Watch candidates
- main-branch deployment to the live site

The weekly docs workflow does two separate checks: it exports recent Discord discussion for review leads, and it scans all source-linked docs repositories for watched changes even when those repos were not mentioned in Discord that week. Manual runs can use `full`, `discord-only`, or `source-only` mode. The workflow labels tracking and per-page issues, writes a run summary, closes stale weekly tracking issues, and opens per-page review issues only when a source-linked page may need attention. If everything is already reviewed or low-signal, it comments on the tracking issue and closes it automatically.

The AI draft PR workflow is manual. It uses GitHub Models to propose draft documentation PRs from Source Watch candidates, labels them for human review, and never auto-merges. Configure `DOCS_BOT_TOKEN` if those generated PRs should trigger normal pull request workflows.

Read the full overview in [Documentation Automation](docs/contribute/automation.md).

## Contributing

> [!IMPORTANT]
> **No bounties are available for ErgoDocs.** Contributions are voluntary and unpaid. Please do not open issues or pull requests to propose paid work or seek reward program approval, either directly or through an AI agent.

Good documentation changes are:

- focused: one topic or workflow per change where practical
- sourced: technical claims point to durable references
- connected: pages are reachable through navigation and linked from relevant nearby pages
- readable: written as public documentation, not as internal review notes
- checked: commands, links, examples, and affected pages were verified

Use pull requests for documentation and tooling changes. If you are unsure where a change belongs, start with [Contributing to the Documentation](docs/contribute/docs.md).

## Deployment

Pull requests touching docs or tooling run the docs quality workflow. Main branch deploys through [Deploy and verify live site](https://github.com/ergoplatform/ergodocs/actions/workflows/ci.yml).

The Linux build job runs the [regression tests](docs/start_here.md#documentation-regression-tests), including all four Fleet tutorials, then builds with strict MkDocs checks and audits internal links. A separate job publishes the generated site. A final job compares changed pages, code examples, the search index and the sitemap with the build. File paths are case-sensitive and new pages must be committed.

## Repository Hygiene

Do not commit generated output, secrets, local caches, virtualenvs, or scan state:

- `site/`
- `.venv/`
- `.env`
- `__pycache__/`
- `.DS_Store`
- `tools/state/`
- `tools/discord_dev_digest/state/`
