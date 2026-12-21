# Agent instructions

Before changing this repository:

1. Read `README.md`, `docs/DEVELOPMENT_RULES.md`, and the relevant domain documents in `docs/`. The development rules document owns the decision hierarchy, cross-cutting constraints, and release gates.
2. Inspect the current implementation. Treat source files as authoritative when documentation and code disagree; resolve the discrepancy by updating the documentation.
3. For news content, follow `docs/CONTENT_GUIDELINES.md` and `docs/VOCABULARY_PIPELINE.md`. ChatGPT is the editorial author: it researches and selects stories, writes both age versions, independently selects vocabulary for Ib and Da, chooses each term's exact first-occurrence location in the same decision, and writes every vocabulary explanation. Do not delegate editorial decisions or card writing to a separate model/API. Scripts may validate, locate by supplied indices, and render authored material; they do not make editorial choices. For code and release work, follow `docs/ARCHITECTURE.md` and `docs/OPERATIONS.md`.
4. Before changing or deploying the dictionary Worker, read `docs/CLOUDFLARE_WORKER.md` and `worker/README.md`. The existing Worker already has a Cloudflare Workers Builds connection; do not assume a new Cloudflare integration is needed.

## Source-of-truth rules

- `templates/index.html` is the source template for the generated site page. Do not make an isolated edit to the generated root `index.html`.
- `editions/*.md` are the source news editions. `editions.json` is generated; do not edit it manually.
- `scripts/build.py` defines the current edition parser and build-time validation.
- `pwa/` contains the PWA manifest, service worker, and app icons.
- `images/` contains edition illustration assets.
- `_site/` is build output.
- `worker/wrangler.jsonc` defines the Worker runtime/deployment identity; Cloudflare Workers Builds connection and CI settings are stored in Cloudflare and are not fully represented in this repository.

## CSS and layout constraints

Follow the binding CSS and semantic-layout rules in `docs/DEVELOPMENT_RULES.md`. Topic illustration/paragraph relationships must be authored explicitly in `topics/topics.json` with `topic-media-pair` wrappers. Do not reintroduce runtime adjacency inference or element relocation.

## Change discipline

- Follow the decision hierarchy, hard constraints, defaults, and release gates in `docs/DEVELOPMENT_RULES.md`.
- Make the smallest complete change that satisfies the task; preserve existing behavior unless the requested change requires otherwise.
- Update the document that owns any changed requirement or procedure, and keep `HANDOFF.md` current with verified state and actionable next work.
- Review documentation against source, tests, and workflows after roughly three substantive commits, or sooner when a contradiction is found.
- Do not add speculative requirements, abandoned alternatives, or dependencies without a concrete need.

## Verification and commits

1. Run `python scripts/build.py` after changes to templates, build logic, editions, or assets.
2. Review generated output and run a local preview when user-visible behavior changes.
3. Inspect the complete diff for correctness, unintended generated changes, duplicated documentation, stale statements, and unrelated files.
4. Distinguish checks actually run from checks inferred by code review. Never claim browser or device testing that was not performed.
5. Follow the applicable release gates in `docs/DEVELOPMENT_RULES.md`; commit only after reviewing the diff and verification results.
