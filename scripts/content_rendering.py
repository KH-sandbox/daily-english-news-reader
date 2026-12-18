import html
import re


KEY_TERM_MARK_RE = re.compile(
    r'<mark\b(?=[^>]*\bclass=["\']key-term["\'])[^>]*>(.*?)</mark>',
    re.IGNORECASE | re.DOTALL,
)


def extract_key_term_markers(markdown_text: str) -> list[str]:
    """Return authored visible surface forms, decoding HTML entities."""
    terms = []
    for match in KEY_TERM_MARK_RE.finditer(markdown_text):
        term = html.unescape(re.sub(r"<[^>]+>", "", match.group(1))).strip()
        if term:
            terms.append(term)
    return terms


def strip_key_term_markers(markdown_text: str) -> str:
    """Remove key-term wrappers while preserving correctly decoded text."""
    return KEY_TERM_MARK_RE.sub(
        lambda match: html.unescape(match.group(1)),
        markdown_text,
    )


KEY_TERM_TAG_RE = re.compile(
    r'<mark\\b(?=[^>]*\\bclass=["\\']key-term["\\'])[^>]*>|</mark>',
    re.IGNORECASE,
)


def render_marked_markdown(markdown_renderer, markdown_text: str) -> str:
    """Render Markdown while restoring only trusted positional key-term tags.

    Mistune escapes raw HTML by default. Temporarily replace the exact key-term
    wrapper tags with inert tokens, render the Markdown normally, then restore
    those tags. All other raw HTML remains escaped.
    """
    replacements = []

    def replace_tag(match):
        token = f"POSITIONALKEYTERMTAG{len(replacements):04d}TOKEN"
        replacements.append((token, match.group(0)))
        return token

    prepared = KEY_TERM_TAG_RE.sub(replace_tag, markdown_text)
    rendered = markdown_renderer(prepared)
    for token, tag in replacements:
        rendered = rendered.replace(token, tag)
    return rendered
