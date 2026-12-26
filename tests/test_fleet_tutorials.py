"""Check reviewed Fleet projects without running installation commands from Markdown."""

import hashlib
import json
import os
from pathlib import Path
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest


PAGES = Path(__file__).resolve().parents[1] / "docs/dev/tutorials"
FIXTURE = Path(__file__).resolve().parent / "fixtures/fleet"
FENCES = re.compile(r"^```(bash|json|ts|typescript)\n(.*?)^```$", re.M | re.S)

# Each digest covers setup, configuration, sources and tests as run together.
# File destinations are fixed here, never taken from a page.
PROJECTS = {
    "hash-locked-payment": (
        "efefca74d9ba073a9831fcca7cbad4c3d645205d7996bb03cab924d2953d01cc",
        ("src/hashlock.ts", "test/hashlock.test.ts"), 8,
    ),
    "height-locked-savings-box": (
        "66ebd0fb6f010bfdf98d00876918bff66552794aa957c677bac53045c447a511",
        ("tests/savingsLock.spec.ts",), 5,
    ),
    "mockchain-contract-testing": (
        "3e4937acf5d0ef9e0827789bccfb356294b8cc045a6a081e358ebae47aa0c2d6",
        ("tests/escrowDepositContract.spec.ts", "tests/selfReplicatingTokenSaleContract.spec.ts"), 14,
    ),
    "oracle-priced-sale": (
        "55efa431fc14bbb90ee24f56eef8d3dacb3e99c2008b04c4033cc067a13341d5",
        ("src/sale.ts", "test/sale.test.ts"), 12,
    ),
}


def reviewed_files(page):
    digest, names, _ = PROJECTS[page]
    blocks = list(FENCES.finditer((PAGES / f"{page}.md").read_text(encoding="utf-8")))
    payload = "\n".join(block[0] for block in blocks).encode()
    actual = hashlib.sha256(payload).hexdigest()
    if actual != digest:
        raise AssertionError(f"{page}: review the changed examples before running them (SHA-256 {actual})")
    sources = [block[2] for block in blocks if block[1] in ("typescript", "ts")]
    # Savings includes an explanatory excerpt after the complete test file.
    if page == "height-locked-savings-box":
        sources = sources[:1]
    files = dict(zip(names, sources, strict=True))
    for block in blocks:
        if block[1] == "json":
            files["tsconfig.json"] = block[2]
    return files


