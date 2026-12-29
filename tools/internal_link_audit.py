#!/usr/bin/env python3
"""Check local links, images, and anchors in rendered MkDocs pages, including cards."""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from html.parser import HTMLParser
from pathlib import Path
import posixpath
import re
import sys
from urllib.parse import quote, unquote, urlsplit

SITE_HOSTS = frozenset({"docs.ergoplatform.com", "docs.ergoplatform.org"})
# Markdown inside an HTML block can survive the build as literal text. Also
# catch a doubled closing bracket, which prevents a normal link from rendering.
RAW_LINK = re.compile(
    r"\[[^\[\]\n]{1,240}\]\]?\((?:https?://[^\s)]+|[^\s()]+\.md(?:[?#][^\s)]*)?)\)"
)
LITERAL_TAGS = frozenset({"code", "pre", "kbd", "samp", "script", "style", "textarea"})
# Inline formatting can split a literal Markdown link across several text nodes.
# Keep separate paragraphs, real anchors and code examples out of each other's text.
INLINE_FORMATTING = frozenset({
    "b", "del", "em", "i", "ins", "mark", "s", "small", "span", "strong", "sub", "sup", "u",
})


class PageParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.ids: set[str] = set()
        self.duplicate_ids: set[str] = set()
        self.named_anchors: set[str] = set()
        self.links: set[str] = set()
        self.actions: list[str] = []
        self.canonicals: list[str] = []
        self.raw_links: set[str] = set()
        self.empty_link = False
        self.table_headings: set[str] = set()
        self.in_table_cell = False
        self.article_depth = 0
        self.literal_depth = 0
        self.prose: list[str] = []

    def flush_prose(self):
        if self.prose:
            text = "".join(self.prose)
            if "](" in text:
                self.raw_links.update(RAW_LINK.findall(text))
            self.prose.clear()

    def handle_starttag(self, tag, attrs):
        if tag not in INLINE_FORMATTING:
            self.flush_prose()
        if tag == "article":
            self.article_depth += 1
        if tag in {"td", "th"}:
            self.in_table_cell = True
        if tag in LITERAL_TAGS:
            self.literal_depth += 1
        attrs = dict(attrs)
        if self.article_depth and not self.literal_depth and tag == "a" and "href" in attrs:
            if not (attrs["href"] or "").strip():
                self.empty_link = True
        if element_id := attrs.get("id"):
            if element_id in self.ids:
                self.duplicate_ids.add(element_id)
            self.ids.add(element_id)
        if tag == "a" and attrs.get("name"):
            self.named_anchors.add(attrs["name"])
        if tag == "a" and "md-content__button" in (attrs.get("class") or "").split():
            self.actions.append(attrs.get("href") or "")
        if tag == "link" and "canonical" in (attrs.get("rel") or "").split():
            self.canonicals.append(attrs.get("href") or "")
        key = "href" if tag == "a" else "src" if tag == "img" else None
        if key and attrs.get(key):
            self.links.add(attrs[key])

    def handle_endtag(self, tag):
        if tag not in INLINE_FORMATTING:
            self.flush_prose()
        if tag == "article" and self.article_depth:
            self.article_depth -= 1
        if tag in {"td", "th"}:
            self.in_table_cell = False
        if tag in LITERAL_TAGS and self.literal_depth:
            self.literal_depth -= 1

    def handle_data(self, data):
        if self.article_depth and not self.literal_depth:
            # Missing a blank line can make Markdown treat the next heading as a row.
            if self.in_table_cell and re.match(r"^#{2,6}\s+\S", data):
                self.table_headings.add(data.strip())
            self.prose.append(data)

    def close(self):
        super().close()
        self.flush_prose()


@dataclass(frozen=True, order=True)
class Issue:
    page: str
    link: str
    reason: str


def markdown_sources(docs: Path) -> set[str]:
    if not docs.is_dir():
        raise ValueError(f"Markdown directory not found: {docs}")
    return {p.relative_to(docs).as_posix() for p in docs.rglob("*.md") if p.is_file()}


def source_buttons(page: str, sources: set[str]) -> list[str]:
    """Match exactly one source file for this guide, including filename case."""
    if posixpath.basename(page) != "index.html":
        return []
    directory = page.removesuffix("index.html")
    # MkDocs prefers index.md when a directory also contains README.md.
    index = directory + "index.md"
    candidates = {index if index in sources else directory + "README.md"}
    if directory:
        candidates.add(directory.rstrip("/") + ".md")
    matches = candidates & sources
    if len(matches) != 1:
        return []
    source = quote(matches.pop())
    return [
        f"https://github.com/ergoplatform/ergodocs/{action}/main/docs/{source}"
        for action in ("edit", "raw")
    ]


