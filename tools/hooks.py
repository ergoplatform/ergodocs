import hashlib
from pathlib import Path
import re

_FENCE = re.compile(r"^[ \t]*(```|~~~)")
_LIST_ITEM = re.compile(r"^([ \t]*)([*+-]|\d+\.)[ \t]+")
_CODE = re.compile(r"<code\b[^>]*>.*?</code>", re.DOTALL)
_CODE_PART = re.compile(
    r"<[^>]+>|(?<![\w.-])(?P<ref>git@github\.com(?=:)|[\w.-]+@v?\d+(?:\.\d+)+\b"
    r"|[\w.-]+@example\.invalid(?![\w.-]))"
)


def version_assets(config, **kwargs):
    """Give the site's unversioned styles and scripts a content-based cache key."""
    def versioned(entry):
        if not isinstance(entry, str):
            return entry
        match = re.fullmatch(r"(assets/[\w.-]+\.(?:css|js))(?:\?v=[0-9a-f]{12})?", entry)
        if not match:
            return entry
        path = match[1]
        digest = hashlib.sha256((Path(config.docs_dir) / path).read_bytes()).hexdigest()
        return f"{path}?v={digest[:12]}"

    config.extra_css = [versioned(entry) for entry in config.extra_css]
    config.extra_javascript = [versioned(entry) for entry in config.extra_javascript]
    return config


def preserve_code_references(html: str, **kwargs) -> str:
    """Protect package versions, Git SSH URLs and reserved example addresses in code."""
    def protect_code(code: re.Match) -> str:
        # Skip markup, including syntax highlighting and attributes.
        def protect_reference(part: re.Match) -> str:
            if part["ref"]:
                return f'<!--email_off-->{part["ref"]}<!--/email_off-->'
            return part[0]

        return _CODE_PART.sub(protect_reference, code[0]) if "@" in code[0] else code[0]

    return _CODE.sub(protect_code, html) if "@" in html else html


def _indent_width(prefix: str) -> int:
    # tabs inside Markdown list indentation are ambiguous; normalize to spaces.
    return len(prefix.expandtabs(2))


def fix_lists(markdown: str, **kwargs) -> str:
    """
    Normalize over-indented nested list markers to play well with
    mdx_truly_sane_lists (nested_indent=2).

    This keeps existing 2-space nesting intact while repairing common 4/6-space
    nesting patterns that otherwise get flattened into a paragraph.
    """
    lines = markdown.splitlines()
    out = []

    in_fence = False
    # Track source and output indents separately so siblings with legacy
    # indentation stay at the same logical depth after normalization.
    src_stack = []
    out_stack = []

    for line in lines:
        if _FENCE.match(line):
            in_fence = not in_fence
            out.append(line)
            continue

        if in_fence:
            out.append(line)
            continue

        stripped = line.strip()
        if not stripped:
            out.append(line)
            continue

        match = _LIST_ITEM.match(line)
        if match:
            src_indent_text = match.group(1)
            src_indent = _indent_width(src_indent_text)

            while src_stack and src_indent <= src_stack[-1]:
                src_stack.pop()
                out_stack.pop()

            if src_stack:
                parent_src_indent = src_stack[-1]
                parent_out_indent = out_stack[-1]
                if src_indent - parent_src_indent >= 2:
                    out_indent = parent_out_indent + 2
                else:
                    out_indent = src_indent
            else:
                out_indent = src_indent

            if out_indent != src_indent:
                line = (" " * out_indent) + line[len(src_indent_text):]

            src_stack.append(src_indent)
            out_stack.append(out_indent)
            out.append(line)
            continue

        current_indent = _indent_width(line[: len(line) - len(line.lstrip(" \t"))])
        while src_stack and current_indent < src_stack[-1]:
            src_stack.pop()
            out_stack.pop()

        out.append(line)

    return "\n".join(out)
