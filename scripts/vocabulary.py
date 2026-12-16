"""Explicit, source-authored vocabulary annotations.

Article prose owns the selected occurrence: [[vocab:id|exact source text]].
The corresponding TERM CARD heading carries the same ID:
**Visible term** <!-- vocab:id -->

The renderer never searches prose for a vocabulary term.
"""
from __future__ import annotations

import html
import re
import unicodedata

MARKER_RE = re.compile(r"\[\[vocab:([a-z0-9][a-z0-9-]*)\|([^\]\n]+)\]\]")
CARD_SECTION_RE = re.compile(r"(^#### TERM CARD\s*$)([\s\S]*?)(?=^#### |\Z)", re.M)
CARD_HEADING_RE = re.compile(
    r"^\*\*(.+?)\*\*\s*<!--\s*vocab:([a-z0-9][a-z0-9-]*)\s*-->\s*$",
    re.M,
)
ANY_BOLD_HEADING_RE = re.compile(
    r"^\*\*(.+?)\*\*(?:\s*<!--\s*vocab:[a-z0-9][a-z0-9-]*\s*-->)?\s*$",
    re.M,
)


def _normalise_term(value: str) -> str:
    return " ".join(unicodedata.normalize("NFKC", value).casefold().split())


def annotate_explicit_vocabulary(article_md: str, source_name: str = "article", allow_legacy: bool = False):
    """Render explicitly marked spans and enforce a one-to-one card mapping."""
    section = CARD_SECTION_RE.search(article_md)
    if not section:
        raise ValueError(f"{source_name}: missing TERM CARD section")

    prose = article_md[:section.start()]
    cards_text = section.group(2)
    markers = list(MARKER_RE.finditer(prose))
    if MARKER_RE.search(article_md[section.end():]):
        raise ValueError(
            f"{source_name}: vocabulary markers must be in article prose, not card descriptions or later sections"
        )
    if not markers:
        has_tagged_cards = bool(CARD_HEADING_RE.search(cards_text))
        has_any_cards = bool(ANY_BOLD_HEADING_RE.search(cards_text))
        if allow_legacy and not has_tagged_cards and has_any_cards:
            return article_md, []
        raise ValueError(f"{source_name}: missing explicit vocabulary markers")

    card_matches = list(CARD_HEADING_RE.finditer(cards_text))
    all_headings = list(ANY_BOLD_HEADING_RE.finditer(cards_text))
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

    marker_by_id = {m.group(1): m.group(2) for m in markers}
    for card in card_matches:
        card_term, vocab_id = card.group(1), card.group(2)
        if _normalise_term(card_term) != _normalise_term(marker_by_id[vocab_id]):
            raise ValueError(
                f"{source_name}: card term {card_term!r} does not match marked text "
                f"{marker_by_id[vocab_id]!r} for ID {vocab_id!r}"
            )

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
        {"id": vocab_id, "text": marker_by_id[vocab_id]} for vocab_id in card_ids
    ]
