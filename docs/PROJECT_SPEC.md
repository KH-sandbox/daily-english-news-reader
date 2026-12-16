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
- View up to three curated vocabulary cards per story and first-occurrence highlighting for each selected term. Card selection follows `docs/CONTENT_GUIDELINES.md`: reusable subject-area terminology, age-appropriate difficulty, conceptual learning value, exclusion of story-specific names by default, and a matching occurrence in the corresponding article body. Ib and Da are evaluated independently; fewer than three cards are valid when fewer terms meet the criteria.
- In Da, show three comprehension questions per story and reveal each answer on tap.
- In Ib, show two age-appropriate comprehension questions per story and reveal each answer on tap.
- Mark a story as read or unread and view edition progress.
- Keep reading progress separate for Da and Ib.
- Select a word in an article to request a definition from the separate dictionary service: Ib uses Merriam-Webster Elementary Dictionary; Da uses Merriam-Webster Learner's Dictionary.

## Persistence and access

Reading level and completion state are stored in browser local storage on the current device. They are not account-based and do not synchronize between devices.

The site is a public static website. Search-engine exclusion directives reduce discoverability but do not restrict access.

## Content lifecycle

The application does not research, write, or publish news automatically. A new edition is added as a reviewed Markdown file, validated by the build script, and deployed through the repository's GitHub Pages workflow.
