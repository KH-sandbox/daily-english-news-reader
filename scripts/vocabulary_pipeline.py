#!/usr/bin/env python3
"""Separate AI vocabulary selection, exact source-position resolution, and card generation."""
import argparse, hashlib, html, json, os, re, sys, tempfile, urllib.error, urllib.request
from pathlib import Path
from types import SimpleNamespace

API_URL = "https://api.openai.com/v1/chat/completions"
DEFAULT_MODEL = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")
MAX_CARDS = 3

def digest(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()

def read_article(path):
    text = path.read_text(encoding="utf-8")
    if not text.strip():
        raise ValueError(f"Article is empty: {path}")
    return text

WORD_RE = re.compile(r"\\w+(?:['’]\\w+)*", re.UNICODE)

def build_paragraph_index(article):
    paragraphs = []
    for number, match in enumerate(re.finditer(r"\\S(?:[^\\n]*\\S)?", article), 1):
        raw = match.group(0)
        words = [{"start": match.start()+w.start(), "end": match.start()+w.end(), "text": w.group(0)}
                 for w in WORD_RE.finditer(raw)]
        if words:
            paragraphs.append({"id": f"P{number:03d}", "start": match.start(), "text": raw, "words": words})
    return paragraphs

def selection_input(paragraphs):
    return "\\n\\n".join(
        f"{p['id']} SOURCE: {p['text']}\\n{p['id']} WORD INDEX: " +
        " | ".join(f"[{i}]={w['text']}" for i,w in enumerate(p['words']))
        for p in paragraphs
    )

def resolve_selected_span(by_id, item):
    pid = str(item.get("paragraph_id", ""))
    if pid not in by_id:
        raise ValueError(f"Unknown paragraph_id: {pid!r}")
    p = by_id[pid]
    first, last = item.get("start_word_index"), item.get("end_word_index")
    if (not isinstance(first,int) or isinstance(first,bool) or not isinstance(last,int)
        or isinstance(last,bool) or first < 0 or last < first or last >= len(p["words"])):
        raise ValueError("Invalid selected word-token indices.")
    start, end = p["words"][first]["start"], p["words"][last]["end"]
    actual = article_slice = p["text"][start-p["start"]:end-p["start"]]
    if actual != str(item.get("surface_form","")):
        raise ValueError("Selected token span does not exactly equal its source substring; no search fallback.")
    return {"start":start,"end":end,"paragraph_id":pid,"start_word_index":first,
            "end_word_index":last,"surface_form":actual}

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

def select(args):
    article = read_article(args.article)
    level = "7-year-old (Ib)" if args.level == "ib" else "10-year-old (Da)"
    paragraphs = build_paragraph_index(article)
    by_id = {p["id"]:p for p in paragraphs}
    system = """You are an expert children's English-news vocabulary editor.
Select zero to three reusable, age-appropriate subject-area concepts. Do not pad.
Choose terms from the supplied source text. Return the FIRST occurrence only, in reading order.
For every term, return paragraph_id and inclusive start_word_index/end_word_index from the
provided word index. surface_form must exactly equal the original substring between those
token boundaries. Do not invent offsets or ask Python to find the word later.
Return JSON only: {"terms":[{"term":"canonical card title","surface_form":"exact substring",
"paragraph_id":"P001","start_word_index":0,"end_word_index":1,"rationale":"..."}]}."""
    raw = call_model(system, f"Reading level: {level}\\nSelect terms and their first exact token spans from this article body:\\n{selection_input(paragraphs)}", args.model)
    if not isinstance(raw,dict) or not isinstance(raw.get("terms"),list):
        raise ValueError("Selection response must contain a terms array.")
    if len(raw["terms"]) > MAX_CARDS: raise ValueError("Selection exceeds three terms.")
    terms, seen = [], set()
    for item in raw["terms"]:
        if not isinstance(item,dict): raise ValueError("Malformed term selection.")
        term, rationale = str(item.get("term","")).strip(), str(item.get("rationale","")).strip()
        if not term or not rationale: raise ValueError("Each term needs term and rationale.")
        if term.casefold() in seen: raise ValueError(f"Duplicate term: {term}")
        seen.add(term.casefold())
        span = resolve_selected_span(by_id,item)
        terms.append({"id":f"vocab-{len(terms)+1}","term":term,"surface_form":span["surface_form"],
                      "rationale":rationale,"occurrence":{k:span[k] for k in
                      ("start","end","paragraph_id","start_word_index","end_word_index")}})
    result={"schema_version":2,"level":args.level,"source_file":str(args.article),
            "article_sha256":digest(article),"offset_unit":"zero-based Unicode code-point indices",
            "marking_rule":"first occurrence only","terms":terms}
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\\n",encoding="utf-8")
    print(f"Selected {len(terms)} term(s) with first-occurrence spans: {args.output}")

def load_selection(article,path):
    data=json.loads(path.read_text(encoding="utf-8"))
    if data.get("schema_version") != 2 or data.get("article_sha256") != digest(article):
        raise ValueError("Article changed or selection manifest invalid; rerun select.")
    if not isinstance(data.get("terms"),list) or len(data["terms"])>MAX_CARDS: raise ValueError("Invalid term list.")
    previous=-1
    for term in data["terms"]:
        occ=term.get("occurrence",{}); start,end=occ.get("start"),occ.get("end")
        if not isinstance(start,int) or not isinstance(end,int) or start<0 or end<=start or end>len(article):
            raise ValueError("Invalid saved source span.")
        if article[start:end] != term.get("surface_form"): raise ValueError("Saved source span mismatch.")
        if start<previous: raise ValueError("Terms are not in source order.")
        previous=start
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
    result = {"schema_version": 1, "level": selection["level"], "article_sha256": digest(article),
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
    print(f"Rendered {len(spans)} marker(s) and {len(by_id)} card(s): {args.output}")

 
def split_version_block(block,label):
    sm=re.search(r"^#### Source\\s*$",block,re.M)
    cm=re.search(r"^#### TERM CARD\\s*$",block,re.M)
    qm=re.search(r"^#### Questions\\s*$",block,re.M)
    if not sm or not cm or not qm or not sm.start()<cm.start()<qm.start():
        raise ValueError(f"{label}: invalid Source / TERM CARD / Questions structure.")
    prefix=block[:sm.start()]
    title=re.match(r"\\s*(<!-- title: .*? -->)\\s*",prefix,re.S)
    body=re.sub(r"^<!-- title: .*? -->\\s*","",prefix,flags=re.S).strip()
    if not body: raise ValueError(f"{label}: empty article body.")
    return {"title":title.group(1) if title else None,"body":body,
            "source":block[sm.start():cm.start()].strip(),"after":block[qm.start():].lstrip()}

def process_article(args):
    source=read_article(args.article)
    versions=list(re.finditer(r"^#### (7-YEAR-OLD|10-YEAR-OLD) VERSION\\s*$",source,re.M))
    if [m.group(1) for m in versions] != ["7-YEAR-OLD","10-YEAR-OLD"]:
        raise ValueError("Input must be one story containing Ib then Da versions.")
    replacements=[]
    with tempfile.TemporaryDirectory(prefix="vocabulary-article-") as d:
        tmp=Path(d)
        for i,m in enumerate(versions):
            end=versions[i+1].start() if i+1<len(versions) else len(source)
            block=source[m.end():end]
            level="ib" if m.group(1)=="7-YEAR-OLD" else "da"
            parts=split_version_block(block,m.group(1))
            ap=tmp/f"{level}.body.md"; sp=tmp/f"{level}.selection.json"
            cp=tmp/f"{level}.cards.json"; rp=tmp/f"{level}.rendered.md"
            ap.write_text(parts["body"]+"\\n",encoding="utf-8")
            select(SimpleNamespace(article=ap,level=level,output=sp,model=args.model))
            cards(SimpleNamespace(article=ap,selection=sp,output=cp,model=args.model))
            render(SimpleNamespace(article=ap,selection=sp,cards=cp,output=rp))
            rendered=rp.read_text(encoding="utf-8").rstrip()
            marked,sep,card_text=rendered.partition("\\n#### TERM CARD\\n")
            if not sep: raise ValueError(f"{level}: missing rendered card section.")
            rebuilt=marked.strip()+"\\n\\n"+parts["source"]+"\\n\\n#### TERM CARD\\n"+card_text.strip()+"\\n\\n"+parts["after"]
            if parts["title"]: rebuilt=parts["title"]+"\\n\\n"+rebuilt
            replacements.append((m.end(),end,rebuilt))
        output=source
        for a,b,repl in reversed(replacements): output=output[:a]+repl+output[b:]
        args.output.parent.mkdir(parents=True,exist_ok=True)
        args.output.write_text(output,encoding="utf-8")
    print(f"Processed one story (Ib and Da): {args.output}")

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
    p = sub.add_parser("process-article")
    p.add_argument("--article", type=Path, required=True, help="One story with both age versions.")
    p.add_argument("--output", type=Path, required=True, help="New output file; source is not overwritten.")
    p.add_argument("--model", default=DEFAULT_MODEL)
    p.set_defaults(func=process_article)
    args = parser.parse_args()
    try:
        args.func(args)
    except (OSError, ValueError, RuntimeError, json.JSONDecodeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
