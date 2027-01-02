# עברית היום — Daily Hebrew Reading

A static daily magazine for learners reading modern spoken Israeli Hebrew.
Each new issue has separate Alef, Alef Plus, and Bet editions with sourced CURRENT stories, realistic EVERYDAY situations, natural DIALOG conversations, sourced HISTORY stories, one grouped SHORTS page, and a daily common-verb practice page at configurable reading levels.
Almost all Hebrew text is selectable for Russian or English translation.

The repository contains a complete sample issue, so the site can be built and tested without an OpenAI key. The production URL is expected to be `https://teomant.github.io/daily-hebrew-reading/`.

## What is included

- Separate edition homes, archives, dated issues, and fixed-level article pages in the selected “Jerusalem Journal” design.
- Offline archive migration with preserved text and translations, plus compatibility for old links.
  See [Separate reading editions](docs/editions.md) for the format, routes, language profiles, and migration commands.
- Configurable reading levels (`א`, `א+`, `ב` initially) and interface/translation locale registries (`ru`, `en` initially).
- Persisted reading level, translation language, interface language, and Hebrew font (print or handwriting) preferences.
- Keyboard, hover, and tap translation popovers.
- Source links and optional externally hosted, attributed source images with graceful failure.
- Staged OpenAI Responses API generation: web-enabled CURRENT/HISTORY discovery returns compact screening records, strict duplicate review and deterministic selection choose publishable subjects, batched web-enabled requests deeply research only selected HISTORY stories, separate no-web planners create the full generated stories and SHORTS items, and writing handles each full story or short item separately for each level with lexical units and contextual translations.
- A normal 2 CURRENT / 3 HISTORY / 3 EVERYDAY / 2 DIALOG / 1 SHORTS / 1 VERBS-page target mix (12 pages per edition).
  Generated material draws from three pools: essential situations such as healthcare or documents, ordinary routines such as shopping or transport, and experiences such as cooking or trips.
  The five full generated stories target two essential and three routine topics; eleven planned SHORTS target five essential and six routine topics.
  These are editorial targets, not publication gates.
  Each SHORTS item is a two-or-three-sentence mini-situation planned and adapted independently.
  Valid items are kept, fresh replacements are planned after failures, and any remaining valid items (up to eleven) are collected on one page.
  Missing sourced stories reduce the issue size instead of expanding the fixed generated allocation.
- A sourced discovery pool of up to 18 candidates, with no minimum: up to six compact CURRENT and twelve preferred HISTORY leads within the research budget. CURRENT stays within Israel on every pass, using local reporting, municipal updates, and relevant public-service announcements; nonlocal CURRENT candidates are rejected in review. The first two HISTORY attempts focus on Israeli material across varied reference, library, archive, cultural, municipal, educational, and biographical sources; a third attempt may search Jewish history and culture outside Israel for remaining HISTORY slots. Every HISTORY brief must establish an explicit Israeli or Jewish connection. No HISTORY family or source collection has a fixed quota. The strongest surviving subjects are selected in editorial order; invalid or duplicate candidates are removed individually. Reviewed but unselected HISTORY candidates remain reserves, with Israeli candidates ahead of worldwide fallbacks.
- Research allocates 25 web-tool calls, with a requested maximum of eight per response.
  Discovery can use up to 17 calls while keeping eight for history research and three for each later discovery pass.
  If each response uses its full allowance, the three discovery passes receive eight, six, and three calls.
  Unused allowances remain available to later requests.
  Reported usage above a requested allowance produces a budget warning and reduces the remaining budget.
  Prefer well-documented historical developments over isolated archive objects.
  Budget exhaustion keeps supported articles and can reduce the issue size.
