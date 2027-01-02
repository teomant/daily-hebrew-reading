# Implementation log

## 2027-01-02

### Spoken replies and verb meanings

- Replayed the 36 articles from the January 2 issue in memory. The new dialogue check identified the repeated question and confirmation in Bet turns 8–9 of the shift conversation. Both go to the same targeted edit. The writer and reviewer now check whether a reply uses the preceding preference and whether the speaker has already explained a personal detail.
- The Alef Plus exercise used `לרצות` for “to please” instead of “to want”. Writing and editing now check the intended sense. The local check uses explicit English or Russian glosses to flag that conflict for the affected practice item. The existing retry limit and usable-draft fallback apply.
- Joined the detached conjunction in `ו ביום חמישי` and preserved both translations. This repair requires an explicit conjunction after a comma and a following Hebrew word. Restored missing final punctuation on editorial replacements before validation after a market article edit was rejected for this reason.
- Passed 164 offline tests and repository validation. The January 2 run estimated $0.5174 for 140 requests. The changes use existing calls and bounded repairs. No paid generation or deployment.

## 2027-01-01

### Dialogue scenes and topic cleanup

- Split the catalog into 72 dialogue scenes in 24 domains and 223 EVERYDAY and SHORTS activities in 51 groups. Trimmed the original 432 activities, including repeated passport, school, service and household plots. All 36 domains remain available for everyday stories.
- Each dialogue option gives the opening, a detail that changes the conversation and the result. The planner carries them into a three-sentence brief. All levels use that arc with their own Hebrew wording. The reviewer checks whether the change makes sense in the exchange.
- Kept shared rotation and recent-history checks. Mixed append slots offer both formats while options remain. Added an offline test for scene integrity, format selection, retries and appends. The changes use the existing planning and writing calls.

### Everyday speech and dialogue planning

- Both dialogues in the January 1 issue concerned forms. The Bet review flagged the repeated passport answer, but the edited conversation still explained the same label several times. Planning now checks what each speaker needs after the first answer and favors different reasons to talk across the two dialogues. The Hebrew reviewer can revise related turns together and checks how they read in context.
- Added examples of direct questions, short spoken replies and natural verb constructions. The shared topic guide asks where a learner could reuse the words. A paragraph containing only punctuation now counts as missing prose in the writing and review prompts. The January 1 Alef notice about Nof HaGalil had such a paragraph.
- The January 1 run estimated $0.5785 for 144 requests. The changes use the existing calls and retry limits. The estimate covers one invocation. Validated archived content and ran 160 offline tests. No paid generation or deployment.

## 2026-12-31

### Scenario rotation

- The December 15, 23 and 31 issues each featured an adult asking a music teacher to slow down a difficult passage. The eight-entry hobby group offered the same starter every eight days, just outside the seven-day comparison window.
- Replaced the calendar offset with a reproducible shuffle within each group. The shared planning guide now sets aside the recurring lesson. Offline replay of the three dates offered an unfinished project, a print and a pottery technique. Added a regression test for the three dates and repeatable selection.
- Expanded the catalog from 320 to 432 starters in 51 groups. Added 113 ideas and replaced the recurring music lesson. All 36 domains now have catalog suggestions. New scenes include cooking together, neighborhood discoveries, reading, family memories and awkward conversations. The eight previously uncovered domains include travel documents, pharmacy visits, household bills and phone calls.

### Translation guidance for Hebrew edits

- The December 31 run accepted 23 of 33 editorial changes. Ten rejected responses contained missing translations, including 27 instances of the direct object marker את. One VERBS revision also replaced the required infinitive לעשות with עושה.
- Updated the writing and editing prompts to explain grammatical words in both languages, distinguish the pronoun from the object marker and check every edited unit. The reviewer and editor now check each practice item against its exact assigned verb.
- Replayed the ten rejected responses offline. Simulated glosses for את alone made eight edits pass. Preserving לעשות and completing the remaining translations made all ten pass. The replay used in-memory copies of the issue and no API requests.

## 2026-12-30

### Independent Hebrew reading and editing

- Added a fresh high-reasoning Hebrew review after writing and page assembly. Each edition sends all new pages together, including every SHORTS and VERBS item. The reviewer judges natural language, conversational flow, coherence and reading level. It gives a reason and proposed Hebrew wording for each change.
- Reused the targeted editor for one follow-up per flagged page. It receives the complete article and the feedback, and supplies translations for the revised passages. Keep the usable original if the review fails, the rewrite is incomplete or the edited page fails validation. Appended editions review only the additions. The run summary shows review and editing costs separately.
- Replayed the 36 pages from the December 30 issue with simulated API responses. All 171 paragraphs reached the review. Two example edits passed validation and the remaining content was preserved. Tested missing feedback, incomplete rewrites and failed requests offline.

## 2026-12-29

### Higher reasoning for review and repair

- Set Luna to high for sourced duplicate review, targeted text edits and annotation repairs. Discovery, research, planning, writing and full writing retries use medium. The existing attempt limits and web budget still apply.
- Record both settings in the checkpoint identity and the selected effort in each request key and start log. A checkpoint from the single-setting policy requires a fresh run. Checked request parameters and resume behavior offline.

### Targeted editing within the writing budget

- Added narrow checks for a repeated choice and a question about passage immediately after the answer. When all findings in a usable edition point to specific passages, use the next existing attempt to edit those passages in a fresh request. The editor sees the complete Hebrew text and returns only the replacements and translations. The generator checks identity, required factual coverage and the complete result before accepting a change. Failed edits retain the usable draft.
- Replayed the six published dialogues offline with simulated responses. Two requested one turn each and four passed on the first attempt. The other turns, translations and scenario metadata were preserved. The two editing requests measured about 5 KB each versus 42 KB for full retries, including instructions and schemas. This is a payload comparison. The normal usage log will report token counts and estimated cost on live runs.

### Follow-up audit of the regenerated edition

- Compared the saved generation result with commit `7441301` and the live Pages HTML. The three issue pages and all 36 individual articles matched, including the full bodies and lexical translations. The Spanish library dialogue and the reported malformed teasers belong to `0cf7ae4`. The new issue covers different topics. The comparison establishes the live version at the time of inspection.
- Read all six new dialogues and the nine EVERYDAY articles. In Alef, the seller asks which nuts the customer wants after she names them. In Alef Plus, the speaker asks about passage after the other person has already explained that there is room to pass. The structural checks passed both. The plans themselves listed every step and asked for about ten turns. Three titles ended in full stops. The current issue also showed missing spaces around a quoted name and after grade labels.
- Updated the planning and writing prompts only. The dialogue brief now gives the situation, the difference in knowledge or preferences and the stopping point. The writer starts with eight turns and checks the actual question, the answer and the next reaction. The shared guide asks for varied endings across the three everyday stories. Added a final check for headline stops, missing words, repeated punctuation and spaces after joining annotated units.
- Kept the published issue intact. The latest prompt revision was checked offline. The earlier low and medium comparison covered two fixed dialogue plans and is recorded below.

### Medium reasoning for all phases

- Extended medium reasoning to all Luna requests, including web research, duplicate review, planning, writing, retries and annotation repairs. The shared request path logs the effort and keys saved responses by it. Resume now checks the run's reasoning effort before making requests, preventing older checkpoints from silently replaying paid work under a new setting.
- The earlier cost comparison covered DIALOG only. The new setting keeps existing call and search limits. Full-issue cost awaits production usage data.

### Follow-up on writing quality and topic selection

