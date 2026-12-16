import re


def strip_key_term_markers(markdown_text: str) -> str:
    """Remove editorial <mark class="key-term"> wrappers, retaining their text.

    The reader UI highlights terms from the TERM CARD section itself. Keeping
    these raw HTML wrappers in Markdown would be escaped and shown literally.
    """
    opening = re.compile(r'<mark\\b(?=[^>]*\\bclass=["\\\']key-term["\\\'])[^>]*>', re.IGNORECASE)
    return opening.sub("", markdown_text).replace("</mark>", "")
