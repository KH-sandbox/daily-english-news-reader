# Daily English News Reader

A static, responsive English-news reader for children, with two reading levels: **Da** (age 10) and **Ib** (age 7).

## Features

- Date-based editions with 10 stories each, grouped into Science & Technology (4), Economy (4), and World (2).
- A separate Topics mode for evergreen explainers, with Da and Ib versions, topic search, illustrations, and per-topic reading completion.
- Da and simplified Ib versions of every story.
- Child-friendly curiosity cards that answer “What is ...?” with a simple explanation, first-use key-term highlighting, and expandable comprehension answers in both levels (two in Ib and three in Da).
- A separate selectable-word dictionary for quick individual word lookups.
- Select a word in an article to look it up: Ib uses Merriam-Webster Elementary Dictionary; Da uses Merriam-Webster Learner’s Dictionary.
- Search across all published editions, topic filters, and adjustable reading text.
- Per-story completion and separate progress for each reading level, saved on the current device.
- Installable PWA with offline access to editions already downloaded.
- Responsive layout and reduced-motion support.

## Dictionary service

The word-lookup backend is a separate Cloudflare Worker connected to this repository through Cloudflare Workers Builds. Changes under `worker/` are deployed automatically; the static GitHub Pages workflow remains independent. This existing connection should be reused rather than recreated by default.

- Worker: `daily-english-dictionary`
- Deployment root: `worker/`
- Production endpoint: `https://daily-english-dictionary.k-hara-aprl18.workers.dev`

See [worker/README.md](worker/README.md) for service details and [docs/CLOUDFLARE_WORKER.md](docs/CLOUDFLARE_WORKER.md) for the complete connection, deployment, troubleshooting, and verification runbook.

## Tests

Run the Worker unit tests with `npm run test:worker`. GitHub Actions runs them when Worker source or its tests change. A separate live smoke-test workflow verifies the production Worker health endpoint and both dictionary routes.

## Project documentation

- [Agent instructions](AGENTS.md)
- [Project specification](docs/PROJECT_SPEC.md)
- [Development constraints and decision criteria](docs/DEVELOPMENT_RULES.md)
- [Editorial guidelines](docs/CONTENT_GUIDELINES.md)
- [Vocabulary selection and card-generation pipeline](docs/VOCABULARY_PIPELINE.md)
- [Architecture](docs/ARCHITECTURE.md)
- [Development and publishing](docs/OPERATIONS.md)
- [Cloudflare Worker deployment runbook](docs/CLOUDFLARE_WORKER.md)
- [Current handoff](HANDOFF.md)

## Local development

Requires Python 3.12 or newer.

```bash
python -m pip install -r requirements.txt
python scripts/build.py
cd _site
python -m http.server 8000
```

Open http://localhost:8000/.

The build reads Markdown files in `editions/`, generates `editions.json`, and assembles the static site in `_site/`. It also refreshes the generated root-level `index.html` and `editions.json`.

## Add an edition

1. Create `editions/YYYY-MM-DD.md` using the structure and rules in [CONTENT_GUIDELINES.md](docs/CONTENT_GUIDELINES.md).
2. Run `python scripts/build.py` and resolve every validation error.
3. Review both reading levels, sources, dates, questions, answers, and the generated site.
4. Commit the edition and generated files to `main`.

GitHub Actions builds and deploys the site when a push changes a path watched by `.github/workflows/pages.yml`. The workflow can also be started manually from the Actions tab.

## Published site and privacy

The site is published at https://kh-sandbox.github.io/daily-english-news-reader/.

The site sends `noindex, nofollow` directives to search engines. It is still publicly accessible to anyone with the URL; these directives are not authentication or access control.

On iPhone or iPad, open the site in Safari and choose **Share → Add to Home Screen**. The app caches the currently published archive after a successful online load. A newly published edition must be downloaded while online before it is available offline.
