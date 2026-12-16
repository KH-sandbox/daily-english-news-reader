# Vocabulary selection and card-generation pipeline

## Separation of responsibilities

Article writing and vocabulary work are separate processes. Vocabulary selection and source-position selection happen in the **same model decision**:

1. **Joint selection and position selection:** the article is split into ordered paragraphs. Each word in each paragraph is assigned a local token index. The model chooses a useful term and returns the paragraph ID plus the inclusive token-index range for its **first occurrence only**.
2. **Deterministic offset resolution:** Python converts that already-selected token range into character offsets using the prebuilt token index. It does not search the article for the term or surface form. It checks only that the selected range's literal source substring equals the model's returned `surface_form`; a mismatch fails closed, with no fallback search.
3. **Card generation:** a separate AI call receives the frozen term selection and generates one explanation per selected term. It cannot add or change terms or positions.
4. **Rendering:** Python verifies the article hash and saved source slice, then marks exactly the one saved span for each term. It does not search for later occurrences.

The manifest stores the article SHA-256, reading level, term IDs, source surface forms, rationale, and one first-occurrence span per term. Offsets are zero-based Unicode code-point indices into the untouched article string. If the article changes, the hash check fails and selection must be rerun.

## Why there is no second search

The model does not return a word and ask Python to find it afterward. It chooses a term **at a specific indexed location** in the annotated article. Python translates the returned paragraph/token indices to character offsets by direct array lookup. The literal-slice equality check is validation of that selected span, not a search or a second attempt to locate the word. If the model points to the wrong token, the pipeline stops; it never searches elsewhere to rescue the selection.

The model is instructed to choose the first occurrence by reading order. Python does not run a lexical scan to independently discover the first occurrence, because that would reintroduce the unwanted second-search design. The first-occurrence rule is therefore part of the model's selection contract; the returned source position is stored and used unchanged downstream.

## Selection rules

- Select zero to three terms; three is a maximum, not a quota.
- Prefer reusable general terms in the subject area and concepts with learning value.
- Choose worthwhile difficulty for the target age; avoid basic everyday words.
- Exclude people, product names, company names, one-off abbreviations, and one-off scheme/law/institution names by default.
- Avoid redundant concepts.
- Choose the **first textual occurrence only**, reading from top to bottom and left to right.
- Cards are mini-explainers, not dictionary fragments. Explain what the concept is, what it does, how it works, or why it matters in the article. Use age-appropriate language and examples without inventing facts.

## Input contract

The `--article` file contains only one finished age-level article body. Exclude headline, source, questions, answers, and existing vocabulary cards. The paragraph/token index is built from the exact decoded source text. Offsets use zero-based Python Unicode code-point indices, not byte or browser DOM offsets.

## Setup

Python 3.12+; standard library only. Set an OpenAI API key in the environment, never in source files:

```bash
export OPENAI_API_KEY="..."
# Optional; default is gpt-4.1-mini
export OPENAI_MODEL="gpt-4.1-mini"
```

## Workflow

Assume `article-ib.md` and `article-da.md` contain the finished article bodies.

### 1. Select terms and their first positions together

```bash
python scripts/vocabulary_pipeline.py select --article article-ib.md --level ib --output vocabulary/ib.selection.json
python scripts/vocabulary_pipeline.py select --article article-da.md --level da --output vocabulary/da.selection.json
```

Review the selected terms, rationales, and first-occurrence locations.

### 2. Generate cards from the frozen selection

```bash
python scripts/vocabulary_pipeline.py cards --article article-ib.md --selection vocabulary/ib.selection.json --output vocabulary/ib.cards.json
python scripts/vocabulary_pipeline.py cards --article article-da.md --selection vocabulary/da.selection.json --output vocabulary/da.cards.json
```

### 3. Render the saved spans and cards

```bash
python scripts/vocabulary_pipeline.py render --article article-ib.md --selection vocabulary/ib.selection.json --cards vocabulary/ib.cards.json --output vocabulary/ib.rendered.md
python scripts/vocabulary_pipeline.py render --article article-da.md --selection vocabulary/da.selection.json --cards vocabulary/da.cards.json --output vocabulary/da.rendered.md
```

The output is a Markdown fragment with one explicit marker per selected term and the generated `#### TERM CARD` section. Insert it into the matching age-level section and review before publishing.

## Failure behavior

Missing API key, API errors, malformed JSON, duplicate terms, invalid token indices, a selected span that does not exactly match its source slice, overlapping spans, changed article text, stale offsets, or mismatched card sets stop the pipeline. There is no lexical fallback search. Zero selected terms is valid.

## Current scope

This is an editorial-time workflow, not a runtime service. AI calls occur only when an editor runs `select` or `cards`; the website and static build do not call an AI API. The first implementation accepts one article body per invocation and does not yet split an edition Markdown file into stories or batch-process an entire edition.


## One-story end-to-end command

The normal editorial unit is **one story**, not an entire ten-story edition. The story Markdown file contains its headline and both age-level sections in this order:

- `#### 7-YEAR-OLD VERSION` (Ib)
- `#### 10-YEAR-OLD VERSION` (Da)

Each version must contain its article body, `#### Source`, `#### TERM CARD`, and `#### Questions` in that order. The command extracts only the article body for selection; it preserves the source attribution, questions, answers, and other story metadata.

Run the complete pipeline for one story:

```bash
python scripts/vocabulary_pipeline.py process-article \
  --article stories/story-01.md \
  --output stories/story-01.processed.md
```

This command independently processes Ib and Da. For each version it performs, in order:

1. Select terms and their first source spans together.
2. Generate cards from the frozen selection.
3. Render one marker per selected term at its saved first-occurrence span.
4. Replace only the article body and TERM CARD section in the story copy.

The source file is never overwritten. The output is written only after both versions complete successfully. If either version fails, no partial output is written. Run the command separately for each story; do not pass an entire edition file.

The lower-level `select`, `cards`, and `render` commands remain available for review and debugging. The one-story command is the normal workflow.

## Scope and safeguards

- One story is one processing unit; Ib and Da are separate vocabulary selections.
- The maximum is three cards per version; zero cards is valid.
- The selection manifest contains exactly one occurrence span per term.
- The renderer uses that saved span only. It does not search the body for the selected term.
- The original story input is immutable; output is a separate file.
- Existing Source, Questions, Answers, headline, and Ib display-title metadata are retained.
