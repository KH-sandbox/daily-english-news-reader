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

## Curiosity cards (formerly TERM CARD)

The three cards in each story are not miniature dictionary entries. They are short, friendly explanations for a child who has just read an unfamiliar word and is thinking, “What is that?”

Keep the existing `#### TERM CARD` source heading for the content parser, but write each entry as a **mini-explainer**:

- Choose three important words or ideas that unlock the story. Prefer concepts the child needs in order to understand what happened, rather than merely unusual words.
- Start with the child's likely question: explain the idea directly in everyday English, as if answering “What is ...?”.
- Explain what it is **and what it does / why it matters here**. When helpful, add one concrete example, comparison, or familiar connection.
- Use short, natural sentences. A card may use two or three short sentences when that makes the idea clearer; do not compress everything into a dictionary-style fragment.
- Make the explanation understandable without rereading the article. Avoid circular definitions, unexplained technical terms, and simply replacing one difficult word with another.
- Keep the explanation accurate and appropriately qualified. Analogies should clarify one point, not imply that two different things are literally the same.
- Do not repeat the article sentence verbatim. The card should add a small step of understanding.
- Keep the key word as the card title. The interface turns it into a child-facing question (“What is ...?”) and shows the explanation underneath.
- Da and Ib cards should explain the same underlying idea, but Ib should use more familiar words and simpler examples. Do not merely shorten Da by deleting details.

**Weak (dictionary-style):**

> **Galaxy**  
> A huge group of stars, gas and dust held together by gravity.

**Better (child-facing mini-explainer):**

> **Galaxy**  
> A galaxy is a huge family of stars, gas and dust held together by gravity. Our Sun is one star in the Milky Way, so our Solar System lives inside this enormous family.

**Another example:**

> **Cold chain**  
> A cold chain is the journey that keeps food cool from the farm or factory to the shop. It may use refrigerators, cool rooms and chilled trucks so food does not get too warm along the way.

The article's selectable-word dictionary remains a separate tool for looking up an individual word. Curiosity cards should answer the bigger question behind the word, not duplicate the dictionary.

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
- An Ib article body of 75–175 words.
- Exactly two Ib questions and two corresponding answers in each new edition; existing editions may retain no Ib quiz.
- Exactly three Ib vocabulary entries.
- Exactly three Ib vocabulary entries.

The script does not currently validate source completeness, Da word count, Da vocabulary count, or the number and quality of Da questions and answers. Editors must check those items manually.
