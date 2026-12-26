import unittest

from bs4 import BeautifulSoup

from tools.hooks import preserve_code_references


class CodeReferenceTests(unittest.TestCase):
    def test_copyable_versions_and_git_urls_survive_email_filter(self):
        page = (
            '<pre><code>npm<span class="w"> </span>install @fleet-sdk/core@0.12.0 vitest@5.1.2\n'
            'git clone git@github.com:org/repo.git\n</code></pre>'
            '<p><code>@rosen-bridge/cli@2.2.0</code> <code>IERC20.sol@v5.0.2</code></p>'
        )
        result = preserve_code_references(page)
        for ref in ("core@0.12.0", "vitest@5.1.2", "git@github.com", "cli@2.2.0", "IERC20.sol@v5.0.2"):
            self.assertIn(f"<!--email_off-->{ref}<!--/email_off-->", result)
        self.assertEqual(
            BeautifulSoup(result, "html.parser").get_text(),
            BeautifulSoup(page, "html.parser").get_text(),
        )

    def test_only_code_text_changes(self):
        page = (
            '<p>name@example.com package@1.2.3</p>'
            '<code data-version="example@1.0.0"><span title="npm@3.4.5">name@example.com</span></code>'
            '<code>plain</code><a href="https://example.org/lib@1.0.0">link</a>'
        )
        self.assertEqual(preserve_code_references(page), page)

    def test_only_reserved_example_addresses_are_protected(self):
        address = "sender@example.invalid"
        page = f"<p>{address}</p><code>{address} admin@example.invalid.com</code>"
        result = preserve_code_references(page)
        self.assertEqual(result, f"<p>{address}</p><code><!--email_off-->{address}<!--/email_off--> admin@example.invalid.com</code>")
