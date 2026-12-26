"""Guard the copyable wallet previews against known unsafe example patterns."""

from pathlib import Path
import re
import unittest


DOCS = Path(__file__).resolve().parents[1] / "docs" / "dev"


def examples(page):
    text = (DOCS / page).read_text(encoding="utf-8")
    return "\n".join(re.findall(r"^```(?:typescript|cs|javascript)\n(.*?)^```", text, re.M | re.S))


class UnsignedExamplesTest(unittest.TestCase):
    def test_previews_leave_signing_and_submission_to_the_reader(self):
        for page in ("protocol/tx/babel-impl.md", "protocol/tx/babel-fleet.md", "stack/fleetsharp.md"):
            with self.subTest(page=page):
                code = examples(page)
                self.assertTrue(code)
                self.assertNotRegex(
                    code,
                    r"(?i)\b(?:sign_tx|submit_tx|SignTransaction|SubmitSignedTransaction)\s*\(",
                )
                self.assertNotRegex(code, r"""["'][1-9A-HJ-NP-Za-km-z]{51,52}["']""")

    def test_babel_preview_passes_wallet_change_to_the_builder(self):
        page = examples("protocol/tx/babel-impl.md")
        swap = examples("protocol/tx/babel-fleet.md")
        self.assertRegex(page, r"changeAddress\s*=\s*await wallet\.get_change_address\(\)")
        self.assertRegex(page, r"previewSwap\(\s*height,\s*inputs,\s*changeAddress,")
        self.assertIn("Network.Testnet", swap)
        self.assertIn("BabelSwapPlugin(offer,", swap)
        self.assertEqual(re.findall(r"\.sendChangeTo\(([^)]+)\)", swap), ["changeAddress"])

    def test_fleetsharp_builders_require_explicit_change(self):
        code = examples("stack/fleetsharp.md")
        drafts = code.split("static ErgoUnsignedTransaction ")[1:]
        self.assertEqual(len(drafts), 4)
        for draft in drafts:
            with self.subTest(method=draft.partition("(")[0]):
                self.assertIn("ErgoAddress changeAddress", draft.partition("{")[0])
                self.assertIn(".sendChangeTo(changeAddress)", draft)
                self.assertIn(".build()", draft)
        self.assertIn(".fromForcedInclusion(", code)
