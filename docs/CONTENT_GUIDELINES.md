# Editorial and content guidelines

## Editorial ownership and workflow

ChatGPT is the responsible editorial author for this project. This is an explicit project assumption, not a task delegated to a separate model or an automated content-generation service.

For every edition and every story, ChatGPT is responsible for:

1. Researching current events, selecting stories that meet the date, significance, category, and variety requirements, and checking primary sources and reliable reporting.
2. Verifying facts, dates, figures, uncertainty, and the claims made by the source material.
3. Writing the complete Da (10-year-old) and Ib (7-year-old) versions of each story. Both versions must describe the same event accurately while differing in depth and language.
4. Selecting vocabulary independently for each version, choosing the concept and its exact first occurrence in the article body in the same editorial decision.
5. Writing every vocabulary mini-explainer and checking that each explanation is accurate, age-appropriate, and useful beyond the single story.
6. Writing the comprehension questions and answers, and checking that they test meaningful understanding of the article.
7. Reviewing the assembled story and edition before it is committed or published.

Do not use a separate LLM, API model, or script to choose news stories, choose vocabulary, or write vocabulary definitions. Deterministic scripts may validate authored content, map explicitly supplied paragraph/token indices to source offsets, render markers, build the site, and report structural errors. They must not silently replace an editorial decision with a search or fallback heuristic.

## News selection and verification


- Select news published approximately within five days of the edition date.
- Prefer primary sources: official announcements, research papers, public data, and statements from the organizations directly involved. Use reputable reporting when it adds necessary context.
- Record the publisher and publication date for every story. Distinguish the date of a press release from the date of an underlying paper, event, or dataset when they differ.
- Verify names, dates, quantities, units, locations, and causal claims against the cited material.
- Separate confirmed facts from estimates, early findings, proposals, predictions, and claims made by an interested party.
- Explain important uncertainty and limitations. Do not turn a possible discovery into a confirmed one or imply that correlation proves causation.
- Simplify explanations without changing the underlying facts. Do not invent details to make a story easier or more exciting.

## Edition composition

Every edition must contain exactly 10 stories, in this order:

1. Science & Technology — 4 stories
2. Economy — 4 stories
3. World — 2 stories

Choose stories with clear significance and variety. Avoid padding a category with weak items merely to fill the count.

## Two reading versions

Each story has both versions, in this order:

### Ib — 7-year-old version

- Use familiar vocabulary, short sentences, and one main idea per paragraph.
- Target 75–175 words for the article body. The build script enforces this range.
- Include zero to three vocabulary cards under `#### TERM CARD`, selected according to the criteria in **Vocabulary card selection and writing rules**. Three is a maximum, not a target.
- Include exactly two comprehension questions under `#### Questions` and two corresponding answers under `#### Answers`, immediately after the questions.
- A different, simpler headline may be supplied immediately after the version heading using `<!-- title: ... -->`.

### Da — 10-year-old version

- Give a fuller explanation, including enough background to understand why the news matters.
- Use precise terms, then explain unfamiliar or technical terms in context.
- Include a `#### Source` section, a `#### TERM CARD` section, and three comprehension questions under `#### Questions`.
- Put the three corresponding answers, in the same order, under `#### Answers` immediately after the questions.
- Questions must test understanding of meaningful facts or explanations in the article. Use short, familiar wording suitable for a 7-year-old. Avoid arbitrary, trivial, ambiguous, or answerable only by guessing questions.

Both versions must describe the same underlying event accurately. The Ib version may omit detail, but it must not contradict or materially distort the Da version.

## Vocabulary card selection and writing rules

Vocabulary cards are a small, curated set of reusable subject-area terms. They are not a list of difficult words, unusual words, or words selected merely because they appear in the article.

### Selection criteria

Evaluate the Ib and Da versions independently. A term that is appropriate for one reading level is not automatically appropriate for the other.

Apply all of the following criteria:

