"""Build-time vocabulary annotation and audit helpers.

The current Markdown TERM CARD format is retained during migration. Each card is
matched only against article prose (never source, quiz, answer, or card sections).
"""
from __future__ import annotations

import html
import re


SECTION_RE = re.compile(r"^#### (?:Source|TERM CARD|Questions|Answers)\s*$", re.M)


def annotate_story_vocabulary(article_md: str, source_name: str):
    """Return (annotated_markdown, audit_records) for the article prose.

    During migration, the first exact whole-word occurrence is marked. Missing
    and repeated occurrences are recorded rather than silently discarded; the
    audit is consumed by the build and later becomes a CI gate once all content
    has explicit match metadata.
    """
    term_section = re.search(
        r"^#### TERM CARD\s*$([\s\S]*?)(?=^#### |\Z)", article_md, re.M
    )
    if not term_section:
        return article_md, []

    prose_end = SECTION_RE.search(article_md)
    prose = article_md[:prose_end.start()] if prose_end else article_md[:term_section.start()]
    card_text = term_section.group(1)
    terms = re.findall(r"^\*\*(.+?)\*\*\s*$", card_text, re.M)
    audit = []
    marked_prose = prose

    # Longest labels first prevents a shorter label consuming a longer phrase.
    for index, term in enumerate(sorted(terms, key=len, reverse=True), start=1):
        words = [re.escape(word) for word in term.split()]
        pattern = re.compile(
            r"(?<![A-Za-z0-9])" + r"\s+".join(words) + r"(?![A-Za-z0-9])",
            re.I,
        )
        matches = list(pattern.finditer(marked_prose))
        # Ignore occurrences already wrapped by a generated marker.
        available = [
            match for match in matches
            if not re.search(r'<mark class="key-term"[^>]*>[^<]*$', marked_prose[:match.start()])
        ]
        record = {
            "source": source_name,
            "term": term,
            "occurrences": len(available),
            "status": "missing" if not available else ("ambiguous" if len(available) > 1 else "matched"),
        }
        audit.append(record)
        if not available:
            continue

        match = available[0]
        literal = match.group(0)
        marker = (
            '<mark class="key-term" data-vocab-term="'
            + html.escape(term, quote=True)
            + '">'
            + literal
            + "</mark>"
        )
        marked_prose = marked_prose[:match.start()] + marker + marked_prose[match.end():]

    # Reattach everything from the first structural section onward unchanged.
    return marked_prose + article_md[len(prose):], audit
