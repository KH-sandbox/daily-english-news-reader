# Vocabulary selection and card-generation pipeline

## Separation of responsibilities

Article writing and vocabulary work are separate processes. The vocabulary pipeline must not rewrite or regenerate the article body. Run it independently for Ib and Da:

1. **Selection:** AI evaluates the finished article and returns zero to three terms. It returns an exact `surface_form` copied from the article, but does not provide offsets.
2. **Position resolution:** deterministic Python code finds every exact occurrence, calculates character offsets, and records them in a selection manifest. Unlocatable terms are rejected; there is no fuzzy fallback.
3. **Card generation:** a separate AI call receives the frozen selection manifest and generates one explanation per selected term. It cannot add or change terms.
4. **Rendering:** deterministic Python verifies the article has not changed, rechecks positions, marks every occurrence with `<mark class="key-term">`, and appends the generated `TERM CARD` section.

The manifest contains the article SHA-256, reading level, term IDs, exact surface forms, rationales, and source positions. If the article changes, the hash check fails and selection must be rerun.

## Selection rules

- Prefer general terms that recur across stories in the same subject area.
- Choose terms with worthwhile difficulty for the target age; avoid basic everyday words.
- Prioritize conceptual learning value that helps a child understand a field, process, system, or phenomenon.
- Exclude people, product names, company names, one-off abbreviations, and individual scheme/law/institution names by default.
- Every selected term must occur exactly in the corresponding article body.
- Select zero to three terms. Three is a maximum, not a quota.
- Avoid redundant terms that teach substantially the same idea.

Cards are mini-explainers, not dictionary fragments. Explain what the concept is and what it does, how it works, or why it matters in the article. Use age-appropriate language and examples. Do not invent facts or merely repeat the article.

## Input contract

The `--article` file must contain only one finished age-level article body. Exclude headline, source, questions, answers, and existing vocabulary cards. Offsets are zero-based Python Unicode code-point indices into the exact decoded source string, not byte or browser DOM offsets. SHA-256 binds the manifest to that exact source.

## Setup

Python 3.12+; standard library only. Set an OpenAI API key in the environment, never in source files:

```bash
export OPENAI_API_KEY="..."
# Optional; default is gpt-4.1-mini
export OPENAI_MODEL="gpt-4.1-mini"
```

## Workflow

Assume `article-ib.md` and `article-da.md` contain the finished article bodies.

### 1. Select terms independently

```bash
python scripts/vocabulary_pipeline.py select --article article-ib.md --level ib --output vocabulary/ib.selection.json
python scripts/vocabulary_pipeline.py select --article article-da.md --level da --output vocabulary/da.selection.json
```

Inspect each manifest and its rationales before continuing.

### 2. Generate cards from the frozen selection

```bash
python scripts/vocabulary_pipeline.py cards --article article-ib.md --selection vocabulary/ib.selection.json --output vocabulary/ib.cards.json
python scripts/vocabulary_pipeline.py cards --article article-da.md --selection vocabulary/da.selection.json --output vocabulary/da.cards.json
```

This stage cannot reselect terms and must return exactly one card for each selected term.

### 3. Render explicit markers and cards

```bash
python scripts/vocabulary_pipeline.py render --article article-ib.md --selection vocabulary/ib.selection.json --cards vocabulary/ib.cards.json --output vocabulary/ib.rendered.md
python scripts/vocabulary_pipeline.py render --article article-da.md --selection vocabulary/da.selection.json --cards vocabulary/da.cards.json --output vocabulary/da.rendered.md
```

The output is a Markdown fragment with explicit markers for every exact occurrence and the generated `#### TERM CARD` section. Insert it into the matching age-level section of the edition source and review it before publishing.

## Failure behavior

Missing API key, API errors, malformed JSON, empty definitions, duplicate terms, unlocatable surface forms, overlapping spans, changed article text, stale offsets, or mismatched card sets stop the pipeline. Zero selected terms is valid.

The current site build still requires exactly three Ib cards. That legacy validator conflicts with the editorial rule of zero to three and must be revised before publishing an edition with fewer than three Ib cards. Do not pad the selection.

## Current scope

This is an editorial-time workflow, not a runtime service. AI calls occur only when an editor runs `select` or `cards`; the website and static build do not call an AI API. Article generation remains outside this program.

The first implementation accepts one article body per invocation. It does not yet split an edition Markdown file into stories or batch-process an entire edition.