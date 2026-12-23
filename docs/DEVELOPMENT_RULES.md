# Development constraints and decision criteria

This document is the cross-cutting policy for product, content, architecture, and release decisions. It separates non-negotiable constraints from defaults that require editorial or engineering judgment.

## 1. Authority and conflict resolution

Apply requirements in this order:

1. The user's latest explicit instruction for the current task.
2. Previously approved user decisions and requirements that remain applicable.
3. The current product specification and the domain-specific rules linked below.
4. Existing implementation and tests, as evidence of current behavior—not as permission to contradict an approved requirement.
5. General engineering or editorial convention.

If two approved requirements conflict, do not silently choose one. Identify the conflict, preserve the more restrictive safety/privacy constraint where relevant, and ask for a decision when the conflict changes user-visible behavior. If documentation conflicts with code, inspect source and tests, determine which is stale, and update the appropriate side. Do not treat an accidental implementation as an approved design decision.

## 2. Requirement classes

| Class | Meaning | Decision rule |
|---|---|---|
| Hard constraint | Must always hold | Do not trade it away for convenience or speed |
| Release gate | Must pass before declaring the change complete | Fix failures; do not report an unverified deployment |
| Default | Preferred behavior | Deviate only for a concrete, documented reason |
| Editorial judgment | Requires contextual quality assessment | Apply the editorial criteria; do not replace with a mechanical heuristic |
| Known limitation | Current behavior that is not yet the target | State it accurately; do not imply it is fixed |

## 3. Product and content invariants

- The reader has two levels: Ib (age 7) and Da (age 10). Both versions describe the same underlying event without contradiction.
- A dated edition contains exactly 10 stories in this order: Science & Technology (4), Economy (4), World (2).
- The archive opens the newest available edition and retains older editions.
- Each story has source attribution, age-appropriate questions and corresponding answers, and independently curated vocabulary.
- News freshness is measured against the edition date: normally published within approximately five days. A justified exception must be identified as such.
- Topics are evergreen explainers and remain a separate content/rendering path from dated news.
- The published site is public. noindex is discoverability guidance, not access control.
- Reading progress is device-local; do not imply account sync or cross-device persistence.

Detailed editorial rules and exact Markdown structure are in CONTENT_GUIDELINES.md. Vocabulary authorship, saved positions, and renderer invariants are in VOCABULARY_PIPELINE.md.

## 4. Non-negotiable implementation constraints

### Source of truth and generated output

