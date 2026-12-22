#!/usr/bin/env python3
"""Prepare indexed story text and render ChatGPT-authored vocabulary without AI/API calls."""
import argparse
import hashlib
import html
import json
import re
import sys
from pathlib import Path

VOCABULARY_PROFILES = {'news': {'max_cards': 3, 'minimum_cards': 0}, 'topics': {'max_cards': 8, 'minimum_cards': 6}}
DEFAULT_PROFILE = 'news'
WORD_RE = re.compile(r"\w+(?:['’]\w+)*", re.UNICODE)
VERSION_RE = re.compile(r"^#### (7-YEAR-OLD|10-YEAR-OLD) VERSION\s*$", re.M)
SECTION_RE = re.compile(r"^#### (Source|TERM CARD|Questions|Answers)\s*$", re.M)


def digest(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def read_text(path):
    text = path.read_text(encoding="utf-8")
    if not text.strip():
        raise ValueError(f"Input is empty: {path}")
    return text


def extract_story(source):
    versions = list(VERSION_RE.finditer(source))
    if [m.group(1) for m in versions] != ["7-YEAR-OLD", "10-YEAR-OLD"]:
        raise ValueError("Input must contain exactly one story with Ib then Da versions.")
    extracted = {}
    for i, match in enumerate(versions):
        end = versions[i + 1].start() if i + 1 < len(versions) else len(source)
        block = source[match.end():end]
        headings = list(SECTION_RE.finditer(block))
        if not headings:
            raise ValueError(f"{match.group(1)}: expected Source, TERM CARD, Questions, or Answers section.")
        prefix = block[:headings[0].start()]
        title_match = re.match(r"\s*(<!-- title: .*? -->)\s*", prefix, re.S)
        body = re.sub(r"^\s*<!-- title: .*? -->\s*", "", prefix, flags=re.S).strip()
        if not body:
            raise ValueError(f"{match.group(1)}: empty article body.")
        level = "ib" if match.group(1) == "7-YEAR-OLD" else "da"
        extracted[level] = {
            "block_start": match.end(), "block_end": end, "body": body,
            "title": title_match.group(1) if title_match else None, "block": block,
        }
    return extracted


def build_paragraph_index(body):
    paragraphs = []
    for number, match in enumerate(
        re.finditer(r"\S(?:.*?\S)?(?=\n[ \t]*\n|\s*\Z)", body, re.S), 1
    ):
        raw = match.group(0)
        words = [
            {"index": i, "text": word.group(0),
             "start": match.start() + word.start(), "end": match.start() + word.end()}
            for i, word in enumerate(WORD_RE.finditer(raw))
        ]
        if words:
            paragraphs.append({"id": f"P{number:03d}", "text": raw, "words": words})
    return paragraphs


def prepare(args):
    source = read_text(args.article)
    versions = extract_story(source)
    result = {"schema_version": 1, "article_file": str(args.article), "versions": {}}
    for level in ("ib", "da"):
        body = versions[level]["body"]
        result["versions"][level] = {
            "body_sha256": digest(body), "body": body,
            "paragraphs": build_paragraph_index(body),
        }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Prepared Ib and Da paragraph/token indexes: {args.output}")


def first_surface_occurrence(body, paragraphs, surface):
    """Return the first exact surface-form span in reading order from the token index."""
    target = [match.group(0).casefold() for match in WORD_RE.finditer(surface)]
    if not target:
        raise ValueError("surface_form must contain at least one word token.")
    for paragraph in paragraphs:
        words = paragraph["words"]
        for start_index in range(len(words) - len(target) + 1):
            candidate = words[start_index:start_index + len(target)]
            if [word["text"].casefold() for word in candidate] != target:
                continue
            start, end = candidate[0]["start"], candidate[-1]["end"]
            if body[start:end].casefold() == surface.casefold():
                return paragraph["id"], start_index, start_index + len(target) - 1, start, end
    return None


def validate_editorial(body, level, data, max_cards=None):
    if not isinstance(data, dict) or data.get("body_sha256") != digest(body):
        raise ValueError(f"{level}: article body hash mismatch; prepare and select again.")
    terms = data.get("terms")
    if max_cards is None:
        max_cards = VOCABULARY_PROFILES[DEFAULT_PROFILE]['max_cards']
    if not isinstance(terms, list) or len(terms) > max_cards:
        raise ValueError(f"{level}: terms must be a list of zero to {max_cards} items.")
    paragraphs = build_paragraph_index(body)
    by_id = {p["id"]: p for p in paragraphs}
    seen_terms, spans, normalized = set(), [], []
    for i, item in enumerate(terms, 1):
        if not isinstance(item, dict):
            raise ValueError(f"{level}: term entry {i} must be an object.")
        term = str(item.get("term", "")).strip()
        surface = str(item.get("surface_form", ""))
        definition = str(item.get("definition", "")).strip()
        rationale = str(item.get("rationale", "")).strip()
        pid = str(item.get("paragraph_id", ""))
        first, last = item.get("start_word_index"), item.get("end_word_index")
        if not term or not surface or not definition or not rationale:
            raise ValueError(f"{level}: term {i} needs term, surface_form, rationale, and definition.")
        if term.casefold() in seen_terms:
            raise ValueError(f"{level}: duplicate term: {term}")
        seen_terms.add(term.casefold())
        if pid not in by_id:
            raise ValueError(f"{level}: unknown paragraph_id {pid!r}.")
        words = by_id[pid]["words"]
        if (not isinstance(first, int) or isinstance(first, bool) or
            not isinstance(last, int) or isinstance(last, bool) or
            first < 0 or last < first or last >= len(words)):
            raise ValueError(f"{level}: invalid token indices for {term}.")
        start, end = words[first]["start"], words[last]["end"]
        actual = body[start:end]
        if actual != surface:
            raise ValueError(
                f"{level}: selected span for {term!r} does not exactly match source slice "
                f"({actual!r} != {surface!r}); no fallback search."
            )
        first_occurrence = first_surface_occurrence(body, paragraphs, surface)
        selected_occurrence = (pid, first, last, start, end)
        if first_occurrence != selected_occurrence:
            first_location = (
                f"{first_occurrence[0]} words {first_occurrence[1]}–{first_occurrence[2]}"
                if first_occurrence else "not found"
            )
            raise ValueError(
                f"{level}: selected span for {term!r} is not its first exact occurrence; "
                f"first occurrence is {first_location}."
            )
        spans.append((start, end, f"vocab-{i}"))
        normalized.append({
            "id": f"vocab-{i}", "term": term, "surface_form": surface,
            "definition": definition, "rationale": rationale,
            "occurrence": {"start": start, "end": end, "paragraph_id": pid,
                           "start_word_index": first, "end_word_index": last},
        })
    ordered = sorted(spans)
    for left, right in zip(ordered, ordered[1:]):
        if right[0] < left[1]:
            raise ValueError(f"{level}: selected vocabulary spans overlap.")
    return normalized, ordered


def render_body(body, spans):
    rendered = body
    for start, end, term_id in reversed(spans):
        rendered = (
            rendered[:start] +
            f'<mark class="key-term" data-vocab-id="{term_id}">' +
            html.escape(body[start:end]) + "</mark>" +
            rendered[end:]
        )
    return rendered


def replace_sections(block, body, title, terms, spans, label):
    headings = list(SECTION_RE.finditer(block))
    if not headings:
        raise ValueError(f"{label}: missing expected Markdown sections.")
    card_heading = next((h for h in headings if h.group(1) == "TERM CARD"), None)
    if card_heading is None:
        raise ValueError(f"{label}: missing TERM CARD section.")
    next_heading = next((h for h in headings if h.start() > card_heading.start()), None)
    card_end = next_heading.start() if next_heading else len(block)
    body_end = headings[0].start()
    rendered_body = render_body(body, spans)
    leading_whitespace = re.match(r"^\s*", block).group(0)
    body_prefix = leading_whitespace + ((title + "\n\n") if title else "")
    card_lines = ["#### TERM CARD", ""]
    for item in terms:
        card_lines.extend([f"**{item['term']}**", "", item["definition"], ""])
    card_section = "\n".join(card_lines).rstrip() + "\n\n"
    replacements = [
        (0, body_end, body_prefix + rendered_body + "\n\n"),
        (card_heading.start(), card_end, card_section),
    ]
    result = block
    for start, end, replacement in sorted(replacements, reverse=True):
        result = result[:start] + replacement + result[end:]
    return result


def render_article(args):
    if args.article.resolve() == args.output.resolve():
        raise ValueError("Output must be a different file; source files are never overwritten.")
    source = read_text(args.article)
    editorial = json.loads(read_text(args.editorial))
    if editorial.get("schema_version") != 1 or not isinstance(editorial.get("versions"), dict):
        raise ValueError("Editorial JSON must use schema_version 1 and contain versions.")
    versions = extract_story(source)
    replacements = []
    for level, heading in (("ib", "7-YEAR-OLD"), ("da", "10-YEAR-OLD")):
        part = versions[level]
        terms, spans = validate_editorial(part["body"], level, editorial["versions"].get(level), max_cards=VOCABULARY_PROFILES["news"]["max_cards"])
        new_block = replace_sections(part["block"], part["body"], part["title"], terms, spans, heading)
        replacements.append((part["block_start"], part["block_end"], new_block))
    output = source
    for start, end, replacement in reversed(replacements):
        output = output[:start] + replacement + output[end:]
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(output, encoding="utf-8")
    count = sum(len(editorial["versions"][level]["terms"]) for level in ("ib", "da"))
    print(f"Rendered one story: {count} vocabulary card(s), output: {args.output}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("prepare", help="Extract one story's Ib/Da bodies and create token indexes.")
    p.add_argument("--article", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    p.set_defaults(func=prepare)
    p = sub.add_parser("render-article", help="Validate and render ChatGPT-authored terms and explanations.")
    p.add_argument("--article", type=Path, required=True)
    p.add_argument("--editorial", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    p.set_defaults(func=render_article)
    args = parser.parse_args()
    try:
        args.func(args)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())



class _TopicHTMLIndexer(__import__("html.parser", fromlist=["HTMLParser"]).HTMLParser):
    """Extract visible paragraph text and map every character to its original HTML offset."""

    BLOCK_TAGS = {"p", "li", "blockquote", "aside", "figcaption", "div", "ul", "ol", "h1", "h2", "h3", "h4", "h5", "h6"}

    def __init__(self, source):
        super().__init__(convert_charrefs=False)
        self.source = source
        self.line_starts = [0]
        for match in re.finditer("\n", source):
            self.line_starts.append(match.end())
        self.paragraphs = []
        self.current = None
        self.ignored_depth = 0
        self.media_pairs = []
        self.div_media_pair_stack = []

    def _offset(self):
        line, column = self.getpos()
        return self.line_starts[line - 1] + column

    def _append_paragraph(self, paragraph):
        paragraph["id"] = f"P{len(self.paragraphs) + 1:03d}"
        self.paragraphs.append(paragraph)

    def _finish_paragraph(self):
        if self.current is not None and self.current["text"].strip():
            if self.current.get("defer_until_media_pair_end") and self.media_pairs:
                self.media_pairs[-1]["deferred"].append(self.current)
            else:
                self._append_paragraph(self.current)
        self.current = None

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style"):
            self.ignored_depth += 1
            return
        if self.ignored_depth:
            return
        if tag == "div":
            is_media_pair = "topic-media-pair" in set(
                (dict(attrs).get("class") or "").split()
            )
            self.div_media_pair_stack.append(is_media_pair)
            if is_media_pair:
                self.media_pairs.append({
                    "deferred": [],
                    "in_figure": False,
                    "defer_figure_text": dict(attrs).get("data-vocab-order") == "copy-first",
                })
        if tag == "figure" and self.media_pairs:
            self.media_pairs[-1]["in_figure"] = True
        if tag in self.BLOCK_TAGS:
            self._finish_paragraph()
            self.current = {
                "id": "",
                "text": "",
                "source_map": [],
                "defer_until_media_pair_end": bool(
                    self.media_pairs
                    and self.media_pairs[-1]["in_figure"]
                    and self.media_pairs[-1]["defer_figure_text"]
                ),
            }

    def handle_endtag(self, tag):
        if tag in ("script", "style") and self.ignored_depth:
            self.ignored_depth -= 1
            return
        if not self.ignored_depth:
            if tag in self.BLOCK_TAGS:
                self._finish_paragraph()
            if tag == "figure" and self.media_pairs:
                self.media_pairs[-1]["in_figure"] = False
            if tag == "div" and self.div_media_pair_stack:
                is_media_pair = self.div_media_pair_stack.pop()
                if is_media_pair:
                    self._finish_paragraph()
                    context = self.media_pairs.pop()
                    for paragraph in context["deferred"]:
                        self._append_paragraph(paragraph)

    def handle_data(self, data):
        if self.current is None or self.ignored_depth:
            return
        start = self._offset()
        self.current["text"] += data
        self.current["source_map"].extend(
            (start + index, start + index + 1) for index in range(len(data))
        )

    def _handle_reference(self, raw):
        if self.current is None or self.ignored_depth:
            return
        start = self._offset()
        decoded = html.unescape(raw)
        self.current["text"] += decoded
        self.current["source_map"].extend(
            (start, start + len(raw)) for _ in decoded
        )

    def handle_entityref(self, name):
        self._handle_reference("&" + name + ";")

    def handle_charref(self, name):
        self._handle_reference("&#" + name + ";")


def build_topic_html_index(source):
    """Return normalized visible text and token positions mapped to original HTML offsets."""
    parser = _TopicHTMLIndexer(source)
    parser.feed(source)
    parser.close()
    parser._finish_paragraph()

    body = "\n\n".join(paragraph["text"] for paragraph in parser.paragraphs)
    paragraphs = []
    cursor = 0
    for paragraph in parser.paragraphs:
        words = []
        for index, match in enumerate(WORD_RE.finditer(paragraph["text"])):
            local_start, local_end = match.span()
            words.append({
                "index": index,
                "text": match.group(0),
                "start": cursor + local_start,
                "end": cursor + local_end,
                "source_start": paragraph["source_map"][local_start][0],
                "source_end": paragraph["source_map"][local_end - 1][1],
            })
        paragraphs.append({
            "id": paragraph["id"],
            "text": paragraph["text"],
            "visible_start": cursor,
            "words": words,
        })
        cursor += len(paragraph["text"]) + 2
    return body, paragraphs


def validate_topic_editorial(source_html, level, data, max_cards=8, min_cards=6):
    body, paragraphs = build_topic_html_index(source_html)
    normalized, _ = validate_editorial(body, level, data, max_cards=max_cards)
    if not min_cards <= len(normalized) <= max_cards:
        raise ValueError(
            f"{level}: Topics requires {min_cards} to {max_cards} vocabulary cards."
        )
    by_id = {paragraph["id"]: paragraph for paragraph in paragraphs}
    spans = []
    for item in normalized:
        occurrence = item["occurrence"]
        paragraph = by_id[occurrence["paragraph_id"]]
        first = occurrence["start_word_index"]
        last = occurrence["end_word_index"]
        start = paragraph["words"][first]["source_start"]
        end = paragraph["words"][last]["source_end"]
        # Include inline tags that form part of a phrase crossing text nodes.
        tag_end = source_html.rfind(">", 0, start)
        tag_start = source_html.rfind("<", 0, tag_end + 1) if tag_end >= 0 else -1
        if tag_start >= 0 and source_html[tag_start + 1:tag_end].split(None, 1)[0].lower() in {
            "strong", "em", "b", "i", "span", "a"
        } and not source_html[tag_start + 1:tag_end].startswith("/"):
            if not source_html[tag_end + 1:start].strip():
                start = tag_start
        while True:
            closing_tag = re.match(
                r"</(?:strong|em|b|i|span|a)\s*>",
                source_html[end:],
                re.IGNORECASE,
            )
            if not closing_tag:
                break
            end += closing_tag.end()
        spans.append((start, end, item["id"]))
    spans.sort()
    for left, right in zip(spans, spans[1:]):
        if right[0] < left[1]:
            raise ValueError(f"{level}: selected HTML vocabulary spans overlap.")
    return body, normalized, spans


def render_topic_html(source_html, spans):
    rendered = source_html
    for start, end, term_id in reversed(spans):
        if not (0 <= start < end <= len(source_html)):
            raise ValueError(f"Invalid HTML source span for {term_id}.")
        rendered = (
            rendered[:start]
            + f'<mark class="key-term" data-vocab-id="{term_id}">'
            + rendered[start:end]
            + "</mark>"
            + rendered[end:]
        )
    return rendered
