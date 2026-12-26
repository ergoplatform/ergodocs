"""Check what a reader can copy after MkDocs processes nested lists."""

from html import unescape
import json
from pathlib import Path
import re
import unittest

import markdown
from mkdocs.config import load_config

from tools.hooks import fix_lists


ROOT = Path(__file__).resolve().parents[1]


class RenderedExamplesTest(unittest.TestCase):
    def test_copyable_examples_survive_rendering(self):
        config = load_config(config_file=str(ROOT / "mkdocs.yml"))
        for name in (
            "dev/tutorials/hash-locked-payment.md",
            "dev/tutorials/height-locked-savings-box.md",
            "dev/tutorials/mockchain-contract-testing.md",
            "dev/tutorials/oracle-priced-sale.md",
            "eco/rosen/guard.md",
            "node/operations/backups.md",
            "node/install/build-from-source.md",
            "node/install/manual.md",
            "node/install/snapshot-dependencies.md",
            "node/install/troubleshooting.md",
            "uses/off_the_grid_tut.md",
        ):
            with self.subTest(page=name):
                source = (ROOT / "docs" / name).read_text(encoding="utf-8")
                html = markdown.markdown(
                    fix_lists(source),
                    extensions=config.markdown_extensions,
                    extension_configs=config.mdx_configs,
                )
                blocks = re.findall(r"<pre\b[^>]*>(.*?)</pre>", html, re.S)
                fences = re.findall(r"^([ \t]*)```[^\n]*\n(.*?)^\1```[ \t]*$", source, re.M | re.S)
                self.assertTrue(fences)
                # Remove only list indentation. Console output can have meaningful leading spaces.
                expected = [
                    "\n".join(line.removeprefix(indent) for line in block.rstrip("\n").splitlines())
                    for indent, block in fences
                ]
                actual = [unescape(re.sub(r"<[^>]+>", "", b)).rstrip("\n") for b in blocks]
                self.assertEqual(actual, expected)

    def test_sdk_long_examples_retain_json_type_and_precision(self):
        # Observed with DataJsonEncoder.encodeData/decodeData from each sigma-state_2.12 JAR.
        source = (ROOT / "docs/dev/scs/sigmastate-interpreter.md").read_text(encoding="utf-8")
        rows = re.findall(r"^\| \[(6\.0\.[789])\]\([^)]*\) \| `([^`]+)` \| ([^|]+) \|$", source, re.M)
        expected = {
            "6.0.7": (9007199254740993, "Number"),
            "6.0.8": ("9007199254740993", "Number or decimal string"),
            "6.0.9": (9007199254740993, "Number"),
        }
        self.assertCountEqual([v for v, _, _ in rows], expected.keys())
        for version, encoded, accepted in rows:
            with self.subTest(version=version):
                value = json.loads(encoded)
                self.assertIs(type(value), type(expected[version][0]))
                self.assertEqual((value, accepted), expected[version])

    def test_opcode_table_uses_unsigned_wire_values(self):
        source = (ROOT / "docs/dev/scs/sigma/lang-ops.md").read_text(encoding="utf-8")
        _, heading, rest = source.partition("| Interpreter constant")
        self.assertTrue(heading, "Missing opcode table")
        table = rest.split("\n\n", 1)[0]
        rows = []
        for line in table.splitlines()[2:]:
            row = re.fullmatch(r"\|\s*`(\w+)`\s*\|\s*(\d+)\s*\|\s*`0x([0-9a-f]{2})`\s*\|", line)
            self.assertIsNotNone(row, line)
            rows.append(row.groups())
        codes = {name: int(decimal) for name, decimal, _ in rows}
        self.assertEqual(len(codes), len(rows))
        self.assertEqual(len(set(codes.values())), len(rows))
        for name, decimal, hex_byte in rows:
            self.assertEqual(int(decimal), int(hex_byte, 16), name)
        # Sigma-State 6.0.7 OpCodes.scala adds each shift to LastConstantCode (112).
        for name, shift in (
            ("TaggedVariableCode", 1), ("FalseCode", 16), ("LtCode", 31),
            ("HeightCode", 51), ("FilterCode", 69), ("ExtractRegisterAs", 86),
            ("ProveDlogCode", 93), ("GetVarCode", 115), ("SigmaOrCode", 123),
        ):
            self.assertEqual(codes.get(name), 112 + shift, name)