- Edit templates/index.html, not generated root index.html.
- Edit editions/*.md, not generated editions.json.
- topics/topics.json is the Topics source.
- scripts/build.py is authoritative for the current static-site build and structural validation.
- _site/, root index.html, and editions.json are generated artifacts. Regenerate them through the build; do not hand-maintain them.

### Vocabulary marker integrity

- News markers are generated from ChatGPT-authored paragraph/token positions and stored editorial data.
- The first exact occurrence in reading order is mandatory.
- A body hash or source-slice mismatch is a hard error.
- Rendering must not search for a replacement occurrence, apply fuzzy matching, or fall back to a later match.
- Each card has exactly one corresponding marker, and the published edition must match deterministic renderer output.
- During Markdown conversion, restore only balanced positional `<mark class="key-term">` wrappers. Keep unrelated raw HTML escaped; reject unclosed positional markers and leave unmatched closing tags escaped.
- Topic vocabulary markers are generated from saved positions at build time; the browser must not search article text to reconstruct vocabulary highlights.
- Topic illustrations must be paired with their intended paragraph in `topics/topics.json` using a `topic-media-pair` wrapper. Each wrapper declares a shared layout variant (`text-left`, `image-left`, or `standalone`) and image-size variant (`small`, `medium`, or `large`).
- Runtime JavaScript must validate and render these authored relationships without inferring adjacency, moving figures, or selecting a paragraph heuristically.

### CSS and content layout

- Never create styling or layout rules dedicated to one article or one Topic. Do not use story/topic slugs, IDs, one-off classes, content-specific selectors, or equivalent JavaScript conditionals as styling hooks.
- Prefer reusable structural and visual variants selected in content markup.
- HTML/data must express semantic relationships such as which paragraph an illustration belongs to. JavaScript must not infer pairings from adjacency or move elements to repair missing structure.
- A new visual requirement should improve the shared system rather than introduce a one-off exception.
- Every Topic illustration must be inside exactly one valid authored media-pair wrapper. Build validation and regression tests must reject missing wrappers, invalid variants, or incorrect paragraph/figure counts.

### Illustration integrity and responsive controls

- Treat SVG as XML, not as an opaque image blob. Escape reserved characters and validate every published SVG during the build; malformed image markup must fail the build.
- Include all image assets, including lazily fetched news sprites, in the Service Worker build fingerprint. News image fetches must prefer the network while retaining a cached offline fallback.
- Shared mobile header controls must remain visible and operable at phone widths. Da/Ib options must not be clipped or overlap the archive selector in either News or Topics mode. Use shared responsive layout rules and regression tests; do not add edition-specific styling.

### Dictionary service and secrets

- The dictionary is a separate Cloudflare Worker. Do not merge its deployment assumptions with GitHub Pages.
- The existing Worker/Workers Builds connection is already established. Do not create a second Worker or reconnect GitHub by default.
- API keys belong only in Cloudflare Secrets. Never commit, print, or expose secret values.
- Ib and Da dictionary selection is automatic from reading level; do not expose a dictionary-choice control to readers.

### Dependencies and scope

- Make the smallest complete change that satisfies the approved requirement.
- Do not add a dependency where existing platform/project code is sufficient.
- Do not silently remove existing behavior, data, or history.
- Do not automate destructive cleanup or delete source artifacts unless explicitly authorized.

## 5. Editorial decision criteria

When choosing stories, prioritize verified significance, source quality, timeliness, category fit, diversity, and child suitability. Do not fill the 10-story quota with weak stories. Distinguish established facts from estimates, proposals, forecasts, preliminary results, and interested-party claims.

When writing for children, simplify language rather than facts. Preserve material qualifications, units, dates, and uncertainty. Avoid frightening or unnecessarily distressing detail where it is not essential to understanding the news.

Vocabulary is not a difficulty-word list. Select zero to three reusable concepts per level. Aim for three only when three genuinely worthwhile candidates exist. Prefer subject-area concepts and mechanisms; reject basic everyday terms, story-specific names by default, and redundant candidates. Ib and Da are assessed independently. Each card must explain what the concept is and how it works or why it matters, in natural age-appropriate English.

Questions must test comprehension of important content, not trivia or guessing. Answers must directly correspond to the questions and be supported by the article.

## 6. Engineering decision criteria

- Prefer deterministic, testable transformations over runtime heuristics when exact authored data exists.
- Keep content authoring separate from mechanical validation and rendering.
- Fail closed on stale hashes, invalid offsets, malformed source structure, and missing required configuration; do not silently repair ambiguous input.
- Preserve accessibility, responsive behavior, reduced-motion support, and offline behavior when changing the interface.
- Keep state and persistence behavior explicit. Do not imply server-side or cross-device persistence where only local storage exists.
- Avoid duplicated sources of truth. Generated output must be reproducible from canonical inputs.

## 7. Release gates and verification evidence

A change is complete only when the relevant checks have actually passed.

### Content or build changes

1. Run python scripts/build.py and resolve all validation errors.
2. Run PYTHONPATH=scripts python -m unittest discover -s tests -v.
3. Run python scripts/vocabulary_pipeline.py --help when vocabulary tooling or its integration changes.
4. Review the full diff, including generated files.
5. For user-visible changes, inspect a local preview at relevant viewport sizes. Record browser/device checks separately; do not infer them from a successful build.
6. For historical multi-story migrations, commit and deploy each story independently. Verify both Pages build and deploy jobs before starting the next story.

### Worker changes

1. Run npm run test:worker from the repository root.
2. Verify the Cloudflare Workers Builds deployment independently from Pages.
3. Check /health, then test both /define routes (level=7 and level=10).
4. Confirm secrets are configured without exposing their values.

### Evidence and reporting

- Distinguish unit tests, build, deployment, live smoke tests, and manual browser/device inspection.
- A successful build is not a successful deployment. A successful deployment is not proof that runtime secrets or external APIs work.
- Report the commit and workflow run when available. State any unperformed check explicitly.
- Documentation-only commits do not trigger Pages under the current workflow path filter. Do not claim a deployment occurred unless a workflow actually ran.

## 8. Documentation ownership map

| Document | Owns | Must not become |
|---|---|---|
| PROJECT_SPEC.md | Stable product behavior and user-facing scope | A chronological work log |
| DEVELOPMENT_RULES.md | Cross-cutting constraints, decision hierarchy, release gates | A duplicate of every detailed procedure |
| CONTENT_GUIDELINES.md | News research, child writing, sources, questions, edition structure | A code/deployment manual |
| VOCABULARY_PIPELINE.md | Term selection, exact anchor data, JSON contract, deterministic rendering | A dated migration diary |
| ARCHITECTURE.md | Actual components, data flow, source/generated boundaries, runtime behavior | An aspirational design document |
| OPERATIONS.md | Local commands, tests, commit/deploy and verification procedures | A product requirements catalogue |
| CLOUDFLARE_WORKER.md | Worker-specific connection, secrets, deploy, recovery and live checks | A Pages runbook |
| HANDOFF.md | Current state, verified progress, next actionable task, known blockers | A permanent history of intermediate attempts |
| AGENTS.md | Short instructions telling agents which canonical documents to read and obey | A parallel copy of the full policy |

## 9. Maintenance

After a material behavior or policy change, update the owning document and any affected cross-reference. Review documentation against code after roughly three substantive commits, or sooner when contradictions are found. Remove obsolete status claims rather than appending another contradictory note. Keep historical migration evidence concise and verifiable.