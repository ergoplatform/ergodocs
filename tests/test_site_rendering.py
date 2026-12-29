"""Exercise the production Markdown extensions and our Material template overrides."""

from base64 import b64decode
import hashlib
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest

from bs4 import BeautifulSoup
from jinja2 import ChoiceLoader, DictLoader, Environment, FileSystemLoader
import markdown
from mkdocs.config import load_config

from tools.hooks import version_assets
from tools.verify_deployment import THEME_ASSETS


ROOT = Path(__file__).resolve().parents[1]


class SiteRenderingTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.config = load_config(config_file=str(ROOT / "mkdocs.yml"))
        # Render only the blocks we override, using Material's real icons.
        loader = ChoiceLoader([
            DictLoader({"base.html": (
                "{% block footer %}{% endblock %}"
                "{% block scripts %}<script src='theme.js'></script>{% endblock %}"
            )}),
            FileSystemLoader(cls.config.theme.dirs),
        ])
        cls.template = Environment(loader=loader).get_template("main.html")

    def render(self, source):
        page = None
        if source is not None:
            page = SimpleNamespace(content=markdown.markdown(
                source, extensions=self.config.markdown_extensions,
                extension_configs=self.config.mdx_configs,
            ))
        return BeautifulSoup(self.template.render(page=page), "html.parser")

    def test_load_only_the_renderers_required_by_the_page(self):
        math = r"Inline \(x+1\)"
        graph = "```mermaid\ngraph TD\nA --> B\n```"
        for source, expected in (
            (None, set()), ("Plain text", set()), ("`mermaid`", set()),
            (math, {"mathjax"}), (graph, {"mermaid"}),
            (math + "\n\n" + graph, {"mathjax", "mermaid"}),
        ):
            with self.subTest(source=source):
                doc = self.render(source)
                self.assertEqual(len(doc.select('script[src="theme.js"]')), 1)
                scripts = doc.select('script:not([src="theme.js"])')
                self.assertEqual(len(scripts), len(expected))
                for script in scripts:
                    self.assertRegex(script["src"], (
                        r"^https://cdn\.jsdelivr\.net/npm/(mathjax|mermaid)@\d+\.\d+\.\d+/"
                    ))
                    self.assertIn(script["src"].split("/npm/")[1].split("@")[0], expected)
                    self.assertIn("defer", script.attrs)
                    self.assertEqual(script["crossorigin"], "anonymous")
                    algorithm, digest = script["integrity"].split("-", 1)
                    self.assertEqual(algorithm, "sha384")
                    self.assertEqual(len(b64decode(digest, validate=True)), 48)
        for entry in self.config.extra_javascript:
            self.assertNotRegex(str(entry).lower(), "mermaid|mathjax|chatbase")

    def test_config_versions_every_verified_theme_asset(self):
        config = load_config(config_file=str(ROOT / "mkdocs.yml"))
        config = config.plugins.on_config(config)
        urls = [*config.extra_css, *config.extra_javascript]
        expected = []
        for name in THEME_ASSETS:
            data = (ROOT / "docs" / name).read_bytes()
            expected.append(f"{name}?v={hashlib.sha256(data).hexdigest()[:12]}")
        self.assertCountEqual([url for url in urls if str(url).startswith("assets/")], expected)

    def test_rebuild_only_changes_the_modified_assets_url(self):
        with TemporaryDirectory() as tmp:
            asset = Path(tmp) / "assets/extra.js"
            asset.parent.mkdir()
            asset.write_bytes(b"original")
            external = "https://example.org/assets/extra.js"
            config = SimpleNamespace(docs_dir=tmp, extra_css=[], extra_javascript=["assets/extra.js", external])
            first = version_assets(config).extra_javascript.copy()
            self.assertEqual(version_assets(config).extra_javascript, first)
            asset.write_bytes(b"new")
            second = version_assets(config).extra_javascript
            self.assertNotEqual(first[0], second[0])
            self.assertRegex(second[0], r"^assets/extra\.js\?v=[a-f0-9]{12}$")
            self.assertEqual(second[1], external)

    def test_chat_starts_offline_and_has_a_keyboard_fallback(self):
        doc = self.render("Plain text")
        link = doc.select_one("#docs-chat-link")
        self.assertTrue(link["href"].startswith("https://www.chatbase.co/chatbot-iframe/"))
        self.assertIn("noopener", link["rel"])
        dialog = doc.select_one("dialog#docs-chat")
        self.assertIsNotNone(dialog.find(id=dialog["aria-labelledby"]))
        self.assertIsNotNone(dialog.select_one('form[method="dialog"] button[autofocus]'))
        self.assertFalse(doc.select("iframe[src], iframe[srcdoc], script[src*=chatbase]"))
        self.assertNotIn("allow-top-navigation", dialog.iframe["sandbox"])
        self.assertEqual(dialog.iframe["referrerpolicy"], "no-referrer")
        self.assertFalse(self.render(None).select("#docs-chat-link, dialog"))
        js = (ROOT / "docs/assets/extra.js").read_text(encoding="utf-8")
        self.assertNotIn("embed.min.js", js)
