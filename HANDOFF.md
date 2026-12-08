# Current handoff

**Snapshot date:** 2026-12-08  
**Repository:** `KH-sandbox/daily-english-news-reader`  
**Primary branch:** `main`  
**Source revision reviewed:** `643206d31fc6728c3f8a6ecdce4fd2a0a416fafb`

## Current state

- Static English-news reader published through GitHub Pages.
- Latest edition in the repository at review time: **7 December 2026**.
- Each edition contains 10 stories: Science & Technology (4), Economy (4), World (2).
- Every story has a Da (age 10) and Ib (age 7) version.
- Reader features include archive selection, archive-wide search, topic filters, text-size controls, vocabulary cards, first-use term highlighting, Da comprehension questions with revealable answers, and per-story read status.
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

## Verification status

The repository structure, current README, build script, reader template, PWA files, deployment workflow, and latest edition were inspected for this handoff. This documentation change does not modify application code or news content. No browser/device test is claimed for this documentation-only change.

## Continuing work

1. Read `AGENTS.md` and the relevant documents under `docs/`.
2. Re-check the current `main` branch and working tree before editing; this snapshot is not a substitute for inspecting newer commits.
3. Follow the content or implementation workflow in `docs/OPERATIONS.md`.
4. Update this file after meaningful work. Keep only the current state and actionable unresolved work; do not turn it into a chronological discussion log.
