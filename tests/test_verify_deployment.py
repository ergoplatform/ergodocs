"""Exercise the production verifier with local responses, including stale HTTP 200s."""

import hashlib
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock, patch

from tools import verify_deployment as deployment


class VerifyDeploymentTest(unittest.TestCase):
    def setUp(self):
        work = TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.site = Path(work.name) / "site"
        self.receipt = Path(work.name) / "receipt"
        self.receipt.mkdir()
        (self.site / "search").mkdir(parents=True)
        (self.site / "guide with space").mkdir()
        self.marker = b"2026-12-26T19:37:10Z\n"
        (self.receipt / "marker").write_bytes(self.marker)
        (self.receipt / "pages").write_bytes(b"index.html\0guide with space/index.html\0")
        (self.site / "assets").mkdir()
        assets = {}
        styles = scripts = ""
        for name in deployment.THEME_ASSETS:
            data = f"/* {name} */".encode()
            (self.site / name).write_bytes(data)
            url = f"{name}?v={hashlib.sha256(data).hexdigest()[:12]}"
            assets["/" + url] = data
            if name.endswith(".css"):
                styles += f'<link rel="stylesheet" href="{url}">'
            else:
                scripts += f'<script src="{url}"></script>'
        home = f"<head>{styles}</head><main><article>Home</article></main>{scripts}".encode()
        (self.site / "index.html").write_bytes(home)
        (self.site / "guide with space/index.html").write_bytes(
            b"<main><article><pre>npm install <!--email_off-->lib@1.0<!--/email_off--></pre></article></main>"
        )
        self.search = b'{"docs":[{"location":""},{"location":"guide with space/#example"}]}'
        self.sitemap = (
            b'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
            b'<url><loc>https://docs.ergoplatform.com/</loc></url>'
            b'<url><loc>https://docs.ergoplatform.com/guide%20with%20space/</loc></url></urlset>'
        )
        (self.site / deployment.SEARCH).write_bytes(self.search)
        (self.site / deployment.SITEMAP).write_bytes(self.sitemap)
        self.guide = "/guide%20with%20space/"
        self.responses = {
            "/.deployed-at": self.marker,
            "/": home.replace(b"<head>", b"<head>edge"),
            **assets,
            self.guide: b"<main><article><pre>npm install lib@1.0</pre></article></main>",
            "/" + deployment.SEARCH: self.search,
            "/" + deployment.SITEMAP: self.sitemap,
        }
        self.public = deployment.PublicSite()
        self.addCleanup(self.public.connection.close)
        self.public.get = Mock(side_effect=self.responses.__getitem__)

    def verify(self):
        with patch.object(deployment.time, "sleep"), patch("builtins.print"):
            deployment.verify(self.site, self.receipt, self.public)

    def test_checks_all_pages_and_both_markers(self):
        self.verify()
        requests = [call.args[0] for call in self.public.get.call_args_list]
        self.assertCountEqual(requests, [*self.responses, "/.deployed-at"])
        self.assertEqual(requests[0], requests[-1])

    def test_rejects_old_asset_bytes_and_old_urls_even_with_current_articles(self):
        for route in self.responses.copy():
            if route.startswith("/assets/"):
                with self.subTest(route=route), patch.dict(self.responses, {route: b"old"}):
                    with self.assertRaisesRegex(RuntimeError, "Published content differs"):
                        self.verify()
        with patch.dict(self.responses, {"/": self.responses["/"].replace(b"?v=", b"?old=")}):
            with self.assertRaisesRegex(RuntimeError, "Published content differs"):
                self.verify()
        (self.site / "assets/extra.js").write_bytes(b"changed after HTML was built")
        with self.assertRaisesRegex(ValueError, "stale asset URL"):
            self.verify()

    def test_nested_pages_keep_their_asset_versions(self):
        page = (b'<link rel="stylesheet" href="../../assets/extra.css?v=123">'
                b'<main><article>Hello</article></main><script src="../../assets/extra.js?v=456"></script>')
        expected = deployment.main_content(page)
        self.assertFalse(deployment.matches_html(expected, page.replace(b"?v=123", b"")))
        self.assertFalse(deployment.matches_html(expected, page.replace(b"?v=456", b"?v=000")))
        self.assertTrue(deployment.matches_html(expected, page + b'<script src="/cdn-cgi/x.js"></script>'))

    def test_rerun_checks_previously_published_guide_even_if_unchanged(self):
        (self.receipt / "pages").write_bytes(b"index.html\0")
        self.assertEqual(list(deployment.changed_pages(self.site, self.receipt)), ["/"])
        self.responses[self.guide] = b"<main><article>Previous version</article></main>"
        with patch.object(deployment.time, "sleep"), patch("builtins.print"):
            with self.assertRaisesRegex(RuntimeError, "Published content differs"):
                deployment.verify(self.site, self.receipt, self.public, all_pages=True)

    def test_checks_metadata_despite_injected_head_scripts(self):
        for tag in (b"<title>Current</title>", b'<meta name="description" content="Current">',
                    b'<link rel="canonical" href="https://docs.ergoplatform.com/Current/">'):
            page = b"<head>" + tag + b"</head>" + self.responses[self.guide]
            expected = deployment.main_content(page)
            self.assertTrue(deployment.matches_html(expected, page.replace(b"</head>", b"<script></script></head>")))
            self.assertFalse(deployment.matches_html(expected, page.replace(b"Current", b"Old")))

    def test_stale_or_incomplete_response_is_not_success(self):
        for route, body in (
            (self.guide, self.responses[self.guide].replace(b"lib@1.0", b"lib@0.9")),
            (self.guide, b"<html>Loading</html>"),
            ("/.deployed-at", b"2026-01-01T00:00:00Z\n"),
            ("/search/search_index.json", b'{"docs":[]}'),
            ("/sitemap.xml", b"<urlset/>"),
        ):
            with self.subTest(route=route), patch.dict(self.responses, {route: body}):
                with self.assertRaisesRegex(RuntimeError, route):
                    self.verify()

    def test_edge_may_mask_a_contact_but_never_code(self):
        contact = b'<a href="mailto:name@example.org">name@example.org</a>'
        mask = (b'<a href="/cdn-cgi/l/email-protection#abcd">'
                b'<span class="__cf_email__" data-cfemail="1234">protected</span></a>')
        page = b"<main><article>" + contact + b"<code>" + contact + b"</code></article></main>"
        self.assertTrue(deployment.matches_html(page, page.replace(contact, mask, 1)))
        self.assertFalse(deployment.matches_html(page, page.replace(contact, mask)))
        self.assertFalse(deployment.matches_html(page, page.replace(contact, b"", 1)))

    def test_edge_can_catch_up_but_marker_must_remain_current(self):
        first = True

        def respond(route):
            nonlocal first
            if route == self.guide and first:
                first = False
                return b"<main><article>old</article></main>"
            return self.responses[route]

        self.public.get.side_effect = respond
        self.verify()
        self.assertFalse(first)
        values = iter([self.marker, b"changed", b"changed", b"changed"])
        self.public.get.side_effect = lambda route: next(values) if route == "/.deployed-at" else self.responses[route]
        with self.assertRaisesRegex(RuntimeError, "deployed-at"):
            self.verify()

    def test_indexes_must_list_each_guide_even_if_published_verbatim(self):
        for name, body in ((deployment.SEARCH, self.search), (deployment.SITEMAP, self.sitemap)):
            with self.subTest(name=name):
                broken = body.replace(b"guide", b"unrelated")
                (self.site / name).write_bytes(broken)
                with patch.dict(self.responses, {"/" + name: broken}), self.assertRaisesRegex(ValueError, "missing from"):
                    self.verify()
                (self.site / name).write_bytes(body)

    def test_receipt_cannot_select_external_or_missing_paths(self):
        for name in (b"", b"index.html", b"missing.html\0", b"../x.html\0", b"//other/x.html\0",
                     b"/index.html\0", b"search/search_index.json\0", b"bad\nname.html\0"):
            with self.subTest(name=name):
                (self.receipt / "pages").write_bytes(b"index.html\0" + name if name else b"")
                with self.assertRaises(ValueError):
                    self.verify()
        self.public.get.assert_not_called()
