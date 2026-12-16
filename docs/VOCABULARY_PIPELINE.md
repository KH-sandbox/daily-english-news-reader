# Vocabulary selection, authorship, and rendering

## Editorial ownership

ChatGPT is the sole editorial author for vocabulary. It selects the news story, writes the article, chooses vocabulary terms independently for Ib and Da, and writes every card explanation. These decisions are made in the conversation as part of preparing the article. Do not delegate selection or definition writing to a second model or an OpenAI API call from the repository script.

The intended code interface is a deterministic validation and rendering aid. It may verify an authored selection, translate explicitly supplied paragraph/token indices into source offsets, and place a marker. It must not choose a term, decide which occurrence is intended, write a definition, or search for a term after selection.

**Implementation status:** the current `scripts/vocabulary_pipeline.py` is an earlier API-backed prototype. Its `select`, `cards`, and `process-article` commands still delegate selection and definition generation to a separate model. They do not satisfy this editorial ownership rule and must not be used for normal content production. Until the script is refactored to accept ChatGPT-authored selections/cards and perform deterministic validation/rendering only, prepare the content in ChatGPT and apply the saved markers/cards directly in the story Markdown. The existing helper tests verify only parts of the position/rendering logic; they do not make the API-backed command suitable for the canonical workflow.

## Editorial unit and sequence

The unit is one story at a time. For each story:

1. ChatGPT researches and selects the news event, verifies sources and claims, and writes both age-level versions.
2. ChatGPT reads the exact finished body for Ib and chooses zero to three useful terms. For each term, it chooses the first occurrence in reading order at the same time as the term itself. It records the paragraph ID and inclusive token-index range from the indexed body.
3. ChatGPT independently repeats vocabulary selection for Da. Do not force the two levels to share terms.
4. ChatGPT writes one mini-explainer for each selected term. It cannot be a dictionary fragment; it explains what the concept is and what it does, how it works, or why it matters in the article.
5. The authored term, exact source position, and card explanation are checked and rendered. A mismatch is corrected by ChatGPT; no fallback search is permitted.
6. ChatGPT reviews the finished story and the user can review the result before publication.

## Vocabulary criteria

- Select zero to three terms per story per reading level. Three is a maximum, not a quota.
- Prefer reusable subject-area concepts that help the reader understand future stories, not merely unusual or long words.
- Select a worthwhile learning step for the target age. Avoid basic everyday vocabulary.
- Prefer conceptual learning value: mechanisms, systems, processes, and phenomena.
- Exclude people, product names, company names, one-off abbreviations, and one-off scheme/law/institution names by default.
- Avoid redundant terms that teach substantially the same idea.
- Evaluate Ib and Da independently; sharing a term is acceptable only when it independently meets the criteria at both levels.
- Never pad the list to reach three. A smaller set is better than weak selections.

## First-occurrence anchoring: no second search

The selection decision must include both the term and its location. The indexed article body is divided into paragraphs (`P001`, `P002`, …); each paragraph has zero-based word-token indices. For each selected term ChatGPT returns:

- the canonical card title;
- the exact source surface form (including inflection/case as it appears);
- paragraph ID;
- inclusive start and end word-token indices;
- a concise editorial rationale.

The indices must identify the first occurrence in reading order (paragraph order, then token order). A separate post-selection search for the term or surface form is prohibited. Python may map the supplied token indices to character offsets by direct array lookup and verify that the selected source slice exactly equals the surface form. That equality check is validation of the selected position, not a search. If it fails, stop and correct the authored selection.

The renderer places exactly one marker at the saved span for each card. It does not mark every occurrence or look for later matches. The article hash binds the manifest to the exact body text; if the article changes, regenerate the authored positions.

## Card writing standard

Each card is a child-facing mini-explainer:

- Start with a direct explanation in natural, everyday English.
- Explain what the concept is and what it does, how it works, or why it matters.
- Add a concrete example or familiar comparison when it improves understanding.
- Use short, natural sentences. Two or three sentences are usually sufficient.
- Avoid circular definitions, unexplained technical terms, and replacing one difficult word with another.
- Preserve scientific and factual qualifications. An analogy must not imply that unlike things are literally identical.
- Do not simply repeat the article sentence.
- Ib uses familiar vocabulary and concrete examples. Da may include more mechanism, context, and subject-specific precision.

## Story Markdown structure

One story contains both age versions in this order:

- `#### 7-YEAR-OLD VERSION` (Ib)
- `#### 10-YEAR-OLD VERSION` (Da)

Each version contains its body, source attribution, term cards, questions, and answers according to `docs/CONTENT_GUIDELINES.md`. Only the article body is indexed for vocabulary. Headlines, source details, cards, questions, and answers are not eligible term locations.

## Deterministic validation and rendering

The validation/rendering layer must:

- accept only authored selection and card data;
- enforce zero to three unique terms per reading level;
- verify paragraph IDs and inclusive token-index bounds;
- derive character offsets from the indexed tokens without a lexical search;
- verify exact source-slice equality;
- reject overlapping or stale spans and article-hash mismatches;
- require exactly one card for every selected term and no extra cards;
- render exactly one `<mark class="key-term">` per selected term;
- preserve source, questions, answers, titles, and all other story metadata.

No API key is needed. No network request or model call is allowed in deterministic validation/rendering tests. The editorial selection and explanation work happens in ChatGPT, not in the script.

## Review checklist

For each story, inspect Ib and Da separately:

- Is each term worth learning at that age?
- Is it reusable beyond this one story?
- Does it add conceptual understanding rather than merely translating a difficult word?
- Is the explanation correct, clear, age-appropriate, and self-contained?
- Does the recorded span match the exact surface form?
- Is it truly the first occurrence in reading order?
- Are there exactly as many markers as cards, with one marker per card?
- Are source, questions, answers, and the rest of the story preserved?

## Documentation maintenance

Review project documentation after approximately every three commits. Compare the instructions with the current implementation and editorial workflow, resolve contradictions, update `HANDOFF.md`, and commit the review. The cadence rule is also recorded in `AGENTS.md`.
