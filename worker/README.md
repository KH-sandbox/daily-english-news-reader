# Dictionary Worker

This is a standalone Cloudflare Worker for the Daily English News Reader. It is independent of the PokeLoom project and its Cloudflare Worker.

- Worker name: `daily-english-dictionary`
- Wrangler configuration: `worker/wrangler.jsonc`
- Entry point: `worker/src/index.js`
- Production endpoint: `https://daily-english-dictionary.k-hara-aprl18.workers.dev`

## Automated deployment from GitHub

Connect this existing Worker to this repository using Cloudflare Workers Builds:

1. In Cloudflare Dashboard, open **Workers & Pages**.
2. Select the existing Worker **daily-english-dictionary**.
3. Open **Settings → Builds** and choose **Connect**.
4. Connect the GitHub account that owns `KH-sandbox/daily-english-news-reader`.
5. Select this repository and the `main` branch.
6. Set **Root directory** to `worker`.
7. Leave **Build command** empty.
8. Set **Deploy command** to `npx wrangler deploy`.
9. Keep the default Preview command (`npx wrangler preview`) or set it explicitly.
10. Save the settings.

The Worker name in the Cloudflare dashboard must match the `name` in `wrangler.jsonc`. After the connection is saved, pushes that change files under `worker/` can trigger automatic deployment. The website's GitHub Pages workflow remains separate.

## Secrets

Configure these in the Cloudflare Worker under **Settings → Variables and Secrets** as Secrets, not plain-text variables:

- `MW_ELEMENTARY_API_KEY`
- `MW_LEARNERS_API_KEY`

Do not put API keys in this repository, Wrangler configuration, build variables, or browser code. The existing Worker Secret values should remain attached to this Worker when connecting GitHub Builds.

## Endpoint

`GET /define?word=apple&level=10`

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

After the first GitHub-connected build succeeds:

1. Open `https://daily-english-dictionary.k-hara-aprl18.workers.dev/health`.
2. Confirm `ok`, `elementaryConfigured`, and `learnersConfigured` are all `true`.
3. Test `/define?word=apple&level=7` and `/define?word=apple&level=10` from the published reader.
4. Confirm the two levels return results from their assigned dictionaries.

A successful deployment alone does not prove that the two API Secrets are configured. Do not expose or log their values.