- Enabled medium reasoning for Luna DIALOG writing and content retries after the two-scenario comparison below. The observed total was about 8% lower with medium because the low arm needed an extra writing attempt and three annotation repairs. The sample is small. Planning, other article formats and standalone repairs use low. The effort appears in the start log and the checkpoint request key.
- Updated the dialogue example to show two separate moments in a delivery. The writer chooses one and ends on the last useful reply. Added examples of natural phrasing for everyday situations, brief exchanges, verb practice, news and history. The writer checks that the claim matches the source, including the distinction between more restaurants and more customers. Added focused signals for unfinished headlines and extra punctuation around closing quotes. The short-item length and assigned verb checks still apply.
- Reconstructed December 29 topic suggestions offline using the original settings, verified against the checkpoint hash, and the preceding 28 days of domain history. Compared the resulting offers with the saved plans. Four of five full fictional stories matched proposed activities, including the parcel, necklace, torn bag and library. Nine of the first eleven SHORTS matched, including the playground glass, book shelf, rug, tour map and parking ticket. The umbrella replacement came from outside the offered line. Two full stories took options from the same line, as did two SHORTS. Clarified the one-activity-per-line instruction and preserved the fallback for unsuitable options. HISTORY questions about technology, musical collaboration and a station aligned with the WEIZAC, musical and railway leads. These are search directions. The catalog does not guarantee publication of any lead.
- The isolated Alef Plus writing requests favored past-tense narration. Added a preferred time frame for each SHORTS and VERBS item, with a date offset and a repeating sequence of five present, three past and two future cues. These are preferences, with no new calls or tense rejection. Revised the December 29 exercises and mini-scenes by hand. The practice page keeps all ten assigned verbs. Replaced repeated `רציתי` openings in Bet. Restored the missing outcomes in the parking and hearing-assistance scenes.
- Corrected the restaurant story using the stored factual brief and the musical title and character spelling using the [National Library of Israel catalog](https://www.nli.org.il/he/items/NNL_MUSIC_AL990034574870205171/NLI). Updated the corresponding bilingual units, scenario history and reading times.
- Verified prompt routing, effort selection, retries, topic suggestions and time-frame rotation offline. No further paid generation or deployment was run.

### Initial audit and local comparison

- Checked the December 27–29 samples against the original issue files at `0cf7ae4`. All 18 dialogues passed the previous structural checks. The December 29 generation checkpoint already contained the malformed musical teaser, duplicate stops and the library plan spanning a promise and the delivery. The edition writer and site render the stored units in order. The first source of repeated prose was the model output. Punctuation cleanup missed a stop attached to a word followed by a separator, and terminal restoration did not recognize a full-width stop.
- Corrected the flagged Hebrew, the conflicting apartment numbers and actions in the neighbors’ dialogue, and the composer’s name using the stored history brief. Removed five repeated teasers or repeated endings. Updated the affected annotations, scenario history and reading times. Retained all 99 articles across the three dates. Removed 89 earlier issues and their index and history entries. Offline tests now use the legacy fixture.
- Changed the shared planning prompt to vary how events unfold. The old four-to-five-beat sequence encouraged a problem, a suggestion and an agreement. Domain rotation varied the activity while duplicate detection compared slugs, sources, scenario identifiers and briefs. It now also compares the existing goal, interaction and outcome across formats. Dialogue writing chooses a continuous moment and checks what each person knows and has. The new local checks use the existing bounded attempts and log unresolved warnings.
- Compared the two original December 29 DIALOG plans from the saved checkpoint using the new adaptation prompts, three editions per plan and both reasoning settings. Each arm used the same inputs, model and validation limits. Annotation repair stayed on low. No search or other article types were involved. The two runs finished locally with complete usage reports.

| Effort | Writing requests | Writing retries | Annotation repairs | Input tokens | Output tokens | Reasoning tokens | Estimated USD |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| low | 7 | 1 | 3 | 54,064 | 35,727 | 1,776 | 0.02275528 |
| medium | 6 | 0 | 0 | 43,230 | 33,412 | 9,743 | 0.02102900 |

The estimates use observed usage and the rates in `src/generation_usage.py`. Reasoning is included in output. The low arm used 5,718 cached input tokens. Its writing alone cost an estimated $0.01524788, with $0.00750740 for annotation repair. The single writing retry was for missing speaker labels in two Alef Plus cooking turns. The local total was $0.04378428. The earlier cancelled Actions run returned one low response with 187 reasoning tokens and an estimated $0.00239110. A second request started without a usage record. The provider’s billing total is unknown.

### Matched dialogue excerpts

The examples below are from the original issue and the two local outputs before manual editing. Each comparison uses the same topic and edition.

**Library, Alef Plus**

- Original — `נועה: אז אביא רק את הספרים האחרים לבדיקה.` Two turns later `נועה: הבאתי את הספרים האחרים בשקית קטנה.`
- Low — `גיל: נכון. תביאי את השאר בשקית קטנה, וצוות האוסף יעבור עליהם.` The next reply starts `נועה: הבאתי אותם היום.`
- Medium — `בפעם שעברה הבאתי יותר מדי, אז היום הבאתי רק שקית קטנה.` The past experience explains today’s choice. The ending still repeats the library’s conditions.

**Library, Bet**

- Original — `גיל: רעיון טוב. תוכלי להביא אותם בתיק קטן יותר.` The next reply starts `נועה: הבאתי את התיק הקטן.`
- Low — `נועה: אז אביא רק את הספרים שלא מצאתם ברשימה. יש לי אותם בתיק קטן, כך שלא אצטרך להביא את כל הארגז!`
- Medium — `נועה: אז אביא רק את שאר הספרים בשקית קטנה, ותוכלו לבדוק אם הם מתאימים.` Two turns later she says `הנה השקית`.
- Final edit — `נועה: מזל שהבאתי רק שקית קטנה! אפשר להשאיר את אלה לבדיקה?` The books are present from the start. The local timing check now flags both the request followed by a completed delivery and the promise followed by the bag appearing.

**Cooking, Alef Plus**

- Original — `מאיה: נכון, אני רוצה שהכול יהיה שחום, אבל הקישוא לא יתפרק.`
- Low — `מאיה: אולי. אני רוצה שהכול ישחים, אבל שלא יתפרק.`
- Medium — `מאיה: נכון. אתמול חתכתי אותו קטן מדי, והוא כמעט התפרק.` The previous attempt gives Maya a reason to change the cut.

**Cooking, Bet**

- Original — `מאיה: אני רוצה שהכול ישחים, אבל לא רוצה שהקישוא יתפרק.`
- Low — `אני רוצה שהכול ישחים, רק שלא יתפרק.`
- Medium — `מאיה: אני רוצה שהכול יהיה שחום, אבל לא בא לי שהקישוא יהפוך לעיסה.` This wording survived the edit. The conversation ends with Oren remembering the salt.

The two examples favor medium for conversational detail in the kitchen. Both settings missed continuity in the library. The sample covers adaptation of fixed plans only. The production default remains low. The final issue uses edited dialogue variants, preserving the other topics and their sources.

- Passed 154 offline tests, repository validation, JavaScript syntax checks and a local static build.

## 2026-12-20

- Added print and handwriting buttons to the article settings panel, synchronized with the shared header selector and its saved preference. The button labels follow the chosen interface language.
- Passed 20 build and edition tests, repository content validation, JavaScript syntax, and local Firefox checks of two-way synchronization, translations, persistence, and the 320-pixel layout.

## 2026-12-19

- Added a shared print/handwriting selector in the site header with Russian and English labels. The browser remembers the choice across articles and reading editions.
- Bundled Gveret Levin from Google Fonts under the SIL Open Font License 1.1. The selected typeface applies to Hebrew story cards, article text, and adjacent story titles. Translation popovers show the original word in print for reference.
- Passed all 150 unit tests, repository content validation, JavaScript syntax, the static build, and local Firefox checks of font loading, translations, language changes, saved preferences, and the 320-pixel layout.

## 2026-12-16

- Pulled the December 15 and 16 issues. The December 15 EVERYDAY story about watering a neighbor's potted herbs repeats themes from November 21 and 28. It was outside the seven-day detailed comparison window and came from outside the supplied catalog.
- Extended starter-first planning to EVERYDAY and DIALOG, keeping broad domain preferences for requests without catalog options. Consolidated guidance on recurring plots in the shared diversity prompt, so older motifs such as watering potted plants and setting aside unexplained bill entries get a break across formats. Useful fresh scenarios may still go off-catalog within the existing calls and acceptance checks.
- Passed five focused generation tests, repository content validation, and offline prompt checks for full stories, appends, SHORTS, and retries.
- Reviewed HISTORY published December 13–16. The Israel Film Archive appears among cited sources for seven of the twelve stories. Added a rotation for generals, politicians, journalists, landmarks, toys and games, modern technologies, music, and modern companies to the Israeli discovery passes.
- Added verified archive entry points and an optional near-date anniversary angle. The existing discovery requests explore priority questions early and use evidence to identify subjects and dates.
- Passed focused tests, repository content validation, and offline checks of the eight-topic rotation, anniversary guidance, and separate diaspora questions.
- Explicitly allowed Wikipedia for discovering HISTORY subjects and citing well-sourced background. Both HISTORY stages use the shared guide to follow its footnotes and cite the underlying consulted sources for the facts they support.

## 2026-12-14

- Checked the December 13 and 14 issues after the topic-catalog release. December 13 used catalog activities including weighing nuts without the jar and matching a replacement button. A December 14 SHORTS item repeated the bill-entry plot from December 12 with different wording, which passed the existing similarity checks.
- Made concrete suggestions the first choice for SHORTS and reserved the broad preferred-domain list for requests without catalog options. Updated the planner to give the recurrent unexplained-entry plot a break and prioritize a useful action with a visible result over pool balance. The prompts use the existing calls and acceptance checks.
- Passed three focused generation tests, a prompt check, and repository content validation offline. Confirmed the published December 14 SHORTS page omits the reading-time label.

## 2026-12-13

- Added an editable catalog of 320 practical situations for EVERYDAY, DIALOG, and SHORTS, including a personal services domain for hairdressing, manicures, tailoring, and dry cleaning. The existing planners receive up to three optional suggestions per item. A shared date-based rotation supplies fresh options to retries and replacements.
- Added 64 open questions for HISTORY discovery, with different selections on the Israeli passes and a separate bank for the Jewish-history fallback. Search continues to identify subjects through evidence.
- Kept topic guidance advisory within existing requests, with the usual metadata and acceptance checks applied to the actual output.
- Removed reading-time labels from homes, issue pages, archives, story cards, and article headers. Removed client-side minute formatting and preserved the stored index format.
- Passed 90 generation and build tests, repository content validation, and a check of the rendered pages in both interface languages and all three editions. Verification used no paid model calls.

## 2026-12-07

- Fixed the home-page random-article test after the December 6 issue published different articles in each edition. The test now uses the Alef archive and checks the exact set of article URLs. Both December 7 preflight failures reproduced as `KeyError: 'alef'` when the test tried to render an article available only in other editions.

## 2026-12-02

- Diagnosed the failed manual generation run `46925303972`. Generation and the build succeeded, but a configuration push advanced `master` before the issue could be pushed. Recovered the completed issue from that run's checkpoint with zero model requests.
- Updated publication to reapply generated content to newer `master` revisions that have no content changes. It validates and rebuilds before pushing the updated revision, allows up to three attempts, and preserves published content and the checkpoint if the branch diverges or content changes.
- Verified the restored files against the checkpoint, validated and built the site offline, and ran 11 focused tests. Local Git remotes reproduced an advance before publication, a rejected push during the build, a concurrent content change, and a push denial.
- Scheduled generation every 90 minutes with two UTC cron expressions, preserving the 01:37 slot.
- Added a shared overlap check for scheduled and manual starts, including append and recovery requests. An earlier active generation run causes the new run to skip publication before model access.
- Kept a concurrency group around the reusable publication workflow through deployment. The issue check reads the latest branch revision, and generation uses the revision that was checked.
- Offline checks verified all 16 cron slots, the overlap and issue decisions, workflow syntax, and repository content. The 149 other unit tests passed in the full run, and the updated workflow test passed separately.

## 2026-11-30

- Replaced weekday topic lists for EVERYDAY, DIALOG, and SHORTS with a 28-day domain ranking. Each domain counts once per issue date across editions and formats.
- Prioritized domains absent from the latest issue and filtered the preferences using existing and retained scenarios, including for retries, SHORTS replacements, and same-day appends.
- Added domains for family and friends, reading, recreational sports, creative hobbies, and community activities. Full issues aim to include a fresh experience with useful speech.
- Made the communicative purpose part of scenario planning. The diversity guide gives narrow activities a break across formats, and adaptation retains the planned activity and purpose across editions.
- Added offline regressions for the ranking window, edition deduplication, and retained-topic guidance. The change uses existing planning calls and publication checks.
- All 150 tests, repository content validation, and the whitespace check passed offline. No paid generation or deployment was run.

## 2026-11-22

- Keep weekday-based topic selection for EVERYDAY, DIALOG, and SHORTS in Python. Planning prompts receive the selected topics without the publication date or weekday label.
- Remove daily topic guidance from VERBS. Choose a fresh situation around the assigned verb and keep same-edition comparison context.

## 2026-11-17

- Fixed the remaining grouped-edition test fixture after CI reported one error among 148 tests.
  Added production-shaped verb IDs and changed its expectation to retain both the ten-item Alef page and nine-item Bet page.
  Verified the retained Bet metadata matches its surviving items.
  All 14 focused edition/verb tests passed, and the direct diff review and whitespace check passed.
  This follow-up changes tests only; product behavior is unchanged.

- Recorded the owner's priority: retain usable imperfect articles.
  Scope covers Cyrillic leakage, proofreading improvements, and partial VERBS pages.
  Source selection, scenario completeness, and reading-level policies remain outside this change.
- Added a generation-only Cyrillic check for Hebrew titles, teasers, and body paragraphs before accepting usable output.
  Translation fields and Latin names remain allowed.
  Affected editions use existing bounded retries; dialogue quality fallback cannot accept Cyrillic prose.
  Added local repeated-punctuation cleanup and concrete gender, missing-word, and language-boundary proofreading guidance without another model call or grammar rejection gate.
- VERBS now accepts one to four sentences while targeting two or three.
  Page assembly matches successful items by ID and retains their original daily-batch order independently for each edition.
  Public validation accepts 1–10 matching records and paragraphs, and repository validation checks every edition's subset against the catalog.
  Zero surviving items omit only that edition's page.
  Logs report partial counts, and the teaser no longer promises ten items.
- Replaced Russian passages in the November 16 Bet kibbutz article with Hebrew and contextual RU/EN lexical translations, preserving their factual meaning.
  Corrected the observed Hebrew forms and repeated punctuation in that issue and refreshed its index metadata.
  Updated README, edition contracts, and product requirements.
- Verification: 26 focused verb and generation-quality regression tests passed offline.
  Repository validation completed before the static build produced its output.
  The corrected issue passed a separate structural and Cyrillic check before commit.
  The broader test run was interrupted and has no confirmed final result.
  Completed one focused direct diff review and the whitespace check.
  No paid generation or deployment was run.

## 2026-11-16

- Replaced weekday plot examples with broad practical topic areas while preserving eight areas per day.
  Made the selected weekday the primary direction, with other areas available for novelty or the requested pool mix.
  Consolidated repeated diversity guidance around selecting `storyPattern` before detailed briefs.
  Independent editions now preserve the selected goal, relationship, and interaction while varying details and outcomes.
- Added weekday guidance and private current-issue comparison context to existing VERBS writing requests.
  Each edition receives compact completed fictional scenario records and its own earlier completed verb bodies.
  Failed items and other editions are excluded, and private context is not published.
  Kept the five-day verb rotation, historical windows, schemas, publication checks, and request limits unchanged.
  Updated generation and edition documentation.
- Verification: ten focused offline tests passed, including successful and partially failed verb batches, edition isolation, private-context removal, rotation, and existing planning exclusions and pool contracts.
  Weekday routing checks passed for all seven days, retries, and appends.
  Completed one focused direct review and the whitespace check.
  No paid generation or deployment was run.

## 2026-11-13

- Adjusted discovery allocation at the owner's request after the latest run exhausted its ten-call discovery allowance with two HISTORY slots still empty.
  Kept the overall 25-call allocation and requested eight-call response limit.
  Discovery now protects eight calls for history research and three for each later discovery pass.
  It can use up to 17 calls; full-use discovery allocations are eight, six, and three.
  Actual overages reduce later allowances and produce a visible warning in logs and summaries.
  Checkpoint identity includes the new allocation policy to prevent incompatible resume behavior.
  Updated budget documentation and summary fields.
  All 15 focused budget, recovery, and summary tests and the whitespace check passed.
  Completed one focused direct review.
  No full-suite rerun, paid generation, deployment, commit, or push was performed.

- Added compact generation reports after the latest run required reading a large log to explain its missing HISTORY slots.
  The generator saves JSON and Markdown with targets, counts by edition and type, history IDs, research decisions, omissions, bounded diagnostics, web budgets, API usage, and estimated cost.
  Prompt logging bypasses report collection.
  Reports include normal failure paths and distinguish current-invocation costs from resumed budget counters.
  Report write errors do not invalidate generated content.
  Added candidate counts by type and explicit unresolved-history replacement or omission messages.
  GitHub Actions displays the report and uploads a separate 90-day summary artifact after successful or failed generation.
  Updated README retrieval instructions and product documentation.
  All 18 focused summary, recovery, usage, and workflow tests passed.
  The whitespace check passed.
  Stopped the broader test run after the owner requested no further broad verification.
  Completed one focused direct diff review without another review cycle.
  No paid generation or deployment was run.

## 2026-11-12

- Updated master to `e05d738` before adjusting the reading profiles at the owner's request.
  Alef fiction remains mainly in the present tense and now permits occasional familiar past forms for completed actions or brief background.
  Alef Plus keeps present and past as its main tenses and now permits occasional common future forms for simple plans, next steps, and practical requests.
  Updated the configured guidance, adaptation prompt, generated request instructions, and reading-profile documentation.
  Clear time cues support tense changes; no per-article tense quota or validation change was added.
  The focused offline edition-request test and whitespace check passed.
  Completed one focused direct review; no paid generation or deployment was run.

- Implemented the owner's approved research-cost and recovery trial.
  Research now permits at most 25 built-in web-tool calls, including at most ten during discovery and eight per response.
  The API receives `max_tool_calls`; budgeted web requests disable SDK retries so uncertain retries cannot bypass the allowance.
  Unknown or interrupted requests keep their reserved budget.
  Discovery can return fewer than eighteen candidates, and prompts prefer well-documented historical developments over isolated posters, photographs, and poorly documented events.
  Exhaustion retains supported articles and omits unresolved history subjects without weakening factual contracts or increasing the generated allocation.
- Added `src/generation_state.py` and atomic checkpoints under the ignored `build/generation-state/` directory.
  Explicit resume reuses completed structured responses with provenance findings, retains budget counters, and follows earlier failed branches when later progress was saved.
  Final issue/index/history payloads are saved before the transactional write and can be restored without paid requests.
  Resume rejects conflicting content, configuration, prompts, model, or append count.
  Checkpoints contain no credentials or environment variables.
- Added the workflow's `resume_run_id` input and seven-day recovery-artifact upload, including failed generation steps.
  A new manual run on current master can recover a compatible failed run's saved work.
  Runs made before this feature have no recovery artifacts.
  Updated README, product specifications, and the recovery procedure.
- Verification passed 25 relevant existing generation checks, nine edition checks, and seven focused recovery/budget checks.
  Workflow YAML, embedded shell syntax, Python compilation, and whitespace checks passed.
  Completed one focused direct review and removed the temporary plan.
  No paid generation, deployment, commit, or push was performed; actual cost and article yield remain to be measured in the next normal run.

- Fixed the generation command's final success message after run `43208561889` failed with `KeyError: 'stories'`.
  Generation had saved and validated twelve articles per edition, but the CLI summary still read the schema-1 top-level stories list.
  The summary now reads the available editions and reports each article count.
  Added a regression test that calls the CLI entry point with a schema-2 result and different edition counts.
  Both CLI outcome tests and the whitespace check passed.
  Completed one focused direct review without paid generation or deployment.
  The failed run's observed cost estimate was $0.7897; sourced discovery and history research accounted for $0.5920, including 54 web-search calls.
  The owner subsequently approved the research-cost and recovery trial recorded above.

- Investigated the mobile screenshot showing unstyled edition links below the home actions.
  The published stylesheet exactly matched the new local stylesheet, while the screenshot showed the earlier layout rules.
  Added content hashes to CSS and JavaScript URLs to prevent old cached assets from styling newly deployed pages.
  The build computes each hash once and uses it on edition pages and legacy redirect pages.
  Added a focused offline check for versioned asset paths, matching versions across pages, and URL changes when stylesheet content changes.
  The focused check and whitespace check passed; one direct review found no remaining issues.
  Local preview remains skipped at the owner's request.

- Implemented the approved separate Alef, Alef Plus, and Bet editions.
  Fetched and fast-forwarded `master` to `ffe03ea` before implementation.
  Removed the November 12 issue, its index entry, and its sixteen scenario-history records so the date can be regenerated.
- Added issue and index schema version 2, with independent article content and metadata per edition and a shared topic ID.
  Added the offline `src.migrate_editions` script with dry-run default, validation, transactional writes, and repeat-run stability.
  Migrated seventy retained issues containing 2,457 edition articles.
  Compared every migrated issue with the original Git content through the lossless conversion; all text, translations, and metadata were preserved.
- Kept topic selection and sourced research shared, then split writing into one request per level.
  Fiction can use different situations within the selected topic and records its actual scenario metadata per edition.
  News and history keep shared research and required factual coverage.
  Retained successful editions when another edition fails, including separate SHORTS collection and the complete-ten-item VERBS rule per edition.
  Updated the A1.1, A1.2, and A2 writing profiles and retained the emphasis on everyday spoken Hebrew.
- Added separate edition home, archive, day, and article routes.
  Removed article level switching and added a fixed edition badge.
  Navigation stays within the edition, while legacy URLs select an available edition using the saved preference.
  Preserved translation controls and added safe preference handling when browser storage is unavailable.
  Updated README, product documentation, and `docs/editions.md`.
- Ran the offline suite once: 123 tests, with seven test methods initially needing fixture updates or fixes for compact planning records.
  All seven affected methods passed their focused rerun.
  The seven edition tests also passed after the final append-context correction.
  Added a focused regression check for a stale legacy index, which now returns a validation error instead of raising a key error.
  The static build, archive link checks, Python compilation, JavaScript syntax check, and whitespace checks passed.
  Completed one direct review and removed the temporary task plan.
  Stopped local preview work at the owner's request after the homepage check.
  No paid generation or deployment was run for verification.
  The owner subsequently requested staging, committing, and pushing the migration with the message `Migration to a new format`.

- The owner approved all four improvements from the November 8–11 article review and requested a stronger emphasis on real spoken Hebrew.
  Kept communication and documentation in English and limited review to one focused direct pass.
- Lowered the adaptation response-schema minimum to two paragraphs for EVERYDAY and HISTORY at every level.
  CURRENT, DIALOG, SHORTS, and verb-practice format requirements remain unchanged.
  Consolidated prose checking around distinct content, complete sentences, no repeated endings or drafting fragments, grammatical agreement, required prepositions, and consistent roles.
- Added ordinary spoken phrasing and dialogue-response guidance, with simpler correct constructions preferred over formal vocabulary.
  Preserved factual coverage and prohibited invented conversations in sourced stories.
- Changed editorial pool targets to two essential and three routine full stories, and five essential and six routine SHORTS.
  Experience domains remain available as optional alternatives without reserved slots.
  Reduced repeated cooking suggestions in weekday lists and aligned SHORTS and DIALOG planning with practical conversational needs.
  Updated README and product documentation.
  Public validation, automatic cleanup, published content, model calls, and retry budgets are unchanged.
- Four focused offline tests passed for prose/DIALOG/SHORTS response schemas, planning exclusions, revised pool targets, retained items, extra slots, and append behavior.
  Whitespace checks passed, and one direct review found no remaining issues in the change.
  No full-suite rerun, paid generation, or deployment was performed.
  The effect on generated Hebrew must be assessed in the next normal issues.

## 2026-11-04

- Fetched and fast-forwarded `master` to `a153146` before editing.
  Reviewed recent generated scenarios and the owner-identified November 3 prescription article, `resident-and-pharmacist-clarify-a-prescription-pickup`.
  In both Alef Plus and Bet, paragraphs 4–6 retell the complete visit from paragraphs 1–3 with different wording.
  The same issue contains a pharmacy story, a clinic dialogue, and a medical SHORTS item.
  Recent issues also repeat medical visits and claims-paperwork patterns across different domain labels.
- Updated the adaptation prompt to require one final telling per level.
  Added a check for repeated event sequences before annotation, a prohibition on appended rewrites, and guidance to distribute distinct supported beats across the existing paragraph structure.
  Required complete replacement prose on retries while preserving required facts.
- Added weekday topic lists in the prompt-building code for EVERYDAY, DIALOG, and SHORTS, as the owner requested.
  Each weekday has eight common practical topic areas covering work, home, money, errands, family, food, transport, and leisure.
  A shared helper supplies only the target publication weekday's list to both planning prompts, including retries and appends.
  Other underrepresented topics remain available for novelty and existing pool targets.
  A shared prompt file supplies cross-format diversity guidance.
  Medical domains count as one topic cluster for prompt-level variety, with an editorial aim of at most one medical situation across the issue and non-medical choices after recent medical clusters.
  Updated README and product documentation.
  Python changes only supply prompt context and load the shared guide.
  Validation, schemas, retries, content cleanup, and published articles are unchanged.
- The initial offline suite passed all 116 tests, and repository content validation passed.
  After the owner requested a lighter review, moved topic selection into code and limited final verification to a focused review and weekday prompt checks.
  No paid generation or deployment ran.
  Prompt effectiveness must be assessed in future generated output.
- The owner requested fewer activities, no shared calendars, and more useful language for ordinary life in Israel.
  Replaced activity-heavy topics with rent, bills, groceries, payments, forms, service appointments, transport, childcare, household problems, and basic phone conversations.
  Added shared prompt guidance that excludes calendar and file-organization stories and reduces organized leisure activities.
  Kept the weekday selection logic, existing pool targets, and all validation behavior unchanged.
  Updated product documentation and used a focused review, topic-list smoke check, and whitespace check only.

## 2026-10-29

- Fetched and fast-forwarded `master` to `f370498` before implementation.
  The owner requested a 50-verb daily rotation and first position in the article list.
  Interpreted “sports” as the existing SHORTS page; asked for clarification and proceeded with that assumption.
- Stored fifty common verbs in HebrewPod101's displayed order, with normalized forms, meanings, source URL, access date, and a note that this is a study list rather than a statistical ranking.
  Added deterministic date-based selection using days since Gregorian 0001-01-01 modulo five.
- Added independent no-web verb adaptation through the existing bounded retries and annotation repair.
  Public VERBS pages contain ten ordered target records and ten pieces at every level.
  Added target-word, batch, and per-piece translation checks.
  Incomplete pages are logged and omitted without dropping other valid articles.
  Normal issues now target twelve pages; same-day appends remain unchanged.
- Added numbered rendering, RU/EN labels, archive counts, and client-side level support.
  Promoted VERBS and SHORTS in article lists and navigation while preserving the remaining archive order.
  Updated README and product contracts.
- Verification passed all 114 tests in the full offline suite.
  A later targeted run passed all nine verb tests, including one added regression that retains a valid SHORTS page when one verb exhausts its retries.
  Repository validation, the production-path static build, Python compilation, JavaScript syntax checking, and whitespace checks passed.
  No paid generation, commit, push, or deployment ran.
  Actual generated Hebrew quality remains to be observed on a future generation run.
- The focused direct review found that annotation repair also needed the per-piece translation check.
  Added that check so a failed repair preserves the original usable piece.
  Added a regression for translated titles masking an untranslated body.
  All 19 verb and annotation-quality tests passed after the fix, as did Python compilation and whitespace checks.
  Removed the temporary task plan before handoff.

## 2026-10-28

- The owner approved fixes for beginner level fit, dialogue consistency, topic variety, and sentence-sized translation targets, with cost estimates in GitHub Actions logs.
  A temporary plan and one independent plan review clarified sentence boundaries and metadata storage before implementation.
  The owner then requested removal of the plan, one direct review by default, and preservation of usable imperfect articles.
  Removed the plan and added these project rules to `AGENTS.md`.
- Added beginner grammar guidance, preserved speaker identity, retained valid adaptation levels across retries, and added one bounded annotation-only repair per story or SHORTS item.
  Added compact story-pattern metadata to planning and recent context, including individual SHORTS.
  Added response usage logging before output parsing and a per-run summary on success or failure.
  Existing published content and the model/research flow remain unchanged.
  The initial 105 offline tests passed before the owner clarified the quality fallback.
  Updated fallback behavior to retain usable levels and original annotation after bounded quality repair, while preserving core validation.
  One focused direct review fixed a repair interaction so an existing dialogue-style warning cannot reject improved segmentation.
  The final full test run exposed an overly broad fallback for SHORTS; restricted that fallback to dialogue style and preserved the existing two-or-three-sentence SHORTS contract.
  All other tests in the 105-test run passed, and the affected test plus the quality/usage tests passed in a final 15-test rerun, including one additional repair regression.
  Repository content validation, the production site build, Python compilation, and whitespace checks passed.
  No paid generation, commit, push, or deployment ran.
  Actual learner fit, variety, and cost changes require observation of future output.

## 2026-10-24

- Owner requested a quick prompt improvement for repeated topics and plots, especially in SHORTS, without a plan document or repeated reviews.
  Updated local `master` to `ce69c3a` and inspected October 17–24 story briefs and recent scenario records.
  Found repeated staff-question plots, clinic and repair situations, and clusters of Haifa news and religious-history subjects.
- Replaced the question-heavy SHORTS examples with guidance for varied actions, relationships, and outcomes.
  Added comparison of plot patterns across recent full stories and short items, plus a check that removes names and objects to expose cosmetic variations.
  Added matching guidance for EVERYDAY/DIALOG and topic variety in sourced discovery.
  Kept existing domains, pool targets, schemas, generation stages, and published content.
  All 92 offline unit tests and whitespace checks passed.
  No paid generation ran; the effect on variety must be assessed in future output.

## 2026-10-18

- Owner requested a fourteen-day HISTORY exclusion window, stronger source priorities with concrete reliable sources, useful and interesting articles, and an Israeli/Jewish connection even for fallback subjects. Clarified that “repairable” was a typo for “reliable”; no source-repair machinery is needed. Kept CURRENT/generated windows at seven days. Removed the completed task plan and empty plans directory at the owner’s request.
- Added `historyIssueContextDays` and type-specific filtering in the existing issue-context loader, used by discovery and both duplicate checks. Added the shared HISTORY source guide to discovery and research prompts, with concrete collection URLs, search routes, evidence limitations, and live access observations. Restricted the final fallback to Jewish history outside Israel and removed its country-count target. Existing route labels, optional source metadata, reserve handling, stage counts, and published content are preserved.
- Updated README/product contracts and tests for window boundaries, backward-compatible default behavior, catalog wiring/isolation, and Jewish fallback wording. Repository content validation and whitespace checks passed. All 92 offline unit tests passed. One short independent read-only implementation review found no material defects. Actual article quality and source adherence remain to be observed in future generation. No paid generation or deployment was run.

## 2026-10-15

- Owner requested more engaging articles and clearer א/א+/ב fit, with usable imperfect articles preferred over omissions and no fact-checking expansion. Reviewed October 11–15 output; one independent plan review found no blocking issues. Removed the temporary plan after implementation at the owner's request.
- Revised generated-scenario prompts and their request guidance to supply actual answers, varied interactions, concrete ordinary actions, and consistent speaker roles instead of defaulting to official-instruction referrals. Retained the existing boundary against invented current official rules and medical advice.
- Strengthened configurable level guidance and adaptation instructions with a same-meaning Hebrew contrast, preservation of memorable details across levels, and proofreading for agreement, role continuity, missing words, stray English, and punctuation. These are best-effort instructions with no added rejection gates or model calls.
- Lowered only CURRENT's adaptation-schema paragraph minimum from four to two to avoid repetitive padding; added coverage for CURRENT and unchanged HISTORY bounds across all three levels. Updated README and product specification. Existing issues and validation/retry policies remain unchanged. All 91 unit tests, repository content validation, and whitespace checks passed. No paid generation or deployment run; actual prose improvement remains to be assessed in future output. One focused independent implementation review found no defects.

## 2026-10-09

- Investigated the October 9 generation log. Eleven SHORTS briefs were planned, but three items failed the two-or-three-sentence adaptation rule after individual retries, leaving eight valid items; the old ten-item gate omitted the entire page. The owner clarified that this count is a target, not a publication gate. Generation now retains each valid item, plans and adapts unrelated replacements one at a time, and counts every replacement cycle against an eleven-cycle limit. Exhausted SHORTS adaptation requests omit only that item. A page with any 1–11 valid items publishes; zero valid items omit only the page. Updated validation, product documentation, and regression tests for full refill, an exhausted refill that publishes eight retained items, a valid one-item page, and a zero-item fallback that publishes the other stories.
- Restricted CURRENT discovery to stories whose central subject is in Israel on every pass. The prompt now names local reporting, municipal updates, and public-service notices as search leads across regions, while only HISTORY uses the final worldwide fallback. The existing sourced reviewer now returns a separate nonlocal-CURRENT verdict and discards such candidates, including overseas stories from Israeli outlets or candidates with no established Israeli setting. Updated the review prompt, README, product specification, and focused tests. Source leads were checked against live mynet, Hai Po, Kolbo, municipal, gov.il, and Calcalist pages; these are examples rather than a publisher whitelist.
- Removed the generated October 9 issue (nine stories), its single index entry, and its five generated-scenario history records so the date can be regenerated. Earlier dates and records remain. Focused refill and locality tests passed; all 91 unit tests, repository content validation, Python compilation, site build, and whitespace checks passed. The independent read-only review found no confirmed defects and suggested exercising the one-item and zero-item boundaries; those cases were added and passed. No paid live generation was run.

## 2026-10-08

- Owner redirected generated EVERYDAY, DIALOG, and SHORTS themes from optional leisure and pleasant group plans toward broadly useful daily interactions for someone living in Israel. Their supermarket, injury, bank, vet, passport, and tax examples were explicitly illustrative, not an exhaustive list. Replaced the leisure-forward canonical domain pool and positive-activity quota in generated planning with practical domains and a reusable-language test. Updated each planning prompt and the adaptation prompt to require a concrete need, useful question or explanation, clarification, and actionable next step. Kept the no-web fictional boundary: prompts ask for current terms or official instructions instead of inventing fees, rules, diagnoses, or entitlements.
- Updated the product specification and README, and refreshed the focused planning assertion and mocked generated-story examples. The public schema, issue mix, stored historic issues, and sourced CURRENT/HISTORY pipeline were not changed. Repository content validation passed; all 87 unit tests passed; Python compilation and whitespace checks passed. No paid generation was run, so actual theme selection remains to be observed in a future issue.
- Independent read-only review found that adaptation could repeat an unsupported current fact if the fictional brief already contained it. Corrected the adaptation system prompt and request to omit such specifics while retaining the practical task and showing how to confirm the real detail. Also updated stale canonical-domain examples in the product specification. The focused planning test, content validation, Python compilation, and whitespace checks passed after these corrections. The follow-up independent review found no remaining concrete defects.
- Owner clarified that cooking, travel, and trips remain useful themes and suggested drawing from multiple topic lists each day. Grouped 30 canonical domains into essential, routine, and experience pools, with soft 2/2/1 targets for the five full generated stories and 5/4/2 for eleven planned SHORTS. Retry prompts now calculate remaining desired pool counts from retained briefs, including an overfilled-pool case; append requests use no fixed quota. Updated EVERYDAY, DIALOG, SHORTS, adaptation, README, product specification, and focused tests so a concrete cooking or trip experience qualifies while a thin plan to start a hobby does not. The earlier independent plan review identified and resolved the overfilled-retry ambiguity before implementation. All 89 tests, content validation, Python compilation, and whitespace checks passed. The independent read-only implementation review found no concrete defects. No paid generation was run; actual pool balance still needs observation in a future issue.
- At the owner's request, removed the task plan from the working tree and Git index. No plan file remains in the repository changes; the prompt and generator edits remain available for review.

## 2026-10-03

- Following the approved editorial plan, removed fixed HISTORY family and discovery-source quotas and added an optional `otherArchive` lane; retained individual source and duplicate checks. HISTORY selection now follows ranked surviving candidates, and researched subjects may use distinct factual facets without a forced setup/turning-point/outcome arc. Updated discovery, research, and adaptation prompts to allow historical politicians and broader CURRENT/HISTORY subjects while preserving the current-politics exclusion and no-event CURRENT rejection. Set both prompt lookbacks to seven days; older stored content remains untouched.
- Added a small frequency-aware Hebrew prompt reference derived from `wordfreq` 3.1.1 with attribution and data license; it is loaded for every adaptation call and used as soft examples for Alef, Alef Plus, and Bet without a hard vocabulary gate. New and explicitly appended issues receive generated-first story order while retaining story objects. Updated regression tests and current README/product contracts for open HISTORY selection, thematic factual beats, seven-day prompt inputs, vocabulary inclusion, and stable ordering. No paid generation was run.
- The independent review found that retained place/archaeology pool caps had become advisory after removing fixed family slots: three ranked place candidates could all be selected. Enforced the caps in ranked selection and reserve replacement and added regression coverage. The reviewer also identified one stale “narrative beats” documentation phrase and a global adaptation sentence that could imply invented interactions/outcomes; both were corrected. Alef HISTORY now allows a few simple optional facts when its defining facts alone are too thin. Final verification passed all 87 unit tests, repository content validation, Python compilation, JavaScript syntax, the production site build, and whitespace checks. The follow-up independent review found no remaining concrete defects. No paid generation, publication, or deployment was run.
- At the owner's request, removed the generated 2026-10-03 issue so it can be regenerated: deleted its 11-story JSON, its one index entry, and its 16 EVERYDAY/DIALOG/SHORTS scenario-history records. Earlier dates and history remain. Removed the temporary plan file and its staged Git entry at the owner's request. Repository content validation, all 87 unit tests, a fresh site build, and whitespace checks passed; no paid generation was run.

## 2026-10-01

- Owner narrowed the quality fix to CURRENT only and explicitly chose to keep the September 30 “no verified news story” article for its humor. Left all existing issue data, HISTORY adaptation and selection, and Alef behavior unchanged. For future discovery, CURRENT candidates now need a usable source after source cleanup; the existing duplicate-review call also rejects CURRENT briefs with no actual event or development. Discovery may leave CURRENT slots empty instead of manufacturing placeholders; extra HISTORY screening candidates fill the discovery pool when CURRENT is scarce, without changing the normal HISTORY or generated-story output targets. Updated the discovery/review prompts, product specification, and regression tests. All 86 tests, repository content validation, and whitespace checks passed. An independent read-only review found no confirmed defects; the semantic rejection still needs observation in a future generation. No paid generation was run.

## 2026-09-29

- Tightened only the adaptation prompt for future Alef output after the regenerated issue still showed dense HISTORY prose. Alef now starts from the required story sequence, omits optional researched details by default, keeps the central subject identifiable, and uses short concrete sentences before lexical segmentation. No issue data or generation code changed, and no paid generation was run. The focused adaptation-contract test and whitespace check passed; independent read-only review found no contract conflicts. Actual language improvement remains to be checked on the next generation.
- Removed the latest generated September 29 issue at the owner's request so the date can be generated afresh with the revised prompts. Deleted its issue JSON, removed its single index entry, and removed its 16 generated-scenario history records (five full stories and eleven SHORTS items). Earlier issues and scenario history remain. Repository validation, all 84 unit tests, and whitespace checks passed; checks confirmed September 28 is again the newest indexed issue and no September 29 history records remain. Independent review confirmed that all earlier index and history entries match their pre-cleanup state and found no defects.
- Reviewed the latest issue's CURRENT selection and Alef text. Both CURRENT stories retold similar bus diversions, and several Alef HISTORY passages carried dense dates, names, and specialist terms despite the end-of-Alef target. Per owner direction, changed only generation prompts: discovery now ranks complementary CURRENT candidates, requires a supported practical consequence in each brief, and favors subjects explainable at Alef; HISTORY research marks only the causal backbone as required; adaptation preserves concrete CURRENT details and retells required HISTORY facts in short, familiar Alef sentences. Existing issue content and selector code were left as they were. Repository validation, all 84 unit tests, and whitespace checks passed. No paid generation was run; the effect on a future issue remains to be observed. An independent review found that discovery briefs did not explicitly require the consequence needed in adaptation; that finding was confirmed and corrected. The follow-up independent review found no remaining defects.
- Rebalanced new issues to 2 CURRENT, 3 HISTORY, 3 EVERYDAY, 2 DIALOG, and one grouped SHORTS page. Reduced sourced discovery from 36 candidates to 18 (6 CURRENT / 12 HISTORY), with only three selected HISTORY subjects receiving deep research. Added broader generated domains for learning, exercise, pets, personal care, hosting, events, day trips, volunteering, household money, parenting, and outdoor life.
- Added SHORTS as a first-class page containing 10–11 independent mini-situations. Each item is planned separately, adapted in its own request as one compact paragraph of exactly two or three complete sentences at every configured level, tracked independently in generated-scenario history, then collected into a numbered responsive page with the normal level and translation controls.
- Strengthened DIALOG planning with two binding Hebrew speaker names and a prompt contract that uses them at every level. Adaptation now receives three focused attempts for generated dialogues; code normalizes names, colons, and alternation before validation, and remaining dialogue-style findings are non-fatal when the ordinary public-content schema is valid instead of silently dropping the article.
- Replaced alphabetic-separator rejection as the first response with deterministic repair. Clear one-letter Hebrew prefixes are reattached to the following lexical unit, while other language-bearing separators are reclassified as meaningful units before validation; archived rendering behavior remains compatible.
- Made level progression wording-driven rather than length-driven. Prompts define Alef through common vocabulary and simple clauses, Alef Plus through broader everyday vocabulary and connectors, and Bet through richer natural language and moderately more complex structures. Removed the unused minimum, target, and maximum word fields; Python has no vocabulary-difficulty or length-progression publication gate.
- Verification passed all 82 unit tests, repository content validation, Python compilation, JavaScript syntax checking, a production site build, and whitespace checks. Per owner direction, review was one focused local code-and-diff pass with no independent reviewer and no paid live generation; it found and corrected stale 36/24 counts in the static discovery prompt before the final checks.
- Switched the entire production generation flow to `gpt-6-luna` at low reasoning effort. The CLI now defaults to Luna, the production workflow pins it rather than depending on a repository variable, and every discovery, duplicate-review, research, planning, adaptation, lexical-annotation, and translation call continues through the same model boundary. Explicit local model overrides remain available for tests and experiments.
- Tightened SHORTS to one tiny action or question and its immediate result. The planner and adapter require exactly two or three complete sentences per level, with sentence-count findings retried and omitted per item through the existing isolated adaptation path; there is still no vocabulary-difficulty or length-progression rejection. The page target is eleven independently adapted items and publication requires ten, so a complete eleven-item plan can lose one adaptation without losing the page.
- Removed the latest generated 2026-09-29 issue, its index entry, and all fourteen generated-scenario history records so the date can be regenerated with the Luna-only flow and revised SHORTS format.
- Verification passed repository content validation, all 84 unit tests, Python compilation, JavaScript syntax checking, a production site build, and whitespace checks. Per owner direction, review was one focused local diff and behavior pass with no independent reviewer and no paid live generation.

## 2026-09-25

- Audited the regenerated 13-story issue and the supplied mobile screenshots. Generated lexical annotation had ignored the existing 1–3-word prompt and stored many complete sentences as single interactive units; because each unit renders as a button, browser-default button alignment centered wrapped Hebrew inside otherwise right-aligned paragraphs. New adaptations now reject any meaningful lexical unit over four whitespace-delimited words and short whole-sentence units at sentence boundaries through the existing article-isolated retry/omit path, with concise per-level feedback. Article titles and teasers are explicitly right-aligned, and lexical buttons inherit their RTL container's alignment and direction while translation popovers keep their own LTR styling.
- Removed the `2026-09-25` issue, its index entry, and its four generated-scenario history records so the owner can regenerate the date manually. Repository validation, all 79 unit tests, Python compilation, JavaScript syntax checking, the production build, date-removal assertions, and whitespace checks passed.
- The independent implementation review identified short whole sentences and separately stored terminal punctuation as gaps in the initial length-only validation. Validation now evaluates complete sentence spans across meaningful and separator units; focused regressions cover both punctuation representations, and the final confirmation review found no remaining issues.
- Audited workflow run `36097709563`: generation planned 11 articles, but adaptation validation omitted five after paid retries and published only six. Oversized and sentence-sized lexical units were the direct cause or part of the failure for multiple sourced articles. Removed lexical chunk size and whole-sentence segmentation as publication gates; the adaptation prompt now states that returning every usable article is the primary goal and gives literal bad/good segmentation examples based on the observed school-break-in output. Segmentation remains a best-effort quality instruction, while existing structural separator and DIALOG checks remain isolated per article.
- Removed the resulting six-story `2026-09-25` issue, its index entry, and its two generated-scenario history records so the date can be regenerated manually with the corrected priority.
- Verification passed repository content validation, all 77 unit tests, Python compilation, JavaScript syntax checking, the production build, date-removal assertions, and whitespace checks. Per owner direction, review was limited to a quick local diff and behavior check; no independent review or paid generation was run.

## 2026-09-24

- Audited the eight latest issues and their production logs. Only five of 18 DIALOG stories followed the intended direct-speech structure at every level; recent generated scenarios overused work, delays, deliveries, missing items, repairs/access problems, and changed plans. Many published paragraphs had no terminal punctuation, and alphabetic text misclassified as separators produced glued Hebrew such as `לנועהיש` and `אתהמטען`. The renderer preserves supplied punctuation and spacing rules, so these were generation and generation-validation failures rather than frontend loss.
- Added new-content-only quality controls without invalidating archived issues or restoring minimum-word failures. Missing terminal punctuation on teasers and body paragraphs is repaired deterministically. Alphabetic separators and malformed DIALOG structure enter the existing isolated retry and then omit only that article. DIALOG schemas require 8–12 turns, validation requires labeled alternating speakers stable across levels, and only dialogue calls receive a literal bad-versus-good eight-turn structure example. Generated planning now uses canonical broad domains, keeps them distinct within the current issue, and explicitly varies interaction shapes while including positive cooperative situations. Alef keeps its existing word targets but now favors frequent concrete vocabulary, active simple forms, and more short sentences instead of reducing content. Verification passed content validation, all 76 unit tests, Python compilation, JavaScript syntax checking, the production build, and whitespace checks. The independent implementation review found that the first extra-speaker check could mistake an ordinary phrase followed by a colon for another speaker; the check now considers only the known speaker names, its regression test covers both cases, and the focused confirmation review found the issue resolved. No paid live generation was run.

## 2026-09-22

- Diagnosed scheduled generation failures `35315352876` (2026-09-18) and `35570932785` (2026-09-21). In each run, one HISTORY article still omitted required researched beat IDs after its second adaptation response, and the article-level validation exception aborted the entire otherwise viable issue. Adaptation remains one article per request and retains its one focused retry, but a response that is still invalid now logs and omits only that article before continuing with later stories. API/request failure on the final attempt and final combined-issue validation remain fatal. An all-invalid append leaves existing files byte-for-byte unchanged; an all-invalid fresh run exits successfully without creating an empty issue. Added regression coverage for partial publication, both mixed request/validation retry orders, zero-valid fresh output, unchanged append persistence, and the CLI success path. Final verification passed content validation, all 72 unit tests, Python compilation, the production static build, and whitespace checks. The first independent implementation review found one stale README failure-policy sentence; after correcting it, the follow-up review found no remaining issues. Paid live generation was not run.

## 2026-09-17

- Refocused HISTORY discovery on Israeli collections without adding direct third-party API clients. The first two 36-candidate passes now search Israeli material in Hebrew and English and balance their 24 HISTORY leads across model-reported Wikimedia/reference, National Library/Historical Jewish Press, state visual-archive, and culture-archive lanes; those internal lanes guide variety but are neither URL-verified provenance nor public story data. Only a third and final pass may use worldwide fallback candidates. Reviewed Israeli reserves stay ahead of worldwide reserves, and unresolved HISTORY slots keep consuming compatible reserves until one succeeds or the family is exhausted; two consecutive API request failures still abort. Fresh-issue generated planning is capped at the normal four EVERYDAY/DIALOG stories, so missing sourced stories no longer turn into a mostly AI-generated issue. Updated prompts, contracts, documentation, and regression coverage accordingly. Verification and independent review are recorded below when complete; no paid live generation was run.
- Removed the latest 15-story `2026-09-17` issue, its issue-index entry, and all eight matching EVERYDAY/DIALOG scenario-history records so the owner can regenerate the date manually with the Israel-focused collection flow.
- Removed the regenerated `2026-09-17` issue again, removed its issue-index entry, and removed its four matching EVERYDAY/DIALOG scenario-history records so the owner can regenerate the date manually after this change. The shared JSON files were restored mechanically to their pre-issue state rather than reconstructed from model output.
- Replaced HISTORY fact collection during 36-candidate screening with selected-only deep research. Discovery now returns compact CURRENT and HISTORY records, strict semantic review and deterministic family selection run before research, and duplicate-reviewed unselected HISTORY candidates are retained as consumable reserves. A normal run adds one batched web request for the selected seven; invalid or insufficient packs are replaced from compatible reserves in a second and final batch. Valid partial packs survive retries, exact ID coverage is enforced, and two total research-request failures abort instead of silently converting the issue to generated stories.
- Added an 8–12-beat private HISTORY research contract with stable beat IDs, narrative roles, and required flags. Following the first production run, source links became optional metadata by owner decision: useful verified links are retained, but missing or discarded URLs no longer invalidate otherwise usable factual beats. Public issue JSON stores the English beat texts and any retained sources. The public validator accepts 6–12 beats to preserve compatibility with previously published 6-beat stories.
- Made factual retelling coverage publication-blocking for newly researched HISTORY: every configured level must report every required setup/action/turning-point/outcome beat. Prompts reject source summaries, résumés, exhibition or institutional promotion, and generic “shows/reflects/represents” significance prose as substitutes for events. Word count remains editorial guidance and never blocks publication.
- Added regression coverage for compact discovery, selected-only research schemas and provenance, exact-once partial result handling, reserve replacement, total research outage behavior, strict beat coverage and minimum length, persistence boundaries, and 6–12-beat compatibility. The first independent implementation review found that an arbitrary reserve fallback could break the selected HISTORY family balance; confirmed replacements are now limited to the same family, with `event` and `place` interchangeable only for their shared final slot, and an incompatible reserve leaves the slot for normal generated fallback. Final verification passed content validation, all 65 unit tests, Python compilation, JavaScript syntax checking, the production static build, and whitespace checks. The follow-up independent review found no remaining issues. Paid live generation was not run.
- Diagnosed workflow run `35200214107`: both adaptation attempts were rejected before inference because OpenAI Structured Outputs does not permit `uniqueItems`. Removed that schema keyword and kept duplicate coverage validation in Python. The same run showed that both HISTORY research passes retained zero packs; the research schema now structurally requires 8–12 beats whenever status is `sufficient`, while optional sources cannot reject the pack. Verification passed content validation, all 65 unit tests, Python compilation, JavaScript syntax checking, the production static build, and whitespace checks; paid live generation was not run.
- Diagnosed workflow run `35225131271`: research succeeded, but one HISTORY adaptation remained below all three configured `minimumWords` values and failed after a costly retry. Per owner decision, minimum word counts are now non-blocking for HISTORY as well as every other type; required beat coverage remains enforced.

## 2026-09-15

- Audited the 20 HISTORY stories published from 2026-09-11 through 2026-09-15 and found 14 were primarily museums, heritage sites, parks, fortresses, reserves, or tourist-place stories. Rebalanced discovery around explicit internal families: historical people, Israeli companies/manufacturers and other industry, culture, concrete events, places, and archaeology.
- Increased a normal issue from 12 to 15 stories by adding three HISTORY slots, for targets of 4 CURRENT, 7 HISTORY, 2 EVERYDAY, and 2 DIALOG and a flexible 13–16 range. Expanded sourced screening to 36 candidates (12 CURRENT / 24 HISTORY). The HISTORY pool now requires at least six person, six Israeli-industry, six culture, and four event candidates, while capping place-led candidates at two and archaeology at one.
- Added deterministic HISTORY-family selection in Python so the seven intended published slots contain at least two people, two Israeli-industry stories, two culture stories, and one event or exceptional place, with no archaeology and at most one place. The internal family tag is validated during discovery and removed before adaptation and publication. Generic park preservation, travel-guide, fortress-visit, museum-building, and “nature and history meet” pitches are explicitly rejected; modern startups, unicorns, funding, valuations, launches, and executive profiles do not qualify as industry history.
- Changed adaptation from two-story batches to one story per request. A failed request retries only that article, while short-but-coherent adaptations remain non-fatal under the existing word-count policy.
- Verification passed content validation, all 57 unit tests, Python compilation, JavaScript syntax checking, workflow YAML parsing, the production static build, and whitespace checks. A first direct read-only implementation review removed a test-shaped exception from exact 12/24 candidate-mix validation; the follow-up review found no remaining defects. No content was generated and no commit or push was performed.

## 2026-09-10

- Added the all-days random-article action to the bottom navigation of every article, beside the existing previous and next controls. The current article is excluded from its choices, and the layout remains stacked on narrow screens. Content validation, all 54 unit tests, Python compilation, JavaScript syntax checking, the production build, generated-route assertions, and whitespace checks passed; the attempted Firefox screenshot was skipped because the system browser could not start in this environment. The final read-only implementation review checked all 91 built article pages and found no issues.
- Removed the generated `2026-09-10` issue, its issue-index entry, and all six matching EVERYDAY/DIALOG scenario-history records at the owner's request so the date can be regenerated cleanly. Content validation, all 53 unit tests, the static rebuild, date-removal checks, and whitespace checks passed; no commit or push was performed.
- Investigated the persistent scheduler anomaly. GitHub recorded workflow `352875783` as active, and scheduled runs `34319831061` and `34445928360` were both created and started near 06:36 UTC on 9 and 10 September. Both were `schedule` events, while the exact workflow revisions used by those runs contained `37 1 * * *`. Added an OpenAI-credentials-free first job that logs the event's actual `github.event.schedule` value plus runner time, run identity, actors, ref, head SHA, workflow ref/SHA, resolved target date, append input, and decision so the next run can distinguish delayed delivery of the 01:37 event from a stale registered schedule.
- Made scheduled and manual generation idempotent by default. The workflow's append input now defaults to zero; when the resolved issue file already exists and no positive append is explicitly requested, the generation/build/deploy path is skipped before setup, dependency installation, secrets, or AI calls. A positive manual append remains available.
- Rebalanced a normal 12-story issue to 4 CURRENT, 4 HISTORY, 2 EVERYDAY, and 2 DIALOG targets. Expanded sourced screening from 20 candidates (12 CURRENT / 8 HISTORY) to 28 (12 / 16), and directed HISTORY discovery toward events, notable people, nature sites, parks, landmarks, interesting Israeli places, and destinations. Archaeology-led candidates are capped at two in the HISTORY pool and one among its first four.
- Added a localized homepage button that selects a random article across every available issue. Removed the fixed 40–50-minute homepage promise and the footer's publication-time claim while retaining calculated reading estimates.
- Updated two generation fixtures to use a deliberately unpublished future date instead of assuming the current date had no issue. Final verification passed content validation, all 53 unit tests, Python compilation, JavaScript syntax checking, locale JSON parsing, workflow YAML parsing, the production build, removed-copy checks, and whitespace checks. A headless Firefox desktop inspection confirmed the random-article action fits the homepage hero and the removed claims are absent. A final direct read-only implementation review found no blocking defects; scheduler delivery and runtime event metadata remain verifiable only after the owner pushes and the next scheduled event arrives.

## 2026-09-08

- Removed the generated `2026-09-08` issue, its issue-index entry, and all six matching EVERYDAY/DIALOG scenario-history records so the owner can regenerate the date as a clean new issue. Content/JSON validation, all 51 unit tests, and a direct read-only implementation review passed; no commit or push was performed.
- Began forcing a fresh GitHub Actions scheduler registration after three scheduled runs continued firing near the retired 06:00 UTC cron and none fired near the configured 01:15 UTC time. Removed `.github/workflows/generate.yml` as phase one of a deliberate two-push replacement; the new workflow must be added under a different filename and display name only after GitHub has observed this deletion. Per owner direction, Codex did not commit or push the change.
- Confirmed through the GitHub Actions API that old workflow ID `350520994` entered the `deleted` state after the owner pushed phase one. Added the unchanged generation/deployment jobs under `.github/workflows/generate-daily-v2.yml` with the new display name `Generate daily issue v2` and the intended `15 1 * * *` schedule, updated the Actions-tab name in the README, and left all commits and pushes to the owner.
- Final verification passed workflow YAML parsing with the 01:37 UTC cron assertion, content validation, all 50 unit tests, documentation/footer consistency checks, and whitespace checks. A direct read-only implementation review found no code or documentation issues; scheduler registration and timing can only be verified after the owner pushes the replacement.
- Changed the not-yet-pushed replacement schedule from 01:15 UTC to the owner-selected 01:37 UTC (`37 1 * * *`) and synchronized the README, product specification, and localized site footers. This moves the trigger farther from common scheduler boundaries while retaining UTC scheduling.
- Strengthened sourced and generated planning briefs so later adaptations have enough supported facts, story beats, and dialogue turns for developed texts. Adaptation now treats each level's target as a strong editorial goal, estimates body length before segmentation, and makes one supported expansion pass when short. It explicitly returns the best coherent shorter version when further expansion would require invention, repetition, or filler; word count remains non-blocking, backed by a validator regression test. Content validation, all 51 unit tests, compilation, and whitespace checks passed, and a direct read-only implementation review found no issues.

## 2026-09-07

- Removed the latest 12-story `2026-09-07` issue, its index entry, and all 11 matching generated-scenario history records so the fixed 20-candidate discovery flow can be tested with a clean deployment generation.
- Expanded each CURRENT/HISTORY web-search attempt to exactly 20 compact screening candidates before deduplication and final selection. The first pass aims for roughly 12 CURRENT and eight HISTORY candidates; a retry is explicitly a new worldwide replacement search with at least 15 non-Israeli candidates across six countries or regions, and forbids alternate coverage or renamed variants of rejected stories. Candidate responses omit adaptations, scenario metadata, and images.
- Removed the regenerated 12-story `2026-09-07` issue, its index entry, and all seven matching generated-scenario history records so the binding sourced duplicate-review gate can be tested on a clean deployment run.
- Made sourced novelty binding instead of prompt-only: after every successful CURRENT/HISTORY search response, a separate compact no-web LLM review must classify every candidate against recent sourced briefs, already selected briefs, and the candidate batch. Duplicate verdicts are removed before adaptation; incomplete or failed review coverage discards the unreviewed batch and falls back through search retry/generated filling without failing publication. Also canonicalized normal and `/amp` article URLs to the same duplicate key.
- Removed the latest 12-story `2026-09-07` issue, its index entry, and all seven matching generated-scenario history records so the worldwide sourced-retry prompt can be tested through a clean deployment generation.
- Expanded sourced retries beyond Israel: the first CURRENT/HISTORY discovery remains nationwide and Israel-focused, while any retry may search worldwide for practical, safe, well-sourced news and short relatable history under the same duplicate exclusions.
- Confirmed that the regenerated Bet Ha-Bad HISTORY item repeated yesterday's named street through a different IAA report, and that the desalination CURRENT item was another status update of the same algae shutdown covered on the preceding three days. Tightened sourced discovery so any recently used named HISTORY subject is forbidden regardless of source, period, excavation layer, fact, or angle, and so ongoing CURRENT status reports and changed statistics remain the same event. Added an explicit final rejection pass and focused prompt assertions.
- Removed the existing `2026-09-07` issue, its index entry, and all nine matching EVERYDAY/DIALOG history records so the date can be regenerated with the new three-stage flow.
- Replaced the mixed research/planning request with three isolated stages. Web-enabled sourced discovery now handles only CURRENT and HISTORY, searches across Israel, retries duplicate or missing sourced candidates with another search, and allows both date-related and timeless Israeli history. A separate no-web planner then creates EVERYDAY and DIALOG briefs for the remaining target slots, and adaptation receives only frozen briefs plus Hebrew level, segmentation, and translation rules. Each phase receives only relevant recent records and also compares against stories already selected in the current run.
- Kept retries stateless and compact instead of chaining `previous_response_id`: each retry includes retained records and exact validation feedback, avoiding billable irrelevant conversation history and rejected-output anchoring. Added Python rejection for exact repeated generated-scenario IDs, retained non-blocking type targets and total shortfall behavior, and kept complete phase-specific prompt logging for production debugging.

## 2026-09-06

- Removed three topic-duplicate CURRENT stories introduced by a second same-day generation run (desalination shutdowns, Mahane Yehuda renovation, and parent–teacher contact rules) and restored the issue index metadata to the cleaned 12-story issue.
- Strengthened append validation with order-independent significant-word overlap in addition to the existing source, slug, and sequence checks, so substantially rephrased versions of an existing topic are rejected during research and by repository validation.
- Fixed article rendering when generated lexical units carry leading or trailing whitespace inside clickable text. Server-rendered HTML and client-side level/translation rerenders now place boundary whitespace outside the button while preserving the unit's internal text and translations.
- Added focused generation, validation, and rendering regression tests for both observed failures.
- Added DIALOG as a minimal first-class generated story type for natural conversations useful to the learner and their family. New issues target 4 CURRENT, 3 EVERYDAY, 3 DIALOG, and 2 HISTORY entries; sourced-story counts remain flexible for a 10–13 story range.
- Reused the existing scenario metadata, diversity history, level adaptations, lexical translations, cards, and article pages for DIALOG. Added RU/EN type labels, AI-generated disclosure, source/image restrictions, dedicated prompt guidance, and focused tests without introducing a separate screenplay model or UI. Fixed new-issue counts apply only when creating a date.
- Verification passed repository content validation, 38 unit tests, Python compilation, JavaScript syntax checking, the production static build, workflow YAML parsing, and whitespace checks. Per owner direction, no local browser run or additional independent review was performed for these changes.
- Corrected generation workflow ordering after a paid generation completed before a repository-test failure: validation and unit tests now run as a preflight before any OpenAI call, while generated content validation and the production build remain after generation.
- Removed a later three-story append after confirming that all three entries repeated existing stories. Research now sends the LLM one explicit forbidden list containing current and recent story IDs, English briefs, and normalized source URLs, with cross-language semantic no-repeat instructions. Python rejects non-English internal briefs and near-duplicate slugs as defensive backstops.
- Reduced generation tokens by sending the research LLM only compact forbidden records (`id`, English `brief`, normalized source URLs), compacting scenario-history context, preferring larger phrase-level translation units, and omitting ordinary-space separator objects. Existing local whitespace restoration and empty-unit cleanup handle harmless formatting without an adaptation retry.
- Restricted same-day append runs to fully AI-generated EVERYDAY or DIALOG stories in any mix. The append prompt and Structured Outputs schema exclude CURRENT and HISTORY, Python validation rejects them defensively, and web search is disabled for append planning so it cannot spend calls researching sourced stories.
- Removed mandatory per-type counts from new-issue validation while keeping the normal 4 CURRENT / 3 EVERYDAY / 3 DIALOG / 2 HISTORY mix as an editorial target. When research validation finds only duplicate errors, generation keeps the unique candidates and asks the LLM to replace only rejected slots with AI-generated EVERYDAY or DIALOG stories, using an AI-only schema and no web search for the replacement call. If the last replacement still duplicates another story, a new issue continues with the remaining unique stories whenever their total is still within the configured range.
- Tightened DIALOG generation instructions after a generated parking story was written as narration. Future dialogues must use labeled Hebrew speaker turns in every paragraph and every level; mainly narrated scenarios must be classified as EVERYDAY. Existing published content was left unchanged at the owner's request.

## 2026-09-07

- Audited the generated issue and confirmed that 11 of 12 stories repeated the previous day, including four exact reused source URLs. The research LLM ignored the supplied forbidden records, while Python compared candidates only within the new batch because no same-day issue existed.
- Strengthened the research prompt so previous stories are explicitly prohibited material, not examples to rewrite, and removed the recent-follow-up loophole. Python now checks candidate IDs/slugs, English briefs, and source URLs against compact records from recent issues before adaptation; detected repeats enter the existing AI-only replacement path.
- Completely removed the generated `2026-09-07` issue, its index entry, and its six generated-scenario history records so the date can be regenerated cleanly.
- Split discovery and adaptation into separate system prompt sets without changing models. Consolidated repeated exclusion warnings into one precise novelty contract, distinguished real duplicates from merely shared places/domains/vocabulary, prohibited deriving searches or scenarios from forbidden records, and defined when sourced research is complete. Dialogue discovery now plans a direct-speech-ready scenario while dialogue rendering stays in the adaptation prompt. Every OpenAI call logs its complete system and user prompt immediately before sending, with safe readable role and phase markers. Per owner direction, generation and local tests were not run; verification was limited to a short self-review and static diff checks.
- Required normal new-issue discovery to inspect at least twelve distinct sourced candidate pages for six sourced slots, discard matches without counting them, continue searching, and use AI replacements only after the surplus pool is exhausted. Tightened adaptation chunks to normally one to three Hebrew words, prohibited sentence-sized units, and explicitly kept Hebrew prefixes attached. The configured model remains unchanged.
- Removed the latest regenerated `2026-09-07` issue, its index entry, and all ten matching generated-scenario history records at the owner's request so the date can be regenerated cleanly with the updated prompts.
- Split normal sourced discovery into surplus pools of at least eight CURRENT and four Israeli HISTORY candidates before selecting the usual four and two. HISTORY is now explicitly timeless rather than date-driven, while exact recent generated-scenario IDs and cosmetically renamed versions of the same interaction are explicitly forbidden in both the dynamic novelty contract and type-specific prompts. The type mix remains non-blocking and AI fallback remains available only after both sourced pools are exhausted. All 44 repository tests passed after the update.
- Removed the subsequent 13-story `2026-09-07` regeneration, its issue-index entry, and all ten matching generated-scenario history records so the improved history and novelty prompts can be tried on a clean date.
- Audited the next regeneration and its production log: the initial batch contained ten duplicates, including its sourced CURRENT/HISTORY candidates, so the existing duplicate-only path kept three generated scenarios and replaced all ten rejected slots without web search, yielding 13 generated stories and no sourced types. Updated future DIALOG adaptation to use 8–12 short turns with exactly one labeled speaker turn per paragraph-array item, which the existing renderer displays on separate lines; expanded the structured-output paragraph allowance accordingly. This is prompt-guided rather than a publication-blocking content check, and all 45 repository tests passed.
- Removed that all-generated `2026-09-07` issue, its index entry, and all 13 matching scenario-history records so the updated discovery and dialogue prompts can be tested with a clean new-issue run.

## 2026-09-04

- Translated and recorded the supplied Russian product document in `docs/product-specification.md`; added confirmed decisions for daily UTC generation, the project Pages base path, same-day append behavior, source-linked images, interface languages, and extensible levels/locales.
- Researched the Alef/Alef Plus/Bet interpretation against Hebrew University Rothberg descriptors. Kept the requested short magazine bands and documented that Alef assumes readers can decode unpointed Hebrew.
- Prepared four complete-page visual directions and recorded the owner's choice of Direction 1, “Jerusalem Journal.”
- Added configuration-driven content contracts, validation, reading-time calculation, an OpenAI Responses API pipeline that freezes researched briefs before adaptation, search-grounded source/image-rights URLs, transactional content writes with rollback, flexible issue counts, duplicate checks, and 30-day EVERYDAY history context.
- Added the selected static frontend with home/archive/day/article routes, locale and level persistence, lexical popovers, sources, optional remote images, responsive styling, and project-Page-safe URLs.
- Added a dated sample issue with real NASA/JPL and Science Museum sources, all three initial levels, and RU/EN lexical translations.
- Added daily/manual generation and push-only deployment workflows, basic unit tests, repository setup instructions, and `.gitignore` entries for `.idea/`, virtual environments, secrets, caches, and generated output.
- Verification completed during implementation: content validation, Python compilation, JavaScript syntax check, static build, and unit tests. Final browser and review results are recorded in the handoff after the last pass.
- Applied the independent implementation review: image and rights URLs are checked against actual research results, research briefs are validated before adaptation, equivalent source URLs are deduplicated, the homepage renders the whole issue, and date/minute localization is delegated to browser internationalization for future locales.
- Final verification passed content validation, 14 unit tests, Python compilation, JavaScript syntax checking, workflow YAML parsing, the production project-path build, and link checks. Headless Firefox checks covered the desktop homepage and a narrow mobile article page; the temporary server, builds, browser profiles, screenshots, and caches were removed afterward.
- The post-fix independent confirmation review found no remaining issues or regressions.

## 2026-09-05

- Fixed the first live generation failure caused by OpenAI web-search actions returning `sources: null`; URL extraction now safely handles null or malformed search-result entries, with a regression test matching the observed response.
- Improved readability without changing the selected Jerusalem Journal direction: enlarged small interface text and controls, strengthened Hebrew headings, and increased article body size and line spacing on desktop and mobile.
- Content validation, 15 unit tests, JavaScript syntax checking, static building, and desktop/mobile headless-browser checks passed after the changes.
- Added timestamped generation diagnostics for research, adaptation, validation, retries, and transactional writes. Refactored retries so an adaptation error no longer repeats the expensive research phase.
- Prevented the observed empty-title-unit failure through the Structured Outputs schema and prompt, plus a defensive normalization that removes only zero-length units while retaining meaningful whitespace separators.
- Routed unverified search URLs into visible research-validation feedback instead of aborting before the retry loop, added a third research-only attempt, removed redundant source references only when a story retains a unique source, and strengthened the prompt against homepages, section pages, generic latest pages, and liveblogs.
- Reformatted validation diagnostics as one error per line for readable GitHub Actions logs.
- Hardened generated-URL handling by rejecting URL whitespace/control characters and escaping control characters in logs and exception reports.
- Simplified source handling by allowing source-free CURRENT/HISTORY stories and silently discarding duplicate or unverified URLs plus dependent images, so source quality alone does not trigger another paid research call.
- Made lexical rendering restore omitted spaces in both generated HTML and client-side level changes, switched all typography to system Arial, and stacked mobile story-card content so titles and metadata no longer compete for the same narrow row.
- Rebalanced generation around 4 practical CURRENT, 4 EVERYDAY, and 2 HISTORY stories; CURRENT prioritizes Israeli/local daily-life reporting, while HISTORY prioritizes local places, institutions, customs, and approaching holidays. Deprioritized technology/science spectacle and expanded conversational situations.
- Raised per-level targets to provide roughly 40–50 learner-reading minutes, required 4–5 generated paragraphs, and added localized “fully AI-generated” disclosure to EVERYDAY cards and article pages. Removed the generated 2026-09-04 issue, index entry, and matching EVERYDAY-history records for a clean retry.
- Split long adaptation output into independently validated two-story batches and enabled SDK connection retries. A dropped API connection now retries only the affected batch instead of losing one oversized all-story adaptation response.
- Made empty lexical translations non-fatal after the second adaptation attempt. The Hebrew unit is retained, untranslated units have no tooltip in the selected language, and structural validation failures remain blocking.
- Required 3–5 EVERYDAY stories in both the research prompt and research validation. Added compact summaries from the previous three calendar days to the research prompt to reduce repeated current events, history subjects, and everyday plots across issues.
- Moved the daily GitHub Actions schedule from 06:00 UTC to 01:15 UTC and updated the site footer and repository documentation.
- Kept language work in one inexpensive adaptation pass per story batch: the model is instructed to write and proofread Hebrew before segmenting and translating it. Translations may be empty for genuinely untranslatable units and must cover at least 75% per level and locale.
- Final verification passed content validation, 20 unit tests, Python compilation, JavaScript syntax checking, workflow YAML parsing, and the production static build.
