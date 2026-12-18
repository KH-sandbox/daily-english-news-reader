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
