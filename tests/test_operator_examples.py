"""Check published operator examples as data. Never execute commands from a page."""

from pathlib import Path
import re
import shlex
import unittest
from urllib.parse import urlsplit

import yaml


DOCS = Path(__file__).resolve().parents[1] / "docs"
ROSEN = DOCS / "eco/rosen"
FENCE = re.compile(r"^[ \t]*```[\w+-]*[ \t]*\n(.*?)^[ \t]*```[ \t]*$", re.M | re.S)


def examples(page):
    return "\n".join(FENCE.findall(page.read_text(encoding="utf-8")))


def yaml_examples(page):
    text = page.read_text(encoding="utf-8")
    return [yaml.safe_load(b) for b in re.findall(r"^```yaml\n(.*?)^```", text, re.M | re.S)]


class OperatorExamplesTest(unittest.TestCase):
    def test_rosen_commands_preserve_data_and_restrict_access(self):
        pages = [ROSEN / name for name in (
            "watcher.md", "ergo-watcher.md", "bitcoin-watcher.md", "rosen-preq.md", "guard.md"
        )]
        pages.extend([DOCS / "node/operations/backups.md", DOCS / "node/operations/upgrades.md"])
        for page in pages:
            with self.subTest(page=page.name):
                code = examples(page)
                self.assertNotRegex(code, r"docker\s+(?:volume\s+(?:remove|rm|prune)|system\s+prune)\b")
                self.assertNotRegex(code, r"\bcompose\b.*\bdown\b.*(?:--volumes| -\w*v)\b")
                self.assertNotRegex(code, r"\bchmod\s+(?:-R\s+)?(?:707|777|a\+rwx|o\+w)\b")
                self.assertNotRegex(code, r"\b(?:pg_dump|psql)\b.*\s-[Ud]\s+POSTGRES_(?:USER|DB)\b")

    def test_backup_uses_container_credentials_and_checks_the_dump(self):
        code = examples(DOCS / "node/operations/backups.md")
        self.assertIn("umask 077", code)
        self.assertIn("mktemp -d", code)
        self.assertIn("docker compose exec -T db", code)
        self.assertRegex(code, r'pg_dump -Fc .*"\$\{POSTGRES_USER:\?\}".*"\$\{POSTGRES_DB:\?\}"')
        self.assertIn("set -eu", code)
        # Reading only the catalog can accept a truncated data section.
        commands = code.replace("\\\n", " ")
        dump = re.search(r'pg_dump .* > "\$dest/database\.partial" \|\| exit 1', commands)
        read = re.search(
            r'pg_restore --exit-on-error --file=/dev/null\s+< "\$dest/database\.partial" \|\| exit 1',
            commands,
        )
        self.assertIsNotNone(dump)
        self.assertIsNotNone(read)
        self.assertLess(dump.start(), read.start())
        self.assertLess(read.end(), commands.index('mv "$dest/database.partial" "$dest/database.dump"'))

    def test_fresh_compose_setup_includes_private_profile_files(self):
        for role, logger in (("watcher", "logger"), ("guard", "alloy")):
            with self.subTest(role=role):
                code = examples(ROSEN / f"{role}.md")
                setup, validation, _ = code.partition("docker compose config -q")
                self.assertTrue(validation)
                self.assertIn("umask 077", setup)
                for template, target in (("logger", logger), ("monitoring", "monitoring")):
                    self.assertIn(f"cp env.{template}.template .env.{target}", setup)
                    self.assertIn(f"/{role}/.env.{target}", setup)
                self.assertIn(">> ../.git/info/exclude", setup)

    def test_watcher_examples_configure_both_scanners(self):
        for name, network, confirmations in (
            ("watcher.md", "ergo", 9), ("ergo-watcher.md", "ergo", 9),
            ("watcher.md", "handshake", 2), ("bitcoin-watcher.md", "bitcoin", 1),
        ):
            with self.subTest(page=name, network=network):
                configs = yaml_examples(ROSEN / name)
                full = [c for c in configs if isinstance(c, dict) and c.get("network") == network and "ergo" in c]
                self.assertTrue(full, "Expected a complete watcher configuration")
                for c in full:
                    self.assertEqual(c.get("observation", {}).get("confirmation"), confirmations)
                    self.assertIn(c["ergo"]["type"], ("node", "explorer"))
                    self.assertIsInstance(c["ergo"].get("initialHeight"), int)
                    self.assertGreater(c["ergo"]["initialHeight"], 0)
                    endpoints = [c["ergo"]["node"]["url"]]
                    if network != "ergo":
                        self.assertIsInstance(c[network]["initial"]["height"], int)
                        self.assertGreater(c[network]["initial"]["height"], 0)
                        endpoints.append(c[network][c[network]["type"]]["url"])
                    for url in endpoints:
                        parsed = urlsplit(url)
                        self.assertIn(parsed.scheme, ("http", "https"))
                        self.assertNotIn(parsed.hostname, (None, "localhost", "127.0.0.1", "0.0.0.0", "::1"))
                        self.assertIsNone(parsed.username)

    def test_bitcoin_rpc_does_not_allow_every_peer(self):
        code = examples(ROSEN / "bitcoin-watcher.md")
        self.assertNotRegex(code, r"(?im)^\s*(?:rpcbind|rpcallowip)\s*=\s*(?:0\.0\.0\.0|::)")
        self.assertNotRegex(code, r"https?://[^/\s]+:[^/\s]+@")

    def test_guard_examples_leave_ceremony_values_to_the_operator(self):
        configs = yaml_examples(ROSEN / "guard.md")
        for chain in ("firo", "handshake"):
            with self.subTest(chain=chain):
                settings = [c[chain] for c in configs if isinstance(c, dict) and chain in c]
                self.assertTrue(settings)
                for config in settings:
                    # A bare YAML dash would replace the operator's path with [None].
                    self.assertTrue({"bankPublicKey", "tssChainCode", "derivationPath"}.isdisjoint(config))

    def test_retired_installer_has_no_prompts_or_service_commands(self):
        script = (ROSEN / "rosen_mac_install.sh").read_text(encoding="utf-8")
        self.assertNotRegex(script, r"\b(?:read|sudo|curl|wget|docker|java|eval|source)\b")
        self.assertIn("exit 1", script)

    def test_archived_config_disables_sample_credentials_and_public_rest(self):
        config = (DOCS / "node/conf/application.conf").read_text(encoding="utf-8")
        rest = config.split("restApi {", 1)[1].split("}", 1)[0]
        self.assertRegex(rest, r'bindAddress\s*=\s*"127\.0\.0\.1:')
        self.assertRegex(rest, r"apiKeyHash\s*=\s*null\b")
        self.assertRegex(rest, r"corsAllowedOrigin\s*=\s*null\b")

    def test_ergotool_walkthrough_does_not_export_keys_or_send(self):
        code = examples(DOCS / "dev/stack/ergotool.md")
        self.assertIn("extractStorage", code)
        self.assertNotRegex(code, r"extractStorage\b.*\b(?:masterKey|secretKey)\b")
        for line in code.splitlines():
            if "./ergo-tool.sh" in line:
                args = shlex.split(line)
                self.assertEqual(args[1:3], ["--conf", "../ergotool-demo/testnet.json"])
                self.assertIn(args[3], ("help", "createStorage", "extractStorage", "listAddressBoxes"))
                if args[3] in ("createStorage", "extractStorage"):
                    self.assertEqual(Path(args[4]).parts[:2], ("..", "ergotool-demo"))
        self.assertNotRegex(code, r"\b[1-9A-HJ-NP-Za-km-z]{51,52}\b")
