# Agent instructions

Before changing this repository:

1. Read `README.md` and the relevant documents in `docs/`.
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

- **Negative requirement: never create CSS rules dedicated to an individual article or topic.** Do not use article titles, slugs, IDs, topic-specific classes, content-specific selectors, or equivalent conditionals to alter an individual article's layout or appearance.
- Do not assign article-specific IDs/classes merely to target CSS; that is still article-specific styling even if the selector looks generic.
- Layout and visual variants must be reusable across all articles. Define shared structural/layout classes and variants in CSS; select among those shared variants in the article HTML/data.
- HTML declares semantic relationships (including which paragraph an illustration belongs to) and selects shared layout/size variants; CSS defines those variants.
- JavaScript must not infer paragraph/image relationships from adjacency or move article elements to compensate for missing HTML structure.
- When a new article needs a visual treatment, improve the shared system rather than adding an article-specific exception.

## Change discipline

- Make the smallest complete change that satisfies the task.
- Preserve existing behavior unless the requested change requires otherwise.
- Update the relevant documentation when product behavior, content rules, architecture, or operating procedures change.
- **Documentation review cadence:** after every three commits (approximately), review the relevant project documents against the current code, content, and workflow. Correct stale or contradictory guidance, update `HANDOFF.md`, and commit the documentation review. Do not wait for a feature request to notice documentation drift.
- Keep `HANDOFF.md` current after meaningful work: record the resulting state and actionable unresolved work, not a chronological discussion.
- Do not add speculative requirements, abandoned alternatives, or explanations of things the project does not use.
- Do not add dependencies without a concrete need.

## Verification and commits

1. Run `python scripts/build.py` after changes to templates, build logic, editions, or assets.
2. Review the generated output and run the local preview when the change affects user-visible behavior.
3. Inspect the complete diff for correctness, unintended generated changes, duplicated documentation, stale statements, and unrelated files.
4. Distinguish checks actually run from checks inferred by code review. Never claim browser or device testing that was not performed.
5. Commit only after the diff and verification results have been reviewed. Use a concise message describing the delivered change.
