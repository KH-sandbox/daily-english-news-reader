"""Explicit, source-authored vocabulary annotations.

The article body owns the selected occurrence: [[vocab:id|exact source text]].
A matching TERM CARD heading carries the same stable ID:
**Visible term** <!-- vocab:id -->
No term is searched for in prose.
"""
from __future__ import annotations

import html
import re

MARKER_RE = re.compile(r"\[\[vocab:([a-z0-9][a-z0-9-]*)\|([^\]\n]+)\]\]")
CARD_SECTION_RE = re.compile(
    r"(^#### TERM CARD\s*$)([\s\S]*?)(?=^#### |\Z)", re.M
)
CARD_HEADING_RE = re.compile(
    r"^\*\*(.+?)\*\*\s*<!--\s*vocab:([a-z0-9][a-z0-9-]*)\s*-->\s*$",
    re.M,
)


def annotate_explicit_vocabulary(article_md: str, source_name: str = "article"):
    """Render explicit body markers and validate their one-to-one card mapping.

    Legacy articles without any explicit markers are passed through unchanged
    during migration. Once an article opts in, every card must have an ID and
    every ID must occur exactly once in the article prose.
    """
    markers = list(MARKER_RE.finditer(article_md))
    section = CARD_SECTION_RE.search(article_md)
    if not markers:
        if section and "<!-- vocab:" in section.group(2):
            raise ValueError(f"{source_name}: vocabulary card IDs exist without body markers")
        return article_md, []
    section = CARD_SECTION_RE.search(article_md)
    if not section:
        raise ValueError(f"{source_name}: vocabulary markers exist without a TERM CARD section")

    prose = article_md[:section.start()]
    cards_text = section.group(2)
    card_matches = list(CARD_HEADING_RE.finditer(cards_text))
    all_headings = re.findall(r"^\*\*(.+?)\*\*(?:\s*<!--\s*vocab:[a-z0-9][a-z0-9-]*\s*-->)?\s*$", cards_text, re.M)
    if len(card_matches) != len(all_headings):
        raise ValueError(f"{source_name}: every TERM CARD heading must have a <!-- vocab:id -->")

    card_ids = [m.group(2) for m in card_matches]
    marker_ids = [m.group(1) for m in markers]
    if len(card_ids) != len(set(card_ids)):
        raise ValueError(f"{source_name}: duplicate vocabulary card ID")
    if len(marker_ids) != len(set(marker_ids)):
        raise ValueError(f"{source_name}: each vocabulary ID must mark exactly one body span")
    if set(card_ids) != set(marker_ids):
        missing_markers = sorted(set(card_ids) - set(marker_ids))
        missing_cards = sorted(set(marker_ids) - set(card_ids))
        raise ValueError(
            f"{source_name}: vocabulary ID mismatch; cards without body marker={missing_markers}; "
            f"body markers without card={missing_cards}"
        )

    # Replace only author-specified spans. The exact text is never searched.
    rendered = []
    cursor = 0
    for marker in markers:
        rendered.append(prose[cursor:marker.start()])
        vocab_id, exact_text = marker.group(1), marker.group(2)
        rendered.append(
            '<mark class="key-term" data-vocab-id="'
            + html.escape(vocab_id, quote=True)
            + '">'
            + html.escape(exact_text)
            + '</mark>'
        )
        cursor = marker.end()
    rendered.append(prose[cursor:])
    return "".join(rendered) + article_md[section.start():], [
        {"id": vocab_id, "text": next(m.group(2) for m in markers if m.group(1) == vocab_id)}
        for vocab_id in card_ids
    ]