- Completed responses and final content are saved for [generation recovery](docs/editions.md#generation-recovery).
- Safe same-day append behavior; existing stories are preserved, duplicates are rejected, and new entries are only EVERYDAY or DIALOG in any mix.
  The combined issue is ordered VERBS, SHORTS, EVERYDAY, DIALOG, CURRENT, HISTORY without changing story text.
- Content validation, tests, daily/manual GitHub Actions, and GitHub Pages deployment.

HISTORY discovery and research both receive the [source guide](prompts/history-sources.md) with starting points for biographies, legislation, press, music, heritage sites, toys, technology, and company history. The guide supports relevant Israeli and international archives, museum collections, scholarship, and independent reporting. Wikipedia can provide leads and well-sourced background. Follow its references and cite the consulted sources that substantiate the historical details.

The full English product requirements are in [docs/product-specification.md](docs/product-specification.md). The earlier design choices remain available in [design-previews/README.md](design-previews/README.md).

## Local build

Python 3.12 or newer is recommended. Building and testing the sample requires no third-party packages:

```bash
python -m src.validate_content
python -m unittest discover -s tests -v
python -m src.build_site --base-path /
python -m http.server 8000 --directory dist
```

Open `http://localhost:8000/`. Omit `--base-path /` for the production GitHub Pages build.

Generation additionally requires the official OpenAI SDK:

```bash
python -m pip install -r requirements.txt
export OPENAI_API_KEY="..."
export OPENAI_MODEL="gpt-6-luna"
python -m src.generate_issue --date 2026-09-04
```

If that date does not exist, the generator creates a normal full issue. If it already exists, it appends three fully AI-generated EVERYDAY or DIALOG stories by default, in any mix and without web research:

```bash
python -m src.generate_issue --date 2026-09-04 --additional-stories 2
```

Generation validates completed content before replacing any repository files. Unusable planning or research and invalid final combined content exit with an error before writing content.
An individual edition article that remains unusable after bounded writing attempts is omitted while other editions and topics continue.

Future articles target beginner Alef after alphabet decoding, with familiar words, explicit subjects, and one simple clause per sentence.
HISTORY and EVERYDAY allow 2–12 paragraphs at every level; Alef normally uses 2–4 short paragraphs.
Alef Plus and Bet may finish in two or three paragraphs, with 4–5 used only when distinct supported details need the space.
Alef Plus connects familiar ideas, while Bet uses richer conversational language.
All levels favor natural spoken Hebrew, familiar verbs, direct requests, and replies that answer the preceding turn.
Each level should tell the story once, without appending a rewritten draft or restarting the same events after the outcome.
Before annotation, one final prose check covers repeated events, complete sentences, blank paragraphs, drafting fragments, grammar, and consistent roles within each article.
New generation checks Hebrew titles, teasers, and paragraphs for Cyrillic leakage and retries only the affected edition within the existing limits.
The check does not inspect translation fields or reject Latin brand names and abbreviations.
It is a targeted script check, not a general language detector.
The generator normalizes repeated punctuation within and across lexical units before restoring missing terminal marks. It converts full-width stops and preserves intentional ellipses. A repeated teaser or long repeated ending is trimmed at an annotation boundary. If the repetition falls inside a unit, the generator requests a corrected edition with aligned translations.
Narrow wording checks flag incomplete comparisons and a missing object after להכפיל. The checks run on the same joined Hebrew the reader sees.
Grammar and readability are editorial goals. A weak assessment never blocks publication of a usable article.
The [wording reference](prompts/frequent-hebrew.md) includes short calibration examples.
Difficulty remains a writing judgment, without a numeric vocabulary gate.
New dialogue structure and lexical segmentation receive local checks and bounded repairs.
Usable imperfect articles remain publishable with quality warnings, and archived issues remain readable.

## Daily verb practice

“50 most used verbs” targets one numbered page with ten independent mini-stories for each normal new issue.
The stored [verb catalog](config/common-verbs.json) follows the default order of [HebrewPod101’s common-verb list](https://www.hebrewpod101.com/hebrew-vocabulary-lists/50-most-common-verbs).
It is a study list, not a measured corpus ranking.
Entries use unpointed infinitives, except the modal יכול.
The zero-based batch is `(issue_date - date(1, 1, 1)).days % 5`.
Each batch contains ten consecutive entries, so all fifty recur every five days without a year reset.
The requested issue date controls the batch, including backdated runs.

Each item gets one no-web writing request per configured level, with at most three content attempts and the existing bounded annotation repair.
The body must naturally contain its assigned spelling at every level; extra conjugated forms are welcome.
Each piece targets two or three sentences; one to four complete sentences are accepted.
Each piece keeps the normal Russian/English lexical translations.
Successful levels remain intact during retries.
If an item still fails core checks, generation skips only that item in the affected edition.
Each edition publishes its surviving 1–10 items in daily-batch order, with matching verb records and body paragraphs.
Only zero surviving items omit that edition's VERBS page.
The assigned verb and per-item translation coverage remain required.
Existing article allocations remain unchanged, and API usage stays in the normal cost logs.
Same-day append does not regenerate or backfill the page.
The fixed rotation is separate from the ordinary scenario repetition history.
Verb writing chooses everyday contexts around each assigned verb and receives compact scenario records from the completed fictional stories and SHORTS in the same edition.
Each later verb also receives the completed earlier verb bodies from that edition, without translations.
The writer chooses a distinct goal and interaction before writing the mini-story.
This adds current-issue context to existing requests, without loading older issues or adding planning calls.
Failed items do not enter that context, and private comparison data is not published.

Article lists and navigation show VERBS first, then SHORTS.
The other articles keep their existing order when the site is built, including archived issues.
Newly generated and appended issues use EVERYDAY, DIALOG, CURRENT, HISTORY after these two pages.

## Content and configuration

The public archive starts on December 1, 2026. The legacy sample used by offline tests lives in `tests/fixtures/legacy-issue.json`.

- `content/YYYY-MM-DD.json` — schema-2 issue with ordered articles under `editions[levelId].stories`.
- `content/index.json` — schema-2 dates with story counts and reading times per edition.
- `content/everyday-history.json` — EVERYDAY, DIALOG, and individual SHORTS scenario history used to reduce repetition.
- `config/site.json` — base path, enabled locales, defaults, flexible new-issue count range, and prompt lookback windows: fourteen days for HISTORY, seven for CURRENT and generated scenarios.
- `config/common-verbs.json` — 50 ordered verbs with meanings and source attribution.
- `config/scenario-topics.json` — 223 activities for EVERYDAY and SHORTS in 51 groups covering all 36 generated domains.
- `config/dialog-topics.json` — 72 dialogue scenes across 24 domains. Each has a start, a change in direction and a result.
- `config/history-search-topics.json` — 96 open HISTORY search questions grouped by geographic scope and angle.
- `config/reading-levels.json` — ordered level IDs, wording guidance, and reading speeds.
- `i18n/*.json` — interface dictionaries. Adding a locale requires a matching dictionary and adding its code to `site.json`.
- `prompts/*.md` — sourced editorial, selected-HISTORY research, deduplication, everyday, dialogue, adaptation, and curated frequent-Hebrew guidance.

Old issues list their own available levels/locales and remain readable when new levels, locales, or story types are configured later. The validator checks each available edition separately and requires at least 75% contextual translation coverage per story level and language; individual units may remain untranslated when no useful direct translation exists.

## GitHub setup

The repository owner needs to configure these once:

1. In **Settings → Pages**, keep **Source: GitHub Actions**. No custom or verified domain is required for the free `github.io` address.
2. In **Settings → Environments**, use the environment named `daily-hebrew-reading`.
3. In that environment, add secret `OPENAI_API_KEY`. The workflow pins `gpt-6-luna`. Search, research, planning and writing, including full writing retries, use medium reasoning. Sourced duplicate review, Hebrew review, targeted text edits and annotation repairs use high. The generator logs the effort for each request, includes it in the request key and stores both settings in the checkpoint identity.
4. Under **Settings → Actions → General → Workflow permissions**, allow **Read and write permissions** so the generator can commit `content/` to `master`.

The OpenAI API is billed separately from ChatGPT Plus. The API uses the credits on the API account; GitHub Pages is free for a public repository under GitHub's normal Pages/Actions quotas.

## Running the workflows

- **Generate daily issue v2** is scheduled every 90 minutes, starting at `00:07 UTC` and `01:37 UTC` each day. It can also be started from **Actions → Generate daily issue v2 → Run workflow**.
- Both scheduled and manual starts check for an earlier active generation run. If one is active, the new run skips publication. The existing run continues through deployment.
- Leave `date` blank to use the current UTC date. The workflow defaults `additional_stories` to `0`; if that issue already exists, it logs the trigger details and stops before setup or AI access. Enter a positive value to explicitly append that many EVERYDAY or DIALOG stories. The value is ignored when creating a new full issue.
- **Validate and deploy site** runs on an ordinary push to `master` and never calls OpenAI.

Generation logs timestamp each phase and print its complete system and user prompts safely.
For routine diagnosis, read the generation summary on the GitHub Actions run page first.
Each generation invocation saves `build/generation-summary/YYYY-MM-DD.json` and `.md`, including failed invocations that reach the Python generator.
The workflow uploads both files as `generation-summary-YYYY-MM-DD` with 90-day retention, separate from the seven-day recovery checkpoint.
Download the small report with `gh run download RUN_ID --name generation-summary-YYYY-MM-DD --dir /tmp/generation-summary-RUN_ID`.
The report records run identity, requested targets, final counts by type and edition, history IDs, discovery and research decisions, omissions, bounded warning samples, web budgets, API usage, and estimated cost.
It excludes full prompts and article bodies; omitted event counts point to the full log when further detail is needed.
Counts cover the complete resulting issue, including earlier articles on append runs.
Usage and cost cover only the current invocation; resumed budgets include earlier saved reservations.
Generation success does not imply that the later build, commit, or deployment succeeded.
Local invocations replace that date's summary; each Actions run has its own artifact.
Skipped generation and failures before the generator starts have no report artifact.
Sourced discovery has up to three attempts: CURRENT remains local, while HISTORY has two Israel-focused passes and one Jewish-history fallback.
Selected HISTORY research normally uses one batched call; two consecutive research request failures abort generation.
Generated scenarios keep all three topic pools, but full stories now target two essential and three routine situations; SHORTS target five essential and six routine situations.
Full-story planning aims to include a fresh experience with useful spoken language. It can take the place of an essential or routine target.
EVERYDAY, DIALOG, and SHORTS receive ranked domains from the previous 28 calendar days and a shared [diversity guide](prompts/scenario-diversity.md).
The ranking favors domains absent from the most recent issue, then domains used on fewer issue dates. Each domain counts once per date across editions and formats.
Planning gives priority to domains unused in the current issue, including on retries and appends.
Python shuffles the groups and the starters within each group using the issue date and existing story IDs as a reproducible seed. It offers up to three starters per planned item, favoring varied domains and topic groups. All three formats share one rotation during a run, so retries and SHORTS replacements draw from fresh suggestions. Planners may choose another fresh situation and report the actual scenario in the existing metadata.
EVERYDAY, DIALOG, and SHORTS use the concrete starters as their first choice and fall back to broad domain guidance when the catalog supplies no options. A fresh, useful activity takes precedence over a pool target. The shared guide sets aside overused plots across formats, including older examples outside the recent window.
Each numbered line offers alternatives for one story or short item. Choose one option with its domain per line. For a same-day append, each line offers both EVERYDAY and DIALOG choices while both catalogs have options. Use the indicated format. If none fits, create a fresh alternative in that format.
Seven days of detailed scenario history and same-issue context help planners give narrow activities and repeated plot patterns a break across formats.
The existing duplicate check also compares goal, interaction and outcome in `storyPattern` across recent history and selected stories. A close match on all three triggers the existing replacement path. The shared prompt varies the sequence of actions so a change of venue alone does not count as variety.
HISTORY discovery receives up to four open search questions per pass. Each Israeli pass gives early attention to up to two rotating areas from generals, politicians, journalists, landmarks, toys and games, music, modern technology, and modern companies. The final pass uses questions about Jewish communities outside Israel. A verified anniversary near publication can suggest a lead. Evidence determines the names, places, and dates.
HISTORY excludes fourteen days of recent subjects; CURRENT and generated scenarios use seven days.
Older stored content without pattern metadata remains supported.

Writing runs one story or SHORTS item for one level at a time.
Topic selection and research run once.
Fictional editions keep the selected topic, goal, relationship and interaction. EVERYDAY and SHORTS can vary the outcome. DIALOG keeps the planned result and varies the wording, reactions and pacing.
They record their actual scenario metadata.
For Alef Plus, SHORTS and VERBS receive a preferred time frame per item. The date shifts the starting point of a ten-item sequence with five present, three past and two future suggestions. These are writing cues. Each example should sound natural in context, with no tense-based rejection.
News and history retain a shared factual contract.
Valid levels are retained; only unresolved levels are requested again within the existing two-attempt limit, or three for DIALOG and SHORTS.
DIALOG planning turns one complete scene into three short English sentences. The opening establishes the two speakers and why they talk now. The middle gives a detail that changes the exchange. The result sets the stopping point. The writer starts with eight turns and adds more only when the exchange changes. Each reply uses what the other person just said. Visible actions can stay implicit.
Code can restore a colon after an unambiguous separate name unit, but never assigns identities by paragraph position.
A dialogue stays in one scene. If a brief covers two visits, the writer chooses one and keeps future actions pending. Alef Plus can connect an earlier event to a choice now. Bet can convey a reaction with a short idiomatic reply.
Local checks flag unknown labels, nonalternating turns, detectable narration, repeated sentences, selected redundant questions and role or timing conflicts. For a question that echoes an explicit wish to keep something unchanged, the repair can include the following confirmation. These signals cover specific wording patterns. Naturalness and broader semantic consistency still require editorial judgment.
When the checks can isolate a wording problem in a usable edition, the next writing attempt opens a fresh no-web request with the full Hebrew text, the brief and the flagged passages. The editor returns only those titles, teasers or paragraphs with new lexical units and translations. The generator preserves the other passages and scenario, checks speaker identity and revalidates the complete edition. A failed edit leaves the usable draft available. Missing content and structural failures still use the edition retry.
After retries, retain the latest usable level with a warning if public structure, translation coverage, identity, and required factual coverage pass.
Only failures of those core contracts omit that edition's article or item.
Semantic role consistency and reading-level fit still require observation of future output.

Local generation checks flag oversized units and whole multiword sentence targets, including punctuation stored separately.
Writing and editing join a clearly translated ו after a comma to the following Hebrew word and combine the glosses. The writer and reviewer check the assigned verb meaning. A targeted check catches `לרצות` glossed as “please” or “угождать” when the practice item means “want”.
One additional no-web annotation repair is allowed per story or SHORTS item, containing only affected groups and their Hebrew context.
Repair must preserve the rendered Hebrew exactly and produce valid contextual translations.
Invalid or failed annotation repair preserves the original usable article and logs the remaining quality defect.
SHORTS retain the existing eleven replacement-cycle limit and publish any valid items up to eleven.

After writing, a fresh [Hebrew review](prompts/hebrew-review.md) reads every new page in each edition, including all SHORTS and VERBS items. One request per edition judges natural phrasing, readability, dialogue flow and level fit. The editor gives each page a verdict and proposes specific Hebrew replacements for weak passages. For a dialogue that repeats a settled answer, the reviewer can propose a connected rewrite of several turns and check the resulting exchange in context.
Each flagged page gets at most one separate editing request with the full text and feedback. Only the requested passages and their translations may change. The generator checks the result against the original speaker, factual, practice and translation requirements. Incomplete or rejected edits leave the original usable page in the issue. Appends review only new pages.
Both steps use high reasoning without web search. The run report lists their reasoning tokens and estimated cost separately.

Each API response logs input, cached-input, output, reasoning, and web-search counts with an estimated USD cost.
Reasoning tokens are included in output tokens and are not charged twice in the estimate.
A run summary is emitted on success, empty output, or failure, with observed subtotals and unknown/unpriced request counts.
`src/generation_usage.py` uses [standard Luna rates](https://developers.openai.com/api/docs/pricing) checked on October 28, 2026, including long-context multipliers and web-search calls.
Requests explicitly select the standard `default` service tier.
Unknown models, unsupported tiers, and missing usage produce unavailable estimates rather than guessed costs.
Estimates exclude unreported cache writes and SDK-internal retry usage; OpenAI billing is authoritative.
Logs contain no credentials through usage tracking, and no usage data is published in article JSON.

After the overlap check, the generation workflow reads the latest branch revision and logs the GitHub event, schedule expression, workflow identity, SHAs, run metadata, resolved date, and issue-existence decision. A default same-day repeat stops there. When generation is needed, repository validation and unit tests run on the inspected revision before OpenAI, so code or fixture failures stop without API spend. After generation it validates the changed content again and builds the exact site that will be committed and deployed.

Discovery receives only the editorial screening prompt and does not create HISTORY story beats. After duplicate review and selection, the selected-HISTORY research prompt freezes 8–12 distinct factual beats and marks at least two defining facts required; a dramatic story arc is not mandatory. Source links are retained when trustworthy URLs are available, but missing or discarded links do not invalidate an otherwise usable HISTORY pack. Adaptation develops those facts instead of substituting a résumé, source summary, institutional promotion, or generic statement about importance or legacy. Every newly researched HISTORY level must report coverage of every required beat. Reading levels are distinguished by wording and grammar: Alef uses common concrete language and simple clauses, Alef Plus broadens everyday vocabulary and connectors, and Bet uses richer natural language and moderately more complex structures. The small [frequency-aware Hebrew reference](prompts/frequent-hebrew.md) is passed to every adaptation as a soft wording preference, not a whitelist or difficulty gate. Python does not classify words as too difficult and does not fail content based on level length. New adaptations receive missing terminal punctuation automatically; alphabetic separator units are repaired in code by reclassifying language-bearing units or reattaching clear Hebrew prefixes before validation. The finished Hebrew defaults to single written words, with short indivisible expressions and names kept together.
New generation flags units over four words and whole multiword sentence targets for targeted repair.
Single-word replies, a small set of conventional short replies, and short name-only units are allowed. Individual empty translations are allowed, but each story level must reach at least 75% coverage per language.

The generation workflow commits with the GitHub Actions bot, then deploys the validated build. If `master` advances without content changes, it reapplies the generated commit, validates and rebuilds against the new revision, and tries the push again. Publication allows up to three push attempts and stops if the branch history diverges or published content changes. The recovery artifact is saved before publication.

## Security

The API key is read only by the generation job from its GitHub environment. It is never written to JSON, HTML, frontend JavaScript, or Git. `.env`, `.idea/`, `.venv/`, and generated `dist/` output are ignored.
