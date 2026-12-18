import html
import re


KEY_TERM_MARK_RE = re.compile(
    r'<mark\b(?=[^>]*\bclass=["\']key-term["\'])[^>]*>(.*?)</mark>',
    re.IGNORECASE | re.DOTALL,
)


def strip_key_term_markers(markdown_text: str) -> str:
    """Remove key-term wrappers while preserving correctly decoded text."""
    return KEY_TERM_MARK_RE.sub(
        lambda match: html.unescape(match.group(1)),
        markdown_text,
    )


KEY_TERM_TAG_RE = re.compile(
    r'<mark\\b[^>]*>|</mark>',
    re.IGNORECASE,
)
KEY_TERM_OPEN_RE = re.compile(
    r'<mark\\b(?=[^>]*\\bclass=["\\']key-term["\\'])[^>]*>',
    re.IGNORECASE,
)

def render_marked_markdown(markdown_renderer, markdown_text: str) -> str:
    """Render Markdown while restoring only trusted positional key-term tags.

    Mistune escapes raw HTML by default. Temporarily replace the exact key-term
    wrapper tags with inert tokens, render the Markdown normally, then restore
    those tags. All other raw HTML remains escaped.
    """
    replacements = []
    inside_key_term = False

    def replace_tag(match):
        nonlocal inside_key_term
        tag = match.group(0)
        is_opening_key_term = KEY_TERM_OPEN_RE.fullmatch(tag) is not None
        is_closing_mark = tag.lower() == "</mark>"
        if is_opening_key_term:
            inside_key_term = True
        elif is_closing_mark and inside_key_term:
            inside_key_term = False
        else:
            return tag

        token = f"POSITIONALKEYTERMTAG{len(replacements):04d}TOKEN"
        replacements.append((token, tag))
        return token

    prepared = KEY_TERM_TAG_RE.sub(replace_tag, markdown_text)
    if inside_key_term:
        raise ValueError("Unclosed positional key-term marker.")
    rendered = markdown_renderer(prepared)
    for token, tag in replacements:
        rendered = rendered.replace(token, tag)
    return rendered
