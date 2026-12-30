from pathlib import Path
import re
import unittest


DOCS = Path(__file__).resolve().parents[1] / "docs"
SITE = "https://docs.ergoplatform.com/"


class LlmsTxtTests(unittest.TestCase):
    def test_linked_pages_exist(self):
        text = (DOCS / "llms.txt").read_text(encoding="utf-8")
        pages = [url[len(SITE):].strip("/") for url in re.findall(r"\]\(([^)\s]+)\)", text) if url.startswith(SITE)]
        self.assertGreater(len(pages), 20)
        for page in pages:
            with self.subTest(page=page):
                self.assertTrue((DOCS / f"{page}.md").is_file(), f"docs/{page}.md is missing")