def expected_canonical(page: str) -> str:
    return "https://docs.ergoplatform.com/" + quote(page.removesuffix("index.html"))


def page_links(page: str, parsed: PageParser, sources: set[str]) -> list[Issue]:
    if posixpath.basename(page) != "index.html":
        return []
    issues = []
    canonical = expected_canonical(page)
    if parsed.canonicals != [canonical]:
        issues.append(Issue(page, canonical, "missing or incorrect canonical URL"))
    expected = source_buttons(page, sources)
    if not expected or sorted(parsed.actions) != expected:
        issues.append(Issue(page, str(parsed.actions), "edit and source buttons must match the Markdown file"))
    return issues


def audit(
    site: Path, site_hosts: frozenset[str] = SITE_HOSTS, *, docs: Path | None = None
) -> tuple[int, list[Issue]]:
    # Match exact filename casing even when running on a case-insensitive filesystem.
    files = {p.relative_to(site).as_posix(): p for p in site.rglob("*") if p.is_file()}
    sources = markdown_sources(docs) if docs else None
    pages = {}
    for name, path in files.items():
        if path.suffix.lower() == ".html":
            parser = PageParser()
            parser.feed(path.read_text(encoding="utf-8"))
            parser.close()
            pages[name] = parser
    issues = []
    for page, parsed in sorted(pages.items()):
        if sources is not None:
            issues.extend(page_links(page, parsed, sources))
        for raw_link in parsed.raw_links:
            issues.append(Issue(page, raw_link, "unrendered Markdown link"))
        if parsed.empty_link:
            issues.append(Issue(page, 'href=""', "empty article link"))
        for heading in parsed.table_headings:
            issues.append(Issue(page, heading, "Markdown heading inside table cell"))
        for element_id in parsed.duplicate_ids:
            issues.append(Issue(page, f"#{element_id}", "duplicate HTML id"))
        for link in sorted(parsed.links):
            try:
                url = urlsplit(link)
            except ValueError:
                issues.append(Issue(page, link, "invalid URL"))
                continue
            if url.scheme or url.netloc:
                if (
                    url.scheme not in {"", "http", "https"}
                    or url.hostname not in site_hosts
                ):
                    continue
            path = unquote(url.path)
            if url.netloc:
                path = path or "/"
            if not path:
                target = page
            elif path.startswith("/"):
                target = posixpath.normpath(path.lstrip("/"))
            else:
                target = posixpath.normpath(
                    posixpath.join(posixpath.dirname(page), path)
                )
            if target == ".." or target.startswith("../"):
                issues.append(Issue(page, link, "path escapes site"))
                continue
            if target not in files:
                target = posixpath.join(target, "index.html")
                if target.startswith("./"):
                    target = target[2:]
            if target not in files:
                issues.append(Issue(page, link, "missing file (case-sensitive)"))
                continue
            # Text fragments have no corresponding HTML id.
            fragment = unquote(url.fragment).split(":~:text=", 1)[0]
            if fragment and target in pages:
                dest = pages[target]
                if fragment not in dest.ids and fragment not in dest.named_anchors:
                    issues.append(Issue(page, link, f"missing anchor #{fragment}"))
    return len(pages), sorted(issues)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--site-dir", type=Path, required=True, help="Output directory of mkdocs build."
    )
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Return nonzero when a local target is broken.",
    )
    parser.add_argument(
        "--site-host",
        action="append",
        default=[],
        help="Additional hostname whose absolute URLs should resolve against this build.",
    )
    parser.add_argument(
        "--docs-dir", type=Path,
        help="Also verify ErgoDocs canonical URLs, edit buttons and raw links against the source tree.",
    )
    args = parser.parse_args()
    if not args.site_dir.is_dir():
        parser.error("Build the site first; --site-dir must be an existing directory.")
    if args.docs_dir and not args.docs_dir.is_dir():
        parser.error("--docs-dir must be an existing directory.")
    count, issues = audit(args.site_dir, SITE_HOSTS | frozenset(args.site_host), docs=args.docs_dir)
    if not count:
        print("No HTML pages found; build the site first.", file=sys.stderr)
        return 2
    print(f"Rendered HTML pages: {count}")
    print(f"Broken internal targets: {len(issues)}")
    for issue in issues:
        print(f"  {issue.page}: {issue.link} ({issue.reason})")
    return 1 if args.strict and issues else 0


if __name__ == "__main__":
    sys.exit(main())
