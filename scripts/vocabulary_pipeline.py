#!/usr/bin/env python3
"""Select vocabulary together with its first source span, then generate cards separately."""
import argparse, hashlib, html, json, os, re, sys, urllib.error, urllib.request
from pathlib import Path

API_URL = "https://api.openai.com/v1/chat/completions"
DEFAULT_MODEL = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")
MAX_CARDS = 3
WORD_RE = re.compile(r"\w+(?:['’]\w+)*", re.UNICODE)

def digest(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()

def read_article(path):
    text = path.read_text(encoding="utf-8")
    if not text.strip():
        raise ValueError(f"Article is empty: {path}")
    return text

def build_paragraph_index(article):
    """Return ordered paragraphs with word-token offsets into the untouched source."""
    paragraphs = []
    for paragraph_no, match in enumerate(re.finditer(r"\S(?:[^\n]*\S)?", article), 1):
        raw = match.group(0)
        words = [{"start": match.start() + word.start(), "end": match.start() + word.end(),
                  "text": word.group(0)}
                 for word in WORD_RE.finditer(raw)]
        if words:
            paragraphs.append({"id": f"P{paragraph_no:03d}", "start": match.start(),
                               "end": match.end(), "text": raw, "words": words})
    return paragraphs

def selection_input(paragraphs):
    """Show untouched source text plus its token-index map; indices point into the source."""
    chunks = []
    for paragraph in paragraphs:
        tokens = [f"[{i}]={word['text']}" for i, word in enumerate(paragraph["words"])]
        chunks.append(f"{paragraph['id']} SOURCE TEXT: {paragraph['text']}\n"
                      f"{paragraph['id']} WORD INDEX: " + " | ".join(tokens))
    return "\n\n".join(chunks)

def call_model(system, user, model):
    key = os.getenv("OPENAI_API_KEY")
    if not key:
        raise RuntimeError("OPENAI_API_KEY is not set.")
    body = json.dumps({"model": model, "temperature": 0.2,
        "response_format": {"type": "json_object"},
        "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}]}).encode()
    req = urllib.request.Request(API_URL, data=body,
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=90) as response:
            data = json.loads(response.read().decode())
    except urllib.error.HTTPError as exc:
        raise RuntimeError(f"OpenAI API HTTP {exc.code}: {exc.read().decode(errors='replace')}") from exc
    except urllib.error.URLError as exc:
        raise RuntimeError(f"OpenAI API connection failed: {exc}") from exc
    try:
        return json.loads(data["choices"][0]["message"]["content"])
    except (KeyError, IndexError, TypeError, json.JSONDecodeError) as exc:
        raise RuntimeError("Model returned invalid JSON.") from exc

def resolve_selected_span(paragraphs_by_id, item):
    """Resolve the model-selected token indices directly; never search the article for a term."""
    paragraph_id = str(item.get("paragraph_id", ""))
    if paragraph_id not in paragraphs_by_id:
        raise ValueError(f"Unknown paragraph_id: {paragraph_id!r}")
    paragraph = paragraphs_by_id[paragraph_id]
    start_i, end_i = item.get("start_word_index"), item.get("end_word_index")
    if (not isinstance(start_i, int) or isinstance(start_i, bool)
            or not isinstance(end_i, int) or isinstance(end_i, bool)
            or start_i < 0 or end_i < start_i or end_i >= len(paragraph["words"])):
        raise ValueError(f"Invalid word-index span for {item.get('term', 'term')}.")
    first, last = paragraph["words"][start_i], paragraph["words"][end_i]
    start, end = first["start"], last["end"]
    actual = paragraph["text"][start - paragraph["start"]:end - paragraph["start"]]
    surface = str(item.get("surface_form", ""))
    if not surface or actual != surface:
        raise ValueError(
            f"Selected token span does not exactly equal surface_form: "
            f"span={actual!r}, surface_form={surface!r}. No fallback search is performed."
        )
    return {"start": start, "end": end, "paragraph_id": paragraph_id,
            "start_word_index": start_i, "end_word_index": end_i, "surface_form": actual}

def select(args):
    article = read_article(args.article)
    level = "7-year-old (Ib)" if args.level == "ib" else "10-year-old (Da)"
    paragraphs = build_paragraph_index(article)
    by_id = {p["id"]: p for p in paragraphs}
    system = """You are an expert children's English-news vocabulary editor.
Select 0 to 3 useful vocabulary terms. Prefer reusable general terminology within the subject;
choose worthwhile difficulty for the target age; prioritize conceptual learning value; exclude
people, products, companies, one-off abbreviations, and one-off scheme/law/institution names
by default; avoid redundant concepts.
CRITICAL POSITION RULES:
- Select each term FROM THE NUMBERED WORD TOKENS supplied. Do not invent a term absent from them.
- For each selected term, return the paragraph_id and inclusive start_word_index/end_word_index
  of the exact token span that constitutes the term.
- Select the FIRST occurrence in the article, reading paragraphs from top to bottom and words
  from left to right. Return only that one occurrence; do not return later occurrences.
- surface_form must equal the exact source substring covered by those token indices, including
  the original capitalization and any punctuation/spacing between the first and last word.
- Do not estimate character offsets and do not search for terms after selection.
Return JSON only:
{"terms":[{"term":"canonical card title","surface_form":"exact source substring",
"paragraph_id":"P001","start_word_index":0,"end_word_index":0,
"rationale":"why it meets the criteria"}]}."""
    raw = call_model(system, f"Reading level: {level}\nChoose terms and their first exact token spans from this article, in source order:\n{selection_input(paragraphs)}", args.model)
    if not isinstance(raw, dict) or not isinstance(raw.get("terms"), list):
        raise ValueError("Selection response must contain a terms array.")
    if len(raw["terms"]) > MAX_CARDS:
        raise ValueError("Selection exceeds the maximum of three terms.")
    terms, seen = [], set()
    for item in raw["terms"]:
        if not isinstance(item, dict):
            raise ValueError("Each selected term must be an object.")
        term = str(item.get("term", "")).strip()
        rationale = str(item.get("rationale", "")).strip()
        if not term or not rationale:
            raise ValueError("Each term needs term and rationale.")
        if term.casefold() in seen:
            raise ValueError(f"Duplicate term: {term}")
        seen.add(term.casefold())
        span = resolve_selected_span(by_id, item)
        terms.append({"id": f"vocab-{len(terms)+1}", "term": term,
                      "surface_form": span["surface_form"], "rationale": rationale,
                      "occurrence": {k: span[k] for k in
                                     ("start", "end", "paragraph_id", "start_word_index", "end_word_index")}})
    result = {"schema_version": 2, "level": args.level, "source_file": str(args.article),
              "article_sha256": digest(article),
              "offset_unit": "zero-based Unicode code-point indices", "marking_rule": "first occurrence only",
              "terms": terms}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Selected {len(terms)} term(s) with first-occurrence positions: {args.output}")

def load_selection(article, path):
    data = json.loads(path.read_text(encoding="utf-8"))
    if data.get("schema_version") != 2 or data.get("article_sha256") != digest(article):
        raise ValueError("Article changed or selection manifest is invalid; rerun select.")
    if not isinstance(data.get("terms"), list) or len(data["terms"]) > MAX_CARDS:
        raise ValueError("Invalid selection term list.")
    previous = -1
    for term in data["terms"]:
        occurrence = term.get("occurrence", {})
        start, end = occurrence.get("start"), occurrence.get("end")
        if not isinstance(start, int) or not isinstance(end, int) or start < 0 or end <= start or end > len(article):
            raise ValueError(f"Invalid saved source span for {term.get('term')}.")
        if article[start:end] != term.get("surface_form"):
            raise ValueError(f"Saved source span does not match {term.get('term')}.")
        if start < previous:
            raise ValueError("Selected terms are not ordered by their source positions.")
        previous = start
    return data

def cards(args):
    article = read_article(args.article)
    selection = load_selection(article, args.selection)
    if not selection["terms"]:
        generated = []
    else:
        system = """Generate exactly one accurate child-friendly mini-explainer for each supplied term.
Do not add, remove, rename, or reorder terms. Explain what it is and what it does, how it works,
or why it matters in the article. Use everyday English and short sentences; give an example if
helpful. Avoid dictionary fragments, circular definitions, unexplained technical words, and
invented facts. Ib: familiar words and concrete examples. Da: more mechanism/background.
Return JSON only: {"cards":[{"id":"vocab-1","term":"...","definition":"two or three concise sentences"}]}."""
        raw = call_model(system, f"Level: {selection['level']}\nARTICLE:\n{article}\nFINAL SELECTED TERMS:\n{json.dumps(selection['terms'], ensure_ascii=False)}", args.model)
        generated = raw.get("cards") if isinstance(raw, dict) else None
        if not isinstance(generated, list):
            raise ValueError("Card response must contain a cards array.")
    expected = {t["id"]: t for t in selection["terms"]}
    by_id = {}
    for card in generated:
        if not isinstance(card, dict) or card.get("id") not in expected:
            raise ValueError("Unknown or malformed card in model response.")
        term = expected[card["id"]]
        if str(card.get("term", "")).strip().casefold() != term["term"].casefold():
            raise ValueError(f"Card title changed for {term['id']}.")
        definition = str(card.get("definition", "")).strip()
        if not definition:
            raise ValueError(f"Empty definition for {term['term']}.")
        by_id[card["id"]] = {"id": card["id"], "term": term["term"], "definition": definition}
    if set(by_id) != set(expected):
        raise ValueError("Must generate exactly one card per selected term.")
    result = {"schema_version": 2, "level": selection["level"], "article_sha256": digest(article),
              "cards": [by_id[t["id"]] for t in selection["terms"]]}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Generated {len(result['cards'])} card(s): {args.output}")

def render(args):
    article = read_article(args.article)
    selection = load_selection(article, args.selection)
    card_data = json.loads(args.cards.read_text(encoding="utf-8"))
    if card_data.get("article_sha256") != digest(article) or card_data.get("level") != selection["level"]:
        raise ValueError("Cards do not belong to this article and reading level.")
    by_id = {c["id"]: c for c in card_data.get("cards", [])}
    if set(by_id) != {t["id"] for t in selection["terms"]}:
        raise ValueError("Card set does not exactly match selected terms.")
    spans = sorted((t["occurrence"]["start"], t["occurrence"]["end"], t["id"])
                   for t in selection["terms"])
    for left, right in zip(spans, spans[1:]):
        if right[0] < left[1]:
            raise ValueError("Selected spans overlap; resolve the selection first.")
    marked = article
    for start, end, term_id in reversed(spans):
        marked = (marked[:start] + f'<mark class="key-term" data-vocab-id="{term_id}">'
                  + html.escape(marked[start:end]) + '</mark>' + marked[end:])
    output = [marked.rstrip(), "", "#### TERM CARD", ""]
    for term in selection["terms"]:
        output.extend([f"**{term['term']}**", "", by_id[term["id"]]["definition"], ""])
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text("\n".join(output).rstrip() + "\n", encoding="utf-8")
    print(f"Rendered {len(spans)} first-occurrence marker(s) and {len(by_id)} card(s): {args.output}")

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("select")
    p.add_argument("--article", type=Path, required=True, help="Only the finished article body.")
    p.add_argument("--level", choices=("ib", "da"), required=True)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--model", default=DEFAULT_MODEL)
    p.set_defaults(func=select)
    p = sub.add_parser("cards")
    p.add_argument("--article", type=Path, required=True)
    p.add_argument("--selection", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--model", default=DEFAULT_MODEL)
    p.set_defaults(func=cards)
    p = sub.add_parser("render")
    p.add_argument("--article", type=Path, required=True)
    p.add_argument("--selection", type=Path, required=True)
    p.add_argument("--cards", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    p.set_defaults(func=render)
    args = parser.parse_args()
    try:
        args.func(args)
    except (OSError, ValueError, RuntimeError, json.JSONDecodeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
