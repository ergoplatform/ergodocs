from pathlib import Path
import unittest

from bs4 import BeautifulSoup
from jinja2 import ChoiceLoader, DictLoader, Environment, FileSystemLoader


class PageActionsTests(unittest.TestCase):
    def test_source_button_preserves_directory_and_file_names(self):
        overrides = Path(__file__).resolve().parents[1] / "overrides"
        env = Environment(loader=ChoiceLoader([
            FileSystemLoader(overrides),
            DictLoader({".icons/test.svg": "<svg></svg>"}),
        ]))
        actions = env.get_template("partials/actions.html")
        repo = "https://github.com/ergoplatform/ergodocs"
        for action, path in (
            ("edit", "uses/mutual_credit.md"),
            ("edit", "nav/use/use-case-library/defi-and-markets/credit-and-risk/index.md"),
            ("blob", "dev/scs/microcredit.md"),
        ):
            with self.subTest(action=action, path=path):
                edit_url = f"{repo}/{action}/main/docs/{path}"
                rendered = actions.render(
                    page={"edit_url": edit_url},
                    config={"theme": {"icon": {"edit": "test", "view": "test"}}},
                    lang={"t": str},
                    features=["content.action.edit", "content.action.view"],
                )
                links = BeautifulSoup(rendered, "html.parser").select("a[href]")
                self.assertEqual(
                    [link["href"] for link in links],
                    [edit_url, f"{repo}/raw/main/docs/{path}"],
                )
