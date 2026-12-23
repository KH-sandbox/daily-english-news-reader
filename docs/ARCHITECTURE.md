# Architecture

## Overview

The project is a static website. The browser renders the reader using HTML, CSS, and vanilla JavaScript. Python converts Markdown editions into JSON and assembles the deployable site. There is no application server or runtime content-generation service.

## Source files and generated files

| Path | Role |
|---|---|
| `templates/index.html` | Canonical HTML and browser-side JavaScript template |
| `styles.css` | Shared shell, news reader, and dictionary presentation |
| `topics.css` | Topics landing page, article layout, illustrations, and responsive presentation |
| `editions/*.md` | Canonical source for each dated news edition |
| `topics/topics.json` | Canonical Da/Ib article HTML, metadata, and sprite-sheet references for evergreen Topics |
| `topics/vocabulary.json` | ChatGPT-authored vocabulary terms, definitions, source hashes, and first-occurrence token positions for every Topic and reading level |
| `scripts/build.py` | Markdown parser, structural validation, JSON generation, and site assembly |
| `requirements.txt` | Pinned Python build dependency |
| `pwa/manifest.webmanifest` | PWA metadata |
| `pwa/sw.js` | Service worker and cache policy |
| `pwa/icons/` | PWA icons |
| `pwa/apple-touch-icon.png` | iOS home-screen icon |
| `images/` | Edition illustration sprite sheets |
| `index.html` | Generated copy of the template at repository root |
| `editions.json` | Generated archive data at repository root |
| `_site/` | Complete generated deployment directory |

The build script copies the template to both the root and `_site/`, writes the archive JSON to both locations, and copies both stylesheets, PWA assets, and image assets into `_site/`. Stylesheet content and every file under `images/` contribute to the Service Worker build fingerprint, so CSS and illustration changes invalidate the versioned cache. Every SVG image is parsed as XML during the build; malformed XML fails the build rather than being deployed as a browser-undecodable asset. Edit source files, then rebuild; do not hand-edit generated files.

## Build and data flow

1. The build script reads all Markdown files in `editions/`, ordered by descending filename.
2. It parses the date, categories, stories, and both reading versions.
3. Markdown is converted to HTML with Mistune. `scripts/content_rendering.py` restores only balanced positional key-term mark wrappers; all unrelated raw HTML remains escaped, and an unclosed positional marker fails the build.
4. The script creates one JSON archive containing each edition's metadata and rendered stories, including separate title, teaser, HTML, and search text for Ib and Da.
5. The browser fetches `editions.json`, selects the newest edition, and renders story cards.
6. Search traverses the editions already included in that JSON archive. It does not query the web.
7. The build validates `topics/vocabulary.json` against the visible text extracted from each Topic HTML body, maps saved token positions to original HTML offsets, inserts positional `<mark>` elements, and replaces legacy word-card sections with normalized vocabulary markup.
8. The browser loads the generated `topics.json` for the separate Topics mode and renders the selected Da or Ib topic content. Topic search is performed locally in the loaded topic data.

The JSON story records include the story number, Da and Ib titles, teasers, rendered HTML, vocabulary counts, and normalized search text.

## Header information architecture

- The header is divided into a shared identity/navigation tier and a control tier.
- The shared primary row contains the News/Topics mode switch and global actions (update check and search/menu).
- The secondary row contains the News-only archive selector, the shared Da/Ib reading-style selector, and the shared reading-progress indicator. Switching to Topics hides only the archive selector; it does not relocate or remove the shared controls.
- At tablet and phone widths, the same hierarchy is retained and reflows into rows rather than allowing the mode switch, actions, archive, reading level, and progress to compete in one compressed grid.
- When Topics is active, the archive selector is hidden and the shared reading-style and progress controls are rebalanced across the available width.

## Browser behavior and persistence

- Story cards use native `details` and `summary` elements.
- Source, vocabulary, and quiz sections are transformed into reader panels by the front-end enhancement code.
- External source anchors are removed from rendered story content; source titles remain visible as attribution.
- News vocabulary markers are authored and inserted by the deterministic saved-position pipeline. The browser retains the pre-rendered `<mark class="key-term">` elements and does not search for terms or reconstruct news highlights from TERM CARD labels.
- News and Topics use the same vocabulary validator and marker renderer. News permits zero to three cards; Topics requires six to eight cards when worthwhile concepts qualify. The Topics HTML adapter maps visible text positions back to original HTML offsets, preserving inline markup. Both modes retain pre-rendered `<mark class="key-term">` elements; the browser performs no vocabulary text search.
- Reading level is stored under `daily-english-news-reader.reading-level`.
- Completion state is stored under `daily-english-news-reader.completed.v2`, separately for levels `7` and `10`. The application migrates the legacy v1 completion list to Da (age 10).
- Storage is local to the browser/device. There is no cross-device synchronization.

## Illustrations and Topic article layout

