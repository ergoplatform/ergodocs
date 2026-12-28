"""Cross-check copyable reference-node instructions without contacting upstream."""

from pathlib import Path
import re
import unittest


DOCS = Path(__file__).resolve().parents[1] / "docs"
NODE = DOCS / "node"


def read(path):
    return path.read_text(encoding="utf-8")


class ReferenceNodeGuidesTest(unittest.TestCase):
    def test_stable_install_commands_select_the_same_release(self):
        guide = read(NODE / "install.md")
        version, = re.findall(r"\[v(\d+\.\d+\.\d+) stable release\]", guide)
        self.assertIn(f"releases/tag/v{version}) for LevelDB", guide)
        preview, = re.findall(r"\[v(\d+\.\d+\.\d+) prerelease\]", guide)
        self.assertNotEqual(version, preview)
        self.assertIn(f"releases/tag/v{preview}) uses RocksDB", guide)
        cases = (
            ("install/docker.md", r"ergoplatform/ergo:v([\d.]+)", 2),
            ("install/build-from-source.md", r"git checkout --detach refs/tags/v([\d.]+)", 1),
            ("install/node-android/termux-digest.md", r"^version=([\d.]+)$", 1),
            ("testnet/devnet60.md", r"-jar ergo-([\d.]+)\.jar", 2),
            ("testnet/mine-your-own-chain.md", r"-jar ergo-([\d.]+)\.jar", 1),
        )
        for page, pattern, count in cases:
            with self.subTest(page=page):
                matches = re.findall(pattern, read(NODE / page), re.MULTILINE)
                self.assertEqual(matches, [version] * count)

    def test_bootstrap_examples_obey_startup_checks(self):
        # ErgoSettingsReader rejects snapshots with Digest state. Header
        # bootstrap without a snapshot requires a nonnegative retention count.
        for page, state in (
            ("modes/light-full-node.md", "digest"),
            ("install/node-android/termux-digest.md", "digest"),
            ("modes/pruned-full-node.md", "utxo"),
        ):
            with self.subTest(page=page):
                example, = (
                    block for block in re.findall(r"```[^\n]*\n(.*?)```", read(NODE / page), re.S)
                    if re.search(r'\bstateType\s*=\s*"', block)
                )
                self.assertRegex(example, rf'\bstateType\s*=\s*"{state}"')
                self.assertRegex(example, r"\bnipopowBootstrap\s*=\s*true\b")
                self.assertRegex(example, r"\bblocksToKeep\s*=\s*\d+\b")
                expected = "true" if state == "utxo" else "false"
                self.assertRegex(example, rf"\butxoBootstrap\s*=\s*{expected}\b")
        self.assertNotRegex(read(NODE / "conf/conf-node.md"), r"\bnipopowSuffix\s*=")

    def test_extension_validation_and_parameter_encoding(self):
        page = read(DOCS / "dev/data-model/extension-section.md")
        self.assertRegex(page, r"Block validation:.*32 KiB")
        self.assertRegex(page, r"Parsing:.*1 MiB")
        key, value = re.search(r"Key:\s*0x(\w+)\s+Value:\s*0x(\w+)", page).groups()
        self.assertEqual(bytes.fromhex(key), bytes([0, 2]))  # MinValuePerByteIncrease
        self.assertEqual(bytes.fromhex(value), (360).to_bytes(4, "big"))
