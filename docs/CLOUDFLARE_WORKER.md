# Cloudflare Worker deployment

This document is the operational source of truth for the Daily English News Reader dictionary Worker. It records the existing deployment path so a new development conversation does not mistake this project for a new Cloudflare integration task.

## Scope and separation

The reader is hosted as a static site on GitHub Pages. Dictionary lookup is provided by a separate Cloudflare Worker.

- GitHub repository: `KH-sandbox/daily-english-news-reader`
- Production branch: `main`
- Worker name: `daily-english-dictionary`
- Worker root directory: `worker`
- Wrangler configuration: `worker/wrangler.jsonc`
- Worker entry point: `worker/src/index.js`
- Production endpoint: `https://daily-english-dictionary.k-hara-aprl18.workers.dev`
- Health endpoint: `https://daily-english-dictionary.k-hara-aprl18.workers.dev/health`

Do not confuse this Worker with the separate PokeLoom Worker. The deployment pattern is similar, but the projects, Worker names, code, and settings are independent.

## Existing GitHub connection

The `daily-english-dictionary` Worker is already connected to this repository using **Cloudflare Workers Builds** (Cloudflare Dashboard → Workers & Pages → `daily-english-dictionary` → Settings → Builds).

Recorded production settings:

| Setting | Value |
|---|---|
| Repository | `KH-sandbox/daily-english-news-reader` |
| Production branch | `main` |
| Root directory | `worker` |
| Build command | Empty |
| Deploy command | `npx wrangler deploy` |
| Preview command | `npx wrangler preview` |
| Watched include path | `worker/*` |

The GitHub authorization and build configuration are stored in Cloudflare, not in this repository. `worker/wrangler.jsonc` defines the Worker runtime/deployment identity; it is not a backup of the Workers Builds connection settings.

**Do not create a second Cloudflare project, reconnect GitHub, or introduce an MCP/Codex integration merely to deploy this Worker.** First inspect the existing Worker and its Builds settings. Reconnection is only appropriate if the existing Cloudflare Git connection has actually been removed or broken.

## Normal deployment workflow

1. Make the required change under `worker/`.
2. Run the Worker unit tests locally: `npm run test:worker` (from the repository root; use the repository's documented Node.js version).
3. Review and commit the change to `main`.
4. Cloudflare Workers Builds detects changes under `worker/*` and runs `npx wrangler deploy`.
5. Inspect the corresponding build in Cloudflare Dashboard → Workers & Pages → `daily-english-dictionary` → Settings → Builds / deployment history.
6. Verify the production health endpoint and both dictionary levels (see below).

A change only to the static reader does not trigger this Worker deployment. GitHub Pages deployment is a separate workflow. Documentation-only changes do not trigger the Pages workflow under its current path filter.

## Runtime configuration and secrets

`worker/wrangler.jsonc` currently declares:

- `name`: `daily-english-dictionary`
- `main`: `src/index.js`
- `compatibility_date`: `2026-12-11`
- `workers_dev`: `true`

The Worker requires these Cloudflare Worker Secrets:

- `MW_ELEMENTARY_API_KEY`
- `MW_LEARNERS_API_KEY`

Manage them in the Worker settings under **Settings → Variables and Secrets**. They must be Secrets, not plain-text variables. Never commit their values, place them in Wrangler configuration, expose them in browser code, or print them in logs. A redeployment should preserve the existing Worker Secrets; do not delete or recreate them as part of an ordinary code deployment.

## Production verification

1. Request `GET /health` at the production endpoint.
2. Confirm `ok`, `elementaryConfigured`, and `learnersConfigured` are all `true`.
3. Test `GET /define?word=apple&level=7` (Ib → Merriam-Webster Elementary, `sd2`).
4. Test `GET /define?word=apple&level=10` (Da → Merriam-Webster Learner's Dictionary, `learners`).
5. Confirm both requests return valid definitions and that the published reader can make the requests.

A successful build/deployment does not prove that the API Secrets are configured. The health endpoint confirms presence only; it never returns secret values.

## Troubleshooting and recovery

- **No Worker build after a commit:** confirm the changed file is under `worker/`, the production branch is `main`, and the watched include path is `worker/*`. Then inspect Workers Builds connection status and build logs.
- **Build starts but deploy fails:** inspect the Cloudflare build log and compare the Worker name/root directory/deploy command with this document and `worker/wrangler.jsonc`.
- **Health check reports a missing dictionary configuration:** inspect the two Secret names in Worker settings. Do not paste secret values into chat or GitHub.
- **Need to reconnect GitHub:** only after confirming the existing connection is absent or broken, use the existing Worker in Cloudflare Dashboard and connect the same repository/branch/root directory. Do not create a replacement Worker unless explicitly required. Preserve existing Secret configuration.
- **Assistant cannot open Cloudflare Dashboard:** that is a limitation of the current browser/session access, not evidence that the Worker or GitHub connection is down. Continue with repository inspection and GitHub-side build evidence where available; request an authenticated Dashboard session only for actions that require Cloudflare account access.

## Known verification history

The project handoff records that on 11 December 2026 the production health check and live smoke tests passed for health, Ib lookup, and Da lookup. Treat this as historical evidence, not proof of the current live state. Re-run the checks after a new deployment or when investigating an incident.
