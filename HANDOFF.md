# Current handoff

**Snapshot date:** 2026-12-16  
**Repository:** `KH-sandbox/daily-english-news-reader`  
**Primary branch:** `main`  
**Source revision reviewed:** `866152afb99c72effab345e8bed5f0c40200c8b4`

## Current state

- Static English-news reader published through GitHub Pages.
- Latest edition in the repository at review time: **16 December 2026**.
- Each edition contains 10 stories: Science & Technology (4), Economy (4), World (2).
- Every story has a Da (age 10) and Ib (age 7) version.
- Reader features include archive selection, archive-wide search, topic filters, text-size controls, vocabulary cards, shared paragraph-scoped vocabulary highlighting across inline nodes for news and Topics, two Ib and three Da comprehension questions per story, with revealable answers, and per-story read status.
- Reading progress is stored separately for Da and Ib on the current device.
- PWA installation and offline caching are implemented.
- Read-completion celebrations include a small effect for an individual story and a larger 20-firework effect when an edition is completed.
- The reading-level selector is a Da / Ib segmented switch.
- A separate Topics mode is implemented with three evergreen topics, Da/Ib article variants, local search, illustrations, and per-topic completion state. The new `generative-ai-helpful-tool` Topic uses `images/topic-generative-ai.webp` with `spriteGrid: "3x3"`; the two existing Topics retain the legacy 2×2 default. Topic sprite rendering supports configurable grids through optional `spriteGrid` metadata; legacy records default to 2×2 and new 3×3 sheets are supported.

## Source layout

- `templates/index.html`: canonical reader template and front-end behavior.
- `editions/`: dated Markdown source editions.
- `topics/topics.json`: source data for evergreen Topics articles and their Da/Ib variants.
- `scripts/build.py`: parser, validation, and static-site build.
- `pwa/`: manifest, service worker, and icons.
- `images/`: edition illustration sprite sheets.
- `.github/workflows/pages.yml`: GitHub Pages build and deployment.

See `docs/` for the product, editorial, architecture, and operating specifications.

## Dictionary lookup and Cloudflare deployment

- Article readers can select a single word to open an in-page definition panel.
- The browser calls the separate Cloudflare Worker; API credentials are not embedded in the static site.
- Worker source is in `worker/src/index.js`; runtime configuration is `worker/wrangler.jsonc`.
- Worker name: `daily-english-dictionary`; production endpoint: `https://daily-english-dictionary.k-hara-aprl18.workers.dev`.
- Ib (`level=7`) uses Elementary Dictionary (`sd2`); Da (`level=10`) uses Learner's Dictionary (`learners`).
- Cache keys use the normalized word, with separate cached results per dictionary. Positive results have a 24-hour TTL and not-found results a 15-minute TTL in Cloudflare's location-scoped Cache API.
- **The existing Worker is already connected to this GitHub repository through Cloudflare Workers Builds. Do not treat Cloudflare as an unconnected new service or start a new integration by default.**
- Recorded Workers Builds settings: repository `KH-sandbox/daily-english-news-reader`; production branch `main`; root directory `worker`; build command empty; deploy command `npx wrangler deploy`; preview command `npx wrangler preview`; watched include path `worker/*`.
- A commit changing `worker/*` triggers the independent Worker deployment. Static-site changes use the separate GitHub Pages workflow.
- Cloudflare Workers Builds stores the GitHub connection and build settings in Cloudflare; `worker/wrangler.jsonc` stores the runtime configuration. The latter is not a backup of the dashboard connection.
- Required Cloudflare Secrets: `MW_ELEMENTARY_API_KEY` and `MW_LEARNERS_API_KEY`. Never commit or expose their values.
- Worker root path `/` has no homepage; use `/health` or `/define`.
- Full setup, deployment, troubleshooting, and verification instructions are in `docs/CLOUDFLARE_WORKER.md`; concise service details are in `worker/README.md`.

## CSS architecture and constraints

- styles.css contains shared shell/news-reader/dictionary styles; topics.css contains shared Topics page/article styles.
- **Prohibited:** CSS dedicated to an individual article or topic. No article/topic slug, ID, article-specific class, content-specific selector, or equivalent conditional may control an individual article's layout or appearance. Do not introduce article IDs merely as CSS hooks.
- Shared HTML structure must declare paragraph/illustration relationships and select reusable layout and image-size variants. CSS defines those variants centrally. JavaScript must not infer pairings from adjacency or move figures to repair markup.
- The current source still uses runtime adjacency pairing (topic-figure-row). HTML-authored pairing/size/side is the agreed target but is not yet implemented. Do not report it as deployed.

