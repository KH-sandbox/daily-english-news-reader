# Current handoff

**Snapshot date:** 2026-12-16  
**Repository:** `KH-sandbox/daily-english-news-reader`  
**Primary branch:** `main`  
**Source revision reviewed:** `a88702970f0a9700fd2e40de1da41997bc600f64`

## Current state

- Static English-news reader published through GitHub Pages.
- Latest edition in the repository at review time: **7 December 2026**.
- Each edition contains 10 stories: Science & Technology (4), Economy (4), World (2).
- Every story has a Da (age 10) and Ib (age 7) version.
- Reader features include archive selection, archive-wide search, topic filters, text-size controls, vocabulary cards, shared paragraph-scoped vocabulary highlighting across inline nodes for news and Topics, two Ib and three Da comprehension questions per story, with revealable answers, and per-story read status.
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

## CSS architecture and constraints

- styles.css contains shared shell/news-reader/dictionary styles; topics.css contains shared Topics page/article styles.
- **Prohibited:** CSS dedicated to an individual article or topic. No article/topic slug, ID, article-specific class, content-specific selector, or equivalent conditional may control an individual article's layout or appearance. Do not introduce article IDs merely as CSS hooks.
- Shared HTML structure must declare paragraph/illustration relationships and select reusable layout and image-size variants. CSS defines those variants centrally. JavaScript must not infer pairings from adjacency or move figures to repair markup.
- The current source still uses runtime adjacency pairing (topic-figure-row). HTML-authored pairing/size/side is the agreed target but is not yet implemented. Do not report it as deployed.

## Vocabulary highlighting revision (16 December 2026)\n\n- News and Topics now share a paragraph-scoped text-range matcher that can match phrases split across inline markup. It excludes vocabulary, quiz, and source panels and applies at most one marker per selected vocabulary item.\n- Topic and news highlights use the same matching engine; their visual classes remain separate. Ordinary editorial emphasis no longer uses the same yellow fill as vocabulary markers, and source-panel `<mark>` elements are visually neutralized.\n- Explicit aliases are centralized in `termAliases`; add only genuine wording variants. Content-level term-to-body correspondence still requires editorial validation and is not guaranteed by the browser matcher alone.\n\n## Vocabulary pipeline (16 December 2026)

- Article writing and vocabulary work are separate. The article body is finalized first; vocabulary processing does not rewrite it.
- `scripts/vocabulary_pipeline.py` provides separate `select`, `cards`, and `render` commands. Run independently for Ib and Da.
- Selection returns zero to three terms using the editorial criteria. The model supplies an exact body `surface_form`, not offsets.
- Python calculates all exact occurrence offsets and records them in a SHA-256-bound selection manifest. Missing matches, overlapping spans, stale article hashes, or stale offsets fail closed.
- Card generation consumes the frozen selection and must return exactly one card per selected term; it cannot reselect.
- Render marks every verified occurrence with `<mark class="key-term">` and appends the corresponding card section. The existing browser highlighter skips those explicit markers, avoiding duplicate highlights.
- The static build validator now accepts zero to three cards for both age levels.
- API calls are editorial-time only and require `OPENAI_API_KEY`; no API call is made by the website or static build.
- **Current limitation:** the tool accepts one article body per invocation. Editors still extract the age-specific body, insert the rendered fragment into the edition Markdown, and review it. Full-edition splitting/batch processing and end-to-end automated application remain future work.
- Documentation: `docs/VOCABULARY_PIPELINE.md`.

## Verification status

The 7 December 2026 edition includes two age-appropriate Ib comprehension questions and answers per story. The build validates paired Ib questions, and the reader displays the question count for either level. The Worker unit-test workflow passed (9 tests). The production live smoke-test workflow passed (3 tests: health, Ib lookup, Da lookup) on 11 December 2026. This is historical evidence, not proof of the live state at the time of a future conversation. No interactive browser/device test of word selection in the published PWA has been performed yet.

## Continuing work

1. Read `AGENTS.md`, `README.md`, and the relevant documents under `docs/`.
2. Re-check the current `main` branch and working tree before editing; this snapshot is not a substitute for inspecting newer commits.
3. The new Generative AI Topic is registered in `topics/topics.json` with nine 3×3 panels in both Da and Ib variants. Preserve the legacy 2×2 defaults on the two existing Topics.
4. Follow the content or implementation workflow in `docs/OPERATIONS.md`.
5. Update this file after meaningful work. Keep only the current state and actionable unresolved work; do not turn it into a chronological discussion log.