class FleetTutorialsTest(unittest.TestCase):
    def test_fixture_matches_reviewed_install_commands(self):
        manifest = json.loads((FIXTURE / "package.json").read_text(encoding="utf-8"))
        pins = set()
        for page in PROJECTS:
            text = (PAGES / f"{page}.md").read_text(encoding="utf-8")
            installs = re.findall(r"^npm install (.+)$", text, re.M)
            self.assertEqual(len(installs), 1, page)
            args = shlex.split(installs[0])
            self.assertIn("--ignore-scripts", args)
            self.assertIn("--save-exact", args)
            pins.update(arg for arg in args if not arg.startswith("-"))
            for package, version in manifest["overrides"].items():
                self.assertIn(f"overrides.{package}={version}", text, page)
        self.assertEqual(pins, {f"{k}@{v}" for k, v in manifest["devDependencies"].items()})

        lock = json.loads((FIXTURE / "package-lock.json").read_text(encoding="utf-8"))
        self.assertEqual(lock["packages"][""]["devDependencies"], manifest["devDependencies"])
        for path, entry in lock["packages"].items():
            if path:
                self.assertTrue(entry["resolved"].startswith("https://registry.npmjs.org/"), path)
                self.assertRegex(entry["integrity"], r"^sha512-[A-Za-z0-9+/]{86}==$", path)

    def test_reviewed_examples_and_reported_counts(self):
        for page, (_, _, count) in PROJECTS.items():
            with self.subTest(page=page):
                reviewed_files(page)
                text = (PAGES / f"{page}.md").read_text(encoding="utf-8")
                summaries = re.findall(r"Tests\s+(\d+) passed \((\d+)\)", text)
                expected = [] if page == "mockchain-contract-testing" else [(str(count), str(count))]
                self.assertEqual(summaries, expected)

    def test_transaction_token_table_encoding(self):
        text = (PAGES.parent / "protocol/tx/format.md").read_text(encoding="utf-8")
        self.assertIn("count of 129 encodes as `81 01`", text)
        self.assertIn("index 128, encoded as `80 01`", text)
        modules = os.environ.get("FLEET_TUTORIAL_MODULES")
        if not modules:  # test_typescript_examples requires the fixture on CI.
            return
        node = shutil.which("node")
        self.assertIsNotNone(node)
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "node_modules").symlink_to(Path(modules).resolve(strict=True), target_is_directory=True)
            script = shutil.copy(FIXTURE / "transaction-format.mjs", root)
            output = subprocess.check_output(
                [node, script], cwd=root, text=True, timeout=30,
                env={"HOME": temp, "TMPDIR": temp, "PATH": os.path.dirname(node)},
            )
            self.assertEqual(json.loads(output), {"count": "8101", "index": "8001"})

    def test_typescript_examples(self):
        node = shutil.which("node")
        modules = os.environ.get("FLEET_TUTORIAL_MODULES")
        if os.environ.get("GITHUB_ACTIONS") == "true" and not modules:
            self.fail("CI must install the locked tutorial fixture and set FLEET_TUTORIAL_MODULES")
        if not node or not self.supports_typescript(node):
            if modules or os.environ.get("GITHUB_ACTIONS") == "true":
                self.fail("Expected Node.js 22.13 or newer")
            self.skipTest("Node.js 22.13 or newer is needed for TypeScript syntax checks")
        for page, (_, names, count) in PROJECTS.items():
            with self.subTest(page=page), tempfile.TemporaryDirectory() as temp:
                root = Path(temp)
                (root / "package.json").write_text('{"type":"module","private":true}', encoding="utf-8")
                files = reviewed_files(page)
                for name, content in files.items():
                    dest = root / name
                    dest.parent.mkdir(exist_ok=True)
                    dest.write_text(content, encoding="utf-8")

                def run(*args):
                    result = subprocess.run(
                        [node, *args], cwd=root, timeout=90, text=True, capture_output=True,
                        env={"HOME": temp, "TMPDIR": temp, "PATH": os.path.dirname(node), "CI": "1"},
                    )
                    self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

                for name in names:
                    run("--experimental-strip-types", "--check", name)
                if page == "oracle-priced-sale":
                    self.check_price_rounding(files["src/sale.ts"], root, run)
                if modules:
                    self.run_sdk(Path(modules).resolve(strict=True), root, names, count, run)
                    print(f"{page}: type check and {count} MockChain cases passed", file=sys.stderr)

    def check_price_rounding(self, reviewed, root, run):
        # This pure helper also runs on the hosted runner without any npm packages.
        function = re.search(r"^export function requiredNanoErg\(.*?^}", reviewed, re.M | re.S)
        self.assertIsNotNone(function)
        cases = ((1, 1), (100, 1), (101, 1), (2_000_000_001, 1_250), (9_007_199_254_740_993, 100))
        checks = [function[0]]
        for rate, price in cases:
            expected = -(-(rate * price) // 100)
            checks.append(
                f"if (requiredNanoErg({rate}n, {price}n) !== {expected}n) "
                f"throw Error('Incorrect rounding for {rate} at {price} cents');"
            )
        (root / "rounding.ts").write_text("\n".join(checks), encoding="utf-8")
        run("--experimental-strip-types", "rounding.ts")

    @staticmethod
    def supports_typescript(node):
        version = subprocess.check_output([node, "--version"], env={}, timeout=5, text=True)
        return tuple(map(int, version.lstrip("v").split(".")[:2])) >= (22, 13)

    def run_sdk(self, modules, root, names, count, run):
        # Only use a caller-supplied, trusted installation. Never fetch packages here.
        manifest = json.loads((FIXTURE / "package.json").read_text(encoding="utf-8"))
        for name, version in (manifest["devDependencies"] | manifest["overrides"]).items():
            package = json.loads((modules / name / "package.json").read_text(encoding="utf-8"))
            self.assertEqual((package["name"], package["version"]), (name, version))
        (root / "node_modules").symlink_to(modules, target_is_directory=True)
        args = [] if (root / "tsconfig.json").exists() else [
            "--strict", "--target", "ESNext", "--module", "ESNext",
            "--moduleResolution", "bundler", "--skipLibCheck", *names,
        ]
        run(modules / "typescript/bin/tsc", "--noEmit", *args)
        run(modules / "vitest/vitest.mjs", "run", "--no-cache", "--maxWorkers=1",
            "--no-file-parallelism", "--reporter=json", "--outputFile=results.json")
        report = json.loads((root / "results.json").read_text(encoding="utf-8"))
        self.assertTrue(report["success"])
        self.assertEqual(report["numTotalTests"], count)
        self.assertEqual(report["numPassedTests"], count)
