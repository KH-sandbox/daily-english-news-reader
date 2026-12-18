# Vocabulary selection, authorship, and rendering

## Editorial ownership

ChatGPT is the sole editorial author. The user has consistently commissioned article selection, research, writing, vocabulary selection, first-occurrence anchoring, and vocabulary explanations from ChatGPT. The existence of an API-capable script in the repository must not be interpreted as evidence that an external model was used for past editorial work.

For every story, ChatGPT independently selects zero to three useful terms for Ib and Da, chooses each term's first occurrence in the exact body at the same time as selecting the term, and writes its mini-explainer. No separate LLM/API performs editorial work. The script is a deterministic preparation, validation, and rendering utility only.

## One-story workflow

The unit is one story at a time, with both age versions in a single Markdown file. Do not process an entire edition as one unit.

1. ChatGPT researches and selects the news event, verifies sources and claims, and writes both age-level versions.
2. ChatGPT completes the article body before vocabulary selection.
3. Run the prepare command to extract the Ib/Da bodies and produce paragraph IDs, token indices, and body hashes. This command makes no editorial choices.
4. ChatGPT independently selects zero to three terms per level. For each term, it supplies the canonical card title, exact source surface form, paragraph ID, inclusive token indices, rationale, and complete child-facing explanation.
5. ChatGPT chooses the first exact occurrence in reading order from the prepared paragraph/token index. The validator independently checks that the supplied indices identify that first occurrence. Do not defer this decision to rendering.
6. Run render-article. It validates the supplied position and explanation, then replaces only the article body and TERM CARD section in a new output file.
7. Review educational quality, factual accuracy, first-occurrence position, one marker per card, and preservation of all other sections.

## Commands

    python scripts/vocabulary_pipeline.py prepare --article stories/story-01.md --output stories/story-01.index.json
    python scripts/vocabulary_pipeline.py render-article --article stories/story-01.md --editorial stories/story-01.editorial.json --output stories/story-01.processed.md

The source file is never overwritten. The index JSON contains the exact body text, SHA-256 hash, paragraph IDs, and zero-based word-token indices. It is a reference for ChatGPT's editorial decision, not an instruction to an automated model.

## Editorial JSON contract

The file passed to render-article has this shape:

    {
      "schema_version": 1,
      "versions": {
        "ib": {
          "body_sha256": "SHA-256 from prepare",
          "terms": [{
            "term": "Galaxy",
            "surface_form": "galaxy",
            "paragraph_id": "P001",
            "start_word_index": 1,
            "end_word_index": 1,
            "rationale": "A reusable astronomy concept.",
            "definition": "A galaxy is a huge system of stars, gas and dust held together by gravity."
          }]
        },
        "da": {
          "body_sha256": "SHA-256 from prepare",
          "terms": []
        }
      }
    }

The example is illustrative; actual term choices, locations, rationales, and definitions are authored by ChatGPT for the specific story. The end-to-end regression fixture is the complete original story block for “Gaia Releases a Huge New Map of the Milky Way”, including its existing source links, questions, answers, and old cards. It is stored in `tests/fixtures/gaia-story.md` with its ChatGPT-authored editorial data in `tests/fixtures/gaia-editorial.json`. The same editorial decisions have been applied to the archived story in `editions/2026-12-07.md`. start_word_index and end_word_index are inclusive and local to the specified paragraph. The selected surface_form must equal the exact original substring between those token boundaries.

## Editorial criteria

- Aim for three terms per story per level when three worthwhile, reusable concepts are present. Use fewer only when a third choice would be basic, redundant, or story-specific; three is the maximum.
- Prefer reusable subject-area concepts and mechanisms over merely unusual words.
- Avoid basic everyday vocabulary, redundant concepts, and story-specific names by default.
- Evaluate Ib and Da independently; a shared term must qualify independently at both levels.
- A card is a mini-explainer, not a dictionary fragment. Explain what the concept is and what it does, how it works, or why it matters.
- Use natural, age-appropriate English, concrete examples when helpful, and short self-contained explanations.
- Avoid circular definitions, unexplained technical terms, and unsupported claims.

## First-occurrence anchoring

The term and its first location are one editorial decision. The indexed body is divided into ordered paragraphs (P001, P002, …), each with zero-based word-token indices. ChatGPT supplies the paragraph ID and inclusive start/end token indices.

The script maps those indices directly to character offsets, checks exact source-slice equality, and verifies that the selected token sequence is the first exact occurrence in reading order. It does not search for a term to place a marker or substitute another match. During editorial validation (before rendering), the pipeline scans the indexed token sequence for the exact surface form and rejects any supplied position later than the first exact occurrence. Rendering then uses only the validated character offsets.

The resulting `<mark class="key-term" data-vocab-id="vocab-N">` element is the final highlight anchor. `scripts/build.py` must preserve that element through Markdown-to-HTML conversion, and `templates/index.html` must leave it in place. The news-reader rendering path must never reconstruct vocabulary highlights by searching for card labels, surface forms, aliases, or any other text. Text-search highlighting is implemented by the explicitly named `highlightTopicFirstOccurrence` and `highlightTopicVocabulary` helpers, and is called only by the Topics renderer. `enhanceStory` never calls either helper, never performs a text search, and never reconstructs news markers. Its only responsibility is to transform the already-rendered article panels while retaining the `<mark>` nodes.

## Deterministic safeguards

The script:

