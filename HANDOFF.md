# Current handoff

**Snapshot date:** 2026-12-21  
**Repository:** KH-sandbox/daily-english-news-reader  
**Branch:** main  
**Revision reviewed:** 1977ba388a9d624a98962b3cae8e471ece11b012

## Current product state

- Static English-news reader published through GitHub Pages.
- Latest dated edition currently in the repository: 16 December 2026.
- Each edition has 10 stories: Science & Technology (4), Economy (4), World (2).
- Each story has Ib (age 7) and Da (age 10) reading versions.
- Features include archive selection/search, topic filters, text-size controls, vocabulary cards, comprehension questions with revealable answers, per-story read status, and local reading progress by level.
- PWA installation and offline caching are implemented. Newly published archive data must be fetched online before it is available offline.
- Topics is a separate evergreen-content mode with three topic records, Da/Ib variants, local search, illustrations, and completion state.
- Dictionary lookup uses the separate Cloudflare Worker described in docs/CLOUDFLARE_WORKER.md.

## Canonical source map

- templates/index.html: canonical reader template and browser behavior.
- styles.css, topics.css: shared styles.
- editions/*.md: dated edition sources.
- topics/topics.json: Topics source.
- scripts/build.py: parser, structural validation, and static-site build.
- scripts/vocabulary_pipeline.py: deterministic saved-position vocabulary preparation, validation, and rendering.
- tests/fixtures/*-story.md and *-editorial.json: source fixtures and editorial anchor data.
- pwa/: manifest, service worker, and icons.
- images/: edition and topic illustration assets.
- Root index.html, editions.json, and _site/ are generated. Do not edit them as canonical sources.

## Binding constraints

Read AGENTS.md, docs/DEVELOPMENT_RULES.md, and the relevant domain documents before implementation. In particular:

- No article/topic-specific CSS or equivalent conditional styling.
- News vocabulary markers must use saved first-occurrence positions; no browser-side text search or renderer fallback.
- ChatGPT authors story content, vocabulary choices, anchor positions, explanations, questions, and answers. Scripts validate and render; they do not make editorial decisions.
- Ib and Da vocabulary are selected independently, zero to three cards each. Three is an aim only when three useful concepts qualify.
- Never expose or commit dictionary API secrets.
- A historical multi-story migration is performed one story per commit/deployment, with successful tests, build, and Pages deployment verified before the next story.
- Distinguish actual tests/deployments from manual browser/device checks.

## Historical vocabulary migration status

The approved historical scope is 40 stories across the 16 December, 7 December, 25 November, and 27 September 2026 editions, plus three Topics articles as a separate scope.

| Edition | Migrated | Remaining |
|---|---:|---:|
| 16 December 2026 | 10 / 10 | 0 |
| 7 December 2026 | 10 / 10 | 0 |
| 25 November 2026 | 5 / 10 | 5 |
| 27 September 2026 | 0 / 10 | 10 |
| **Total** | **25 / 40** | **15** |

The 25 November story 5, “Australia's Monthly Inflation Measure Rises to 4.9%”, has been migrated. Ib has three cards/markers; Da has two. Its fixture/editorial pair is tests/fixtures/australia-inflation-story.md and tests/fixtures/australia-inflation-editorial.json. The E2E test checks body hashes, exact first occurrences, marker/card parity, preserved sections, and byte-for-byte renderer parity.

**Next story:** 25 November story 6, “Prices for Services in Japan Rise at Their Fastest Rate Since 1990”.

For each next story: research and review the content; prepare a plain-text fixture and editorial JSON; update the edition from deterministic saved positions; add or update its E2E regression test; run the relevant tests and build; commit and deploy that story independently; verify both Pages build and deploy jobs before proceeding.

Topics migration remains a separate follow-on scope. Its legacy text-search highlighting is intentionally separate from news-story saved-position markers.

## Known implementation limitation

Illustration-to-paragraph pairing still uses the older runtime adjacency enhancement (topic-figure-row). HTML-authored semantic pairing and shared size/side variants are the target architecture, not current deployed behavior. Do not claim otherwise until implementation and deployment are verified.

## Verification evidence

The 25 November story 5 migration was deployed from commit f9c9a3d16b3261c0b176ad56a02520fafea577a1. Python tests, vocabulary pipeline tests, website build, and Pages deployment passed in runs:

- Python tests: https://github.com/KH-sandbox/daily-english-news-reader/actions/runs/50284540136
- Vocabulary pipeline tests: https://github.com/KH-sandbox/daily-english-news-reader/actions/runs/50284540020
- Build and deploy: https://github.com/KH-sandbox/daily-english-news-reader/actions/runs/50284540004

No manual Safari/iOS visual inspection is claimed for this migration.

## Documentation map

- PROJECT_SPEC.md: stable product behavior.
- DEVELOPMENT_RULES.md: cross-cutting constraints and decision criteria.
- CONTENT_GUIDELINES.md: news research and child-facing editorial rules.
- VOCABULARY_PIPELINE.md: vocabulary selection, saved positions, and renderer contract.
- ARCHITECTURE.md: current system structure and data flow.
- OPERATIONS.md: local development, tests, commit/deploy and Pages release process.
- CLOUDFLARE_WORKER.md: Worker deployment and recovery.
- This file: current handoff and actionable queue.
