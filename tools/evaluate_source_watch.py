#!/usr/bin/env python3
"""Compare page selection rules against an independent review, entirely offline."""

from __future__ import annotations

import argparse
import base64
import hashlib
import json
from pathlib import Path
from typing import Any

import docs_update_candidates as candidates
from source_watch_setup import index_patches, review_hints


def fingerprint(data: Any) -> str:
    return hashlib.sha256(json.dumps(data, sort_keys=True).encode()).hexdigest()


def freeze(report: dict[str, Any], *, patches: list[dict] | None = None) -> tuple[dict, dict]:
    """Use the scan's checkout. The current candidate rule reads page text from disk."""
    pages = report.get("pages")
    if not isinstance(pages, list) or len(pages) != report.get("pages_watched"):
        raise ValueError("Expected a complete Source Watch JSON report")
    if report.get("metadata_errors") or report.get("path_errors"):
        raise ValueError("Resolve metadata and path validation errors before freezing")
    scope = report.get("scan_scope", {})
    if scope.get("new_only") or scope.get("message_filtered"):
        raise ValueError("Use a scan without --new-only or --ignore-message to compare filters")
    patch_index = index_patches(report, patches) if patches is not None else {}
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
        if page.get("all_refs_selected") is False or candidates.incomplete_sources(page):
            gaps.append(name)
        changes = page["changes"]
        if not isinstance(changes, list) or any(
            not isinstance(item, dict)
            or item.get("severity") not in ("high", "medium", "low")
            or not isinstance(item.get("url"), str)
            or not item["url"].strip()
            for item in changes
        ):
            raise ValueError(f"Invalid changes for {name}")
        if not changes:
            continue
        # One call per page avoids matching human-readable titles back to filenames.
        chosen, skipped = candidates.build_candidates({"pages": [page]})
        guide = path.read_bytes()
        sources = sorted({item["url"] for item in changes})
        predictions[name] = {
            "guide_sha256": hashlib.sha256(guide).hexdigest(),
            "sources": sources,
            "high": any(item["severity"] == "high" for item in changes),
            "candidate": "review" if chosen else skipped[0]["action"],
        }
        if patch_index:
            predictions[name]["setup_hints"] = review_hints(changes, guide.decode("utf-8"), patch_index)
        worksheet.append(
            {
                "page": name,
                "sources": list(sources),
                "incomplete": name in gaps,
                "decision": "",
                "evidence": "",
            }
        )
    if not predictions:
        raise ValueError("No changed pages to review")
    # Include the checked guide bytes, even when two revisions give the same
    # prediction. Only the blank worksheet goes to the independent reviewer.
    snapshot = {
        "version": 2,
        "report_sha256": fingerprint(report),
        "generated": report["generated"],
        "incomplete": gaps,
        "pages": predictions,
    }
    if patches is not None:
        snapshot["patches_sha256"] = fingerprint(patches)
        snapshot["patches_supplied"] = len(patches)
    snapshot["batch"] = fingerprint(snapshot)
    return snapshot, {"batch": snapshot["batch"], "reviews": worksheet}


def score(snapshot: dict, worksheet: dict) -> dict:
    if worksheet["batch"] != snapshot["batch"]:
        raise ValueError("Worksheet belongs to a different batch")
    # Preserve the original score format for archived v1 reports. They cannot
    # retroactively verify worksheet links, because those were never captured.
    version = snapshot.get("version", 1)
    if version == 2:
        if fingerprint({k: v for k, v in snapshot.items() if k != "batch"}) != snapshot["batch"]:
            raise ValueError("Frozen snapshot has changed since capture")
    elif version != 1 or "report_sha256" in snapshot:
        raise ValueError("Unknown snapshot version")
    gaps = set(snapshot["incomplete"])
    pages = snapshot["pages"]
    decisions = {}
    for row in worksheet["reviews"]:
        name, decision = row["page"], row["decision"]
        if name in decisions or name not in pages:
            raise ValueError(f"Duplicate or unknown page: {name}")
        if version == 2 and (
            row.get("sources") != pages[name]["sources"]
            or row.get("incomplete") is not (name in gaps)
        ):
            raise ValueError(f"Review sources or coverage changed for {name}")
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
    rules = {
        "all": set(pages),
        "high_only": {name for name, row in pages.items() if row["high"]},
        "candidate": {name for name, row in pages.items() if row["candidate"] == "review"},
    }
    if "patches_sha256" in snapshot:
        rules["candidate_with_setup"] = rules["candidate"] | {
            name for name, row in pages.items()
            if row["setup_hints"] and row["candidate"] != "skipped-reviewed"
        }
        result["additional_setup_reviews"] = sorted(rules["candidate_with_setup"] - rules["candidate"])
    for rule, selected in rules.items():
        result["rules"][rule] = {
            "selected": len(selected),
            "assessed_selected": len(selected & labelled),
            "missed_edits": sorted(edited - selected) if labelled else None,
            "reviews_without_edit": (
                sorted((selected & labelled) - edited) if labelled else None
            ),
        }
        if version == 2:
            # Pending and incomplete pages contribute to neither denominator.
            reviewed = selected & labelled
            found = len(reviewed & edited)
            result["rules"][rule].update(
                edits_found=found if labelled else None,
                precision=found / len(reviewed) if reviewed else None,
                recall=found / len(edited) if edited else None,
            )
    return result


