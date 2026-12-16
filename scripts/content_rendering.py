import re


def strip_key_term_markers(markdown_text: str) -> str:
    """Remove editorial key-term mark wrappers while retaining their text."""
    opening = re.compile(r'<mark\b(?=[^>]*\bclass=["\']key-term["\'])[^>]*>', re.IGNORECASE)
    return opening.sub("", markdown_text).replace("</mark>", "")
