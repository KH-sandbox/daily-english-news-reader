# Dictionary Worker

Deploy this file as the Cloudflare Worker named `daily-english-dictionary`.

## Secrets

Configure these as **Secrets**, not plain-text variables:

- `MW_ELEMENTARY_API_KEY`
- `MW_LEARNERS_API_KEY`

## Endpoint

`GET /define?word=apple`

The Worker always queries the Elementary Dictionary (`sd2`) first. It queries Learner's Dictionary only when Elementary returns no dictionary entry. It accepts one word per request.

The response is shared across Da and Ib. Cache keys use the normalized word only; the cache entry contains the result from the first dictionary that found the word. Positive results are cached for 24 hours; not-found results for 15 minutes. Cloudflare's Cache API is data-center scoped, so cache entries are not guaranteed to be globally shared across every Cloudflare location.

## CORS

The Worker allows browser requests from:

`https://kh-sandbox.github.io`

For local development, temporarily add the exact local origin to `ALLOWED_ORIGIN`, then remove it before production.

## Deploy

Paste `src/index.js` into the Worker editor and Deploy. Do not put API keys in this source file or in the website repository.
