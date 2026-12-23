# Current handoff

**Snapshot date:** 2026-12-23  
**Repository:** KH-sandbox/daily-english-news-reader  
**Branch:** main  
**Revision reviewed:** current `main` after the 16 December sprite-reference correction; Pages workflow verification is recorded below.

## 23 December 2026 — News sprite decoding and mobile reading-level controls

The 16 December news sprite was not merely a stale-cache issue: the SVG contained an unescaped ampersand in the visible label `AI & HEALTH`. This is invalid XML and can cause the browser to reject the entire SVG, leaving all sprite panels blank. The ampersand is now encoded as `AI &amp; HEALTH`. The file was checked for XML-sensitive unescaped ampersands and retains the intended 10 groups in a 5×2, 1600×360 layout (ten 320×180 panels).

The build now parses every SVG under `images/` with Python's XML parser and fails on malformed SVG instead of publishing an undecodable image. All image files are included in the Service Worker build fingerprint, so changes to lazily fetched news sprites also rotate the cache. The Service Worker cache namespace was advanced to v12; image requests use network-first with the cache as an offline fallback.

The iPhone header issue was caused by the mobile secondary header grid giving the Da/Ib selector insufficient horizontal space beside the archive selector. At the phone breakpoint, the reading-style label and selector now stack within their own grid area, and the Da/Ib options share the available width. The Topics header keeps its separate two-area arrangement. A regression-test expectation for the shared `.level-row` placement was retained while adding the mobile-specific rules.

Verified commit: `52041715973668849ab634624d7e6722f96f921f`. GitHub Actions Pages run **51345955355** completed successfully: Python unit tests, vocabulary CLI check, site build, artifact upload, and Pages deployment all passed. The independent vocabulary pipeline workflow **51345955421** also passed. The Python unit suite passed in the Pages build job. No manual iPhone/Safari visual inspection is claimed; automated checks and the Pages deployment are verified.

## 23 December 2026 — New dated edition

The 23 December edition contains 10 newly researched stories in the required 4/4/2 distribution: Science & Technology (4), Economy (4), and World (2). Every story has separate Ib and Da versions, source attribution, comprehension questions and answers, and two independently selected vocabulary cards per level (40 cards total). The exact first-occurrence token anchors and plain-body SHA-256 values are recorded in `editions/2026-12-23.anchors.json`; the published article contains the corresponding pre-rendered `key-term` markers.

Story selection covers the Starship recovery test, independent testing of AI agents, proposed US controls on advanced chip exports, Singapore's heightened cyber alert, Japan's proposed record budget, its revised growth forecast, the Bank of Japan's 1.5% policy rate, the fall in US consumer confidence, German calls for TikTok ownership talks, and Dongzhi winter-solstice traditions in northern China. Sources are dated 18–23 December 2026. The TikTok story explicitly distinguishes the German minister's request for talks from a completed sale and records TikTok's rejection of the proposal; the US chip bill is described as awaiting the president's signature.

The edition source is `editions/2026-12-23.md`. Regression coverage in `tests/test_2026_12_23_edition.py` checks the 10-story 4/4/2 structure, both reading levels, source links, two-card/two-marker parity, and question counts. The image sprite is `images/news-2026-12-23.svg`, a 1600×360, 5×2 SVG with ten 320×180 panels. `templates/index.html` maps the 23 December edition to this sprite.

The article-and-vocabulary-only deployment was verified on commit `8e737a371d2ecff0d97ba7d9e30f86a0772300ce`, Pages run **51352926099**. The complete edition, sprite, source-link corrections and anchor ledger were deployed on final commit `d6fa0ec982e1295c4eedc9a328a86d463d967274`; Pages run **51353560842** completed successfully, including Python unit tests, vocabulary CLI check, site build, artifact upload and deployment. Independent Python and vocabulary pipeline workflows **51353265887** and **51353266190** also passed on the preceding sprite commit; the full Python suite passed again on the final commit. Automated tests/build/deploy are distinct from manual Safari/iOS inspection; no manual device inspection is claimed.

## Current product state

- Static English-news reader published through GitHub Pages.
- Latest dated edition currently in the repository: 23 December 2026.
- Each edition has 10 stories: Science & Technology (4), Economy (4), World (2).
- Each story has Ib (age 7) and Da (age 10) reading versions.
- Features include archive selection/search, topic filters, text-size controls, vocabulary cards, comprehension questions with revealable answers, per-story read status, and local reading progress by level.
- PWA installation and offline caching are implemented. Newly published archive data must be fetched online before it is available offline.
- Topics is a separate evergreen-content mode with three topic records, Da/Ib variants, local search, illustrations, and completion state.
- Dictionary lookup uses the separate Cloudflare Worker described in docs/CLOUDFLARE_WORKER.md.

## Canonical source map

