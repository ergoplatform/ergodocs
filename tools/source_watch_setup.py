"""Optional offline review hints from small, path-specific GitHub patch excerpts.

No network or subprocess calls. Guide text and patch contents are data only.
"""

from __future__ import annotations

import re
from typing import Any

FENCE = re.compile(r"^[ \t]*(`{3,}|~{3,})(.*)$")
SETUP = re.compile(r"^(?:touch|mkdir|cp|mv|install)\s+\S+")
COMMIT = re.compile(r"https://github\.com/([^/]+/[^/]+)/commit/([a-f0-9]{40})")
SHELL = {"", "sh", "shell", "bash", "console", "zsh", "shellscript"}


def guide_commands(text: str) -> dict[str, int]:
    """First line number for each literal setup command in a shell fence."""
    found = {}
    fence = ""
    shell = False
    for number, line in enumerate(text.splitlines(), start=1):
        match = FENCE.match(line)
        if match:
            marker, info = match.groups()
            if not fence:
                fence = marker
                shell = info.strip().lower() in SHELL
            elif marker.startswith(fence) and not info.strip():
                fence = ""
            continue
        if fence and shell:
            command = line.strip().removeprefix("$ ").strip()
            if SETUP.match(command):
                found.setdefault(command, number)
    return found


def deleted_commands(patch: str) -> set[str]:
    """Accept a single file's unified hunks. Ignore commands re-added elsewhere."""
    removed, added = set(), set()
    in_hunk = False
    for line in patch.splitlines():
        if re.match(r"^@@ -\d+(?:,\d+)? \+\d+(?:,\d+)? @@", line):
            in_hunk = True
        elif line.startswith(("diff --git ", "--- ", "+++ ")):
            if in_hunk:
                raise ValueError("Supply one file per setup patch")
        elif in_hunk and line.startswith(("-", "+")):
            command = line[1:].strip().removeprefix("$ ").strip()
            if SETUP.match(command):
                (removed if line[0] == "-" else added).add(command)
    if not in_hunk:
        raise ValueError("Expected a unified diff hunk")
    return removed - added


def index_patches(report: dict, patches: list[dict]) -> dict[tuple[str, str], set[str]]:
    """Match each supplied patch to a stable commit and exact path in this scan."""
    if not isinstance(patches, list) or not patches:
        raise ValueError("Expected a non-empty array of setup patches")
    watched = {
        (change["url"], change.get("path")): change
        for page in report["pages"]
        for change in page["changes"]
        if change.get("kind", "commit") == "commit"
    }
    index = {}
    for item in patches:
        key = item["url"], item["path"]
        match = COMMIT.fullmatch(item["url"])
        change = watched.get(key)
        if (
            not match
            or not change
            or not item["path"]
            or change.get("repo") != match[1]
            or change.get("sha") not in (match[2], match[2][:12])
            or key in index
        ):
            raise ValueError("Duplicate patch or unmatched commit and watched path")
        index[key] = deleted_commands(item["patch"])
    return index


def review_hints(
    changes: list[dict[str, Any]], guide: str, index: dict[tuple[str, str], set[str]]
) -> list[dict]:
    commands = guide_commands(guide)
    hints = []
    commits = {
        (c["url"], c["path"]) for c in changes
        if c.get("kind", "commit") == "commit" and c.get("path")
    }
    for url, path in sorted(commits):
        for command in sorted(index.get((url, path), set()) & commands.keys()):
            hints.append({"url": url, "path": path, "command": command, "line": commands[command]})
    return hints
