# Editorial and content guidelines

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
- Include exactly three useful vocabulary cards under `#### TERM CARD`.
- Include exactly two comprehension questions under `#### Questions` and two corresponding answers under `#### Answers`, immediately after the questions.
- A different, simpler headline may be supplied immediately after the version heading using `<!-- title: ... -->`.

### Da — 10-year-old version

- Give a fuller explanation, including enough background to understand why the news matters.
- Use precise terms, then explain unfamiliar or technical terms in context.
- Include a `#### Source` section, a `#### TERM CARD` section, and three comprehension questions under `#### Questions`.
- Put the three corresponding answers, in the same order, under `#### Answers` immediately after the questions.
- Questions must test understanding of meaningful facts or explanations in the article. Use short, familiar wording suitable for a 7-year-old. Avoid arbitrary, trivial, ambiguous, or answerable only by guessing questions.

Both versions must describe the same underlying event accurately. The Ib version may omit detail, but it must not contradict or materially distort the Da version.

## Vocabulary

- Choose three terms or expressions that are useful for understanding the story.
- Definitions must be accurate, concise, and appropriate to the reading level.
- Prefer terms that occur in the article and can be highlighted in context.
- Do not select words merely to satisfy a count when they add no learning value.

The reader extracts terms from the `TERM CARD` section and highlights their first occurrence in the article. If a term does not occur verbatim, the front end currently supports only a small, hard-coded alias map; do not assume arbitrary synonyms will be highlighted.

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
- An Ib article body of 75–175 words.
- Exactly two Ib questions and two corresponding answers in each new edition; existing editions may retain no Ib quiz.
- Exactly three Ib vocabulary entries.
- Exactly three Ib vocabulary entries.

The script does not currently validate source completeness, Da word count, Da vocabulary count, or the number and quality of Da questions and answers. Editors must check those items manually.
