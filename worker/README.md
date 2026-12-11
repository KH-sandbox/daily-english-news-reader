# Dictionary Worker

Deploy this file as the Cloudflare Worker named `daily-english-dictionary`.

## Secrets

Configure these as **Secrets**, not plain-text variables:

- `MW_ELEMENTARY_API_KEY`
- `MW_LEARNERS_API_KEY`

## Endpoint

`GET /define?word=apple&level=10`

The reading level selects the dictionary automatically:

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

## Deploy

Paste `src/index.js` into the Cloudflare Worker editor and Deploy. Do not put API keys in this source file or in the website repository.
