"""Verify what a reader receives against this run's MkDocs artifact."""

from __future__ import annotations

import argparse
import gzip
import hashlib
from http.client import HTTPException, HTTPSConnection
import json
from pathlib import Path
import re
import time
from urllib.parse import quote, unquote, urlsplit
from xml.etree import ElementTree


HOST = "docs.ergoplatform.com"
SEARCH = "search/search_index.json"
SITEMAP = "sitemap.xml"
THEME_ASSETS = ("assets/extra.css", "assets/neoteroi-mkdocs.css", "assets/extra.js")
ASSET_URL = re.compile(
    rb'<(?:link|script)\b[^>]*?\s(?:href|src)="((?:\.\./|/)*assets/[\w.-]+\.(?:css|js)(?:\?[^"]*)?)"'
)
MAX_BYTES = 24 * 1024 * 1024


def changed_pages(site: Path, receipt: Path, *, all_pages: bool = False) -> dict[str, Path]:
    data = (receipt / "pages").read_bytes()
    if not data.endswith(b"\0"):
        raise ValueError("Missing or incomplete changed page list")
    names = set(data[:-1].decode().split("\0"))
    if "index.html" not in names:
        raise ValueError("Publication receipt must include the homepage")
    if all_pages:
        names.update(p.relative_to(site).as_posix() for p in site.rglob("*.html"))
    pages = {}
    for name in names:
        page = site / name
        if (
            not name.endswith(".html")
            or any(part in ("", ".", "..") for part in name.split("/"))
            or "\\" in name
            or not name.isprintable()
            or not page.resolve().is_relative_to(site.resolve())
            or not page.is_file()
        ):
            raise ValueError(f"Invalid artifact path {name!r}")
        route = name.removesuffix("index.html") if page.name == "index.html" else name
        pages[quote("/" + route)] = page
    return pages


def main_content(page: bytes) -> bytes:
    # The edge adds its own head and footer scripts and consumes the email
    # protection comments. Preserve the entire main region, including code and nav.
    main = re.search(rb"<main\b[^>]*>.*</main>", page, re.S)
    if not main or b"<article" not in main[0]:
        raise ValueError("Missing main article")
    head = page[:main.start()]
    metadata = re.findall(rb'<title>.*?</title>|<link rel="canonical"[^>]*>|<meta name="description"[^>]*>', head, re.S)
    # The edge may inject other scripts, but readers must get these exact URLs.
    metadata.extend(ASSET_URL.findall(page))
    return b"".join(metadata) + re.sub(rb"<!--/?email_off-->", b"", main[0])


def matches_html(expected: bytes, actual: bytes) -> bool:
    actual = main_content(actual)
    if actual == expected:
        return True
    # The proxy masks public mailto links and injects its decoder. Accept that
    # substitution only outside examples. Never ignore a changed code block.
    if b"__cf_email__" not in actual or b"mailto:" not in expected:
        return False
    protected = (rb'<a href="/cdn-cgi/l/email-protection#[a-f0-9]+">'
                 rb'<span class="__cf_email__" data-cfemail="[a-f0-9]+">[^<]*</span></a>')
    decoder = (rb'<script data-cfasync="false" src="/cdn-cgi/scripts/'
               rb'[a-f0-9]+/cloudflare-static/email-decode.min.js"></script>')
    mailto = rb'<a href="mailto:([^"]+@[^"]+)">\1</a>'

    def normalize(page, link):
        parts = re.split(rb"(<pre\b.*?</pre>|<code\b.*?</code>)", page, flags=re.S)
        for i in range(0, len(parts), 2):
            parts[i] = re.sub(link, b"<protected-contact>", re.sub(decoder, b"", parts[i]))
        return parts

    return normalize(actual, protected) == normalize(expected, mailto)


def check_indexes(site: Path, pages: dict[str, Path]) -> None:
    docs = json.loads((site / SEARCH).read_bytes())["docs"]
    search = {unquote(urlsplit(doc["location"]).path).strip("/") for doc in docs}
    locations = ElementTree.parse(site / SITEMAP).findall(".//{*}loc")
    sitemap = {
        unquote(urlsplit(loc.text).path).strip("/") for loc in locations
        if loc.text and loc.text.startswith(f"https://{HOST}/")
    }
    for route, page in pages.items():
        if page.name != "index.html":
            continue
        key = unquote(route).strip("/")
        if key not in search:
            raise ValueError(f"{route} missing from search")
        if key not in sitemap:
            raise ValueError(f"{route} missing from sitemap")


class PublicSite:
    def __init__(self):
        self.connection = HTTPSConnection(HOST, timeout=20)

    def get(self, route: str) -> bytes:
        self.connection.request("GET", route, headers={
            "User-Agent": "ErgoDocs deployment verification", "Accept-Encoding": "gzip",
        })
        with self.connection.getresponse() as response:
            if response.status != 200:
                raise ValueError(f"HTTP {response.status}")
            if response.getheader("Content-Encoding") == "gzip":
                with gzip.GzipFile(fileobj=response) as body:
                    data = body.read(MAX_BYTES + 1)
            else:
                data = response.read(MAX_BYTES + 1)
            if not data or len(data) > MAX_BYTES:
                raise ValueError("Empty or oversized response")
            return data

    def match(self, route: str, expected: bytes, *, html: bool = False) -> None:
        for attempt in range(3):
            try:
                actual = self.get(route)
                matches = matches_html(expected, actual) if html else actual == expected
                if not matches:
                    raise ValueError("Published content differs from build")
                return
            except (OSError, HTTPException, EOFError, ValueError) as error:
                self.connection.close()
                if attempt == 2:
                    raise RuntimeError(f"{route}: {error}") from error
                time.sleep(2 ** (attempt + 1))


def verify(site: Path, receipt: Path, public: PublicSite, *, all_pages: bool = False) -> None:
    pages = changed_pages(site, receipt, all_pages=all_pages)
    marker = (receipt / "marker").read_bytes()
    if not re.fullmatch(rb"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ\n", marker):
        raise ValueError("Invalid publication marker")
    public.match("/.deployed-at", marker)
    for index in (SEARCH, SITEMAP):
        public.match("/" + index, (site / index).read_bytes())
    check_indexes(site, pages)
    # Never follow arbitrary URLs in HTML. Verify only the site's own theme files.
    home_assets = ASSET_URL.findall(pages["/"].read_bytes())
    for name in THEME_ASSETS:
        content = (site / name).read_bytes()
        url = f"{name}?v={hashlib.sha256(content).hexdigest()[:12]}"
        if url.encode() not in home_assets:
            raise ValueError(f"Missing or stale asset URL for {name}")
        public.match("/" + url, content)
    blocks = 0
    for route, page in sorted(pages.items()):
        content = main_content(page.read_bytes())
        public.match(route, content, html=True)
        blocks += len(re.findall(rb"<pre\b", content))
        print(f"Verified {route}", flush=True)
    public.match("/.deployed-at", marker)
    print(f"Verified {len(pages)} public pages including home, {blocks} code blocks, theme assets, search and sitemap.")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--site", type=Path, required=True)
    parser.add_argument("--receipt", type=Path, required=True)
    parser.add_argument("--all-pages", action="store_true", help="Include unchanged HTML on reruns.")
    args = parser.parse_args()
    public = PublicSite()
    try:
        verify(args.site, args.receipt, public, all_pages=args.all_pages)
    finally:
        public.connection.close()


if __name__ == "__main__":
    main()
