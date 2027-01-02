# Separate reading editions

Each issue has independent Alef, Alef Plus, and Bet editions.
The normal target is twelve pages per edition.
An article belongs to one edition and cannot change level in place.

## Reading profiles

| Edition | Approximate level | Writing profile |
|---|---|---|
| Alef — א | A1.1 | Familiar concrete words, explicit subjects, simple questions, and mainly single-clause sentences. Everyday fiction mainly uses present tense, with occasional familiar past forms for completed actions or brief background. Sourced articles retain the correct time. |
| Alef Plus — א+ | A1.2 | Common past forms alongside present tense, useful expressions, short connected sentences, and clear sequences. Occasional common future forms introduce simple plans, next steps, and practical requests. |
| Bet — ב | A2 | Present, past, and future forms, precise everyday words, simple conditions and relative clauses, comparisons, reasons, and plans. Avoid dense or formal prose. |

The mapping follows the [Hebrew University descriptors](https://overseas.huji.ac.il/wp-content/uploads/2019/07/ENGLISH-EVAL.pdf).
The [Alef syllabus](https://overseas.huji.ac.il/wp-content/uploads/2023/07/Syllabus-Level-Aleph-2023-REVISED.pdf) includes present and past tense.
The [Bet syllabus](https://overseas.huji.ac.il/wp-content/uploads/2023/01/Syllabus-Level-Bet-2022.pdf) adds future tense.
These are editorial targets, not certification or a placement test.
Alef permits limited past-tense practice, and Alef Plus introduces limited future-tense practice before Bet.
Use clear time cues when switching tense, without a tense quota for each article.
The site assumes that readers can decode unpointed Hebrew.
No word-count target or automatic difficulty gate is added.

## Topic selection and writing

Select topics once using recent domain usage and scenario exclusions.
Research CURRENT and HISTORY subjects once.
Each sourced edition keeps the same subject, factual brief, sources, and required historical facts.
Optional detail and explanations may differ.
Simplification must preserve attribution and uncertainty.
Do not invent conversations in sourced articles.

Write each topic separately for each configured level.
Each writing request receives only that level's guidance and response fields.
Luna uses medium reasoning for discovery, research, planning, writing and full writing retries. Sourced duplicate review, Hebrew review, targeted text edits and annotation repairs use high.
Alef Plus SHORTS and VERBS rotate the suggested time of the main action. The date offsets the starting point in a sequence of five present, three past and two future suggestions per ten items. The writer may choose another tense when the scene calls for it.
EVERYDAY, DIALOG, and SHORTS keep the activity in the brief and the selected goal, relationship, and communicative purpose from `everydayMeta.storyPattern`.
When a seed has no pattern metadata, use the goal and interaction in its brief.
EVERYDAY and SHORTS may vary details, complications, useful answers and outcomes by level.
For DIALOG, choose one scene from the dialogue catalog. Carry the opening situation, change of direction and result into the English brief. Each edition writes its own Hebrew conversation around those three parts.
Keep the topic domain and the planned dialogue participants and roles.
In EVERYDAY, a useful question can appear in the speaker's own words. In DIALOG, a short reply can rely on the preceding question for context, including at Alef. Check familiar combinations of verbs, objects and prepositions in all formats.
Simplify the language without replacing the selected activity with a generic plot.
Return the actual English brief and scenario metadata for the finished fictional article.
Record each edition's scenario in repetition history.
Compare the existing story patterns across formats. Each fictional edition may change the viewpoint or reaction while keeping the selected activity and the speakers’ roles.
The archive and its index and scenario history start on December 1, 2026. Offline tests use the separate legacy fixture.
Past archived records without an edition remain valid and continue to inform topic selection.

Keep the existing bounded content retries and annotation repair for each article.
If writing fails for one edition, retain successful articles in other editions.
SHORTS collects up to eleven successful items separately in each edition.
VERBS writing chooses scenarios around each assigned verb and receives compact completed fictional scenario records, and earlier completed verb bodies from the same issue and edition.
Other editions, older issues, translations, and failed verb items are not added to this context.
Comparison data stays private and does not change the five-day verb rotation or add planning calls.
A VERBS page publishes 1–10 successful assigned items in that edition.
Failed items are skipped; only zero surviving items omit the page.
The ordered `verbItems` subset matches the body paragraphs and retains the original catalog ranks.
Visible item numbering remains consecutive within the page.
Verb pieces target two or three sentences but accept one to four.
Target usage and per-item translation coverage remain required.
Check the intended sense as well as spelling. For `לרצות` meaning “want”, a gloss of “please” or “угождать” triggers a targeted wording repair. The same signal guards against introducing this meaning in an editorial or annotation edit.
The writing and editing prompts ask for a contextual gloss in every language for each meaningful unit. A grammatical particle can take a short explanation of its role. For example, the direct object marker את gets a grammatical gloss, while the pronoun את means “you”. When editing VERBS, check each proposed paragraph against the exact form assigned to that item.
After assembling the new pages, send one fresh, no-web Hebrew review request per edition. Include complete titles, teasers, paragraphs and practice items. The reviewer evaluates how the Hebrew reads in context and suggests replacements for weak passages. One further request per flagged page applies the feedback and updates translations. Preserve the original usable page if review or editing fails. The review covers only added pages on append.
Usage logs include the edition in writing phases and retain cost estimates.

## Stored format

Issue schema version 2 contains `date`, optional `generatedAt`, `availableLevels`, `translationLocales`, and `editions`.
The keys of `editions` exactly match `availableLevels`.
Each edition contains an ordered `stories` list.
Each article stores its existing metadata, a stable `topicId`, and one `content` object with lexical `title`, `teaser`, and `paragraphs` arrays.
It does not store a `levels` map.
The edition key identifies the article's reading level.
The combination of date, edition, and slug identifies its page.
Linked editions share a topic ID, but their fictional briefs and wording may differ.
Sources and research metadata for a shared sourced topic must agree.

`index.json` schema version 2 lists dates newest first.
Each date contains an `editions` map with `storyCount` and `readingMinutes` for each available edition.
Counts refer to pages in that edition, including grouped SHORTS and VERBS pages.
An edition with no successful articles is omitted.
Its home page can still show its latest earlier issue.

`src/editions.py` supplies conversion, topic records, index construction, and a single-edition view for existing lexical checks and templates.
The internal view uses a singleton `levels` map.
It does not expose other editions' article text to the browser.
Schema-1 input remains readable for legacy fixtures and migration.
New generation always writes schema 2.
The generation command reports the article count for each available edition after saving the issue.
Successful appends preserve all existing article content and add new topics per edition.

## Routes and preferences

- Edition homes: `/alef/`, `/alef-plus/`, and `/bet/`.
- Edition archives: `/{edition}/archive/`.
- Dated editions: `/{edition}/YYYY-MM-DD/`.
- Articles: `/{edition}/YYYY-MM-DD/{slug}/`.

All paths support the configured GitHub Pages base path.
CSS and JavaScript URLs include a version derived from each file's content.
Changed assets receive new URLs so browsers do not combine updated pages with cached styles or scripts from an earlier release.
Home, archive, and day edition controls are ordinary navigation links.
Day controls list only editions available on that date.
An article displays a fixed edition badge and retains the translation-language controls.
Brand, archive, back, previous, next, and random navigation stay in the edition.
Random selection excludes the current article.

The old root, archive, day, and article URLs remain compatibility pages.
They select an available destination using the saved reading preference, then the configured default, then the first available edition.
Ordinary destination links work without JavaScript.
A directly opened edition URL always determines its level, regardless of saved preferences.
Interface and translation languages remain separate saved preferences.
Blocked browser storage does not prevent reading.

## Offline migration

Preview the migration:

```bash
python -m src.migrate_editions
```

Apply it:

```bash
python -m src.migrate_editions --write
```

The script validates the repository and all converted issues before writing.
It uses the existing transactional writer with rollback on write errors.
It rebuilds the per-edition index and leaves scenario history unchanged.
Running it again makes no changes.
It copies existing lexical units, translations, metadata, images, sources, and grouped items without rewriting them.
Old wording defects therefore remain in the archive.
No API call is made.

The November 12, 2026 issue and its index/history entries were removed before this migration at the owner's request.
The date is ready for a fresh generation after this code is published.
Local verification does not trigger paid generation or deployment.

## Generation recovery

Each normal generation starts a fresh checkpoint at `build/generation-state/YYYY-MM-DD.json`.
The checkpoint saves completed structured responses, provenance warnings, research-budget counters, and final content payloads.
It stores no credentials or environment variables.
The directory is ignored by Git and is not included in the public site.

To resume locally, use the original date and append count:

```bash
python -m src.generate_issue --date 2026-11-12 --resume
```

For an append, include its original `--additional-stories` value.
Resume requires matching model, reasoning settings, prompts, configuration, and baseline content. Luna checkpoints with a single effort setting require a fresh run under the two-setting policy.
It rejects conflicting content changes instead of overwriting them.
If the saved final content was already written, resume returns that content without appending it again.
Completed API responses are reused and still pass the normal validation.
Earlier failed attempts are replayed when later progress was saved, so resume follows the same selection path to the completed work.
Terminal request failures remain retryable within the remaining budget.
Usage logs count only new requests; restored responses are logged separately.
Unknown or interrupted requests retain their search reservations.

GitHub Actions saves `generation-state-YYYY-MM-DD` as an artifact for seven days, even when generation fails.
To recover, start a new manual generation run on current master, enter the original date and append count, and set `resume_run_id` to the failed run's numeric ID.
Wait for any active generation run to finish before starting recovery. The workflow skips publication when an earlier run is still active.
The workflow downloads the checkpoint and passes `--resume`.
Use a new manual run rather than GitHub's rerun button so the fixed code is used.
Runs made before this recovery feature have no checkpoint to restore.
A runner termination that prevents artifact upload can still lose its local checkpoint.

Research allocates 25 built-in web-tool calls per saved run and requests at most eight in one response through `max_tool_calls`.
Discovery can use up to 17 calls while protecting eight for selected-HISTORY research and three for each later discovery pass.
Full use of each allowance produces discovery allocations of eight, six, and three calls.
Unused allowances remain available to later requests.
If the API reports more calls than requested, generation logs a warning, charges the actual usage, and reduces later allowances.
The allocator stops new requests at budget exhaustion but cannot undo reported excess calls.
Checkpoints from the former ten-call discovery policy cannot resume under this policy.
Budgeted web requests disable SDK retries; the caller's bounded attempts remain.
Page-opening actions can also consume the allowance, so this is a conservative limit rather than a billing guarantee.
When the budget is exhausted, keep supported articles and omit unresolved HISTORY subjects.
Do not invent missing facts or increase the fixed generated allocation to fill those slots.
Each sufficient HISTORY subject still needs 8–12 supported facts and all required facts in each edition.
