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

## Reader functionality

- Open and close individual story cards.
- Switch between Da and Ib.
- Search story titles and article text across the complete local archive.
- Filter stories by category.
- Increase or decrease article text size.
- View vocabulary cards and first-occurrence key-term highlighting.
- In Da, show three comprehension questions per story and reveal each answer on tap.
- In Ib, show two age-appropriate comprehension questions per story and reveal each answer on tap.
- Mark a story as read or unread and view edition progress.
- Keep reading progress separate for Da and Ib.

## Persistence and access

Reading level and completion state are stored in browser local storage on the current device. They are not account-based and do not synchronize between devices.

The site is a public static website. Search-engine exclusion directives reduce discoverability but do not restrict access.

## Content lifecycle

The application does not research, write, or publish news automatically. A new edition is added as a reviewed Markdown file, validated by the build script, and deployed through the repository's GitHub Pages workflow.