- makes no network requests and requires no API key;
- offers only prepare and render-article commands;
- validates the body SHA-256, paragraph IDs, token-index bounds, and exact source substring;
- rejects duplicate terms, overlapping spans, and more than three cards per level;
- uses the exact supplied span to place one key-term marker per card;
- preserves those marker elements through the site build and browser rendering without any second text search;
- preserves source attribution, questions, answers, other story metadata, and the original whitespace before the article body;
- writes to a separate output file and never overwrites the source.

A mismatch is a hard error. Correct the ChatGPT-authored data; do not add a lexical fallback.



The Gaia, El Niño, Tokyo Metro, and South Korea AI fixture tests each execute both CLI commands in sequence. They check prepared body hashes against the editorial records, verify every selected token span against the exact source slice and first textual occurrence, confirm marker/card parity, preserve titles, sources, questions, and answers, and ensure that the source fixtures remain unchanged. Each test also compares renderer output byte-for-byte with its migrated story in the corresponding edition. The Tokyo Metro test covers four markers across the two reading levels. The South Korea AI test covers six markers (three per level) and checks that the additional launch-day service-disruption report is preserved.

## Review checklist

Review Ib and Da separately:

- Does each term provide worthwhile learning value at that age?
- Is it reusable beyond this story?
- Is the explanation accurate, clear, age-appropriate, and self-contained?
- Does the selected span match the exact source substring?
- Is it the first occurrence in reading order?
- Are there exactly as many markers as cards, with one marker per card?
- Are source, questions, answers, titles, and all other content preserved?

## Documentation maintenance

Review project documentation after approximately every three commits. Compare the instructions with the current implementation and editorial workflow, resolve contradictions, update HANDOFF.md, and commit the review. The cadence rule is also recorded in AGENTS.md.


## Migrated edition stories (16 December 2026)

The deterministic prepare/render workflow is covered end to end for articles 1–10. Articles 1–3 have individual end-to-end regression tests; the parameterized edition test covers article 1 and articles 4–10. Articles 2 and 3 retain their dedicated fixture tests. The article 1 fixture is `tests/fixtures/chatgpt-stroke-story.md` with editorial data in `tests/fixtures/chatgpt-stroke-editorial.json`. Articles 4–10 use the following fixtures:

- `chatgpt-stroke-story.md` / `chatgpt-stroke-editorial.json`
- `el-nino-story.md` / `el-nino-editorial.json`
- `tokyo-metro-story.md` / `tokyo-metro-editorial.json`
- `south-korea-ai-story.md` / `south-korea-ai-editorial.json`
- `digital-euro-story.md` / `digital-euro-editorial.json`
- `japan-trade-story.md` / `japan-trade-editorial.json`
- `japan-pmi-story.md` / `japan-pmi-editorial.json`
- `bp-north-sea-story.md` / `bp-north-sea-editorial.json`
- `india-us-trade-story.md` / `india-us-trade-editorial.json`
- `g20-ai-story.md` / `g20-ai-editorial.json`

The test verifies the body hashes, exact selected word spans, first textual occurrences, generated marker/card counts, preservation of source/questions/answers, parity with the published edition, and immutability of source fixtures. Vocabulary choices and explanations are editorial decisions made by ChatGPT; the pipeline only validates and renders them.


## Migrated edition stories (7 December 2026)

All ten stories in the 7 December edition have been migrated to the saved-position vocabulary workflow. The Ib vocabulary selections were re-authored to three useful terms per story; Da selections were retained. Each Ib and Da version now has three cards and three inline markers, for 30 Ib and 30 Da cards/markers (60 total).

Each story has a fixture/editorial JSON pair and a dedicated end-to-end regression test. The fixture body remains plain text; the editorial JSON stores the exact first-occurrence paragraph/token indices, body hash, rationale, and definition. The renderer inserts markers from those saved positions without searching the article text. The published edition is checked byte-for-byte against deterministic renderer output. The validator rejects stale hashes, mismatched spans, and later duplicate occurrences.

Fixture pairs:
- `gaia-story.md` / `gaia-editorial.json`
- `tardigrade-story.md` / `tardigrade-editorial.json`
- `seabirds-story.md` / `seabirds-editorial.json`
- `baby-squid-story.md` / `baby-squid-editorial.json`
- `japan-food-sea-transport-story.md` / `japan-food-sea-transport-editorial.json`
- `mercedes-germany-sites-story.md` / `mercedes-germany-sites-editorial.json`
- `oecd-global-growth-story.md` / `oecd-global-growth-editorial.json`
- `britain-electricity-storage-story.md` / `britain-electricity-storage-editorial.json`
- `namibia-trachoma-story.md` / `namibia-trachoma-editorial.json`
- `indonesia-hiv-treatment-story.md` / `indonesia-hiv-treatment-editorial.json`

The final main-branch revision is `5232102e988703a8b08015f4ee277e57db03261a`. Python tests, vocabulary pipeline tests, website build, and GitHub Pages deployment passed in workflow runs `50238471674`, `50238471634`, and `50238471792`.


Story 5, “Australia's Monthly Inflation Measure Rises to 4.9%”, is also migrated. Its fixture/editorial pair is `tests/fixtures/australia-inflation-story.md` and `tests/fixtures/australia-inflation-editorial.json`. Ib has three cards/markers; Da has two cards/markers because the remaining candidate terms were redundant or insufficiently useful. The E2E test checks both body hashes, exact first-occurrence token positions, card/marker parity, preservation of the source and existing quiz section, and byte-for-byte parity with the published edition. Python tests, vocabulary pipeline tests, build, and deployment passed on commit `f9c9a3d16b3261c0b176ad56a02520fafea577a1`.
