# Current handoff

**Snapshot date:** 2026-12-14  
**Repository:** `KH-sandbox/daily-english-news-reader`  
**Primary branch:** `main`  
**Source revision reviewed:** `331846751f240ed6f2f08cc7bce1524f5013ac35`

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
- A separate Topics mode is implemented with three evergreen topics, Da/Ib article variants, local search, illustrations, and per-topic completion state. The new `generative-ai-helpful-tool` Topic uses `images/topic-generative-ai.webp` with `spriteGrid: "3x3"`; the two existing Topics retain the legacy 2×2 default. Topic sprite rendering supports configurable grids through optional `spriteGrid` metadata; legacy records default to 2×2 and new 3×3 sheets are supported.

## Source layout

- `templates/index.html`: canonical reader template and front-end behavior.
- `editions/`: dated Markdown source editions.
- `topics/topics.json`: source data for evergreen Topics articles and their Da/Ib variants.
- `scripts/build.py`: parser, validation, and static-site build.
- `pwa/`: manifest, service worker, and icons.
- `images/`: edition illustration sprite sheets.
- `.github/workflows/pages.yml`: GitHub Pages build and deployment.

See `docs/` for the product, editorial, architecture, and operating specifications.

## Dictionary lookup and Cloudflare deployment

- Article readers can select a single word to open an in-page definition panel.
- The browser calls the separate Cloudflare Worker; API credentials are not embedded in the static site.
- Worker source is in `worker/src/index.js`; runtime configuration is `worker/wrangler.jsonc`.
- Worker name: `daily-english-dictionary`; production endpoint: `https://daily-english-dictionary.k-hara-aprl18.workers.dev`.
- Ib (`level=7`) uses Elementary Dictionary (`sd2`); Da (`level=10`) uses Learner's Dictionary (`learners`).
- Cache keys use the normalized word, with separate cached results per dictionary. Positive results have a 24-hour TTL and not-found results a 15-minute TTL in Cloudflare's location-scoped Cache API.
- **The existing Worker is already connected to this GitHub repository through Cloudflare Workers Builds. Do not treat Cloudflare as an unconnected new service or start a new integration by default.**
- Recorded Workers Builds settings: repository `KH-sandbox/daily-english-news-reader`; production branch `main`; root directory `worker`; build command empty; deploy command `npx wrangler deploy`; preview command `npx wrangler preview`; watched include path `worker/*`.
- A commit changing `worker/*` triggers the independent Worker deployment. Static-site changes use the separate GitHub Pages workflow.
- Cloudflare Workers Builds stores the GitHub connection and build settings in Cloudflare; `worker/wrangler.jsonc` stores the runtime configuration. The latter is not a backup of the dashboard connection.
- Required Cloudflare Secrets: `MW_ELEMENTARY_API_KEY` and `MW_LEARNERS_API_KEY`. Never commit or expose their values.
- Worker root path `/` has no homepage; use `/health` or `/define`.
- Full setup, deployment, troubleshooting, and verification instructions are in `docs/CLOUDFLARE_WORKER.md`; concise service details are in `worker/README.md`.

## CSS architecture

- `templates/index.html` references `styles.css` for the shared shell/news reader/dictionary and `topics.css` for Topics mode.
- Redundant base declarations for the masthead, brand, mode switch, archive selector, level selector, and progress display were consolidated without changing their final computed values.
- `scripts/build.py` copies both stylesheets to `_site/` and includes their content hashes in the Service Worker build fingerprint.
- `pwa/sw.js` precaches both stylesheets and uses the generated app-shell fingerprint. Each Topic retains its own sprite asset: ChatGPT (2×2), Fireworks (2×2), and Generative AI (3×3). Panel 0 supplies the topic-card artwork; article figures reference only panels from that same topic's sprite. For the Generative AI article, each figure is wrapped with its immediately preceding explanatory paragraph in a two-column row at desktop and mobile widths, controlled by explicit row modifier classes to avoid CSS cascade collisions. Images therefore remain alongside their own paragraph rather than appearing below it or beside the following paragraph. Panel 7 (AI as a learning partner, not a replacement for thinking) has a wider image column; other panels are supporting illustrations. Other topics retain adjacent paragraph/image pairing. Sprite zoom is expressed as concrete percentages to crop panel-edge gutters. This reuses one image request per topic rather than loading one image per figure.

## Verification status

The 7 December 2026 edition includes two age-appropriate Ib comprehension questions and answers per story. The build validates paired Ib questions, and the reader displays the question count for either level. The Worker unit-test workflow passed (9 tests). The production live smoke-test workflow passed (3 tests: health, Ib lookup, Da lookup) on 11 December 2026. This is historical evidence, not proof of the live state at the time of a future conversation. No interactive browser/device test of word selection in the published PWA has been performed yet.

## Continuing work

1. Read `AGENTS.md`, `README.md`, and the relevant documents under `docs/`.
2. Re-check the current `main` branch and working tree before editing; this snapshot is not a substitute for inspecting newer commits.
3. The new Generative AI Topic is registered in `topics/topics.json` with nine 3×3 panels in both Da and Ib variants. Preserve the legacy 2×2 defaults on the two existing Topics.
4. Follow the content or implementation workflow in `docs/OPERATIONS.md`.
5. Update this file after meaningful work. Keep only the current state and actionable unresolved work; do not turn it into a chronological discussion log.
