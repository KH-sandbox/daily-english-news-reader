# Development and operations

## Requirements

- Python 3.12 or newer.
- Dependencies installed from `requirements.txt` (currently Mistune 3.2.1).

## Build and local preview

From the repository root:

```bash
python -m pip install -r requirements.txt
python scripts/build.py
cd _site
python -m http.server 8000
```

Open http://localhost:8000/. Use a local HTTP server rather than opening the HTML file directly, because the reader fetches `editions.json`.

The build writes generated files to `_site/` and refreshes the generated root-level `index.html` and `editions.json`.

## Adding or revising an edition

1. Read `docs/CONTENT_GUIDELINES.md` and `docs/VOCABULARY_PIPELINE.md`.
2. Ask ChatGPT to research and select the stories. It must verify publication dates and source claims, and compose a balanced 10-story edition (Science & Technology 4, Economy 4, World 2).
3. For each story, ChatGPT writes both Da and Ib versions, source attribution, comprehension questions, and answers. Check that both age versions accurately describe the same event.
4. ChatGPT independently selects zero to three vocabulary terms for each age version. For each term, it chooses the exact first occurrence in the article body in the same decision, recording paragraph ID and inclusive token indices. It writes the mini-explainer itself. Do not call a separate model/API for selection or card writing.
5. Review the educational quality of every term and definition: subject-area reuse, age-appropriate difficulty, conceptual value, factual accuracy, clarity, and non-redundancy. Verify that each selected span is the first occurrence and matches the exact source text.
6. Use deterministic validation/rendering only. The renderer must consume the authored terms, definitions, and exact spans; it must not search for terms or generate content. Stop on any mismatch rather than silently substituting another occurrence.
7. Run `python scripts/build.py`. Resolve all validation errors.
8. Preview the site locally. Check both Da and Ib, all 10 stories, source attribution, one marker per card, quiz answer toggles, category filters, archive-wide search, and reading progress.
9. If the edition has illustrations, add its 10-panel sprite asset (SVG or WebP) under `images/` and register the filename in `articleIllustration()` in `templates/index.html`.
10. Review the full diff, including generated files. For a multi-story historical migration, commit one story at a time and deploy it independently; verify the full Pages build and deploy before starting the next story.

## Vocabulary pipeline tests

Run the deterministic pipeline tests and CLI check with:

```bash
PYTHONPATH=scripts python -m unittest discover -s tests -v
python scripts/vocabulary_pipeline.py --help
```

For one story, create the paragraph/token index with `prepare`, have ChatGPT author the editorial JSON for both levels, then run `render-article` to validate and render it. The script has no AI/API calls, does not need an API key, and does not make network requests. See `docs/VOCABULARY_PIPELINE.md` for the exact JSON contract and commands.

See [DEVELOPMENT_RULES.md](DEVELOPMENT_RULES.md) for the binding decision hierarchy, non-negotiable constraints, requirement classes, and release gates.

## Code changes

- Edit the canonical source, not generated output.
- After changing `templates/index.html`, `scripts/build.py`, editions, or assets, run the build and inspect the generated site.
- Test user-visible changes in a browser at relevant viewport sizes. Check reduced-motion behavior when changing animation.
- Update the relevant documentation and `HANDOFF.md` when behavior or operating procedures change.

## Deployment

The workflow `.github/workflows/pages.yml`:

- Runs on pushes to `main` that change one of its configured source paths.
- Can also be started manually with `workflow_dispatch`.
- Installs dependencies, runs `python scripts/build.py`, uploads `_site/`, and deploys it to GitHub Pages.

Documentation-only changes do not match the workflow's current path filter and therefore do not trigger a deployment. A manual run is available when a deployment is needed.

After a deployment-triggering change, check the Actions run and confirm that both build and deploy jobs succeeded. Do not equate a successful build job with a completed deployment. For independent story migrations, complete this check after every story. The published site is:

https://kh-sandbox.github.io/daily-english-news-reader/


