# Dictionary Worker

This is a standalone Cloudflare Worker for the Daily English News Reader. It is independent of the PokeLoom project and its Cloudflare Worker.

- Worker name: `daily-english-dictionary`
- Wrangler configuration: `worker/wrangler.jsonc`
- Entry point: `worker/src/index.js`
- Production endpoint: `https://daily-english-dictionary.k-hara-aprl18.workers.dev`

## GitHub-connected deployment

The existing `daily-english-dictionary` Worker is already connected to this repository through Cloudflare Workers Builds. The recorded production configuration is:

- Git repository: `KH-sandbox/daily-english-news-reader`
- Production branch: `main`
- Root directory: `worker`
- Build command: empty (the Worker needs no compilation step)
- Deploy command: `npx wrangler deploy`
- Preview command: `npx wrangler preview`
- Watched include path: `worker/*`

Commits that change files under `worker/` trigger the Worker deployment independently of the GitHub Pages workflow. Do not repeat the one-time repository connection unless the Cloudflare connection has been confirmed removed or broken. Do not create a second Worker or substitute a Codex/MCP connection for this existing deployment path.

Workers Builds stores the Git connection and CI settings in Cloudflare; `wrangler.jsonc` stores the Worker runtime/deployment configuration. The repository file is therefore not a complete backup of the Cloudflare Builds settings.

For the full operational procedure, recovery conditions, verification steps, and known access limitations, see [Cloudflare Worker deployment runbook](../docs/CLOUDFLARE_WORKER.md).

## Secrets

Configure these in the Cloudflare Worker under **Settings → Variables and Secrets** as Secrets, not plain-text variables:

- `MW_ELEMENTARY_API_KEY`
- `MW_LEARNERS_API_KEY`

Do not put API keys in this repository, Wrangler configuration, build variables, or browser code. An ordinary code deployment should preserve the existing Worker Secret values. Do not delete or recreate them during routine deployment.

## Endpoints

The root path (`/`) does not serve a homepage. Use the health endpoint to check service configuration:

- `GET /health`
- `GET /define?word=apple&level=10`

The reading level selects the dictionary:

- `level=7` (Ib): Merriam-Webster Elementary Dictionary (`sd2`).
- `level=10` (Da): Merriam-Webster Learner's Dictionary (`learners`).

The user never chooses a dictionary. The Worker stores both dictionary results in one cache record per normalized word, so the same word can be looked up in either reading level without one result overwriting the other. Positive results are retained for 24 hours; not-found results for 15 minutes. Cloudflare's Cache API is data-center scoped, so cache entries are not guaranteed to be globally shared across every Cloudflare location.

The endpoint accepts one English word (1–50 letters, with apostrophes or hyphens). It returns up to three short definitions.

## Health check

`GET /health` reports whether both required secrets are configured. It never returns their values.

## CORS

The Worker allows browser requests from:

`https://kh-sandbox.github.io`

For local development, temporarily add the exact local origin to `ALLOWED_ORIGIN`, then remove it before production.

## Deployment verification

After a deployment:

1. Open `https://daily-english-dictionary.k-hara-aprl18.workers.dev/health`.
2. Confirm `ok`, `elementaryConfigured`, and `learnersConfigured` are all `true`.
3. Test `/define?word=apple&level=7` and `/define?word=apple&level=10`.
4. Confirm the two levels return results from their assigned dictionaries and that the published reader can make the requests.

A successful deployment alone does not prove that the two API Secrets are configured. Do not expose or log their values.
