"""Compare Markdown as data. Only the reviewed test fixtures run, never page text."""

import os
from pathlib import Path
import re
import shutil
import signal
import subprocess
import tempfile
import time
import unittest


ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "tests/fixtures"
BACKUP = FIXTURES / "rosen-backup.sh"
TABLES = FIXTURES / "rosen-tables.sh"


class BackupExamplesTest(unittest.TestCase):
    def test_pages_match_the_scripts_exercised_by_the_drill(self):
        for page, heading, fixture in (
            ("node/operations/backups.md", "Rosen PostgreSQL backups", BACKUP),
            ("eco/rosen/guard.md", "Database Backup / Migration", TABLES),
        ):
            with self.subTest(page=page):
                text = (ROOT / "docs" / page).read_text(encoding="utf-8")
                section = text.split(f"## {heading}\n", 1)[1].split("\n## ", 1)[0]
                blocks = re.findall(r"^```shell\n(.*?)^```$", section, re.M | re.S)
                self.assertEqual(blocks, [fixture.read_text(encoding="utf-8")])


# Model only exec -T db. Neither host-side POSTGRES_* value should reach the tools.
COMPOSE = """#!/bin/sh
set -eu
[ "$1 $2 $3 $4" = "compose exec -T db" ] || exit 2
shift 4
export POSTGRES_USER="$DB_ROLE" POSTGRES_DB="$DB_NAME"
case "$1" in
    sh) if [ -n "$CUT_DUMP" ]; then exec cat "$CUT_DUMP"; fi ;;
    pg_restore) ;;
    *) exit 3 ;;
esac
exec "$@"
"""


@unittest.skipUnless(os.name == "posix", "The backup procedure requires a POSIX shell")
class BackupDrillTest(unittest.TestCase):
    def run_tool(self, *cmd, check=True, **env):
        result = subprocess.run(
            cmd, cwd=self.home, env={**self.env, **env}, capture_output=True,
            timeout=30, text=True,
        )
        if check and result.returncode:
            self.fail(f"{cmd[0]} failed: {result.stderr}")
        return result

    def sql(self, database, statement):
        return self.run_tool(
            "psql", "-XAt", "-v", "ON_ERROR_STOP=1", "-d", database, "-c", statement,
        ).stdout.strip()

    def setUp(self):
        config = shutil.which("pg_config")
        candidates = sorted(Path("/usr/lib/postgresql").glob("*/bin"), reverse=True)
        if config:
            bindir = subprocess.check_output([config, "--bindir"], text=True, timeout=5).strip()
            candidates.insert(0, Path(bindir))
        pg = next((p for p in candidates if (p / "initdb").is_file()), None)
        if pg is None or os.geteuid() == 0:
            self.unavailable()

        # Short, private socket path even on macOS. No inherited PG*, Docker or user config.
        tmp = tempfile.TemporaryDirectory(dir="/tmp")
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name).resolve()
        shim = self.home / "docker"
        shim.write_text(COMPOSE, encoding="utf-8")
        shim.chmod(0o700)
        # Keep real Docker clients off PATH even if the shim cannot be executed.
        for name in ("sh", "cat", "mktemp", "mv"):
            (self.home / name).symlink_to(shutil.which(name, path="/bin:/usr/bin"))
        self.env = {
            "PATH": f"{self.home}:{pg}", "HOME": str(self.home), "LC_ALL": "C",
            "PGHOST": str(self.home), "PGPORT": "59473", "PGUSER": "docs_role",
            "PGCONNECT_TIMEOUT": "2", "DB_ROLE": "docs_role", "DB_NAME": "docs sample",
            "POSTGRES_USER": "wrong_host_role", "POSTGRES_DB": "wrong_host_db", "CUT_DUMP": "",
        }
        self.run_tool(
            "initdb", "-D", "data", "--encoding=UTF8", "--no-locale",
            "--auth-local=trust", "--auth-host=reject", "--username=docs_role",
        )
        log = self.home / "server.log"
        with log.open("w") as out:
            server = subprocess.Popen(
                [pg / "postgres", "-D", "data", "-h", "", "-k", self.home, "-p", self.env["PGPORT"],
                 "-c", "shared_buffers=12MB", "-c", "unix_socket_permissions=0700"],
                cwd=self.home, env=self.env, stdin=subprocess.DEVNULL, stdout=out, stderr=subprocess.STDOUT,
            )
        self.addCleanup(self.stop_server, server)
        for _ in range(100):
            if server.poll() is not None:
                break
            if self.run_tool("pg_isready", "-d", "postgres", check=False).returncode == 0:
                return
            time.sleep(0.05)
        self.fail(log.read_text(encoding="utf-8"))

    def unavailable(self):
        if os.environ.get("GITHUB_ACTIONS") == "true":
            self.fail("Expected an unprivileged runner with the PostgreSQL server tools")
        self.skipTest("Needs installed PostgreSQL server tools and an unprivileged user")

    @staticmethod
    def stop_server(server):
        if server.poll() is None:
            server.send_signal(signal.SIGINT)  # PostgreSQL fast shutdown
            server.wait(timeout=15)

    def test_restore_and_preserve_previous_backups_on_failure(self):
        self.assertEqual(self.sql("postgres", "SHOW listen_addresses"), "")
        self.assertEqual(self.sql("postgres", "SHOW data_directory"), str(self.home / "data"))
        db = self.env["DB_NAME"]
        self.run_tool("createdb", db)
        self.run_tool("createdb", "restored")
        self.sql(db, "CREATE TABLE block_entity AS SELECT generate_series(1, 4096) AS height")
        self.assertIn("block_entity", self.run_tool("sh", TABLES).stdout)

        def backup():
            archive = Path(self.run_tool("sh", BACKUP).stdout.strip().removeprefix("Archive: "))
            self.assertEqual(archive.parent.parent, self.home)
            self.assertEqual(archive.name, "database.dump")
            self.assertEqual(archive.parent.stat().st_mode & 0o777, 0o700)
            self.assertEqual(archive.stat().st_mode & 0o777, 0o600)
            return archive

        first, second = backup(), backup()
        self.assertNotEqual(first, second)
        self.run_tool("pg_restore", "--exit-on-error", "-d", "restored", second)
        query = "SELECT height FROM block_entity ORDER BY height"
        self.assertEqual(self.sql("restored", query), self.sql(db, query))

        saved = {file: file.read_bytes() for file in (first, second)}
        # The catalog survives a cut in the data section. A --list-only check would pass.
        cut = self.home / "truncated"
        cut.write_bytes(saved[second][:len(saved[second]) // 2])
        self.run_tool("pg_restore", "--list", cut)
        for failure in ({"DB_NAME": "absent"}, {"DB_ROLE": ""}, {"CUT_DUMP": str(cut)}):
            with self.subTest(failure=failure):
                result = self.run_tool("sh", BACKUP, check=False, **failure)
                self.assertNotEqual(result.returncode, 0)
                self.assertNotIn("Archive:", result.stdout)
                self.assertCountEqual(self.home.glob("rosen-db.*/database.dump"), saved.keys())
                for archive, original in saved.items():
                    self.assertTrue(archive.read_bytes() == original, f"{archive.name} changed")
