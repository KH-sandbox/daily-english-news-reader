# Daily English News Reader

A static, responsive reading site for the Daily English News Reader. It is designed for young English readers and includes separate Age 7 and Age 10 reading versions, topic filters, story search, highlighted key expressions, visual vocabulary cards, adjustable reading text, archive-wide article search, and independently saved reading progress for each age level.

## Install as a web app

This site is a Progressive Web App (PWA). It has a standalone display mode, home-screen icons and a service worker. When the app opens, it checks for the newest site files and the newest news edition. The newest edition is selected automatically; older 10-story editions remain available in the archive selector. The 10 illustrations for each illustrated edition are packed into one compact WebP sprite sheet. Each story displays only its matching cell using CSS background positioning, so the browser downloads one shared image rather than 10 separate files. New editions should receive their own sprite sheet before illustrations are shown for them. The search and topic filters are tucked into the menu button. Search finds individual stories across every edition stored in the reader, not the open web. Per-story read status and edition progress are saved on the device, with a visual celebration when a story is marked read and a larger firework effect when all 10 stories are complete. Source titles are shown for attribution but are not clickable from the installed app. On iPhone and iPad, use Safari's Share menu → Add to Home Screen; there is no in-app install button. After the first successful online load, the reader and the full currently published edition archive are cached for offline access. A newly published edition still needs an internet connection to download.

- **iPhone / iPad:** Open the site in Safari, tap Share → Add to Home Screen, keep **Open as Web App** enabled, then tap Add.
- **Android:** Open the site in Chrome and use Install app from the browser menu or the install button on the page.
- **Desktop:** Use the Install icon or Install app option in a supported browser.

## Search-engine visibility

The site includes \`noindex, nofollow\` meta directives for general crawlers and Googlebot. The site remains publicly accessible to anyone with its URL; this is **not** access control or password protection. Search engines must crawl a page to see the directive, so indexing suppression is a request rather than a guarantee.

Do not add a \`Disallow: /\` rule to \`robots.txt\`: blocking crawlers can prevent them from seeing the \`noindex\` directive.

## Publish with GitHub Pages

1. Create a **new public repository** in the \`KH-sandbox\` GitHub account, for example \`daily-english-news-reader\`.
2. Upload the contents of this project to the repository root (not the enclosing folder).
3. In the repository, open **Settings → Pages**.
4. Under **Build and deployment**, choose **GitHub Actions** as the source.
5. Open the **Actions** tab and confirm that “Build and deploy Daily English News Reader” completes successfully.

The expected site URL for that repository name is:

\`https://kh-sandbox.github.io/daily-english-news-reader/\`

GitHub may take a few minutes to publish the first deployment.

## Add a new edition

1. Add a Markdown file under \`editions/\`, using an ISO date filename such as \`2026-12-07.md\`.
2. Follow the structure in \`editions/2026-11-25.md\`: a bold date, the three category headings, and numbered story headings. Keep each story's 7-YEAR-OLD VERSION (with three word cards and no Questions section), 10-YEAR-OLD VERSION (with Source, TERM CARD, Questions, and Answers sections). Put three numbered answers under an `#### Answers` heading immediately after `#### Questions`; each answer is revealed when its matching question is tapped.
3. Commit the file to \`main\`. GitHub Actions rebuilds and deploys the site automatically.

The edition selector is generated from all Markdown files in \`editions/\`; the newest filename is shown first. The build checks that every edition contains exactly 10 stories. Key words are taken from each article’s existing TERM CARD section and highlighted at their first appearance. Age 10 editions retain their three comprehension questions and answers. Age 7 editions use shorter articles and simpler word cards, with no quiz. Reading progress is stored separately for each level on the device and is not synced between devices.

## Local preview / build

Python 3.12 or newer is recommended.

\`\`\`bash
python -m pip install -r requirements.txt
python scripts/build.py
cd _site
python -m http.server 8000
\`\`\`

Then open \`http://localhost:8000/\`.

## Current content

The latest edition is **7 December 2026**. The 25 November 2026 edition remains available in the archive. The reader offers a simplified Age 7 version and the original Age 10 version for every story. Both retain the same source attribution. Age 7 does not include comprehension questions. This repository does not automatically research or write new news articles: new editions are added as reviewed Markdown files.