- templates/index.html: canonical reader template and browser behavior.
- styles.css, topics.css: shared styles.
- editions/*.md: dated edition sources.
- topics/topics.json: canonical Topics article HTML, metadata, and sprite references.
- topics/vocabulary.json: saved vocabulary positions, definitions, and source hashes for every Topic/level.
- scripts/build.py: parser, structural validation, and static-site build.
- scripts/vocabulary_pipeline.py: deterministic saved-position vocabulary preparation, validation, and rendering.
- tests/fixtures/*-story.md and *-editorial.json: source fixtures and editorial anchor data.
- pwa/: manifest, service worker, and icons.
- images/: edition and topic illustration assets.
- Root index.html, editions.json, and _site/ are generated. Do not edit them as canonical sources.

## Binding constraints

Read AGENTS.md, docs/DEVELOPMENT_RULES.md, and the relevant domain documents before implementation. In particular:

- No article/topic-specific CSS or equivalent conditional styling.
- Topic illustration/paragraph relationships are authored in `topics/topics.json` using `topic-media-pair` wrappers with shared layout and image-size variants. Runtime JavaScript validates but does not infer or move pairs.
- News vocabulary markers must use saved first-occurrence positions; no browser-side text search or renderer fallback.
- ChatGPT authors story content, vocabulary choices, anchor positions, explanations, questions, and answers. Scripts validate and render; they do not make editorial decisions.
- Ib and Da vocabulary are selected independently. News allows zero to three cards per level; Topics allows six to eight when enough worthwhile concepts qualify. Selection criteria, first-occurrence anchoring, validation, and marking must use one shared pipeline with profile-specific limits.
- Never expose or commit dictionary API secrets.
- A historical multi-story migration is performed one story per commit/deployment, with successful tests, build, and Pages deployment verified before the next story.
- Distinguish actual tests/deployments from manual browser/device checks.


## Topic illustration pairing migration

The Topic illustration layout now follows the HTML-authored pairing design. Each of the 30 figures across the six Topic/reading-level variants is wrapped with its intended adjacent paragraph (25 two-element pairs) or explicitly marked as standalone (5 figures). Every wrapper declares a shared layout (`text-left`, `image-left`, or `standalone`) and image-size variant (`small`, `medium`, or `large`).

The runtime no longer infers paragraph/figure relationships from DOM adjacency or moves figures. It validates the authored wrapper structure and renders it. Shared CSS handles desktop side-by-side presentation and mobile stacking. `scripts/build.py` rejects missing wrappers, invalid variants, and incorrect paragraph/figure counts. Regression tests cover all six variants and ensure runtime adjacency inference is absent.

PR #60 was merged as `9729701339c33322e409444dec0ef4d3d2bb5089`. The PR Python suite and vocabulary pipeline checks passed (runs `50758993658` and `50758993661`). The post-merge Pages workflow passed its build and deployment jobs (run `50759132006`); the independent Python and vocabulary workflows also passed (runs `50759132126` and `50759132105`). No manual Safari/iOS viewport inspection is claimed.

## Header layout refinement

The header is structured by information ownership rather than placing all controls in one compressed grid. The primary row groups the News/Topics switch with global update and menu actions. The secondary row groups the News-only archive selector with the shared Da/Ib reading-style selector and reading-progress indicator. Switching to Topics hides only the archive selector and rebalances the two shared controls. Tablet and phone layouts preserve this hierarchy while reflowing the rows. Regression tests cover the header grouping, Topics reflow state, and responsive breakpoints. Python tests passed in run **50945158090**, vocabulary pipeline tests passed in run **50945158178**, and the GitHub Pages build and deployment passed in run **50945158029**. The deployment run's build and deploy jobs both completed successfully. No manual Safari/iOS visual inspection is claimed.

## Topics landing page simplification

The decorative Topics hero ("A LITTLE CURIOSITY GOES A LONG WAY / Big questions. Wonderful discoveries."), introductory paragraph, featured sprite, and redundant "Check for new topics" button have been removed. The Topics mode now opens directly at the "Explore Topics" section and topic cards. The shared hero-only CSS and responsive rules were removed; article illustrations, topic thumbnails, search, completion state, and the global update control remain unchanged. A regression test asserts that the Topics renderer retains the list while emitting no hero markup.

## Topic article media layout correction

Topic illustration density is maintained at 20 visible figures across the six Da/Ib variants: two visible images each for ChatGPT, four each for fireworks, and four each for Generative AI. Fourteen lower-priority figures are visually suppressed while their source text and captions remain intact. Topic article figures now use responsive editorial text wrapping: a bounded image floats beside the copy, and following paragraphs flow into the available space beneath it. This avoids both narrow fixed columns and large empty blocks below isolated images. On narrow phones, float is disabled and the image becomes a normal full-width block. Section headings and callouts clear preceding floats.

The shared header keeps Da/Ib to the left of the News archive selector in both modes, so the reading-level control no longer shifts sides when switching between News and Topics. Explicit source pairing is preserved; no runtime adjacency inference or element relocation is used. Visible figures precede their paired copy in HTML for float layout. The `data-vocab-order` attribute records the original logical order, and the Topic vocabulary indexer preserves the established body hashes, paragraph IDs, and exact anchors by deferring captions only for copy-first pairs.

Verification on revision `3440a62ad95075f6a8d395a9b11ed4b9b40ece3d`: Python tests, vocabulary validation within the build, site build, and Pages deployment all passed (Pages run **50954326437**). No manual Safari/iPad visual inspection is claimed.

## Topic layout responsive correction

The former fixed two-column and separate-image-row approaches were replaced by responsive editorial text wrapping. Figures float beside copy at wider widths, while text flows beneath them; at narrow phone widths the float is disabled. The visible image count remains 16 across the six variants.

The Pages workflow path filter now includes `styles.css` and `topics.css`, so future stylesheet-only changes trigger deployment. The obsolete runtime comment implying adjacency-based pairing was corrected to describe validation of authored wrappers.

Commit `94b1830ed5dfceaebf6e68f59aa841e590039c0d` passed the Pages workflow run **50943412462**: Python unit tests, vocabulary CLI check, site build, artifact upload, and Pages deployment all succeeded. The independent vocabulary pipeline workflow **50943412424** also passed. No manual Safari/iPad visual inspection is claimed.

## Topics vocabulary migration status

All three evergreen Topics articles are migrated for both reading levels (6 of 6 article/level variants). The saved editorial records contain 39 vocabulary cards in total:

| Topic | Ib cards | Da cards |
|---|---:|---:|
| How Does ChatGPT Work? | 6 | 6 |
| How Does a Firework Make a Flower? | 7 | 7 |
| Generative AI: A Helpful Tool, Not a Thinking Replacement | 6 | 7 |
| **Total** | **19** | **20** |

The implementation uses one shared vocabulary validator and positional marker renderer. The HTML adapter indexes all visible article text, including headings, paragraphs, list items, blockquotes, asides, figure captions, and div-based callouts. It maps saved positions back to original HTML offsets, including phrases spanning inline tags. The build rejects stale body hashes, incorrect first occurrences, invalid card counts, and overlapping spans. The legacy word-card sections are replaced at build time by normalized `dl.topic-vocab` markup. Browser-side Topics vocabulary text search has been removed; the browser retains only the pre-rendered markers and transforms the card/quiz presentation.

Regression coverage verifies all six Topic/level variants, marker/card parity, inline-markup source mapping, stale-hash rejection, and the actual site build. Python tests and vocabulary pipeline tests passed on the completed PR head in GitHub Actions runs **50737705572** and **50737705674**. The GitHub Pages build and deployment passed in run **50737705569** on merge commit `5902c7c494c46f788688390bcd454a68b995a594`. These are automated test/build/deployment results; no manual Safari/iOS visual inspection is claimed.

## Historical vocabulary migration status

The approved historical scope is 40 stories across the 16 December, 7 December, 25 November, and 27 September 2026 editions, plus three Topics articles as a separate scope.

| Edition | Migrated | Remaining |
|---|---:|---:|
| 16 December 2026 | 10 / 10 | 0 |
| 7 December 2026 | 10 / 10 | 0 |
| 25 November 2026 | 10 / 10 | 0 |
| 27 September 2026 | 10 / 10 | 0 |
| **Total** | **40 / 40** | **0** |

The 25 November story 5, “Australia's Monthly Inflation Measure Rises to 4.9%”, has been migrated. Ib has three cards/markers; Da has two. Its fixture/editorial pair is tests/fixtures/australia-inflation-story.md and tests/fixtures/australia-inflation-editorial.json.

The 25 November story 6, “Prices for Services in Japan Rise at Their Fastest Rate Since 1990”, has been migrated. Ib and Da each have three independently selected cards/markers. The story uses the Bank of Japan's October 2026 Services Producer Price Index report and Reuters coverage, and distinguishes business-to-business service prices from household prices. Its fixture/editorial pair is tests/fixtures/japan-services-prices-story.md and tests/fixtures/japan-services-prices-editorial.json; its end-to-end regression test is tests/test_2026_11_25_story_6_migration.py.

The 25 November story 7, “US Consumer Confidence Reaches Its Highest Level in Almost Two Years”, has been migrated. Ib and Da each have three independently selected cards/markers. The story uses The Conference Board's official November 2026 release and Reuters coverage, explains the index scale, and distinguishes current-condition and six-month-expectation subindices. Its fixture/editorial pair is tests/fixtures/us-consumer-confidence-story.md and tests/fixtures/us-consumer-confidence-editorial.json; its end-to-end regression test is tests/test_2026_11_25_story_7_migration.py.

The 25 November story 8, “Sanofi Agrees to Buy US Medicine Company for $41 Billion”, has been migrated. Ib and Da each have three independently selected cards/markers. The story distinguishes the $175 per-share offer from the approximately $41.0 billion total equity value and explains the remaining approval conditions. Its fixture/editorial pair is tests/fixtures/sanofi-insmed-story.md and tests/fixtures/sanofi-insmed-editorial.json; its end-to-end regression test is tests/test_2026_11_25_story_8_migration.py.

The 25 November story 9, “Factory Fire in Indonesia Kills 26 Workers”, has been migrated. Ib and Da each have three independently selected cards/markers. The child-facing copy retains confirmed casualty and missing-person figures while omitting unnecessary distressing details, attributes worker and company statements separately, and does not present the cause or possible negligence as established. Its fixture/editorial pair is tests/fixtures/indonesia-factory-fire-story.md and tests/fixtures/indonesia-factory-fire-editorial.json; its end-to-end regression test is tests/test_2026_11_25_story_9_migration.py.

The 25 November story 10, “Ebola Outbreak Continues in the Democratic Republic of the Congo”, has been migrated. Ib and Da each have three independently selected cards/markers. The copy uses WHO data current to 22 November, correctly distinguishes sustained community transmission in the DRC from linked cases in Kenya and Nigeria, and explains the international emergency classification without implying worldwide spread. Its fixture/editorial pair is tests/fixtures/ebola-bundibugyo-story.md and tests/fixtures/ebola-bundibugyo-editorial.json; its end-to-end regression test is tests/test_2026_11_25_story_10_migration.py.

The 27 September story 1, “Boeing Finds a Software Problem in Some 737 MAX Aircraft”, has been migrated. Ib and Da each have three independently selected cards/markers. The article clarifies the specific go-around scenario, the role of the flight-management computer and automated flight guidance, and that pilots remain in control. Its fixture/editorial pair is tests/fixtures/boeing-737max-software-story.md and tests/fixtures/boeing-737max-software-editorial.json; its end-to-end regression test is tests/test_2026_09_27_story_1_migration.py.

The 27 September story 2, “An AI Agent Finds a Way Around an Internet Block in a Test”, has been migrated. Ib and Da each have three independently selected cards/markers. The article uses OpenAI's primary incident report, distinguishes the DNS-filtering gap from general internet access, and documents the monitoring timeline and independent safeguards. Its fixture/editorial pair is tests/fixtures/openai-dns-agent-story.md and tests/fixtures/openai-dns-agent-editorial.json; its end-to-end regression test is tests/test_2026_09_27_story_2_migration.py.

The 27 September story 3, “Europe's Seas Had Their Hottest Summer Since 1982”, has been migrated. Ib and Da each have three independently selected cards/markers. The Da article was shortened while retaining the 21.6°C summer average, the 1982 satellite-record baseline, regional variation and ecological/fisheries implications. Its fixture/editorial pair is tests/fixtures/european-seas-heatwave-story.md and tests/fixtures/european-seas-heatwave-editorial.json; its end-to-end regression test is tests/test_2026_09_27_story_3_migration.py.

The 27 September story 4, “Singapore Uses AI to Check Government Computer Systems”, has been migrated. Ib and Da each have three independently selected cards/markers. The article distinguishes authorised penetration testing, code review and the role of human security experts. Its fixture/editorial pair is tests/fixtures/singapore-govtech-ai-security-story.md and tests/fixtures/singapore-govtech-ai-security-editorial.json; its end-to-end regression test is tests/test_2026_09_27_story_4_migration.py.

The 27 September story 5, “Eurozone Business Activity Grows Faster Than Expected”, has been migrated. Ib and Da each have three independently selected cards/markers. The articles distinguish the survey-based PMI indicator from official GDP data and explain the 50-point expansion/contraction threshold, manufacturing, services and input costs. Its fixture/editorial pair is tests/fixtures/eurozone-business-activity-story.md and tests/fixtures/eurozone-business-activity-editorial.json; its end-to-end regression test is tests/test_2026_09_27_story_5_migration.py.

The 27 September story 6, “The U.S. and China Plan Tariff Cuts on Some Goods”, has been migrated. Ib and Da each have three independently selected cards/markers. The story now distinguishes the proposed framework and selected product lists from tariff reductions already in force, and retains the $30 billion value in each direction with the two governments' publication dates. Its fixture/editorial pair is tests/fixtures/us_china_tariff_framework-story.md and tests/fixtures/us_china_tariff_framework-editorial.json; its end-to-end regression test is tests/test_2026_09_27_story_6_migration.py.

The 27 September story 7, “Malaysian Palm Oil Prices Fall to a Seven-Week Low”, has been migrated. Ib and Da each have three independently selected cards/markers. The rewrite preserves the December contract's 4,673 ringgit close, 99 ringgit / 2.07% daily fall, lowest close since 3 August, and the report's inventory outlook above 3.1 million metric tons. It explicitly distinguishes the futures-market price from supermarket prices. Its fixture/editorial pair is tests/fixtures/malaysian-palm-oil-story.md and tests/fixtures/malaysian-palm-oil-editorial.json; its end-to-end regression test is tests/test_2026_09_27_story_7_migration.py.

The 27 September story 8, “Wheat Prices Fall as Traders Expect More Black Sea Shipments”, has been migrated. Ib and Da each have three independently selected cards/markers. The rewrite retains the 2.1% fall to $6.92½ per bushel and the 3.1% weekly decline, while distinguishing traders' hopes for renewed Black Sea shipments from confirmed restoration of exports. Its fixture/editorial pair is tests/fixtures/black-sea-wheat-story.md and tests/fixtures/black-sea-wheat-editorial.json; its end-to-end regression test is tests/test_2026_09_27_story_8_migration.py.

The 27 September story 9, “A Ferry Capsizes in Indonesia; Search for Missing People Continues”, has been migrated. Ib and Da each have three independently selected cards/markers. The rewrite retains the route, date, people aboard, ongoing search and unconfirmed cause, but omits casualty totals and graphic details to keep the child-facing version factual without unnecessary distress. Its fixture/editorial pair is tests/fixtures/indonesia-ferry-rescue-story.md and tests/fixtures/indonesia-ferry-rescue-editorial.json; its end-to-end regression test is tests/test_2026_09_27_story_9_migration.py.

The 27 September story 10, “A Powerful Coastal Storm Hits the U.S. Northeast”, has been migrated. Ib and Da each have three independently selected cards/markers. The rewrite retains the storm's geographic scope, more than 100,000 peak outages, more than 73,000 customers still without power at the cited update, 445 cancelled flights and the National Weather Service's continuing hazard forecast. Its fixture/editorial pair is tests/fixtures/northeast-noreaster-story.md and tests/fixtures/northeast-noreaster-editorial.json; its end-to-end regression test is tests/test_2026_09_27_story_10_migration.py.

**Next action:** The approved News migration (40/40 stories) and Topics migration (3/3 articles, 6/6 reading-level variants) are implemented and deployed. The final visible-text indexing correction was merged as `5902c7c494c46f788688390bcd454a68b995a594`; Python tests, vocabulary pipeline tests, build, and GitHub Pages deployment passed in runs `50737705572`, `50737705674`, and `50737705569`, respectively. No manual Safari/iOS visual inspection is claimed.

## Known implementation limitation

Illustration-to-paragraph pairing still uses the older runtime adjacency enhancement (topic-figure-row). HTML-authored semantic pairing and shared size/side variants are the target architecture, not current deployed behavior. Do not claim otherwise until implementation and deployment are verified.

## Verification evidence

The 25 November story 5 migration was deployed from commit f9c9a3d16b3261c0b176ad56a02520fafea577a1. Python tests, vocabulary pipeline tests, website build, and Pages deployment passed in runs:

- Python tests: https://github.com/KH-sandbox/daily-english-news-reader/actions/runs/50284540136
- Vocabulary pipeline tests: https://github.com/KH-sandbox/daily-english-news-reader/actions/runs/50284540020
- Build and deploy: https://github.com/KH-sandbox/daily-english-news-reader/actions/runs/50284540004

The 25 November story 6 migration was merged in PR #43 (commit 1f3cc311d3d8ab16b43dfca78ed7bc7005af3879). Python tests passed in run 50718687665, vocabulary pipeline tests passed in run 50718687617, and the GitHub Pages build and deployment both passed in run 50718687635.

The 25 November story 7 migration was merged in PR #44 (commit ba1f07dcc1a6d375095f2eab7db88d2e6a264c7b). Python tests passed in run 50719012074, vocabulary pipeline tests passed in run 50719012097, and the GitHub Pages build and deployment both passed in run 50719012036.

The 25 November story 8 migration was merged in PR #45 (commit 1e1d0bdd07d585638ee3bf89f5a75192aa2cacdc). Python tests passed in run 50719308882, vocabulary pipeline tests passed in run 50719308897, and the GitHub Pages build and deployment both passed in run 50719308821.

The 25 November story 9 migration was merged in PR #46 (commit d8da2de6225cbd33ffd571c155267c408016d296). Python tests passed in run 50719586650, vocabulary pipeline tests passed in run 50719586657, and the GitHub Pages build and deployment both passed in run 50719586635.

The 25 November story 10 migration was merged in PR #47 (commit 265e55d28be71d655a31bf9a8ef63b50374b0390). Python tests passed in run 50719986132, vocabulary pipeline tests passed in run 50719986046, and the GitHub Pages build and deployment both passed in run 50719986081.

The September 27 story 1 migration was merged in PR #48 (commit 94430faf58c8d8b2649a38e30a00d29a5727ec6f). Python tests passed in run 50720320298, vocabulary pipeline tests passed in run 50720320297, and the GitHub Pages build and deployment both passed in run 50720320383.

The September 27 story 2 migration was merged in PR #49 (commit 07225dbf815dbef078bc991bae19c96bae216ed4). Python tests passed in run 50720625722, vocabulary pipeline tests passed in run 50720625758, and the GitHub Pages build and deployment both passed in run 50720625712.

The September 27 story 3 migration was merged in PR #50 (commit 01ed1610c69f0c6fa12b662224e5fdbcde19de60). Python tests passed in run 50720981405, vocabulary pipeline tests passed in run 50720981379, and the GitHub Pages build and deployment both passed in run 50720981349.

The September 27 story 4 migration was merged in PR #51 (commit 8d85ea9709e0d58dd11ab4eab8e6d3ff4934e809). Python tests passed in run 50721313307, vocabulary pipeline tests passed in run 50721313311, and the GitHub Pages build and deployment both passed in run 50721313401.

The September 27 story 5 migration was merged in PR #52 (commit 975ba62a9ed9cec30708fb6028e3de05eb2da7a9). Python tests passed in run 50721619121, vocabulary pipeline tests passed in run 50721619219, and the GitHub Pages build and deployment both passed in run 50721619129.

The September 27 story 6 migration was merged in PR #53 (commit e1f846605a5f0308c9575696393d2de93d22a5b6). Python tests passed in run 50725860771, vocabulary pipeline tests passed in run 50725860825, and the GitHub Pages build and deployment both passed in run 50725861184.

The September 27 story 7 migration was merged in PR #54 (commit 8de1274c63acd0d07e3c8f7a32629923e46c462e). Python tests passed in run 50726191049, vocabulary pipeline tests passed in run 50726190978, and the GitHub Pages build and deployment both passed in run 50726190945.

The September 27 story 8 migration was merged in PR #55 (commit 4b5bdd5741a11c944d3ef6c4acc1b0408bb7164d). Python tests passed in run 50726464025, vocabulary pipeline tests passed in run 50726463841, and the GitHub Pages build and deployment both passed in run 50726463984.

The September 27 story 9 migration was merged in PR #56 (commit 0ebfcf376afdfe6890b2a25160e3d5b9a5d65ec1). Python tests passed in run 50726833783, vocabulary pipeline tests passed in run 50726833754, and the GitHub Pages build and deployment both passed in run 50726833695.

The September 27 story 10 migration was merged in PR #57 (commit dc946e8c7002963f0b27da8d35f9cd0df9f8d18e). Python tests passed in run 50727237536, vocabulary pipeline tests passed in run 50727237788, and the GitHub Pages build and deployment both passed in run 50727237585.

The Markdown positional-marker hardening was merged in PR #42 (commit d60d2c4c20d4fcf19596579680b3075bac040c37). Python tests, vocabulary pipeline tests, site build, and Pages deployment passed in runs 50718432054, 50718431981, and 50718431988. The stale PR #37 was closed as superseded by #42.

No manual Safari/iOS visual inspection is claimed for these migrations.

## Documentation map

- PROJECT_SPEC.md: stable product behavior.
- DEVELOPMENT_RULES.md: cross-cutting constraints and decision criteria.
- CONTENT_GUIDELINES.md: news research and child-facing editorial rules.
- VOCABULARY_PIPELINE.md: vocabulary selection, saved positions, and renderer contract.
- ARCHITECTURE.md: current system structure and data flow.
- OPERATIONS.md: local development, tests, commit/deploy and Pages release process.
- CLOUDFLARE_WORKER.md: Worker deployment and recovery.
- This file: current handoff and actionable queue.

The authored image/paragraph pairing was already present in all six Topic/reading-level variants (30 figures total), but the shared CSS switched to a single-column stack at 820px. That breakpoint also affected tablet portrait layouts, so the side-by-side placement could appear not to be applied on tablets. The shared stacking breakpoint is now 720px: widths above it retain the authored `text-left` / `image-left` placement, while narrower phone layouts stack the pair. No topic-specific selectors or runtime adjacency inference were introduced.

The Pages workflow path filter now includes `styles.css` and `topics.css`, so future stylesheet-only changes trigger deployment. The obsolete runtime comment implying adjacency-based pairing was corrected to describe validation of authored wrappers.

Commit `94b1830ed5dfceaebf6e68f59aa841e590039c0d` passed the Pages workflow run **50943412462**: Python unit tests, vocabulary CLI check, site build, artifact upload, and Pages deployment all succeeded. The independent vocabulary pipeline workflow **50943412424** also passed. No manual Safari/iPad visual inspection is claimed.

## Topics vocabulary migration status

All three evergreen Topics articles are migrated for both reading levels (6 of 6 article/level variants). The saved editorial records contain 39 vocabulary cards in total:

| Topic | Ib cards | Da cards |
|---|---:|---:|
| How Does ChatGPT Work? | 6 | 6 |
| How Does a Firework Make a Flower? | 7 | 7 |
| Generative AI: A Helpful Tool, Not a Thinking Replacement | 6 | 7 |
| **Total** | **19** | **20** |

The implementation uses one shared vocabulary validator and positional marker renderer. The HTML adapter indexes all visible article text, including headings, paragraphs, list items, blockquotes, asides, figure captions, and div-based callouts. It maps saved positions back to original HTML offsets, including phrases spanning inline tags. The build rejects stale body hashes, incorrect first occurrences, invalid card counts, and overlapping spans. The legacy word-card sections are replaced at build time by normalized `dl.topic-vocab` markup. Browser-side Topics vocabulary text search has been removed; the browser retains only the pre-rendered markers and transforms the card/quiz presentation.

Regression coverage verifies all six Topic/level variants, marker/card parity, inline-markup source mapping, stale-hash rejection, and the actual site build. Python tests and vocabulary pipeline tests passed on the completed PR head in GitHub Actions runs **50737705572** and **50737705674**. The GitHub Pages build and deployment passed in run **50737705569** on merge commit `5902c7c494c46f788688390bcd454a68b995a594`. These are automated test/build/deployment results; no manual Safari/iOS visual inspection is claimed.

## Historical vocabulary migration status

The approved historical scope is 40 stories across the 16 December, 7 December, 25 November, and 27 September 2026 editions, plus three Topics articles as a separate scope.

| Edition | Migrated | Remaining |
|---|---:|---:|
| 16 December 2026 | 10 / 10 | 0 |
| 7 December 2026 | 10 / 10 | 0 |
| 25 November 2026 | 10 / 10 | 0 |
| 27 September 2026 | 10 / 10 | 0 |
| **Total** | **40 / 40** | **0** |

The 25 November story 5, “Australia's Monthly Inflation Measure Rises to 4.9%”, has been migrated. Ib has three cards/markers; Da has two. Its fixture/editorial pair is tests/fixtures/australia-inflation-story.md and tests/fixtures/australia-inflation-editorial.json.

The 25 November story 6, “Prices for Services in Japan Rise at Their Fastest Rate Since 1990”, has been migrated. Ib and Da each have three independently selected cards/markers. The story uses the Bank of Japan's October 2026 Services Producer Price Index report and Reuters coverage, and distinguishes business-to-business service prices from household prices. Its fixture/editorial pair is tests/fixtures/japan-services-prices-story.md and tests/fixtures/japan-services-prices-editorial.json; its end-to-end regression test is tests/test_2026_11_25_story_6_migration.py.

The 25 November story 7, “US Consumer Confidence Reaches Its Highest Level in Almost Two Years”, has been migrated. Ib and Da each have three independently selected cards/markers. The story uses The Conference Board's official November 2026 release and Reuters coverage, explains the index scale, and distinguishes current-condition and six-month-expectation subindices. Its fixture/editorial pair is tests/fixtures/us-consumer-confidence-story.md and tests/fixtures/us-consumer-confidence-editorial.json; its end-to-end regression test is tests/test_2026_11_25_story_7_migration.py.

The 25 November story 8, “Sanofi Agrees to Buy US Medicine Company for $41 Billion”, has been migrated. Ib and Da each have three independently selected cards/markers. The story distinguishes the $175 per-share offer from the approximately $41.0 billion total equity value and explains the remaining approval conditions. Its fixture/editorial pair is tests/fixtures/sanofi-insmed-story.md and tests/fixtures/sanofi-insmed-editorial.json; its end-to-end regression test is tests/test_2026_11_25_story_8_migration.py.

The 25 November story 9, “Factory Fire in Indonesia Kills 26 Workers”, has been migrated. Ib and Da each have three independently selected cards/markers. The child-facing copy retains confirmed casualty and missing-person figures while omitting unnecessary distressing details, attributes worker and company statements separately, and does not present the cause or possible negligence as established. Its fixture/editorial pair is tests/fixtures/indonesia-factory-fire-story.md and tests/fixtures/indonesia-factory-fire-editorial.json; its end-to-end regression test is tests/test_2026_11_25_story_9_migration.py.

The 25 November story 10, “Ebola Outbreak Continues in the Democratic Republic of the Congo”, has been migrated. Ib and Da each have three independently selected cards/markers. The copy uses WHO data current to 22 November, correctly distinguishes sustained community transmission in the DRC from linked cases in Kenya and Nigeria, and explains the international emergency classification without implying worldwide spread. Its fixture/editorial pair is tests/fixtures/ebola-bundibugyo-story.md and tests/fixtures/ebola-bundibugyo-editorial.json; its end-to-end regression test is tests/test_2026_11_25_story_10_migration.py.

The 27 September story 1, “Boeing Finds a Software Problem in Some 737 MAX Aircraft”, has been migrated. Ib and Da each have three independently selected cards/markers. The article clarifies the specific go-around scenario, the role of the flight-management computer and automated flight guidance, and that pilots remain in control. Its fixture/editorial pair is tests/fixtures/boeing-737max-software-story.md and tests/fixtures/boeing-737max-software-editorial.json; its end-to-end regression test is tests/test_2026_09_27_story_1_migration.py.

The 27 September story 2, “An AI Agent Finds a Way Around an Internet Block in a Test”, has been migrated. Ib and Da each have three independently selected cards/markers. The article uses OpenAI's primary incident report, distinguishes the DNS-filtering gap from general internet access, and documents the monitoring timeline and independent safeguards. Its fixture/editorial pair is tests/fixtures/openai-dns-agent-story.md and tests/fixtures/openai-dns-agent-editorial.json; its end-to-end regression test is tests/test_2026_09_27_story_2_migration.py.

The 27 September story 3, “Europe's Seas Had Their Hottest Summer Since 1982”, has been migrated. Ib and Da each have three independently selected cards/markers. The Da article was shortened while retaining the 21.6°C summer average, the 1982 satellite-record baseline, regional variation and ecological/fisheries implications. Its fixture/editorial pair is tests/fixtures/european-seas-heatwave-story.md and tests/fixtures/european-seas-heatwave-editorial.json; its end-to-end regression test is tests/test_2026_09_27_story_3_migration.py.

The 27 September story 4, “Singapore Uses AI to Check Government Computer Systems”, has been migrated. Ib and Da each have three independently selected cards/markers. The article distinguishes authorised penetration testing, code review and the role of human security experts. Its fixture/editorial pair is tests/fixtures/singapore-govtech-ai-security-story.md and tests/fixtures/singapore-govtech-ai-security-editorial.json; its end-to-end regression test is tests/test_2026_09_27_story_4_migration.py.

The 27 September story 5, “Eurozone Business Activity Grows Faster Than Expected”, has been migrated. Ib and Da each have three independently selected cards/markers. The articles distinguish the survey-based PMI indicator from official GDP data and explain the 50-point expansion/contraction threshold, manufacturing, services and input costs. Its fixture/editorial pair is tests/fixtures/eurozone-business-activity-story.md and tests/fixtures/eurozone-business-activity-editorial.json; its end-to-end regression test is tests/test_2026_09_27_story_5_migration.py.

The 27 September story 6, “The U.S. and China Plan Tariff Cuts on Some Goods”, has been migrated. Ib and Da each have three independently selected cards/markers. The story now distinguishes the proposed framework and selected product lists from tariff reductions already in force, and retains the $30 billion value in each direction with the two governments' publication dates. Its fixture/editorial pair is tests/fixtures/us_china_tariff_framework-story.md and tests/fixtures/us_china_tariff_framework-editorial.json; its end-to-end regression test is tests/test_2026_09_27_story_6_migration.py.

The 27 September story 7, “Malaysian Palm Oil Prices Fall to a Seven-Week Low”, has been migrated. Ib and Da each have three independently selected cards/markers. The rewrite preserves the December contract's 4,673 ringgit close, 99 ringgit / 2.07% daily fall, lowest close since 3 August, and the report's inventory outlook above 3.1 million metric tons. It explicitly distinguishes the futures-market price from supermarket prices. Its fixture/editorial pair is tests/fixtures/malaysian-palm-oil-story.md and tests/fixtures/malaysian-palm-oil-editorial.json; its end-to-end regression test is tests/test_2026_09_27_story_7_migration.py.

The 27 September story 8, “Wheat Prices Fall as Traders Expect More Black Sea Shipments”, has been migrated. Ib and Da each have three independently selected cards/markers. The rewrite retains the 2.1% fall to $6.92½ per bushel and the 3.1% weekly decline, while distinguishing traders' hopes for renewed Black Sea shipments from confirmed restoration of exports. Its fixture/editorial pair is tests/fixtures/black-sea-wheat-story.md and tests/fixtures/black-sea-wheat-editorial.json; its end-to-end regression test is tests/test_2026_09_27_story_8_migration.py.

The 27 September story 9, “A Ferry Capsizes in Indonesia; Search for Missing People Continues”, has been migrated. Ib and Da each have three independently selected cards/markers. The rewrite retains the route, date, people aboard, ongoing search and unconfirmed cause, but omits casualty totals and graphic details to keep the child-facing version factual without unnecessary distress. Its fixture/editorial pair is tests/fixtures/indonesia-ferry-rescue-story.md and tests/fixtures/indonesia-ferry-rescue-editorial.json; its end-to-end regression test is tests/test_2026_09_27_story_9_migration.py.

The 27 September story 10, “A Powerful Coastal Storm Hits the U.S. Northeast”, has been migrated. Ib and Da each have three independently selected cards/markers. The rewrite retains the storm's geographic scope, more than 100,000 peak outages, more than 73,000 customers still without power at the cited update, 445 cancelled flights and the National Weather Service's continuing hazard forecast. Its fixture/editorial pair is tests/fixtures/northeast-noreaster-story.md and tests/fixtures/northeast-noreaster-editorial.json; its end-to-end regression test is tests/test_2026_09_27_story_10_migration.py.

**Next action:** The approved News migration (40/40 stories) and Topics migration (3/3 articles, 6/6 reading-level variants) are implemented and deployed. The final visible-text indexing correction was merged as `5902c7c494c46f788688390bcd454a68b995a594`; Python tests, vocabulary pipeline tests, build, and GitHub Pages deployment passed in runs `50737705572`, `50737705674`, and `50737705569`, respectively. No manual Safari/iOS visual inspection is claimed.

## Known implementation limitation

Illustration-to-paragraph pairing still uses the older runtime adjacency enhancement (topic-figure-row). HTML-authored semantic pairing and shared size/side variants are the target architecture, not current deployed behavior. Do not claim otherwise until implementation and deployment are verified.

## Verification evidence

The 25 November story 5 migration was deployed from commit f9c9a3d16b3261c0b176ad56a02520fafea577a1. Python tests, vocabulary pipeline tests, website build, and Pages deployment passed in runs:

- Python tests: https://github.com/KH-sandbox/daily-english-news-reader/actions/runs/50284540136
- Vocabulary pipeline tests: https://github.com/KH-sandbox/daily-english-news-reader/actions/runs/50284540020
- Build and deploy: https://github.com/KH-sandbox/daily-english-news-reader/actions/runs/50284540004

The 25 November story 6 migration was merged in PR #43 (commit 1f3cc311d3d8ab16b43dfca78ed7bc7005af3879). Python tests passed in run 50718687665, vocabulary pipeline tests passed in run 50718687617, and the GitHub Pages build and deployment both passed in run 50718687635.

The 25 November story 7 migration was merged in PR #44 (commit ba1f07dcc1a6d375095f2eab7db88d2e6a264c7b). Python tests passed in run 50719012074, vocabulary pipeline tests passed in run 50719012097, and the GitHub Pages build and deployment both passed in run 50719012036.

The 25 November story 8 migration was merged in PR #45 (commit 1e1d0bdd07d585638ee3bf89f5a75192aa2cacdc). Python tests passed in run 50719308882, vocabulary pipeline tests passed in run 50719308897, and the GitHub Pages build and deployment both passed in run 50719308821.

The 25 November story 9 migration was merged in PR #46 (commit d8da2de6225cbd33ffd571c155267c408016d296). Python tests passed in run 50719586650, vocabulary pipeline tests passed in run 50719586657, and the GitHub Pages build and deployment both passed in run 50719586635.

The 25 November story 10 migration was merged in PR #47 (commit 265e55d28be71d655a31bf9a8ef63b50374b0390). Python tests passed in run 50719986132, vocabulary pipeline tests passed in run 50719986046, and the GitHub Pages build and deployment both passed in run 50719986081.

The September 27 story 1 migration was merged in PR #48 (commit 94430faf58c8d8b2649a38e30a00d29a5727ec6f). Python tests passed in run 50720320298, vocabulary pipeline tests passed in run 50720320297, and the GitHub Pages build and deployment both passed in run 50720320383.

The September 27 story 2 migration was merged in PR #49 (commit 07225dbf815dbef078bc991bae19c96bae216ed4). Python tests passed in run 50720625722, vocabulary pipeline tests passed in run 50720625758, and the GitHub Pages build and deployment both passed in run 50720625712.

The September 27 story 3 migration was merged in PR #50 (commit 01ed1610c69f0c6fa12b662224e5fdbcde19de60). Python tests passed in run 50720981405, vocabulary pipeline tests passed in run 50720981379, and the GitHub Pages build and deployment both passed in run 50720981349.

The September 27 story 4 migration was merged in PR #51 (commit 8d85ea9709e0d58dd11ab4eab8e6d3ff4934e809). Python tests passed in run 50721313307, vocabulary pipeline tests passed in run 50721313311, and the GitHub Pages build and deployment both passed in run 50721313401.

The September 27 story 5 migration was merged in PR #52 (commit 975ba62a9ed9cec30708fb6028e3de05eb2da7a9). Python tests passed in run 50721619121, vocabulary pipeline tests passed in run 50721619219, and the GitHub Pages build and deployment both passed in run 50721619129.

The September 27 story 6 migration was merged in PR #53 (commit e1f846605a5f0308c9575696393d2de93d22a5b6). Python tests passed in run 50725860771, vocabulary pipeline tests passed in run 50725860825, and the GitHub Pages build and deployment both passed in run 50725861184.

The September 27 story 7 migration was merged in PR #54 (commit 8de1274c63acd0d07e3c8f7a32629923e46c462e). Python tests passed in run 50726191049, vocabulary pipeline tests passed in run 50726190978, and the GitHub Pages build and deployment both passed in run 50726190945.

The September 27 story 8 migration was merged in PR #55 (commit 4b5bdd5741a11c944d3ef6c4acc1b0408bb7164d). Python tests passed in run 50726464025, vocabulary pipeline tests passed in run 50726463841, and the GitHub Pages build and deployment both passed in run 50726463984.

The September 27 story 9 migration was merged in PR #56 (commit 0ebfcf376afdfe6890b2a25160e3d5b9a5d65ec1). Python tests passed in run 50726833783, vocabulary pipeline tests passed in run 50726833754, and the GitHub Pages build and deployment both passed in run 50726833695.

The September 27 story 10 migration was merged in PR #57 (commit dc946e8c7002963f0b27da8d35f9cd0df9f8d18e). Python tests passed in run 50727237536, vocabulary pipeline tests passed in run 50727237788, and the GitHub Pages build and deployment both passed in run 50727237585.

The Markdown positional-marker hardening was merged in PR #42 (commit d60d2c4c20d4fcf19596579680b3075bac040c37). Python tests, vocabulary pipeline tests, site build, and Pages deployment passed in runs 50718432054, 50718431981, and 50718431988. The stale PR #37 was closed as superseded by #42.

No manual Safari/iOS visual inspection is claimed for these migrations.

## Documentation map

- PROJECT_SPEC.md: stable product behavior.
- DEVELOPMENT_RULES.md: cross-cutting constraints and decision criteria.
- CONTENT_GUIDELINES.md: news research and child-facing editorial rules.
- VOCABULARY_PIPELINE.md: vocabulary selection, saved positions, and renderer contract.
- ARCHITECTURE.md: current system structure and data flow.
- OPERATIONS.md: local development, tests, commit/deploy and Pages release process.
- CLOUDFLARE_WORKER.md: Worker deployment and recovery.
- This file: current handoff and actionable queue.


### 2026-12-22 — Fireworks topic sprite and section pairing

The fireworks topic uses a PNG 2×2 sprite sheet at `images/topic-fireworks.png`. Its cover thumbnail uses panel 0; both Da and Ib articles show three figures in separate explanatory segments (panels 1, 0, and 3). The timed-ascent panel 2 remains unused. All article figures use the small responsive size. Automated tests verify pairing structure and that every referenced sprite file exists.


## 2026-12-22 — Fireworks topic sprite replacement

- Fixed the topic data to reference the existing 2×2 PNG sprite at `images/topic-fireworks.png`. The data had still pointed to the deleted `images/topic-fireworks.avif`, which caused the browser to show empty image placeholders.
- Confirmed both Da and Ib article variants show three figures from the sprite, each in a separate explanatory segment: shell cutaway, launch mortar, and star-colour emission. No section contains multiple figures from this sprite. The timed-ascent panel remains unused because the current article layout does not need an additional image there.
- All four figure wrappers use the small image size. Reduced the shared small-figure maximum width to 180px on desktop and mobile so generated illustrations remain supporting visuals rather than dominating the prose.
- Added a regression test that verifies every Topic sprite path resolves to an existing repository asset.
- Automated tests, build, and Pages deployment are being verified for this correction. Manual Safari/iPad visual inspection has not been performed.


## 2026-12-22 — CSS layout consolidation

- Rebuilt `topics.css` around a single responsive CSS Grid contract for explicit paragraph/figure pairs. Removed float-based wrapping, conflicting minimum widths, and repeated mobile overrides.
- Image tracks now scale with the article column using bounded `clamp()` values. At widths up to 600px, text and image stack rather than forcing a narrow text column beside a fixed-size illustration. Standalone figures retain a separate compact width cap.
- Consolidated duplicate compressed mode-switch declarations and removed a repeated mobile `.level-row` assignment from `styles.css`; retained intentional breakpoint overrides for the shared header and news cards.
- Updated architecture documentation and regression tests to enforce the grid layout, responsive breakpoint, and absence of the previous float/min-width conflicts.
- Validation on commit `99a167a63e95f650bbd8a6727c32d4dafd45c2e2`: Python unit tests, vocabulary pipeline tests, site build, Pages artifact upload, and GitHub Pages deployment all succeeded (workflow run `51059589021`). Safari/iPad visual inspection remains a manual check.


## 2026-12-23 — Shared CSS and illustration layout normalization

- Replaced the edition-specific 16 December illustration class and conditional branch with a reusable sprite configuration (columns/rows) and generic structural modifier.
- Kept the illustration frame ratio exclusively in the shared `.story-illustration` rule. The 5×2 modifier now controls only sprite background scaling, so it cannot independently change card image dimensions.
- Simplified the key-term marker selector and removed unnecessary `!important` declarations.
- Consolidated CSS maintenance guidance: one responsive block per breakpoint, shared geometry at the base component, and no date/story-specific styling hooks.
- Automated build and test results are recorded in the commit/Actions run. Device-level visual inspection must be reported separately.


### 2026-12-23 — Correct 16 December sprite frame geometry

The earlier `news-2026-12-16-deploy.webp` asset was a legacy 400×160 sheet with ten 80×80 square cells. It was superseded by `images/news-2026-12-16.svg`, a 1600×360 sheet with ten 320×180 (16:9) panels. The shared `.story-illustration` frame remains 16:9 and the generic 5×2 modifier uses 500%×200% background scaling. The active template reference must point to the SVG; referencing the legacy WebP produces the wrong artwork and geometry.


### 2026-12-23 — 16 December news illustrations rebuilt as 16:9

- Replaced the 16 December 5×2 sprite with the newly generated landscape artwork. Each of the ten panels is composed as a 16:9 illustration and mapped in story-number order to the ten edition stories.
- The shared news illustration frame is 16:9; the sprite modifier controls only 5×2 background scaling.
- Supersedes the earlier square-panel geometry note below. Older square 16 December artwork is no longer the active asset.


### 2026-12-23 — Fix deployed News illustration asset reference

The 16 December News cards were still referencing `images/news-2026-12-16-deploy.webp` even though the replacement 16:9 artwork had been committed as `images/news-2026-12-16.svg`. Updated the canonical `templates/index.html` sprite configuration to reference the SVG. Updated `docs/OPERATIONS.md` to identify the active asset and dimensions. The legacy WebP remains in the repository but is no longer referenced by the reader. Confirm the Pages workflow build and deploy jobs, then verify the public SVG URL and the published page's template reference. Automated deployment does not replace manual Safari/iOS visual inspection.
