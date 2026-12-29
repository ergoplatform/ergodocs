import tempfile
import unittest
from pathlib import Path
from tools.internal_link_audit import audit, source_buttons


class InternalLinkAuditTest(unittest.TestCase):
    def test_article_placeholders_and_headings_swallowed_by_tables(self):
        with tempfile.TemporaryDirectory() as directory:
            site = Path(directory)
            (site / "index.html").write_text(
                '<a href="">Theme control</a><article><a name="legacy"></a>'
                '<a href="  ">Unfinished link</a><table>'
                '<tr><td>## New section</td><td><code>## Example</code></td></tr>'
                '</table><pre>&lt;a href=""&gt;</pre></article>', encoding="utf-8"
            )
            _, issues = audit(site)
            self.assertCountEqual([issue.reason for issue in issues], [
                "empty article link", "Markdown heading inside table cell",
            ])
            self.assertIn("## New section", [issue.link for issue in issues])

    def test_homepage_prefers_index_and_falls_back_to_readme(self):
        for sources, expected in (
            ({"README.md", "index.md"}, "index.md"),
            ({"README.md"}, "README.md"),
        ):
            with self.subTest(sources=sources):
                self.assertEqual(source_buttons("index.html", sources), [
                    f"https://github.com/ergoplatform/ergodocs/{action}/main/docs/{expected}"
                    for action in ("edit", "raw")
                ])

    def test_checks_canonical_and_both_page_actions_against_exact_source(self):
        with tempfile.TemporaryDirectory() as directory:
            site, docs = Path(directory) / "site", Path(directory) / "docs"
            (site / "Guide").mkdir(parents=True)
            (docs / "Guide").mkdir(parents=True)
            (docs / "Guide/index.md").touch()
            (docs / "other.md").touch()
            file = site / "Guide/index.html"
            base = "https://github.com/ergoplatform/ergodocs"
            html = (
                '<link rel="canonical" href="https://docs.ergoplatform.com/Guide/">'
                f'<a class="md-content__button md-icon" href="{base}/edit/main/docs/Guide/index.md"></a>'
                f'<a class="md-content__button" href="{base}/raw/main/docs/Guide/index.md"></a>'
            )
            file.write_text(html)
            self.assertEqual(audit(site, docs=docs), (1, []))
            for previous, changed in (
                ("/Guide/", "/other/"), ("Guide/index.md", "guide/index.md"),
                ("Guide/index.md", "other.md"), ("/raw/", "/edit/"),
                ("/main/", "/old/"), ("md-content__button", "different"),
                ("https://docs.", "https://old."),
            ):
                with self.subTest(change=changed):
                    file.write_text(html.replace(previous, changed))
                    self.assertTrue(audit(site, docs=docs)[1])

    def run_audit(self, files):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for name, content in files.items():
                path = root / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(content)
            return audit(root)

    def test_resolves_cards_images_root_links_and_encoded_anchors(self):
        count, issues = self.run_audit(
            {
                "index.html": '<a href="guide/?q=1#caf%C3%A9">Card</a><img src="images/a%20b.svg"><a href="/#home">Home</a><h1 id="home">Home</h1>',
                "guide/index.html": '<a name="café"></a><a href="../#home:~:text=Home">Back</a>',
                "images/a b.svg": "<svg></svg>",
            }
        )
        self.assertEqual(count, 2)
        self.assertEqual(issues, [])

    def test_reports_case_mismatch_missing_anchor_and_escaping_path(self):
        _, issues = self.run_audit(
            {
                "index.html": '<a href="guide/">Bad case</a><a href="Guide/#missing">Bad anchor</a><img src="absent.png"><a href="../secret">Escape</a>',
                "Guide/index.html": '<h1 id="exists">Guide</h1>',
            }
        )
        self.assertEqual(len(issues), 4)
        self.assertIn("path escapes site", [i.reason for i in issues])
        self.assertIn("missing anchor #missing", [i.reason for i in issues])

    def test_ignores_external_links_and_text_only_fragments(self):
        _, issues = self.run_audit(
            {
                "index.html": '<a href="https://example.com/bad">External</a><a href="//example.com">External</a><a href="mailto:docs@example.com">Email</a><a href="#:~:text=example">Text</a>'
            }
        )
        self.assertEqual(issues, [])

    def test_same_site_absolute_urls_use_the_local_build(self):
        _, issues = self.run_audit(
            {
                "index.html": '<a href="https://docs.ergoplatform.com/guide/#ok">Good</a><a href="https://docs.ergoplatform.org/absent/">Bad</a><a href="//docs.ergoplatform.com/guide/#missing">Bad anchor</a>',
                "guide/index.html": '<h1 id="ok">Guide</h1><a href="https://docs.ergoplatform.com">Home</a>',
            }
        )
        self.assertEqual(len(issues), 2)
        self.assertIn("missing anchor #missing", [i.reason for i in issues])

    def test_reports_duplicate_ids_once_per_page_even_without_links(self):
        _, issues = self.run_audit(
            {
                "api/index.html": '<h3 id="box">First</h3><a id="box"></a><h3 id="box">Third</h3>',
                "index.html": '<a name="box" id="box">Home</a>',
            }
        )
        self.assertEqual(
            [(issue.page, issue.link, issue.reason) for issue in issues],
            [("api/index.html", "#box", "duplicate HTML id")],
        )

    def test_detects_unrendered_links_in_prose_and_details(self):
        _, issues = self.run_audit({
            "index.html": (
                '<article><details><summary>Help</summary>[Guide](guide.md#start) '
                '[Site](https://example.com/)</details><p>[Cost]](cost.md)</p></article>'
            ),
            "guide/index.html": '<h1 id="start">Guide</h1>',
        })
        self.assertEqual(
            {issue.link for issue in issues},
            {"[Guide](guide.md#start)", "[Site](https://example.com/)", "[Cost]](cost.md)"},
        )
        self.assertTrue(all(issue.reason == "unrendered Markdown link" for issue in issues))

    def test_ignores_markdown_examples_and_bibliography(self):
        _, issues = self.run_audit({
            "index.html": (
                '<nav>[Header](nav.md)</nav><article><pre><code>[Code](file.md)</code></pre>'
                '<code>[Inline](page.md)</code><script>"[JS](script.md)"</script>'
                '<p>Reference [@author] (details).</p></article>'
            )
        })
        self.assertEqual(issues, [])

    def test_detects_links_split_by_inline_formatting(self):
        _, issues = self.run_audit({
            "index.html": (
                '<article>[<em>Guide</em>](guide.md) '
                '[A <span><strong>label</strong></span>]<i>(other.md#start)</i></article>'
            ),
        })
        self.assertEqual(
            {issue.link for issue in issues},
            {"[Guide](guide.md)", "[A label](other.md#start)"},
        )

    def test_does_not_join_across_prose_boundaries(self):
        _, issues = self.run_audit({
            "index.html": (
                '<article><p>[First</p><p>second](page.md)</p>'
                '[Text<code>code</code>](file.md) [Next<br>line](more.md) '
                '[See <a href="./">this</a>](example.md)</article>'
            ),
        })
        self.assertEqual(issues, [])

    def test_empty_directory_has_no_pages(self):
        self.assertEqual(self.run_audit({}), (0, []))


if __name__ == "__main__":
    unittest.main()