def render_worksheet(snapshot: dict, worksheet: dict) -> str:
    """Embed only review inputs. The original guides and their links are untrusted text."""
    guides = []
    root = candidates.ROOT.resolve()
    for row in worksheet["reviews"]:
        name = row["page"]
        path = (root / name).resolve()
        if not path.is_relative_to(root / "docs") or path.relative_to(root).as_posix() != name:
            raise ValueError(f"Invalid guide path: {name}")
        data = path.read_bytes()
        if hashlib.sha256(data).hexdigest() != snapshot["pages"][name]["guide_sha256"]:
            raise ValueError(f"Guide changed while creating worksheet: {name}")
        guides.append(data.decode("utf-8"))
    # JSON in a script element must never contain a literal HTML end tag.
    payload = json.dumps({"sheet": worksheet, "guides": guides})
    payload = payload.replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
    template = Path(__file__).with_name("source_watch_review.html").read_text(encoding="utf-8")
    script = template.split("<script>", 1)[1].split("</script>", 1)[0]
    digest = base64.b64encode(hashlib.sha256(script.encode()).digest()).decode("ascii")
    return template.replace("__SCRIPT_HASH__", digest).replace("__SOURCE_WATCH_INPUT__", payload)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    capture = commands.add_parser(
        "freeze", help="Capture rules and create a blank worksheet"
    )
    capture.add_argument("report", type=Path)
    capture.add_argument("directory", type=Path)
    capture.add_argument(
        "--patches", type=Path,
        help="Optional offline JSON array of {url, path, patch} for the setup-instruction comparison",
    )
    compare = commands.add_parser(
        "score", help="Compare frozen rules using reviewed pages only"
    )
    compare.add_argument("directory", type=Path)
    compare.add_argument(
        "--worksheet", type=Path, help="Downloaded review JSON (defaults to review.json in the batch)"
    )
    args = parser.parse_args()
    directory = args.directory
    try:
        if args.command == "freeze":
            snapshot, worksheet = freeze(
                json.loads(args.report.read_text(encoding="utf-8")),
                patches=json.loads(args.patches.read_text(encoding="utf-8")) if args.patches else None,
            )
            html = render_worksheet(snapshot, worksheet)
            directory.mkdir(parents=True, exist_ok=False)
            for name, data in (("snapshot", snapshot), ("review", worksheet)):
                (directory / f"{name}.json").write_text(
                    json.dumps(data, indent=2) + "\n", encoding="utf-8"
                )
            (directory / "review.html").write_text(html, encoding="utf-8")
            print(
                f"Review all {len(worksheet['reviews'])} changed pages in {directory / 'review.html'}"
            )
            print(
                f"Pages with incomplete sources across the scan: {len(snapshot['incomplete'])}"
            )
        else:
            snapshot = json.loads(
                (directory / "snapshot.json").read_text(encoding="utf-8")
            )
            worksheet = json.loads(
                (args.worksheet or directory / "review.json").read_text(encoding="utf-8")
            )
            print(json.dumps(score(snapshot, worksheet), indent=2))
    except (OSError, KeyError, ValueError, TypeError, AttributeError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
