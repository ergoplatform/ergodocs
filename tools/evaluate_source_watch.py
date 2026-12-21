#!/usr/bin/env python3
"""Compare page selection rules against an independent review, entirely offline."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

import docs_update_candidates as candidates


def incomplete(page: dict[str, Any]) -> bool:
    return any(
        source.get("release_error")
        or any(
            path.get("error") or path.get("skipped") for path in source.get("paths", [])
        )
        for source in page.get("sources", [])
    )


def freeze(report: dict[str, Any]) -> tuple[dict, dict]:
    """Use the scan's checkout. The current candidate rule reads page text from disk."""
    pages = report.get("pages")
    if not isinstance(pages, list) or len(pages) != report.get("pages_watched"):
        raise ValueError("Expected a complete Source Watch JSON report")
    if report.get("metadata_errors") or report.get("path_errors"):
        raise ValueError("Resolve metadata and path validation errors before freezing")
    root = candidates.ROOT.resolve()
    seen = set()
    gaps = []
    predictions = {}
    worksheet = []
    for page in pages:
        name = page["page"]
        path = (root / name).resolve()
        if (
            name in seen
            or not path.is_relative_to(root / "docs")
            or path.relative_to(root).as_posix() != name
            or not path.is_file()
        ):
            raise ValueError(f"Duplicate or missing docs page: {name}")
        seen.add(name)
        if incomplete(page):
            gaps.append(name)
        changes = page["changes"]
        if not isinstance(changes, list) or any(
            item.get("severity") not in ("high", "medium", "low") for item in changes
        ):
            raise ValueError(f"Invalid changes for {name}")
        if not changes:
            continue
        # One call per page avoids matching human-readable titles back to filenames.
        chosen, skipped = candidates.build_candidates({"pages": [page]})
        predictions[name] = {
            "high": any(item["severity"] == "high" for item in changes),
            "candidate": "review" if chosen else skipped[0]["action"],
        }
        worksheet.append(
            {
                "page": name,
                "sources": sorted({item["url"] for item in changes}),
                "incomplete": name in gaps,
                "decision": "",
                "evidence": "",
            }
        )
    if not predictions:
        raise ValueError("No changed pages to review")
    # Bind decisions to both the input report and the rules used at capture time.
    batch = hashlib.sha256(
        json.dumps([report, predictions], sort_keys=True).encode()
    ).hexdigest()
    snapshot = {
        "batch": batch,
        "generated": report["generated"],
        "incomplete": gaps,
        "pages": predictions,
    }
    return snapshot, {"batch": batch, "reviews": worksheet}


def score(snapshot: dict, worksheet: dict) -> dict:
    if worksheet["batch"] != snapshot["batch"]:
        raise ValueError("Worksheet belongs to a different batch")
    pages = snapshot["pages"]
    decisions = {}
    for row in worksheet["reviews"]:
        name, decision = row["page"], row["decision"]
        if name in decisions or name not in pages:
            raise ValueError(f"Duplicate or unknown page: {name}")
        if decision not in ("", "edit", "no-edit"):
            raise ValueError(f"Invalid decision for {name}")
        if decision and (
            not isinstance(row.get("evidence"), str) or not row["evidence"].strip()
        ):
            raise ValueError(f"Missing review evidence for {name}")
        decisions[name] = decision
    if decisions.keys() != pages.keys():
        raise ValueError(
            "Keep all pages in the worksheet and leave pending decisions blank"
        )

    gaps = set(snapshot["incomplete"])
    labelled = {name for name in pages if name not in gaps and decisions[name]}
    edited = {name for name in labelled if decisions[name] == "edit"}
    result = {
        "changed": len(pages),
        "incomplete_sources": sorted(gaps),
        "excluded_changed": sorted(gaps.intersection(pages)),
        "pending": sorted(pages.keys() - gaps - labelled),
        "assessed": len(labelled),
        "edits_needed": len(edited) if labelled else None,
        "rules": {},
    }
    for rule, selected in (
        ("all", set(pages)),
        ("high_only", {name for name, row in pages.items() if row["high"]}),
        (
            "candidate",
            {name for name, row in pages.items() if row["candidate"] == "review"},
        ),
    ):
        result["rules"][rule] = {
            "selected": len(selected),
            "assessed_selected": len(selected & labelled),
            "missed_edits": sorted(edited - selected) if labelled else None,
            "reviews_without_edit": (
                sorted((selected & labelled) - edited) if labelled else None
            ),
        }
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    capture = commands.add_parser(
        "freeze", help="Capture rules and create a blank worksheet"
    )
    capture.add_argument("report", type=Path)
    capture.add_argument("directory", type=Path)
    compare = commands.add_parser(
        "score", help="Compare frozen rules using reviewed pages only"
    )
    compare.add_argument("directory", type=Path)
    args = parser.parse_args()
    directory = args.directory
    try:
        if args.command == "freeze":
            snapshot, worksheet = freeze(
                json.loads(args.report.read_text(encoding="utf-8"))
            )
            directory.mkdir(parents=True, exist_ok=False)
            for name, data in (("snapshot", snapshot), ("review", worksheet)):
                (directory / f"{name}.json").write_text(
                    json.dumps(data, indent=2) + "\n", encoding="utf-8"
                )
            print(
                f"Review all {len(worksheet['reviews'])} changed pages in {directory / 'review.json'}"
            )
            print(
                f"Pages with incomplete sources across the scan: {len(snapshot['incomplete'])}"
            )
        else:
            snapshot = json.loads(
                (directory / "snapshot.json").read_text(encoding="utf-8")
            )
            worksheet = json.loads(
                (directory / "review.json").read_text(encoding="utf-8")
            )
            print(json.dumps(score(snapshot, worksheet), indent=2))
    except (OSError, KeyError, ValueError, TypeError, AttributeError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
