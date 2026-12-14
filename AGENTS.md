# Agent instructions

Before changing this repository:

1. Read `README.md` and the relevant documents in `docs/`.
2. Inspect the current implementation. Treat source files as authoritative when documentation and code disagree; resolve the discrepancy by updating the documentation.
3. For news content, follow `docs/CONTENT_GUIDELINES.md`. For code and release work, follow `docs/ARCHITECTURE.md` and `docs/OPERATIONS.md`.
4. Before changing or deploying the dictionary Worker, read `docs/CLOUDFLARE_WORKER.md` and `worker/README.md`. The existing Worker already has a Cloudflare Workers Builds connection; do not assume a new Cloudflare integration is needed.

## Source-of-truth rules

- `templates/index.html` is the source template for the generated site page. Do not make an isolated edit to the generated root `index.html`.
- `editions/*.md` are the source news editions. `editions.json` is generated; do not edit it manually.
- `scripts/build.py` defines the current edition parser and build-time validation.
- `pwa/` contains the PWA manifest, service worker, and app icons.
- `images/` contains edition illustration assets.
- `_site/` is build output.
- `worker/wrangler.jsonc` defines the Worker runtime/deployment identity; Cloudflare Workers Builds connection and CI settings are stored in Cloudflare and are not fully represented in this repository.

## Change discipline

- Make the smallest complete change that satisfies the task.
- Preserve existing behavior unless the requested change requires otherwise.
- Update the relevant documentation when product behavior, content rules, architecture, or operating procedures change.
- Keep `HANDOFF.md` current after meaningful work: record the resulting state and actionable unresolved work, not a chronological discussion.
- Do not add speculative requirements, abandoned alternatives, or explanations of things the project does not use.
- Do not add dependencies without a concrete need.

## Verification and commits

1. Run `python scripts/build.py` after changes to templates, build logic, editions, or assets.
2. Review the generated output and run the local preview when the change affects user-visible behavior.
3. Inspect the complete diff for correctness, unintended generated changes, duplicated documentation, stale statements, and unrelated files.
4. Distinguish checks actually run from checks inferred by code review. Never claim browser or device testing that was not performed.
5. Commit only after the diff and verification results have been reviewed. Use a concise message describing the delivered change.
