# Current handoff

**Snapshot date:** 2026-12-11  
**Repository:** `KH-sandbox/daily-english-news-reader`  
**Primary branch:** `main`  
**Source revision reviewed:** `dfdc4cb4bf38a05b79d980a35ec7b83a9e45bb6a`

## Current state

- Static English-news reader published through GitHub Pages.
- Latest edition in the repository at review time: **7 December 2026**.
- Each edition contains 10 stories: Science & Technology (4), Economy (4), World (2).
- Every story has a Da (age 10) and Ib (age 7) version.
- Reader features include archive selection, archive-wide search, topic filters, text-size controls, vocabulary cards, first-use term highlighting, two Ib and three Da comprehension questions per story, with revealable answers, and per-story read status.
- Reading progress is stored separately for Da and Ib on the current device.
- PWA installation and offline caching are implemented.
- Read-completion celebrations include a small effect for an individual story and a larger 20-firework effect when an edition is completed.
- The reading-level selector is a Da / Ib segmented switch.

## Source layout

- `templates/index.html`: canonical reader template and front-end behavior.
- `editions/`: dated Markdown source editions.
- `scripts/build.py`: parser, validation, and static-site build.
- `pwa/`: manifest, service worker, and icons.
- `images/`: edition illustration sprite sheets.
- `.github/workflows/pages.yml`: GitHub Pages build and deployment.

See `docs/` for the product, editorial, architecture, and operating specifications.

## Dictionary lookup

- Article readers can select a single word to open an in-page definition panel.
- The browser calls the separate Cloudflare Worker; API credentials are not embedded in the static site.
- Worker source is in `worker/src/index.js`; required Secret names are documented in `worker/README.md`.
- Ib (`level=7`) uses Elementary Dictionary (`sd2`); Da (`level=10`) uses Learner's Dictionary (`learners`).
- Cache keys use the normalized word, with separate cached results per dictionary. Positive results have a 24-hour TTL and not-found results a 15-minute TTL in Cloudflare's location-scoped Cache API.
- `worker/wrangler.jsonc` now defines the independent Worker deployment.
- Remaining one-time setup: connect the existing `daily-english-dictionary` Worker to this repository in Cloudflare Workers Builds, using `worker` as the root directory and `npx wrangler deploy` as the deploy command. Then verify both API Secrets and test the health and lookup endpoints. PokeLoom is a separate project and is not involved.

## Verification status

The 7 December 2026 edition includes two age-appropriate Ib comprehension questions and answers per story. The build validates paired Ib questions, and the reader displays the question count for either level. The GitHub Actions build and deployment workflow runs on the source changes; no browser/device test is claimed.

## Continuing work

1. Read `AGENTS.md` and the relevant documents under `docs/`.
2. Re-check the current `main` branch and working tree before editing; this snapshot is not a substitute for inspecting newer commits.
3. Follow the content or implementation workflow in `docs/OPERATIONS.md`.
4. Update this file after meaningful work. Keep only the current state and actionable unresolved work; do not turn it into a chronological discussion log.