## Vocabulary highlighting architecture

- News vocabulary highlights are authored by `scripts/vocabulary_pipeline.py` from paragraph IDs and token indices. The resulting `<mark class="key-term">` elements must survive `scripts/build.py` and the browser renderer unchanged.
- News rendering must never search article text using TERM CARD labels, aliases, or surface forms to recreate highlights. The paragraph-scoped text-range matcher remains only for Topics, where the content model is separate.
- The shared CSS styles the pre-anchored `mark.key-term` element; CSS does not determine or locate vocabulary spans.

## Editorial and vocabulary workflow

- ChatGPT is the editorial author: it researches/selects news, verifies sources and facts, writes both age versions, selects vocabulary independently for Ib and Da, anchors each term to its first body occurrence in the same decision, and writes every mini-explainer.
- Do not delegate editorial selection or card generation to a separate model/API. Deterministic code may validate supplied paragraph/token indices, resolve source offsets, and render exactly one marker per card; it must not search for terms after selection.
- Vocabulary selection is zero to three terms per story per age level. Three is a maximum, not a quota.
- See `docs/CONTENT_GUIDELINES.md`, `docs/VOCABULARY_PIPELINE.md`, and `docs/OPERATIONS.md` for the canonical workflow.

## Documentation review cadence

- Review relevant documentation after approximately every three commits. Check for stale instructions and contradictions against the current code and editorial workflow, update `HANDOFF.md`, and commit the review. This rule is recorded in `AGENTS.md`.

## Verification status

The 7 December 2026 edition includes two age-appropriate Ib comprehension questions and answers per story. The build validates paired Ib questions, and the reader displays the question count for either level. The Worker unit-test workflow passed (9 tests). The production live smoke-test workflow passed (3 tests: health, Ib lookup, Da lookup) on 11 December 2026. This is historical evidence, not proof of the live state at the time of a future conversation. No interactive browser/device test of word selection in the published PWA has been performed yet.

## Vocabulary pipeline implementation (16 December 2026)

- The 16 December edition's El Niño story has been migrated to deterministic vocabulary cards. Ib has two cards (`El Niño`, `Drought`); Da has three (`El Niño`, `Sea-surface temperature`, `Drought`). Five first-occurrence markers are anchored to indexed body positions. The original story is retained as a fixture with ChatGPT-authored editorial JSON, and an end-to-end test compares renderer output byte-for-byte with the published story.
- The 16 December edition's Tokyo Metro story has also been migrated. Ib has one card (`Emergency battery`); Da has three (`Automatic train operation`, `Emergency stop`, `Emergency battery`). Four first-occurrence markers are anchored to indexed body positions. The original story and editorial JSON are fixtures; its end-to-end test checks hashes, exact first occurrences, marker/card parity, and byte-for-byte renderer parity.
- The 16 December edition's South Korea AI story has been migrated. Ib has one card (`AI helper`); Da has two (`AI model`, `AI agent`). Three first-occurrence markers are anchored to indexed body positions. The story now also notes the launch-day service disruptions reported by Yonhap and includes that follow-up source. Its source fixture and editorial JSON are under `tests/fixtures/`; the E2E test checks hashes, exact first occurrences, marker/card parity, preservation of source/quiz sections, and byte-for-byte renderer parity.
- The build validator now excludes inline HTML tags from Ib word counts. Vocabulary marker markup is not reader-visible prose and must not inflate the 75–175-word limit.
- The build strips only editorial `<mark class="key-term">` wrappers before Markdown conversion. Mistune's default HTML escaping remains enabled for other raw HTML. The browser then applies the visible highlight from the TERM CARD entries; literal markup is not exposed to readers.

- The Gaia article in the 7 December archive has been migrated to the deterministic vocabulary format: three independently selected terms each for Ib and Da, with first-occurrence markers and ChatGPT-authored mini-explainers. The original story text, source links, questions, and answers are preserved.

- Added a real-story end-to-end regression fixture for the Gaia article. The test runs `prepare` and `render-article` as subprocesses, checks body hashes and exact first-occurrence offsets for all six Ib/Da terms, verifies six markers for six cards, and confirms source/quiz sections are preserved without overwriting the input. The fixture and ChatGPT-authored editorial JSON live under `tests/fixtures/`.

