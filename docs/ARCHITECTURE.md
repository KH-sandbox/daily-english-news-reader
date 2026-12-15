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
| `topics/topics.json` | Canonical data for evergreen Topics articles, including Da/Ib content and sprite-sheet references |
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

The build script copies the template to both the root and `_site/`, writes the archive JSON to both locations, and copies both stylesheets, PWA assets, and image assets into `_site/`. Stylesheet content contributes to the Service Worker build fingerprint, so CSS changes invalidate the offline app-shell cache. Edit source files, then rebuild; do not hand-edit generated files.

## Build and data flow

1. The build script reads all Markdown files in `editions/`, ordered by descending filename.
2. It parses the date, categories, stories, and both reading versions.
3. Markdown is converted to HTML with Mistune.
4. The script creates one JSON archive containing each edition's metadata and rendered stories, including separate title, teaser, HTML, and search text for Ib and Da.
5. The browser fetches `editions.json`, selects the newest edition, and renders story cards.
6. Search traverses the editions already included in that JSON archive. It does not query the web.
7. The browser loads `topics/topics.json` for the separate Topics mode and renders the selected Da or Ib topic content. Topic search is performed locally in the loaded topic data.

The JSON story records include the story number, Da and Ib titles, teasers, rendered HTML, vocabulary counts, and normalized search text.

## Browser behavior and persistence

- Story cards use native `details` and `summary` elements.
- Source, vocabulary, and quiz sections are transformed into reader panels by the front-end enhancement code.
- The front end removes external anchors from rendered story content; source titles remain visible as attribution.
- Vocabulary terms are extracted from each version's `TERM CARD` and the first matching occurrence in the article is highlighted.
- Reading level is stored under `daily-english-news-reader.reading-level`.
- Completion state is stored under `daily-english-news-reader.completed.v2`, separately for levels `7` and `10`. The application migrates the legacy v1 completion list to Da (age 10).
- Storage is local to the browser/device. There is no cross-device synchronization.

## Illustrations

The front end maps illustrated edition dates to WebP sprite sheets explicitly in `articleIllustration()`. Each news sheet is arranged as two columns by five rows for the 10 stories. A new edition needs a matching image under `images/` and an entry in that mapping; otherwise its story cards render without an illustration.

Topics use the `sprite` field in `topics/topics.json`. An optional `spriteGrid` field declares the sheet dimensions as a string such as `"3x3"`; it is interpreted as columns × rows. When omitted, the legacy 2×2 layout is assumed, so existing topic records and assets remain compatible. Panel indices are zero-based and must be less than columns × rows. The renderer calculates the selected cell's row, column, background size, and background position from that metadata; it supports grids from 1×1 through 6×6 and rejects malformed grid declarations or out-of-range panel indices. The Generative AI Topic uses its own regular 3×3 sprite sheet with nine equal source panels, referenced by panel indices 0–8 in both reading-level variants. The ChatGPT and fireworks Topics each use a separate 2×2 sprite sheet, with panel 0 for the topic card and panels 1–3 for article illustrations. For the Generative AI Topic, each figure is structurally paired with the immediately preceding explanatory paragraph. The paragraph and figure occupy two columns at desktop and mobile widths. Dedicated row modifier classes, rather than relational :has() selectors, control both breakpoints to avoid cascade collisions. Panel 7, illustrating the central lesson to use AI as a learning partner rather than a replacement for thinking, receives a wider image column than the smaller supporting illustrations. Other topics retain adjacent paragraph/image pairing. Sprite zoom is applied through concrete background-size percentages so panel-edge gutters are cropped consistently. The same topic-specific sprite is reused for its card and all article panels, so opening a topic does not require separate image requests for each figure.

## PWA and offline behavior

The manifest enables standalone display. The service worker uses a versioned cache, refreshes the app navigation and `editions.json` from the network first, and falls back to cached copies when offline. Other same-origin assets use the cache when available.

The app shell, both stylesheets, topic images, and current archive are cached during Service Worker installation. An edition published later is not available offline on a device until the updated archive has been fetched.

## Hosting

GitHub Actions runs the build with Python 3.12 and deploys `_site/` to GitHub Pages. The workflow definition is `.github/workflows/pages.yml`.

## Dictionary lookup

The reader lets a user select a single word in an article to request a definition. The browser calls the Cloudflare Worker at `https://daily-english-dictionary.k-hara-aprl18.workers.dev/define`; the Merriam-Webster API keys remain in Worker Secrets and are never sent to the browser.

The Worker selects the dictionary from the reading level: Ib (`level=7`) uses Elementary Dictionary (`sd2`), while Da (`level=10`) uses Learner's Dictionary (`learners`). Its cache key is the normalized word alone, with separate result slots for each dictionary, so one level's result does not overwrite the other's. Positive entries are cached for 24 hours and not-found results for 15 minutes using the Cloudflare Cache API. Cache entries are scoped to Cloudflare data-center locations and are not a globally replicated dictionary database.

The browser only submits a single word explicitly selected in article text. It does not crawl articles or prefetch vocabulary. The Worker is configured independently in `worker/wrangler.jsonc`. The existing `daily-english-dictionary` Worker is connected to this repository through Cloudflare Workers Builds: production branch `main`, root directory `worker`, deploy command `npx wrangler deploy`, preview command `npx wrangler preview`, watched include path `worker/*`. Changes under `worker/*` trigger this deployment independently of GitHub Pages. The Git connection and build settings are stored in Cloudflare, not fully in the repository. See [Cloudflare Worker deployment runbook](CLOUDFLARE_WORKER.md) for the operational procedure and recovery rules.
