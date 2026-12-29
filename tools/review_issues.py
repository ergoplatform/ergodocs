"""Read a complete snapshot before changing automation-owned GitHub issues."""

from collections.abc import Callable
from typing import Any
from urllib.parse import urlencode


def open_issues(repo: str, get: Callable[[str], Any], label: str = "") -> list[dict]:
    # The repository issues endpoint also returns PRs. Count them for pagination
    # but never allow a PR to become a target of an issue edit or closure.
    params = {"state": "open", "sort": "created", "direction": "asc", "per_page": 100}
    if label:
        params["labels"] = label
    issues = []
    seen = set()
    page = 1
    while True:
        query = urlencode({**params, "page": page})
        batch = get(f"https://api.github.com/repos/{repo}/issues?{query}")
        if not isinstance(batch, list):
            raise ValueError("Expected a GitHub issue list")
        for issue in batch:
            number = issue.get("number") if isinstance(issue, dict) else None
            if not isinstance(number, int) or number in seen:
                raise ValueError("Missing or repeated issue while reading GitHub pages")
            seen.add(number)
            if "pull_request" not in issue:
                issues.append(issue)
        if len(batch) < 100:
            return issues
        page += 1


def labels_of(issue: dict) -> set[str]:
    return {label["name"] for label in issue.get("labels", []) if isinstance(label, dict) and label.get("name")}


def managed(issue: dict, label: str, first_line: str) -> bool:
    """A matching title alone never authorizes a write."""
    return (
        "pull_request" not in issue
        and {"automated", label} <= labels_of(issue)
        and (issue.get("body") or "").split("\n", 1)[0].strip() == first_line
    )