- News-story illustrations are selected by edition date in articleIllustration(); each edition sprite declares its own column/row geometry. The 25 November and 7 December sprites use 2×5 grids; the 16 December and 23 December SVG sprites use 5×2 grids. All ten source panels remain 16:9 and the shared rendered frame remains 16:9.
- Topic illustrations use each topic's own sprite asset and optional spriteGrid metadata. The grid is columns × rows, panel indices are zero-based, and the renderer validates dimensions and indices. Each topic uses its own sprite; do not combine images from different topics.
- Each figure is paired explicitly with its intended paragraph in the canonical Topic HTML through a `div.topic-media-pair` wrapper. `data-layout` records the authored reading order (`text-left`, `image-left`, or `standalone`); `data-image-size` selects a shared `small`, `medium`, or `large` image-width variant. The build rejects missing or malformed pairs.
- Topic article figures use a bounded editorial CSS Grid. Each authored media pair places its paragraph and figure in one predictable row; `text-left` places copy left and image right, `image-left` reverses the columns, and `standalone` centers a figure without a text column. Image tracks use `clamp()` with percentage-based sizing and explicit minimum/maximum bounds, so the illustration scales with the article column rather than remaining at a fixed pixel width. At phone widths (600px and below), paired copy and figure stack in reading order to preserve a readable text measure. No floats or float-clearing rules are used.
- Visible figures precede their paired paragraph in the authored HTML to preserve the established source and vocabulary-indexing order; CSS Grid controls their visual columns without changing the DOM order. The Topic vocabulary indexer defers figure-caption text only for pairs whose original reading order placed copy first; figure-first pairs retain caption-first order. This preserves the established logical reading order, paragraph IDs, body hashes, and vocabulary anchors.
- **CSS prohibition:** no CSS rule may be dedicated to one article or topic. Do not use article/topic slugs, IDs, article-specific classes, content-specific selectors, or equivalent JavaScript branches to style or lay out an individual article. This includes assigning an ID solely to target CSS.
- Reusable layout variants belong to the shared design system. HTML explicitly expresses each paragraph/illustration relationship and selects shared layout and image-size variants. CSS defines those variants once for all articles.
- JavaScript validates and renders the authored structure; it does not guess figure/paragraph relationships from DOM adjacency or relocate figures after rendering.
- Sprite zoom/cropping must be shared and derived from sprite-grid metadata, not article identity.
- Layout and image-size variants are shared across all Topics; article-specific selectors and conditional styling remain prohibited.
- Topic illustrations show only the most useful explanatory sections: two visible figures for each ChatGPT and fireworks variant, and four for each Generative AI variant (16 visible figures across six variants). Lower-priority figures are visually suppressed without deleting their source text/captions, preserving the saved vocabulary body hashes and exact anchors. All visible pairs use the shared paragraph-left / image-right layout.

## PWA and offline behavior

The manifest enables standalone display. The service worker uses a versioned cache, refreshes app navigation, `editions.json`, and image assets from the network first, and falls back to cached copies when offline. Other same-origin assets use the cache when available. Image assets are network-first so a newly deployed sprite is not hidden by an older cache entry; successful network responses replace the cached copy. The cache version is v12 as of 23 December 2026. The build fingerprint includes all image assets, including lazily fetched news sprites.

The app shell, both stylesheets, topic images, and current archive are cached during Service Worker installation. An edition published later is not available offline on a device until the updated archive has been fetched.

## Hosting

GitHub Actions runs the build with Python 3.12 and deploys `_site/` to GitHub Pages. The workflow definition is `.github/workflows/pages.yml`.

## Dictionary lookup

The reader lets a user select a single word in an article to request a definition. The browser calls the Cloudflare Worker at `https://daily-english-dictionary.k-hara-aprl18.workers.dev/define`; the Merriam-Webster API keys remain in Worker Secrets and are never sent to the browser.

The Worker selects the dictionary from the reading level: Ib (`level=7`) uses Elementary Dictionary (`sd2`), while Da (`level=10`) uses Learner's Dictionary (`learners`). Its cache key is the normalized word alone, with separate result slots for each dictionary, so one level's result does not overwrite the other's. Positive entries are cached for 24 hours and not-found results for 15 minutes using the Cloudflare Cache API. Cache entries are scoped to Cloudflare data-center locations and are not a globally replicated dictionary database.

The browser only submits a single word explicitly selected in article text. It does not crawl articles or prefetch vocabulary. The Worker is configured independently in `worker/wrangler.jsonc`. The existing `daily-english-dictionary` Worker is connected to this repository through Cloudflare Workers Builds: production branch `main`, root directory `worker`, deploy command `npx wrangler deploy`, preview command `npx wrangler preview`, watched include path `worker/*`. Changes under `worker/*` trigger this deployment independently of GitHub Pages. The Git connection and build settings are stored in Cloudflare, not fully in the repository. See [Cloudflare Worker deployment runbook](CLOUDFLARE_WORKER.md) for the operational procedure and recovery rules.

- The fireworks topic uses one PNG 2×2 sprite sheet. Each of its four panels is assigned to a distinct explanatory section in both reading levels; the cover thumbnail reuses the launch panel. The article figures use the small size to keep generated illustrations subordinate to the explanatory text.
