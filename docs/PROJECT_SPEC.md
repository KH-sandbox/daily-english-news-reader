# Project specification

## Purpose

Provide a simple, child-friendly way to read current news in English, learn useful vocabulary, and check comprehension. Editions are curated and reviewed before publication.

## Readers and reading levels

The reader provides two versions of each story:

- **Da** — the age-10 version. This is the fuller version and the default reading level.
- **Ib** — the age-7 version. This uses simpler language, shorter explanations, and a separately editable title where needed.

Both versions cover the same event and retain source attribution.

## Edition structure

Each edition contains exactly 10 stories in this order:

| Category | Stories |
|---|---:|
| Science & Technology | 4 |
| Economy | 4 |
| World | 2 |

The archive selector opens the newest edition by default and retains earlier editions.

## Topics

A separate Topics mode presents evergreen explainers rather than dated news. Topic data is maintained in `topics/topics.json`; each topic has Da and Ib titles, teasers, and article HTML, plus a category, reading time, and optional sprite-sheet image. Readers can search topics, open a topic card, and mark a topic as read. Topic completion is stored separately from news-story completion and separately by reading level on the current device.

## Reader functionality

- Open and close individual story cards.
- Switch between Da and Ib.
- Search story titles and article text across the complete local archive.
- Filter stories by category.
- Increase or decrease article text size.
- View up to three curated vocabulary cards per story and first-occurrence highlighting for each selected term. ChatGPT is responsible for selecting terms and authoring explanations; Ib and Da are evaluated independently. Each selected term is anchored to its first occurrence in the corresponding article body as part of the same editorial decision. The static pipeline validates and renders the supplied positions; it does not select vocabulary or generate definitions.
- In Da, show three comprehension questions per story and reveal each answer on tap.
- In Ib, show two age-appropriate comprehension questions per story and reveal each answer on tap.
- Mark a story as read or unread and view edition progress.
- Keep reading progress separate for Da and Ib.
- Select a word in an article to request a definition from the separate dictionary service: Ib uses Merriam-Webster Elementary Dictionary; Da uses Merriam-Webster Learner's Dictionary.

## Persistence and access

Reading level and completion state are stored in browser local storage on the current device. They are not account-based and do not synchronize between devices.

The site is a public static website. Search-engine exclusion directives reduce discoverability but do not restrict access.

## Content lifecycle

ChatGPT performs the editorial work for each edition: it researches and selects timely stories, verifies sources and facts, writes the Da and Ib versions, selects and explains vocabulary independently for each level, and prepares questions and answers. The user reviews the resulting content. A new edition is stored as Markdown, validated by the build script, and deployed through the repository's GitHub Pages workflow. No separate LLM/API is used to make editorial selections or generate vocabulary cards.


## Governing constraints

Cross-cutting implementation constraints, decision hierarchy, and release gates are defined in [DEVELOPMENT_RULES.md](DEVELOPMENT_RULES.md). Editorial requirements are defined in [CONTENT_GUIDELINES.md](CONTENT_GUIDELINES.md), and the deterministic vocabulary contract is defined in [VOCABULARY_PIPELINE.md](VOCABULARY_PIPELINE.md).
