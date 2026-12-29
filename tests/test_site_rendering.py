"""Exercise the production Markdown extensions and our Material template overrides."""

from base64 import b64decode
from pathlib import Path
from types import SimpleNamespace
import unittest

from bs4 import BeautifulSoup
from jinja2 import ChoiceLoader, DictLoader, Environment, FileSystemLoader
import markdown
from mkdocs.config import load_config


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