- Replaced the previous API-capable vocabulary script with a deterministic two-command utility: `prepare` and `render-article`.
- `prepare` extracts the exact Ib/Da body text from one story and emits paragraph/token indices and SHA-256 hashes. ChatGPT makes all editorial decisions and authors all explanations in the conversation.
- `render-article` accepts the ChatGPT-authored editorial JSON, validates the saved first-occurrence token spans and exact source slices, rejects stale hashes/overlaps/duplicates/more than three terms, and renders exactly one marker per card. It preserves source, quiz, and answer sections and writes a separate output file.
- The script contains no API client, API key dependency, network request, or external model call. Its commands cannot select vocabulary or write definitions.
- Verification after the South Korea AI migration: PR vocabulary pipeline tests and Python tests passed (workflow runs 49787541091 and 49787541115). The post-merge Python tests, vocabulary pipeline tests, and GitHub Pages build/deployment are being checked (workflow runs 49787602424, 49787602368, and 49787602255). The South Korea AI end-to-end test verifies three exact first-occurrence markers and byte-for-byte renderer parity. No manual browser/device visual inspection was performed.

## Continuing work

1. Continue the user-approved audit of all 40 articles across four editions, one article at a time. As of 17 December, 11 stories have been migrated: Gaia (7 December story 1), tardigrades (7 December story 2; PR #16 merged and deployed), and all 10 stories in the 16 December edition. The audit is not complete.
2. For each story, assess factual accuracy, age-level quality, term usefulness/reusability, exact first occurrence, card/marker parity, and renderer parity. ChatGPT authors every editorial decision; no external LLM/API.
3. After each migration, run the vocabulary pipeline and complete GitHub Actions checks before merging and deploying.
4. After the tardigrade migration is merged and verified, continue with the next historical story in chronological order (7 December story 3), without bulk processing.
5. Keep this file current after meaningful work.

<!-- Archived continuation notes removed; see project docs for operating procedures. -->



## 2026-12-17 — 16 December edition vocabulary migration

Stories 5–10 of `editions/2026-12-16.md` have been migrated to the deterministic vocabulary renderer. Added six story fixtures and six editorial JSON fixtures, plus a parameterized end-to-end test for hashes, exact first-occurrence spans, card/marker counts, preserved sections, and edition parity. Vocabulary selection and definitions remain ChatGPT-authored; no external model/API is involved. Documentation reviewed and updated in line with the approximately three-commit review cadence.


## 2026-12-17 — Historical archive migration resumed

The next story in the user-approved 40-article audit is story 5 of `editions/2026-11-25.md`, “How Do Tardigrades Survive Without Water?”. PR #16 migrated the story to deterministic vocabulary anchors and replaces its previous card lists with one Ib card (“Survival state”) and three Da cards (“Anhydrobiosis”, “Storage cells”, and “Glass-like state”). The Ib body adds a short explanation phrase to introduce the reusable concept. The story's source links, questions, and answers are retained.

The migration includes `tests/fixtures/tardigrade-story.md`, `tests/fixtures/tardigrade-editorial.json`, and an end-to-end test that checks body hashes, exact first occurrences, marker/card counts, preserved source and quiz sections, and renderer parity. ChatGPT authored the term choices, anchor positions, rationales, and explanations; no external LLM/API is used. The first CI attempts exposed and helped correct fixture-hash and renderer-parity issues. Final vocabulary pipeline tests and Python tests passed on the merged revision. GitHub Pages workflow run 49987478166 completed successfully: unit tests, CLI check, website build, artifact upload, and deployment all passed. The deployed site is https://kh-sandbox.github.io/daily-english-news-reader/.


The 17 December historical migration was merged in PR #16 (merge commit `6260aa33ac506d283b8404af1c78ba18b596a247`). Post-merge Python tests, vocabulary pipeline tests, website build, and GitHub Pages deployment passed in workflow run `49987478166`.


## 2026-12-17 — 7 December archive, story 3

PR migration in progress for “Seabirds Help Scientists Find Ships Missing from Tracking Maps”. The article has been revised to distinguish vessels missing from AIS records from vessels known to have disabled their transmitters. It now correctly states that GPS trackers were used with northern gannets and Balearic shearwaters, while the Westland petrel was studied with a different logger; the paper reports the petrel's GPS was damaged, so its track could not be matched to vessel locations. The reported 32% minimum and 57% estimate apply to northern-gannet vessel-sound detections, not to a count of ships or proof of illegal activity.

The revised Ib/Da bodies introduce AIS, acoustic detection, and bycatch as reusable concepts. Vocabulary choices, first-occurrence anchors, rationales, and definitions are authored here; the fixture/editorial JSON and end-to-end test check exact spans, hashes, and rendered-edition parity. Source links, publication dates, comprehension questions and answers are preserved. Factual cross-check: the *Science Advances* paper (25 November 2026), DOI 10.1126/sciadv.aeh2224, and Nature Research Highlight (2 December 2026), DOI 10.1038/d41586-026-03903-5.


The seabirds migration was merged in PR #17 (merge commit `99c5b6db9be6aee068c01aacd08141283fbb624a`). Vocabulary pipeline tests and Python tests passed; Pages workflow run `49987865983` completed successfully, including build and deployment. Published site: https://kh-sandbox.github.io/daily-english-news-reader/.


## 2026-12-17 — 7 December archive, story 4

PR migration in progress for “Baby Squid Grow Brain Cells in a Surprising Place”. The article is revised to identify the studied animal as the hummingbird bobtail squid (*Euprymna berryi*), remove the unsupported precise “three or four months” wording from the earlier version, and explain the two anterior chamber organs near the eyes. The Da version explains the researchers' term “neural fountains” (*fontes neurales*) and distinguishes these organs from the central nervous system. The Ib version uses simpler language while preserving the key discovery.

Vocabulary terms are “Neural fountains” and “Neuron” for Ib; “Neuron”, “Central nervous system”, and “Neural fountains” for Da. The fixture/editorial JSON and E2E test validate body hashes, first-occurrence indices, marker/card parity, and renderer parity. Factual cross-check: the *Science* paper published 3 December 2026 (DOI 10.1126/science.aee8374), MBL research summary published 3 December 2026, and Harvard FAS researcher Q&A.


The squid-brain migration was merged in PR #18 (merge commit `1954f9339ba7020760e163d16485d551a3710925`). Python tests, vocabulary pipeline tests, site build, and Pages deployment passed in workflow run `49988213430`.


## 2026-12-17 — 7 December archive, story 5

PR migration in progress for “Could Japanese Food Travel Farther by Ship?”. The article is revised to distinguish the announced demonstration from a proven commercial service. It now identifies Kamigumi's role in port and international logistics, Cool Innovation's non-frost cooling/freshness-preservation technology, and the Tokyo co-creation project context without inventing technical details not present in the company announcement.

Ib vocabulary: “Cold chain” and “Non-frost cooling”. Da vocabulary: “Logistics”, “Non-frost cooling”, and “Cold chain”. Added source fixture, editorial JSON, and an E2E test for hashes, exact first occurrences, and renderer parity. The official Kamigumi announcement is dated 4 December 2026: https://www.kamigumi.co.jp/news/news2026/press_20261204/.


The Japanese food sea-transport migration was merged in PR #19 (merge commit `2932d5e79ecf835f05c821f1ec736753699913e6`). Python tests, vocabulary pipeline tests, website build, and GitHub Pages deployment all passed in workflow run `49988619571`.


## 2026-12-17 — 7 December archive, story 6

PR migration in progress for “Mercedes-Benz Makes a Deal to Keep Its German Factories”. The article is revised to distinguish the announced key-points agreement from final implementation: the parties recommend acceptance, but responsible bodies on both sides must still approve it. It preserves the €7 billion-plus investment commitment, the additional 2.5 weekly hours without additional pay, and the planned payment changes through 2031.

Ib terms: “Investment” and “Compromise”. Da terms: “Collective bargaining”, “Investment”, and “Compromise”. The new Da explanation introduces collective bargaining as the negotiation process between an employer and worker representatives. The fixture/editorial JSON and E2E test verify exact first-use anchors, hashes and renderer parity. Factual source: Mercedes-Benz Media, 5 December 2026, https://media.mercedes-benz.com/en/article/60bb540f-35c5-4ce1-9e84-b194aa1b812f.


The Mercedes-Benz historical story migration was merged in PR #22 (merge commit `660d8ab1f0288083d5bb4c3a370155090e477e48`). Python tests, vocabulary pipeline tests, website build, and GitHub Pages deployment passed in workflow run `49989114656`.


## 2026-12-17 — 7 December archive, story 7

PR migration in progress for “OECD Says the World Economy Is Still Growing”. The previous article stated a 2025 world-growth figure that is not supported by the linked report's key figures, so the revised story removes it and uses the report's published global GDP growth projections: 3.2% for 2026 and 3.3% for both 2027 and 2028. It distinguishes global GDP growth from personal income and explains that AI-related trade and investment support growth, while higher energy prices and borrowing costs create risks. The Ib version now explains “world economy” and “inflation” in simpler language.

Ib terms: “Forecast” and “Inflation”. Da terms: “Gross domestic product (GDP)”, “Forecast”, and “Inflation”. Added fixture, editorial JSON and E2E test. Factual source: OECD Economic Outlook, published 4 December 2026; key figures and projections at https://www.oecd.org/en/publications/2026/12/oecd-economic-outlook-volume-2026-issue-2_a0662bef.html.


The OECD global-growth migration was merged in PR #23 (merge commit `87771d7fa2c4f5d4315cc2226af626d7c1a147f0`). Python tests, vocabulary pipeline tests, site build, and Pages deployment passed in workflow run `49989589198`.


## 2026-12-17 — 7 December archive, story 8

PR migration in progress for “Britain Approves 16 Projects to Store Electricity”. The article now distinguishes approval to proceed to final investment decisions/construction from projects already being operational. It preserves the portfolio breakdown (12 battery projects, three pumped-storage hydro stations, one compressed-air project), the 7.65 GW combined capacity, and the government's projected system-cost savings. The Da version explains that long-duration storage is defined as eight hours or more at full power.

Ib terms: “Energy storage” and “Renewable energy”. Da terms: “Long-duration electricity storage”, “Pumped-storage hydropower”, and “Compressed-air energy storage”. Added fixture, editorial JSON and E2E test. Sources: UK Department for Energy Security and Net Zero, 4 December 2026, https://www.gov.uk/government/news/britain-backs-super-batteries-and-first-pumped-hydro-in-40-years; Ofgem, 4 December 2026, https://www.ofgem.gov.uk/press-release/ofgem-gives-green-light-first-wave-long-duration-electricity-storage-projects.


The Britain electricity-storage migration was merged in PR #24 (merge commit `656a68d0830b1a53cd2cc4cc021b02fafdbdeac7`). Python tests, vocabulary pipeline tests, site build, and GitHub Pages deployment passed in workflow run `49989938279`.


## 2026-12-17 — 7 December archive, story 9

PR migration in progress for “Namibia Reaches a Milestone Against an Eye Disease”. The Da version has been corrected to reflect WHO's account: Namibia did not need a dedicated trachoma programme; it reviewed the evidence, conducted population-based surveys in Kunene and Zambezi, integrated detection and management into routine services, and continues surveillance. The article distinguishes elimination as a public health problem from eradication or the impossibility of future cases. It also clarifies the disease's bacterial cause and the complication trichiasis.

Ib terms: “Trachoma” and “Surveillance”. Da terms: “Trachoma”, “Public health problem”, and “Disease surveillance”. Added fixture, editorial JSON and E2E test. Source: WHO, 2 December 2026, https://www.who.int/news/item/02-12-2026-namibia-eliminates-trachoma-as-a-public-health-problem.


The Namibia trachoma migration was merged in PR #25 (merge commit `81b55455c73f0b968abd7ce0ba01c9e2f60b17ef`). Python tests, vocabulary pipeline tests, site build, and GitHub Pages deployment passed in workflow run `49990312174`.


## 2026-12-17 — 7 December archive, story 10

PR migration in progress for “More People in Indonesia Are Receiving HIV Treatment”. The article now distinguishes treatment coverage (the share of people who need treatment and receive it) from the total number of people living with HIV. It adds the source's annual rate-of-progress comparison, notes that antiretroviral therapy controls HIV but does not cure it, and includes the reported return of around 50,000 people to treatment through community collaboration. It also identifies stigma as a barrier to care without sensationalising the topic.

Ib terms: “Treatment coverage” and “Antiretroviral medicine”. Da terms: “Treatment coverage”, “Antiretroviral therapy (ART)”, and “Stigma”. Added fixture, editorial JSON and E2E test. Source: United Nations in Indonesia, 1 December 2026: https://indonesia.un.org/en/326869-world-aids-day-2026-indonesia-increases-hiv-treatment-coverage-nearly-50/.


The Indonesia HIV treatment migration was merged in PR #26 (merge commit `0757dde3aa6619caa1f3ff35dda6d084c614ea8a`). Python tests, vocabulary pipeline tests, site build, and GitHub Pages deployment passed in workflow run `49990720359`. This completes all 10 stories in the 7 December edition; together with the 16 December edition, 20 of the 40 stories are now migrated. The next article is story 1 in `editions/2026-11-25.md`.


## 2026-12-17 — 25 November archive, story 1

PR migration in progress for “A Pakistani Astronaut Travels to China's Space Station”. The article now uses the astronaut's full name, Muhammad Zeeshan Ali, and updates the original forward-looking account with the completed mission outcome: after about five days at Tiangong, Ali returned to Earth on 30 November aboard Shenzhou-23. It distinguishes his role as payload specialist from the Chinese crew's command and engineering roles and explains the in-orbit handover.

Ib terms: “Space station”, “Orbit”, and “Payload specialist”. Da terms: “Orbit”, “Payload specialist”, and “In-orbit handover”. Added fixture, editorial JSON and E2E test. Sources include Reuters (25 November 2026), Xinhua via the State Council Information Office (25 November 2026), and Pakistan's Ministry of Planning November 2026 newsletter.


The Pakistani astronaut migration was merged in PR #28 (merge commit `0fb49659ea047ddb6f885578af520397b4c80ff1`). Python tests, vocabulary pipeline tests, site build, and GitHub Pages deployment passed in workflow run `49991374233`. The audit is now at 21/40 articles; the next story is story 2 in `editions/2026-11-25.md`.


## 2026-12-17 — 25 November archive, story 2

PR migration in progress for “Amateur Astronomers Use AI to Search for Distant Planets”. The original Da card “Quantum state” was unrelated to this article and has been removed. The article now reflects the OpenAI source's full account: Bond's Kepler search, Byrd's TESS and other archive searches, the two Kepler signals, the independent SETI review and Kuber Mehta's independent 13.8-day signal, plus Byrd's 49 candidates and follow-up status. It distinguishes candidate signals from confirmed exoplanets and explains other causes of dimming.

Ib terms: “Exoplanet” and “Transit”. Da terms: “Exoplanet”, “Transit”, and “False positive”. Added fixture, editorial JSON and E2E test. Source: OpenAI, 24 November 2026, https://openai.com/index/searching-for-distant-planets-with-astra/.


The AI exoplanet-search migration was merged in PR #29 (merge commit `b4438f1f3456b98099f798532e9312739ba392b1`). Python tests, vocabulary pipeline tests, site build, and GitHub Pages deployment passed in workflow run `49991836104`. The audit is now at 22/40 articles; the next story is story 3 in `editions/2026-11-25.md`.


## 2026-12-17 — 25 November archive, story 3

PR migration in progress for “Special Light Transfers Rotational Motion to a Superconductor”. The article is clarified to avoid implying that the physical sample or an electric current spins: the rotating pattern is in the superconducting quantum state (the Higgs-mode oscillation). The research paper is added as a source (DOI 10.1103/lwp9-xjym; *Physical Review Letters*, 27 November 2026).

Ib terms: “Superconductor” and “Optical vortex”. Da terms: “Superconductor”, “Orbital angular momentum”, and “Optical vortex”. Added fixture, editorial JSON and E2E test. Source: University of Tokyo press release, 24 November 2026, https://www.s.u-tokyo.ac.jp/en/press/11292/.


The superconductor-light migration was merged in PR #30 (merge commit `64adfb9246f775ed1f7bfe15306c7f5c16c01cf1`). Vocabulary pipeline tests, Python tests, website build, and GitHub Pages deployment passed in workflow run `49992364341`. The audit is now at 23/40 articles; the next story is story 4 in `editions/2026-11-25.md`.


## 2026-12-17 — 25 November archive, story 4

PR migration in progress for “Meta Brings Its AI Assistant Muse to the United Kingdom”. The story is updated to distinguish Muse from a conventional chatbot, explain the connector model, and describe user controls more completely: users select connector access, approve important actions, can review activity, and may opt out of using interactions for AI training. It also includes the dedicated cloud virtual computer, the separation of its data from Meta's advertising systems, and the fact that Muse cannot access passwords or payment methods.

Ib and Da terms: “AI agent”, “Connector”, and “Permission”. Added fixture, editorial JSON and E2E test. Source: Meta, 23 November 2026 (updated 24 November 2026), https://about.fb.com/news/2026/11/introducing-muse-in-the-uk-a-personal-ai-agent-you-control/.


The Meta Muse UK migration was merged in PR #32 (merge commit `e5c4c763d423dd32ea31224223319340f1a7d2be`). Vocabulary pipeline tests, Python tests, website build, and GitHub Pages deployment passed in workflow run `49992945026`. The audit is now at 24/40 articles; the next story is story 5 in `editions/2026-11-25.md`.


## 2026-12-18 — 16 December edition, articles 4–10

Re-authored the vocabulary selections for stories 4–10 from their article bodies. Each Ib and Da version now has three independently selected reusable concepts, with exact first-occurrence spans and matching mini-explanations. Added the South Korea AI fixture to the seven-story end-to-end regression test and updated the pipeline guidance to make three terms the target when three worthwhile concepts are available.

For article 8, the Ib explanation now introduces fossil fuels, offshore facilities, and decommissioning in age-appropriate language. For article 9, the Ib explanation introduces interim trade agreement, investment, and market access. Both edits were kept within the edition's 75–175-word limit. Source attribution, comprehension questions, and answers were preserved.

The seven-story regression test verifies body hashes, token positions, first occurrences, three cards per level, six rendered markers per story, and byte-for-byte parity between renderer output and the edition. The full Python test suite passed (30 tests), the site build passed, and GitHub Pages deployment succeeded in workflow run `50205825487` (18 December 2026). The final edition commit is `920658659f16a05641b172d61a18e81deaac1922`.


## 2026-12-18 — 16 December edition, article 1 positional migration

Article 1, “ChatGPT Notices Signs of a Stroke During a Computer Chat”, is now included in the deterministic prepare/render workflow. The earlier edition had three Ib cards and three Da cards but no inline markers in either body. The story fixture and editorial JSON now preserve all source, question, and answer sections while anchoring each card at its first exact occurrence in the indexed body. The Ib “Symptom” card was replaced with “Transient ischemic attack (TIA)” because the body did not contain an exact occurrence of “symptom”; the replacement is a central, reusable concept present in the article text. Both age levels now have three cards and three markers. The edition regression test now covers article 1 in addition to articles 4–10; articles 2 and 3 retain their dedicated end-to-end tests. The new first-occurrence validator rejects later duplicate selections before rendering; marker insertion itself remains offset-only.


## 2026-12-18 — 7 December edition vocabulary migration

Re-authored the Ib vocabulary selection for all ten stories in `editions/2026-12-07.md`. Every Ib version now has three useful terms, each with an exact first-occurrence anchor, saved paragraph/token indices, rationale, and child-facing explanation. The article fixture, editorial JSON, and published edition were updated for each story; the source fixture bodies remain unmarked, while the published edition is rendered from the saved offsets. Da selections were retained.

The ten stories now contain 30 Ib cards/markers and 30 Da cards/markers (60 total). Every one of the twenty reading versions has exactly three cards and three markers. First-occurrence positions are validated by the editorial validator; marker insertion remains offset-only. Story-specific end-to-end tests verify body hashes, saved positions, first occurrences, card/marker parity, and exact renderer parity with the published edition. The 7 December archive now has the expected section layout: Science & Technology (4), Economy (4), and World (2).

The final main-branch revision is `5232102e988703a8b08015f4ee277e57db03261a`. Python tests, vocabulary pipeline tests, website build, and GitHub Pages deployment all passed in workflow runs `50238471674`, `50238471634`, and `50238471792`, respectively.


## 2026-12-18 — 25 November archive, story 5

Story 5, “Australia's Monthly Inflation Measure Rises to 4.9%”, has been migrated to saved-position vocabulary anchors. The Ib body now introduces “cost of living” naturally and has three cards: “Price measure”, “Inflation”, and “Cost of living”. Da has two cards: “Monthly CPI indicator” and “Trimmed mean inflation”; a third card was not added because the remaining candidate concepts would be redundant or weak. The story fixture is `tests/fixtures/australia-inflation-story.md`, with editorial positions and explanations in `tests/fixtures/australia-inflation-editorial.json`. The E2E test checks hashes, first exact occurrences, renderer parity, and preservation of source and quiz sections.

The migration was deployed from commit `f9c9a3d16b3261c0b176ad56a02520fafea577a1`. Python tests, vocabulary pipeline tests, build, and GitHub Pages deployment passed in workflow runs `50284540136`, `50284540020`, and `50284540004`.