1. **Reusable terminology within a subject area.** Prefer general concepts and terms that recur across different news stories in the same field and help readers build subject-area vocabulary. Avoid words whose usefulness is limited to understanding this one story.
2. **Appropriate difficulty for the target age.** Select terms that offer a worthwhile learning step for that reader. In particular, do not use basic everyday words that a 10-year-old is ordinarily expected to know (for example, “rain,” “cash,” or “trade” in their ordinary senses) merely to fill a card slot. Judge difficulty in context, not by spelling or word length alone.
3. **Conceptual learning value.** Prefer terms that help the child understand how the relevant field, process, system, or phenomenon works. The aim is to build the ability to understand future stories in that subject area, not merely to teach an isolated dictionary meaning.
4. **Exclude story-specific names by default.** Do not normally select people’s names, product names, company names, one-off abbreviations, or names of individual schemes, laws, and institutions. Consider an exception only when the term has become a broadly reusable concept in the field; explain and justify that exception editorially.
5. **Present in the article body.** The selected term or a valid inflected/wording variant must actually occur in the corresponding age-level article body. It must be possible to identify the relevant occurrence and associate the card with it. Do not select a term that appears only in a headline, source attribution, question, answer, or card itself.

### Number of cards and prioritization

- Select **zero to three cards per article per reading level**. Three is a maximum, not a quota.
- Prioritize the terms with the greatest subject-area reuse and conceptual learning value for the target age.
- Do not add a weak or overly basic term just to reach three cards. Two strong cards are better than three cards padded with an unsuitable choice; no card is preferable when no candidate meets the criteria.
- Avoid selecting multiple terms that teach substantially the same concept when a more useful distinct concept is available.
- Do not assume that Ib and Da must use the same terms. Choose independently based on each version's vocabulary, reading level, and learning value. They may share a term when it independently meets the criteria in both versions.

### Writing each card

A selected term must be explained as a **mini-explainer**, not a miniature dictionary entry:

- Explain the concept directly in everyday English, as if answering “What is ...?”.
- Explain what it is and what it does, how it works, or why it matters in the context of the article.
- When helpful, add one concrete example, comparison, or familiar connection.
- Use short, natural sentences. Two or three short sentences are appropriate when they make the concept clearer.
- Make the explanation understandable without rereading the article. Avoid circular definitions, unexplained technical terms, and replacing one difficult word with another.
- Keep the explanation accurate and appropriately qualified. An analogy should clarify a point without implying that two different things are literally the same.
- Do not repeat the article sentence verbatim. The card should add a step of understanding.
- Keep the selected term as the card title. The interface turns it into a child-facing question (“What is ...?”) and displays the explanation.
- When the same term is used for both age levels, explain the same underlying concept accurately, but adjust vocabulary, sentence complexity, and depth for the reader. Ib should use more familiar words and concrete examples; Da may explain more of the mechanism or background. Do not merely shorten Da by deleting sentences.

The article's selectable-word dictionary is a separate tool for looking up an individual word. Vocabulary cards should explain reusable subject-area concepts and should not duplicate a dictionary lookup.

### Article highlighting and correspondence

- Every card must correspond to at least one identifiable occurrence in that same age-level article body.
- The highlighted text must be the occurrence of the selected term, not a different word that happens to be related to the concept.
- ChatGPT must choose the first occurrence in reading order (top to bottom, then left to right) at the same time it chooses the term. Record the paragraph ID and inclusive token-index range from the indexed article body in that same decision.
- The renderer must use the saved position only. It must not search the article for the term after selection, highlight every match, or fall back to another occurrence. A source-slice mismatch is an error requiring editorial correction.
- Check inflections and legitimate wording variants carefully. Do not use broad fuzzy matching that could highlight an unrelated word.
- Review the rendered article to confirm that each card highlights the intended text. A card without a valid body occurrence, or a marker on the wrong phrase, is a content defect.

**Weak selection:** choosing “rain,” “cash,” or “trade” simply because those words appear in an article, even when they are basic vocabulary for the target reader.