## GitHub image asset deployment (binary files)

Use the Git Data API path for binary assets. Do not use the Contents API text helpers (\`create_file\` / \`update_file\`) for images: those helpers accept UTF-8 text and can corrupt binary data.

1. Prepare and inspect the optimized image locally. Record its exact byte size and verify its format/dimensions. For a sprite sheet, verify panel count and order against the edition's story numbering.
2. Encode the exact file bytes as Base64 (not a data URL and not a UTF-8 conversion). Keep the Base64 string intact; do not insert line breaks or truncate it.
3. Call GitHub \`create_blob\` with the repository, complete Base64 content, \`encoding: base64\`, and the GitHub connection that has write permission. If the call fails, inspect the actual error and correct the account selector/connection or payload. Do not conclude that binary upload is unsupported: this repository successfully accepted \`images/topic-fireworks.webp\` in commit \`c049c11d10bb5f6f8ed50995f5752b4f8b602eee\`.
4. Read the current \`main\` ref and its commit/tree SHA immediately before creating the commit. Fetch and edit canonical source files such as \`templates/index.html\` and this operations document; preserve unrelated content.
5. Create UTF-8 blobs for modified text files with \`create_blob\` and \`encoding: utf-8\`. Create one tree based on the current main tree, adding the image and updated text blobs with mode \`100644\` and type \`blob\`. Create a commit whose parent is the current main head, then update \`refs/heads/main\` using the expected previous SHA (lease). Never force-push. If the lease fails, reread main and rebuild the tree on the new head.
6. Verify the new commit and tree contain the expected paths and blob SHAs. Fetch image metadata and compare its size/SHA with the local source. Verify the public image URL returns the expected WebP bytes.
7. Check the GitHub Actions run for the new commit (push event). Confirm both build and deploy jobs succeeded. A commit, a successful build, or a queued workflow is not proof of deployment.
8. Verify the published page references the image and the public image URL responds successfully. If the workflow does not trigger because of path filters, dispatch the Pages workflow manually and verify that run.

### Fallbacks when the GitHub connector cannot carry the payload

- First retry \`create_blob\` after checking the selected GitHub account and ensuring the Base64 is complete and unwrapped.
- If a single tool argument is rejected for size or transport reasons, reduce the image file size locally (without changing its aspect ratio or sprite layout), then re-encode and retry. Validate the reduced image visually before upload.
- If the connector still cannot transmit the payload, use the connected GitHub browser/desktop workflow to upload the exact local binary through the repository UI, or use an authenticated local Git client/API route available in the user's environment. Do not claim completion until the resulting repository blob and deployment are verified.
- Do not replace a binary asset with a text placeholder, guessed URL, or newly generated substitute.

The 9 December 2026 fireworks deployment is a verified precedent: commit \`c049c11d10bb5f6f8ed50995f5752b4f8b602eee\` added \`images/topic-fireworks.webp\` alongside \`templates/index.html\`; the associated Pages build/deploy completed successfully. The exact original upload invocation was not retained, so this procedure records the verified Git Data API route and the checks required to make future runs reproducible.

## PWA installation

- **iPhone / iPad:** Open the published site in Safari, choose Share → Add to Home Screen, and keep the web-app display option enabled.
- **Android:** Open the site in a supported browser and use its Install app or Add to Home Screen command.
- **Desktop:** Use the browser's Install app command when available.

For offline use, open the app online after a new edition is published so the updated archive can be cached.

## Search-engine visibility

The page includes `noindex, nofollow` directives. This is not access control. Do not add a crawler-blocking rule that prevents search engines from fetching the page and seeing those directives.

## Dictionary Worker deployment

The dictionary API is a separate Cloudflare Worker, not part of the GitHub Pages deployment.

- Worker source and runtime configuration: `worker/src/index.js` and `worker/wrangler.jsonc`.
- Existing Cloudflare Workers Builds connection: repository `KH-sandbox/daily-english-news-reader`, production branch `main`, root directory `worker`.
- Build command: empty (no compilation step).
- Deploy command: `npx wrangler deploy`.
- Preview command: `npx wrangler preview`.
- Watched include path: `worker/*`.
- Worker Secrets: `MW_ELEMENTARY_API_KEY` and `MW_LEARNERS_API_KEY`.

The existing Worker is already connected to this repository. Do not create a new Cloudflare project or repeat the GitHub connection by default. After the one-time connection, commits changing `worker/*` trigger the Worker deployment independently of GitHub Pages. Cloudflare stores the Git connection and Workers Builds settings; they are not fully represented by `wrangler.jsonc`.

See [docs/CLOUDFLARE_WORKER.md](CLOUDFLARE_WORKER.md) for the complete deployment, verification, troubleshooting, and reconnection procedure. Never commit API key values.

## Dictionary Worker tests

- Run local unit tests with `npm run test:worker` (Node.js 22 or newer; no third-party test dependency).
- `.github/workflows/worker-tests.yml` runs the Worker unit suite when Worker source or unit tests change.
- `.github/workflows/worker-live.yml` runs production smoke tests for the health endpoint and the Ib/Da dictionary routes when its test or workflow changes, or when manually dispatched.
- The live smoke test makes two real dictionary lookups for the test word `apple`; it does not print or expose API credentials.


## Illustration asset validation and mobile header regression checks

- News edition sprite sheets contain ten 16:9 panels. Their grid geometry is edition-specific and must match the `columns` and `rows` in `articleIllustration()`. The 16 December 2026 asset is `images/news-2026-12-16.svg` (1600×360; 5×2); the 23 December 2026 asset is `images/news-2026-12-23.svg` (1600×360; 5×2). Older editions may use 2×5. Keep the shared rendered frame at 16:9.
- SVG text must be valid XML. Escape ampersands in text and attribute values (for example, `AI &amp; HEALTH`). The build parses every SVG in `images/` and fails if XML is malformed; do not treat a successful file upload as proof that a browser can decode the image.
- All image assets are included in the Service Worker build fingerprint. News images use network-first fetching with cached fallback for offline use. When changing an image, confirm the Service Worker cache namespace changes as part of the generated build.
- For header CSS changes, inspect phone and tablet widths. At phone width, the Da/Ib reading-style label and two options must remain visible without colliding with the archive selector; verify both News and Topics header states. Keep responsive rules in the existing consolidated media blocks.
- Automated CSS regression checks are part of `PYTHONPATH=scripts python -m unittest discover -s tests -v`. They do not replace manual Safari/iOS viewport inspection; report those separately.

## CSS layout maintenance

- Keep the shared story illustration frame ratio in `.story-illustration`; sprite-layout variants may change only background geometry (for example, `background-size`), never the rendered frame ratio or dimensions.
- Use generic structural variant classes such as `.story-illustration--sprite-5x2`. Never use edition dates, story IDs, or article-specific selectors as CSS hooks.
- Keep each responsive breakpoint in one consolidated media block. Add mobile-only dictionary, header, and story adjustments to the existing breakpoint rather than appending another competing block.
- Avoid redundant selector alternatives and unnecessary `!important`; resolve cascade conflicts at the owning shared rule.


## Sprite frame aspect ratios

- Every news illustration source panel must be authored at 16:9. The rendered `.story-illustration` frame also uses `aspect-ratio: 16 / 9`; never stretch or crop a square source panel to simulate a landscape illustration.
- The 16 December 2026 sprite uses `images/news-2026-12-16.svg`, a 1600×360 SVG containing a 5×2 grid of ten 320×180 (16:9) panels. `templates/index.html` must reference this exact filename. The former `news-2026-12-16-deploy.webp` is a legacy 400×160 square-panel asset and must not be used for this edition.
- Sprite `background-size` must match its column/row count (`500% 200%` for 5×2); panel selection must not alter the shared 16:9 frame ratio.
