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


MARK_TAG_RE = re.compile(r'<mark\b[^>]*>|</mark>', re.IGNORECASE)
MARK_CLASS_RE = re.compile(r'\bclass\s*=\s*(["\'])(.*?)\1', re.IGNORECASE | re.DOTALL)


def _is_positional_key_term_opening(tag: str) -> bool:
    """Return whether an opening mark tag carries the key-term class token."""
    match = MARK_CLASS_RE.search(tag)
    return bool(match and "key-term" in match.group(2).split())


def render_marked_markdown(markdown_renderer, markdown_text: str) -> str:
    """Render Markdown and restore only balanced positional key-term wrappers.

    Mistune escapes raw HTML by default. Replace only opening mark tags
    carrying the key-term class and their structurally paired closing tags
    with inert tokens before Markdown conversion. All unrelated raw HTML stays
    escaped. An unclosed positional marker is invalid input and fails the build.
    """
    replacements = []
    mark_stack = []

    def preserve(tag: str) -> str:
        token = f"POSITIONALKEYTERMTAG{len(replacements):04d}TOKEN"
        replacements.append((token, tag))
        return token

    def replace_tag(match):
        tag = match.group(0)
        if tag.lower() == "</mark>":
            if not mark_stack:
                return tag
            is_key_term = mark_stack.pop()
            return preserve(tag) if is_key_term else tag

        # A self-closing mark is not a wrapper and is never restored.
        if re.search(r"/\s*>$", tag):
            return tag

        is_key_term = _is_positional_key_term_opening(tag)
        mark_stack.append(is_key_term)
        return preserve(tag) if is_key_term else tag

    prepared = MARK_TAG_RE.sub(replace_tag, markdown_text)
    if any(mark_stack):
        raise ValueError("Unclosed positional key-term marker.")

    rendered = markdown_renderer(prepared)
    for token, tag in replacements:
        rendered = rendered.replace(token, tag)
    return rendered