**Stronger selection:** choosing a reusable concept such as “inflation,” “ecosystem,” or “renewable energy” when it is present in the article and helps explain the subject beyond that single news event.

**Weak explanation (dictionary-style):**

> **Galaxy**  
> A huge group of stars, gas and dust held together by gravity.

**Better explanation (child-facing mini-explainer):**

> **Galaxy**  
> A galaxy is a huge family of stars, gas and dust held together by gravity. Our Sun is one star in the Milky Way, so our Solar System lives inside this enormous family.

**Another example:**

> **Cold chain**  
> A cold chain is the journey that keeps food cool from the farm or factory to the shop. It may use refrigerators, cool rooms and chilled trucks so food does not get too warm along the way.

## CSS and layout constraints

- **Negative requirement: never create CSS rules dedicated to an individual article or topic.** Do not use article titles, slugs, IDs, topic-specific classes, content-specific selectors, or equivalent conditionals to alter an individual article's layout or appearance.
- Do not assign article-specific IDs/classes merely to target CSS; that is still article-specific styling even if the selector looks generic.
- Layout and visual variants must be reusable across all articles. Define shared structural/layout classes and variants in CSS; select among those shared variants in the article HTML/data.
- HTML declares semantic relationships (including which paragraph an illustration belongs to) and selects shared layout/size variants; CSS defines those variants.
- JavaScript must not infer paragraph/image relationships from adjacency or move article elements to compensate for missing HTML structure.
- When a new article needs a visual treatment, improve the shared system rather than adding an article-specific exception.

## Source format

Include publisher, publication date, and a descriptive article or paper title with its original URL. Use the same source attribution in both versions. The reader displays source titles as attribution text and removes external links from rendered story content; URLs remain in the Markdown source for editorial verification.

## Markdown structure

Use this structure for every edition:

```markdown
# DAILY ENGLISH NEWS READER

**07 December 2026**

*10 news stories for a 10-year-old English-speaking reader*

## SCIENCE & TECHNOLOGY

### 1. Story headline

#### 7-YEAR-OLD VERSION

Article body.

#### TERM CARD

**Term one**

Short definition.

**Term two**

Short definition.

**Term three**

Short definition.

#### Questions

1. A simple question about the article.
2. Another simple question about the article.

#### Answers

1. The corresponding answer.
2. The corresponding answer.

#### Source

- **Publisher:** Publisher name
- **Published:** 7 December 2026
- **Article:** [Article title](https://example.com/article)

#### 10-YEAR-OLD VERSION

Article body.

#### Source

- **Publisher:** Publisher name
- **Published:** 7 December 2026
- **Article:** [Article title](https://example.com/article)

#### TERM CARD

**Term one**

Precise definition.

**Term two**

Precise definition.

**Term three**

Precise definition.

#### Questions

1. A question about the article.
2. A question about the article.
3. A question about the article.

#### Answers

1. The corresponding answer.
2. The corresponding answer.
3. The corresponding answer.

## ECONOMY

### 5. Story headline

...

## WORLD

### 9. Story headline

...
```

The example illustrates the heading structure only. Continue story numbering across category boundaries so the full edition is numbered 1–10.

## Build-enforced structure

`python scripts/build.py` currently checks:

- A bold date in the expected day-month-year format.
- The three supported category headings and their required order.
- Exactly 10 stories, with a 4 / 4 / 2 category distribution.
- Both age-version headings in the expected order for every story.
- An Ib article body of 75–175 words. Inline HTML tags used for presentation (including vocabulary `<mark>` elements) are excluded from the word count; only reader-visible text counts.
- Exactly two Ib questions and two corresponding answers in each new edition; existing editions may retain no Ib quiz.
- The build validator currently checks structural constraints; vocabulary quality and the correspondence between the authored marker and its selected term remain editorial checks. Do not pad content with weak terms merely to reach three cards.

The script does not currently validate source completeness, Da word count, Da vocabulary count, or the number and quality of Da questions and answers. Editors must check those items manually.
