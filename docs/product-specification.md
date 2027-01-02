# Hebrew Reading Magazine — MVP Product Specification

Status: approved product requirements, translated from the Russian specification supplied by the repository owner on 2026-09-04.

This document describes a fully working MVP of a static website for daily reading in modern spoken Hebrew. The product is for learners who want to read contemporary, natural Hebrew regularly but are not yet ready for books or difficult newspaper articles.

The core idea is to give the reader a varied daily issue of interesting local/current material, relatable history, realistic everyday stories, natural dialogues, and compact practical situations. This is neither a conventional news site nor a textbook. News and history supply interesting stories and new vocabulary; generated material covers language for essential situations, ordinary routines, and experiences such as cooking and trips in Israel.

The primary product principle is to select and create material according to what is interesting to read and useful for learning contemporary Hebrew, not according to what is considered the day's most important news.

## 1. Daily issue

A new issue is generated automatically every day. A typical issue contains:

- 2 real, recent stories;
- 3 purpose-written everyday stories;
- 2 purpose-written dialogues;
- 3 historical stories;
- 1 VERBS page with ten mini-stories from the daily common-verb batch;
- 1 SHORTS page targeting 11 independently generated mini-situations, containing any valid items when the target is missed.

This normally produces 12 pages.
Missing sourced material may make the issue smaller, but it does not expand the fixed generated allocation.

CURRENT articles normally contain 2–4 paragraphs as the material supports; the generation schema permits 2–12. Alef HISTORY and EVERYDAY normally use 2–4 short paragraphs, with a schema minimum of two.
Alef Plus and Bet HISTORY and EVERYDAY permit 2–12 paragraphs, with the same minimum of two as Alef.
Two or three complete paragraphs are enough when they cover the material; use 4–5 only when distinct supported details need the space.
DIALOG uses 8–12 short speaker turns, each on its own line.
Every SHORTS item is one compact paragraph of exactly two or three complete sentences.

## 2. Content types

The six public content types are VERBS, SHORTS, EVERYDAY, DIALOG, CURRENT, and HISTORY.

### CURRENT

A real, recent story from external sources. It must be understandable without extensive context, interesting on its own, suitable for a short retelling, useful for Hebrew reading, and non-political. People, culture, industry, places, holidays and local developments are acceptable; practical service changes are not the only option.

CURRENT stories must concern an actual event, person, place, service, or institution in Israel that matters to people living here. Search local Israeli reporting and official updates across regions; a report about an overseas event does not qualify merely because an Israeli outlet published it. Leave CURRENT slots empty when no suitable local stories are found. HISTORY subjects must have an explicit Israeli or Jewish connection. Its final fallback may seek Jewish history and culture outside Israel, never unrelated world history.

### EVERYDAY

A specially generated, realistic story about adult life in Israel. It is not news. It should model useful interactions across shopping and queues, healthcare and pharmacies, banking and bills, government documents and taxes, housing and utilities, work, transport, pets and veterinary care, school and family administration, customer service, digital accounts, cooking, trips, events, outdoor activities, and unexpected problems. These are broad examples, not an exhaustive or fixed rotation. The reader should gain language to describe a situation, ask or explain something, clarify a response, and see an action or outcome.

Avoid artificial classroom exchanges such as a sequence of greetings and a simple price question. Each article needs a small real-life situation with an event, action, and outcome. For example: after a fall, a person explains to a clinic worker how their leg hurts and learns the next appointment step; in another story, two people cook with an unfamiliar ingredient, adjust the recipe, and share the finished meal. A problem is not required, but abstract plans to start a hobby or make a shared album are too thin.

Generated stories use no web research. In medical, banking, tax, government, insurance, benefit, and pricing situations, they must not invent current Israeli rules, fees, rates, deadlines, eligibility, coverage, diagnoses, or entitlements. They may show a person asking about these details, requesting written terms or official instructions, clarifying the response, and taking a practical next step. The exchange should remain useful rather than ending at a generic instruction to check online.

These stories should expose readers to useful constructions such as:

- עדיין לא — not yet;
- כבר — already;
- עוד מעט — soon / in a little while;
- בערך — approximately;
- לא הספקתי — I did not manage to / have time to;
- לא שמתי לב — I did not notice;
- שכחתי — I forgot;
- אמרו לי ש… — they told me that…;
- הבטיחו לי — they promised me;
- אני כבר בדרך — I am already on my way;
- אפשר להחליף? — can it be exchanged?;
- כדאי — it is worth / advisable;
- עדיף — it is preferable;
- אין לי זמן — I do not have time;
- אין לי אפשרות — I cannot / I do not have the option;
- מתי בערך? — roughly when?;
- תוך כמה זמן? — within how much time?;
- בסוף החלטתי — in the end I decided;
- נראה לי — I think / it seems to me;
- לא נורא — it is not so bad / never mind;
- אין בעיה — no problem;
- אין צורך — there is no need;
- זה לא משתלם — it is not worth it;
- מה אפשר לעשות? — what can be done?;
- נשאר — remained / is left;
- נגמר — ran out / ended;
- חסר — is missing / lacking.

### DIALOG

A specially generated short conversation for practical Hebrew learning. A new issue normally aims for about two. Dialogues normally use two speakers handling a concrete need or experience with a shop, clinic, bank, landlord, utility, employer, school, transport provider, government office, service desk, neighbor, friend, or family member. Cooking, trips, and events may also support useful conversations when the speakers do more than choose an activity. Dialogues should model questions, explanations, clarifications, and outcomes that a learner can reuse.

The exchange should sound like ordinary contemporary Israeli conversation, not a classroom exercise, interview, screenplay, dramatic scene, or narrated story. Use 8–12 short turns at every reading level. Planning freezes two Hebrew speaker names, and every paragraph-array item contains exactly one direct-speech turn beginning with one of those names and a colon. Adaptation receives a dialogue-specific example and focused retries; code restores a missing colon only after an unambiguous separate name unit.
Code must never assign a speaker by paragraph position or replace an existing identity.
The brief binds each of the two active participants to a role and responsibility. Choose one continuous scene and establish what each person already knows and has. If a delivery is still planned, leave it pending. A discovery, a refusal or a question can end the exchange. Let Alef Plus connect past and present through a familiar detail. Let Bet use a concise, idiomatic response when the situation calls for one. Do not describe the conversation in third-person prose; a mainly narrated result belongs to EVERYDAY. DIALOG uses the same scenario metadata and repetition history as EVERYDAY and has no external sources or images.

### VERBS — 50 most used verbs

One fully AI-generated page targets ten independent mini-stories, each assigned a different verb from `config/common-verbs.json`.
Publish the surviving 1–10 items for each edition.
The catalog records all fifty entries in the default order of [HebrewPod101’s common-verb list](https://www.hebrewpod101.com/hebrew-vocabulary-lists/50-most-common-verbs), accessed October 29, 2026.
This is a common-verb study list, not a measured frequency ranking.
Forms are normalized to unpointed infinitives, except the modal יכול.

`src/verbs.py` selects batch `(issue_date - date(1, 1, 1)).days % 5`, with zero-based indexing and ten consecutive entries per batch.
Use the requested publication date, not execution time or day of year.
The sequence continues across leap days and year boundaries.
The catalog must contain exactly fifty unique verbs with consecutive ranks and nonempty English meanings.
Validate it before paid generation and during repository checks.

Adapt each verb independently without web research or a separate planning call.
Create a concrete fictional action and immediate result, preferably in two or three sentences per level.
Accept one to four complete sentences for VERBS only; SHORTS keeps its two-or-three-sentence contract.
The assigned spelling must occur as a whole Hebrew word naturally in the body at every level.
Additional conjugations are allowed; a heading or synonym does not satisfy the target.
Keep successful levels during the existing three-attempt content retry loop.
Use the existing one-request annotation repair and usage/cost logging.
Each piece must independently meet the 75% translation-coverage contract in every language.
If an item fails core checks after retries, skip only that item in its edition and log the surviving count.
Publish a page when at least one item survives; omit it only when none survive.
Keep successful items and other editions unchanged.
Quality-only segmentation warnings do not discard usable text.

The public type is `verbs` and the category is `everyday`.
The page stores 1–10 ordered `verbItems` records with `rank`, `verb`, and `meaning`.
Each edition has one body paragraph per retained record, plus its title and a count-neutral teaser.
Public validation checks strictly increasing ranks within the date-derived batch, unique targets, target usage, and translation coverage.
Repository validation checks every edition’s records against the configured daily batch, including editions with different surviving subsets.
Reuse consecutive visible item numbering; catalog ranks remain in metadata.
The page has no scenario metadata, sources, or image.
The source list attribution belongs to the catalog and documentation, not to invented stories.
Do not add this fixed rotation to ordinary scenario deduplication history.

Reuse SHORTS numbering, lexical selection, fixed-edition reading, and AI disclosure.
Show this page first, SHORTS second, and then the remaining articles in their previous order.
Build-time ordering also applies to archives without rewriting their JSON.
New and appended issues use EVERYDAY, DIALOG, CURRENT, HISTORY after the practice pages.
Normal new-issue targets become twelve pages; the existing allocations remain unchanged.
Reduced custom targets below the complete twelve-page mix retain their prior behavior.
Same-day append remains EVERYDAY/DIALOG only and does not regenerate or backfill VERBS.

### SHORTS

One fully AI-generated page targeting eleven independent mini-situations from ordinary life. Examples include asking who is last in a checkout queue, which counter handles a request, whether a payment went through, which ingredient to use, or where a trail begins. Each item teaches a tiny reusable phrase or action and its immediate result. Each item is planned and adapted independently, contains exactly two or three complete sentences, and occupies one compact paragraph. Keep successful items, plan and adapt replacements after failures, and collect any valid items into one numbered page. If zero items pass, publish the other valid stories without a SHORTS page. Each published item has its own scenario metadata and repetition-history record; the page has no sources or image.

For a scene with an unresolved administrative detail, center the short on a concrete ordinary action that can be completed in the scene.

### HISTORY

A real historical reading article, normally three per issue. HISTORY discovery prefers up to twelve well-supported leads within the research budget. Topics include documented episodes in the lives of generals, politicians, and journalists, the history of games and music, and past milestones in technology and companies still operating today. The most interesting distinct, well-supported subjects are selected in editorial order. Present-day startup funding rounds, valuations, launches, and executive profiles do not qualify as HISTORY.

A historical person, company, factory, institution, cultural work, event, or place is a subject, not yet an article. Discovery screens subjects compactly; after duplicate review and selection, a separate batched web-research phase gathers distinct concrete facts about each selected subject. The article may follow actions and changes or explain several interesting facets without a forced turning point and outcome. A shallow profile, roundup, exhibition page, anniversary program, or event listing is only a lead and must not survive unless independent research supports a substantive article. Do not replace historical material with generic claims that the subject “shows,” “reflects,” or “represents” society, culture, memory, influence, or importance.

Recognizable landmarks, fortresses, markets, and public buildings qualify through supported facts about their construction, use, or evolution. At most two of the twelve candidates may be place-led and at most one may be archaeology-led. The first two discovery passes focus on Israel. The final pass can cover Jewish history elsewhere when sourced slots remain open.

It must offer more than a bare date or a generic profile. It does not need to relate to the publication date, current news, an anniversary, or the season. “The Edsel was introduced on 4 September 1957” is insufficient; a useful article would add supported facts about the car, its launch, and why people remember it.

HISTORY should use real sources when a trustworthy canonical URL is available. If no interesting event fits a particular date, do not force an uninteresting date connection.

## 3. Preferred CURRENT topics

Preferred topics include food; restaurants and cafés; shops and supermarkets; purchases, prices, and services; transport, cars, and city life; work and professions; technology, gadgets, applications, the internet, and AI; science and space; nature, animals, and ecology; travel and airports; museums, books, music, film, and culture; education and schools; unusual research and archaeology; consumer stories and everyday regulations; interesting human stories; and unusual business stories that are understandable through ordinary life.

Sources are not limited to Israeli media. International news, scientific, cultural, and local sources are acceptable.

## 4. Excluded topics

For CURRENT, do not use party politics, elections, politicians as principal characters, parliamentary or coalition disputes, ideological arguments, war, combat, military operations, terrorism, geopolitical or diplomatic conflicts, serious crime reporting, murder, mass tragedies, outrage bait, clickbait, or stories that require extensive political context. A historical politician may be a HISTORY subject when the article concerns their past work or life without turning into a current partisan argument or war report.

Practical decisions by a government, city, school, or institution are acceptable when the story itself is non-political. New school rules for phone use are suitable; a political dispute about those rules is not.

## 5. Selecting real stories

News importance is not the main criterion. The primary internal criterion is Language Value, assessed through four dimensions:

1. **Vocabulary usefulness** — frequent verbs, everyday nouns, useful adjectives, conversational expressions, and constructions encountered in real life. This is the most important dimension.
2. **Explainability** — whether an Alef learner can understand the story without extensive background.
3. **Interest** — whether the story has a simple, engaging central idea.
4. **Freshness** — how recent it is.

Freshness matters less than language value. Stories from today, yesterday, or the previous several days are acceptable. A good two-day-old story is preferable to a boring story from today.

## 6. One article, one idea

Each story must have one clear central subject. Do not overload a short article with context.

For a new application feature, explain what appeared, what it does, how a person can use it, and why it is interesting; do not recount the company's entire history. For a restaurant closure, explain how long it operated, why people knew it, what happened, and how regular customers reacted; do not turn it into a history of the country's restaurant industry.

## 7. Article formats and levels

The initial reading bands align approximately with Alef (`A1.1`), Alef Plus (`A1.2`), and Bet (`A2`). These are editorial adaptation targets, not a placement test or formal certification. The distinction is vocabulary, grammar, sentence shape, and natural expression—not a requirement for harder levels to contain more words.

Reading levels are configuration-driven, ordered definitions with stable IDs, display labels, approximate proficiency mapping, adaptation instructions, and reading-speed assumptions. Rendering, generation, validation, and navigation must iterate the configured levels rather than hardcode exactly three.

### Alef — א

Target a beginner who can decode unpointed Hebrew, not an end-of-Alef graduate.
Use familiar concrete words, explicit subjects, and one simple clause per sentence.
Keep fictional situations mainly in the present tense, with occasional familiar past forms for completed actions or brief background.
Use clear time cues when switching tense.
Keep the correct time in sourced articles; use familiar future forms only when facts or the exchange require them.
Avoid passive forms, abstract action nouns, construct chains, nested clauses, and clusters of unfamiliar terms.
Explain a few necessary unfamiliar terms immediately in simple words.
Omit optional names, dates, and specialist details while preserving the central situation and required facts.
The wording reference contains editorial calibration examples; it is not a certified proficiency test.

### Alef Plus — א+

Use common everyday vocabulary, practice present and past forms, and connect short sentences naturally. Give each short exercise a preferred time frame from the date-shifted sequence. Use present for routines or actions in progress, past for completed events and familiar future forms for plans and requests.
Allow occasional common future forms for simple plans, next steps, and practical requests.
Use clear time cues when switching tense, and avoid complex future constructions.
Do not force the additional tense into every Alef or Alef Plus article.
Use practical expressions and occasional short subordinate clauses without nesting.

### Bet — ב

Use present, past, and future forms naturally.
Add precise everyday vocabulary, simple conditions, comparisons, reasons, and plans.
Bet targets A2, not B1.
Keep connected sentences conversational and avoid dense newspaper prose.

Sourced editions preserve the central subject and required facts.
Fictional editions retain the selected practical topic, goal, relationship and interaction. Each dialogue also retains the planned change of direction and result.
Use simple correct Hebrew at every level.
Proofread agreement, speaker roles, tense, prepositions, sentence completeness, and lexical annotation.
The standards and writing profiles are documented in [Separate reading editions](editions.md).


## 8. Do not pad articles

After drafting and annotation, review the full Hebrew of every new page in one fresh request per edition. Include the assembled SHORTS and VERBS pages. Evaluate idiomatic expression, readability, conversational logic and fit for the reader. For each page return a verdict, its reason and concrete Hebrew suggestions for any weak passages.
For each flagged page allow one editing request with the full article and the feedback. Preserve unmarked passages and the actual scenario. Restore missing terminal punctuation on edited prose before validation. Recheck speaker identity, structure, translations, assigned verbs, practice length and required HISTORY coverage. Missing feedback, an incomplete rewrite or an unsuccessful edit preserves the usable draft. Editorial verdicts never remove articles.
Correct speaker structure and useful translation targets are quality goals for newly generated content.
After bounded correction attempts, retain usable imperfect articles and log remaining quality defects.
Existing structural, translation, identity, and HISTORY beat-coverage validation remains in place.
Archived issues are not retroactively rejected by the new quality checks.

Length follows the content format: full articles use developed paragraphs, dialogues use 8–12 turns, and SHORTS items use one compact paragraph. Do not use length to distinguish Alef, Alef Plus, and Bet. Python must not reject an adaptation because it considers a word too difficult or because one level is not longer than another. Do not pad through repetition, empty introductions, invented details, or artificially complex phrasing.

## 9. Hebrew style

Use modern spoken Israeli Hebrew: language in which a contemporary Israeli might naturally tell or explain something to another person.

Avoid biblical or religious language, elevated literary prose, bureaucracy, dense newspaper style, and needlessly formal constructions. For example, prefer אחרי מה שקרה, העירייה הודיעה שהיא עוצרת את הפרויקט בינתיים over בעקבות ההתפתחויות הודיעה העירייה על השהיית הפרויקט. At Alef, simplify further to העירייה החליטה לעצור את הפרויקט עכשיו.

The MVP does not need niqqud. Consequently, even the Alef band assumes the reader has moved beyond initial alphabet and decoding instruction.

## 10. Shared topics and independent editions

Select topics and complete sourced research once.
Write one independent article per requested level in separate no-web calls.
CURRENT and HISTORY editions share the subject, sources, factual brief, and required defining facts.
Optional detail and explanation may vary with the reader's level.
Keep historical time, attribution, and uncertainty accurate.

EVERYDAY, DIALOG, and SHORTS retain the activity in the brief and the selected goal, relationship, and communicative purpose from `everydayMeta.storyPattern`.
Use the goal and interaction in the brief when pattern metadata is absent.
Details, complications, useful answers and outcomes may differ by level for EVERYDAY and SHORTS. DIALOG varies phrasing, reactions and pace within the same scene.
Keep the domain and planned dialogue participants and roles.
Return the actual English brief and scenario metadata for each finished article.
Write and proofread Hebrew before segmentation and translation.

Allow two content attempts per article, or three for DIALOG, SHORTS, and verb pieces.
Retain usable content after bounded quality repairs when structure, translation coverage, identity, and required factual coverage pass.
An article or item that fails the required writing checks after retries is omitted only in that edition.
Keep successful editions and continue with the other topics.
SHORTS and VERBS are assembled separately for each edition.

## 11. Generated-scenario diversity history

Generated everyday stories, dialogues, and individual SHORTS items must not repeat too frequently. Keep their scenario history in Git. For recent entries, retain the date, domain, scenario, main lexical themes, target vocabulary, and English brief.
Fresh generated metadata includes `everydayMeta.storyPattern` with exactly four nonempty English string fields: `goal`, `relationship`, `interaction`, and `outcome`.
Full stories and individual SHORTS store it under `everydayMeta`; history and compact prompt records flatten it to `storyPattern`.
Missing legacy values remain valid.
Preserve patterns and individual SHORTS briefs in recent and same-day append context.
Planners compare patterns across domains and vary the communicative purpose. Detailed scenario context covers seven days plus the existing issue. A separate domain ranking uses 28 prior calendar days and counts each domain once per issue date across editions and formats.

The EVERYDAY and SHORTS catalog supplies 223 activities across the 36 generated domains. The DIALOG catalog supplies 72 three-part scenes across 24 domains. Each slot receives up to three alternatives. A mixed append slot offers at least one option of each format while both are available. Python shuffles groups and their starters reproducibly by date and existing story IDs, spreads suggestions across domains and activity groups, and gives preference to unused domains. Retries and replacements draw from the remaining options. If all options conflict with recent or selected scenes, the planner may create a fresh one in the same format. Catalog matching plays no part in accepting a story.

Use concrete starters first and broad domain preferences when no starters are available. Give fresh, useful activities priority over pool balance. Set aside recurring plots flagged in the shared diversity guide across all three formats, including when their last appearance predates the recent context.

For a new complete issue, the generated allocation targets one ten-item VERBS page, three EVERYDAY stories, two DIALOG stories, and one SHORTS page with eleven items; zero valid SHORTS items omit only that page.
The normal sourced target is two CURRENT and three HISTORY stories.
Discovery returns up to eighteen screening candidates, including up to six genuine CURRENT subjects.
All discovery passes may return fewer candidates, even none, within the research budget.
CURRENT candidates with no actual event, no usable source after cleanup, or no established Israeli setting are discarded, and an unfilled CURRENT slot is preferable to a placeholder article.
Duplicate-reviewed but unselected HISTORY candidates remain in a reserve queue, with Israel-focused passes ordered ahead of the worldwide fallback.

HISTORY discovery can use up to four rotating open questions per pass. The Israeli passes draw up to two questions from 32 focused questions covering generals, politicians, journalists, landmarks, toys, modern technology, music, and companies. The remaining questions come from 48 general Israeli questions. The final Jewish-history fallback draws from a separate set of 16. A verified anniversary near the issue date may guide discovery. Evidence determines the actual subject, place, and period.
Deep research normally uses one batched call for the selected three.
Two consecutive HISTORY research request failures abort generation rather than silently publishing an all-generated substitute issue.
Missing sourced slots do not expand the generated allocation.

Generated topic selection uses three non-overlapping domain pools: essential situations, ordinary routines, and worthwhile experiences.
Across the five full generated stories, planning targets two essential and three routine situations; eleven planned SHORTS target five essential and six routine situations.
Aim for at least one full story in an underused experience domain when a fresh situation offers useful everyday speech.
An experience topic can replace an essential or routine target in either format.
Retry prompts account for retained items and prioritize underrepresented targeted pools.
These are editorial targets, not publication gates: a valid story or short item is not dropped solely because the mix differs, and same-day appends have no fixed pool quota.

A same-day append generates only fully AI-generated EVERYDAY or DIALOG stories, in any mix.
It does not generate CURRENT or HISTORY entries and does not enable web research.
The output schema and pre-adaptation validation both enforce this restriction.
The combined issue keeps all existing story objects and orders them VERBS, SHORTS, EVERYDAY, DIALOG, CURRENT, HISTORY.
This updates card and article-navigation order.

## 12. Generated-scenario domains

The essential pool covers banking and credit, bills and taxes, government documents, health appointments, injuries and symptoms, pharmacies and prescriptions, housing and landlords, home repairs and utilities, work and pay, insurance claims, travel documents, municipal services, employment and job search, and social benefits.
The routine pool covers supermarket queues, shopping returns, personal services such as hairdressing and tailoring, pets and veterinary care, transport routes and fares, driving and parking, delivery and customer service, digital accounts, school and childcare, neighbors and building issues, food service orders, phone and internet service, post and parcels, and everyday relationships with family and friends.
The experience pool covers cooking, day trips and travel, arts and events, nature and outdoor activities, books and reading, recreational sports, creative hobbies, and community activities.

## 13. Do not repeat scenarios

Domain and scenario are different. The `shopping_returns` domain can recur later, but articles should not repeat nearly identical plots. Distinct return scenarios include asking to exchange the wrong size, reporting a damaged item, clarifying a charge, and asking which proof of purchase is needed. Do not invent a store's actual return policy in a fictional scenario.

As a soft guideline, avoid using the same principal domain several times in one week and avoid repeating the same scenario for several weeks. The purpose is to prevent the feeling that only the names changed in a recently read story.

## 14. Vocabulary may repeat

Frequent vocabulary does not need to be new every day; repetition is useful. Words such as להגיע, לחכות, לבחור, כדאי, לבדוק, להזמין, להשתמש, and לשלם may recur. Avoid repeating plots, not language.

Generated briefs provide actual answers, choices, and visible actions, with consistent speaker roles and payment/action direction. Vary discoveries, preferences, misunderstandings, cooperation, and outcomes rather than repeating the same instruction-referral plot. Ordinary fictional details are welcome within the existing no-web boundaries. Official instructions are appropriate when the situation needs them, not the default resolution. An unresolved official question can still lead to a concrete ordinary action. Dialogues show the useful explanation itself rather than saying that the speakers read something and understood it.

## 15. Generated-scenario vocabulary planning

EVERYDAY stories should gradually cover varied conversational vocabulary. One day may emphasize waiting, changing plans, requests, and replacement; another may emphasize comparison, payment, clarification, and mistakes. Do not build a complex curriculum system. Recent scenarios and lexical themes are enough.

## 16. Lexical units

The principal interactive feature is translation of words and expressions. Hebrew text must be segmented into useful lexical units, not merely split on spaces. A unit can be a single word, a fixed expression, a multi-word construction, or a proper noun.

For example, מזג אוויר is one unit translated as “погода” in Russian and “weather” in English; שם לב is one unit translated as “обратить внимание” and “notice / pay attention”; בסופו של דבר is one unit translated as “в итоге / в конце концов” and “in the end / eventually.” Do not mechanically split fixed expressions when doing so makes comprehension worse.

## 17. Translation coverage

Almost all main Hebrew text must be interactive so a reader can select nearly any unfamiliar word or expression. For each meaningful lexical unit, store the Hebrew text, a translation map keyed by stable locale code, and its type. The initial translation locales are `ru` and `en`, but content rendering and validation must use each issue's configured translation locales rather than fixed Russian and English fields. The model should attempt every meaningful unit and translate it according to its meaning and grammatical role in the complete sentence, not as an isolated dictionary entry. An individual translation may be empty when no useful direct translation exists, but each story level must have at least 75% coverage in every configured translation language.

The MVP needs these types: `word`, `expression`, `properNoun`, and `separator`. Default to one written word per meaningful unit.
Keep short indivisible expressions and proper names together, up to four words. A complete multiword sentence must not be stored as one lexical unit.
Generation checks sentence spans ending in `.`, `?`, `!`, or `…`, including separate punctuation units and closing quotes/brackets.
The check excludes a leading dialogue label, single-word replies, a small explicit set of conventional replies, and short name-only units.
It also flags meaningful units longer than four whitespace-delimited words.
After content passes, one no-web annotation-only request may repair all affected groups for that story or SHORTS item.
It must return exactly those group IDs, preserve rendered Hebrew exactly, and pass unit, translation, and segmentation checks atomically.
Failed repair preserves the original usable article and logs a warning; there is no whole-article regeneration for an annotation defect. Attached Hebrew prefixes remain part of their written word. Ordinary single spaces between meaningful units may be omitted from JSON and reconstructed by the renderer; separators are reserved for punctuation or whitespace whose exact placement matters and need no translation.

The MVP does not need roots, binyanim, conjugation, transliteration, niqqud, word frequency, or grammatical analysis.

## 18. Translation tooltip or popover

On desktop, hover reveals a translation and keyboard focus must provide the same access. On mobile, tapping reveals it and tapping outside closes it. The reader chooses one available translation language and sees only that language. The initial choices are RU and EN. The popover must not move the text or break the layout.

The site interface itself also has an independent language selector, initially with Russian and English options. Interface language changes navigation, labels, categories, dates, source labels, and accessibility text; it does not translate the Hebrew article content. Interface strings live in locale dictionaries keyed by locale code, and UI components must not contain language-specific branching. Persist the selected interface language in `localStorage`.

The shared header and article settings panel include synchronized Hebrew font controls with print (Arial, the default) and handwriting (Gveret Levin) options. Apply the selected font to story card titles and teasers, article titles, teasers and body text, and adjacent article titles. The Hebrew word in the translation popover uses the print font as a reading aid. Persist the choice in `localStorage` across pages and editions. The handwriting font and its SIL Open Font License are bundled with the site.

## 19. Site structure and URLs

The site is fully static.
Each edition has a home, archive, dated issue, and article pages.
The initial edition roots are `/alef/`, `/alef-plus/`, and `/bet/`.
Article URLs use `/{edition}/YYYY-MM-DD/{slug}/` under the configured base path.
Old root, archive, dated issue, and article URLs select an available edition using the saved preference.
Compatibility pages also provide ordinary links when JavaScript is disabled.

## 20. Home page

Each edition home shows its latest available issue, date, page count, and complete story list.
Keep the cream, teal, and rust editorial design with a compact introduction and prominent edition links.
An edition link navigates to a separate page.
Archive and random links remain within the edition.
The home page can choose a random article from any issue in the selected edition's archive.
Do not advertise a fixed reading duration or publication time.

## 21. Day page

The dated page shows the selected edition's table of contents.
Cards contain Hebrew titles, categories, teasers, and fixed-edition article links.
Edition navigation lists only editions available on that date.
Counts refer to the selected edition.

## 22. Article page

Show the article's fixed edition, date, type, title, and text.
Do not show a reading-level switch.
Retain translation-language, interface-language, and Hebrew font controls, lexical popovers, and available sources.
Back, previous, next, random, brand, and archive navigation remain in the edition.
Random selection excludes the current article.
Direct URLs determine the edition regardless of browser preferences.
Persist the chosen edition for future visits through old links.
Translation and interface languages remain separate preferences.
Reading must work when browser storage is unavailable.

## 23. Reading-time metadata

Reading-time estimates are retained in the stored edition index for schema compatibility. Reader-facing pages omit those estimates.

## 24. Sources and external images

CURRENT and HISTORY stories may store real publisher, title, and URL data when trustworthy canonical links are available. Missing, duplicate, malformed, or unverified links are discarded. An empty source list is valid for HISTORY and does not invalidate an otherwise usable researched fact pack; source metadata is helpful reader attribution, not a publication gate. CURRENT discovery should still return a real source because it represents a recent external event. EVERYDAY and DIALOG have no sources. Never create fictional links or present generated scenarios as news. The content type must be explicit in stored data.

A CURRENT or HISTORY story may also have one optional image linked directly from one of its original source articles. Store the HTTPS image URL, the source article URL, publisher or credit, localized alt text, and an HTTPS usage-rights/policy URL with a short factual label. The generator may return an image only when the image, source, and policy URLs all appear in its actual web-research results; otherwise it returns no image. The card and article page may display it with source attribution and links to the original article and usage policy. Do not download or commit third-party images for the MVP. If the URL is missing, rejected, or later stops loading, render the story normally without an image or broken layout. Images are optional and must only be used when the applicable source and usage rights allow embedding; generation must not invent ownership or licensing information. EVERYDAY and DIALOG do not use sourced images.

## 25. Content storage

The MVP does not need a database. Store content in Git, using one primary JSON file per day plus an issue index and everyday-history file, for example:

```text
content/
  index.json
  everyday-history.json
  2026-09-04.json
  2026-09-05.json
config/
  site.json
  reading-levels.json
i18n/
  en.json
  ru.json
```

Issue schema 2 stores date, generation timestamp, available levels, translation locales, and `editions[levelId].stories`.
Each article stores its metadata, a shared `topicId`, and a single `content` object containing lexical title, teaser, and paragraph arrays.
There is no stored article `levels` map.
Fictional editions store their actual scenario metadata.
Sourced editions keep consistent research metadata.
SHORTS stores its own successful `shortItems`; VERBS stores the complete daily ten-verb batch.
The index records counts and reading times per edition.
Scenario history includes the edition for newly generated records and continues to accept archived records without it.

## 26. Migration and compatibility

`python -m src.migrate_editions` validates and previews conversion.
Add `--write` to apply it transactionally.
The migration preserves every existing text unit, translation, source, image, and metadata record.
It is idempotent and makes no API calls.
Schema 1 remains accepted as migration input; new generation writes schema 2.
See [Separate reading editions](editions.md) for exact storage and route contracts.

## 27. CURRENT generation

Inspect substantially more candidates than the two final CURRENT slots, filter out duplicates, politics, and unsuitable topics, and evaluate interest, distinctness, and approachable Hebrew. Include human, cultural, community, industry, holiday, and location stories; do not default to transport disruptions or minor service notices. Reject remote disasters, rescue missions, and specialist stories that cannot be explained in ordinary language. Do not select a collection of top headlines by default.

## 28. EVERYDAY generation

Read the recent scenario-history data, remove overly similar ideas, select three EVERYDAY situations, create scenario briefs, and adapt them into the configured levels. Planning uses canonical domains from the three pools and keeps the five full generated stories on distinct domains within the issue. Vary the goal, interaction, and outcome; each brief must identify reusable language and a concrete action or result. Cooking, trips, and other experiences are welcome when something happens beyond deciding to start an activity. Mark every generated story visibly as fully AI-generated.

EVERYDAY, DIALOG, and SHORTS planning share `prompts/scenario-diversity.md`.
`_rank_generated_domains` in `src/generate_issue.py` ranks domains within each pool using the preceding 28 calendar days.
It favors domains absent from the most recent issue, then domains used on fewer issue dates, then domains whose last use was earlier.
Both planners receive up to six preferred domains per pool after removing domains already present in existing or retained scenarios for this issue.
This applies to retries, replacement short items, and same-day appends.
The planners can choose any allowed domain for a fresher situation or a better fit with the requested pool mix.
Use one activity per numbered line, keeping its domain. Pick a fresh activity when all options on that line conflict with the format or recent history. Before expanding briefs, choose a concrete activity and a communicative purpose useful in ordinary adult life in Israel. Reflect both in the brief and the selected `everydayMeta.storyPattern`.
Compare goals, relationships, interactions, and outcomes across formats. Use the existing near-duplicate check on the goal, interaction and outcome together. Vary the sequence of events even when the activities are distinct. Vary purposes such as admitting a mistake, declining an offer, explaining a choice, or passing on what someone said.
Give narrow activities and practical problems from the detailed recent and same-issue records a break. Apply this preference across different venues, domains, and formats.
Exclude shared calendars and organizing digital files as topics.
The prompt treats health appointments, symptoms, and pharmacy scenarios as one medical cluster.
It aims for at most one medical situation across full generated stories and SHORTS in an issue, and favors non-medical topics after a recent medical cluster.
The ranking and preferences operate within existing planning calls and publication checks.

## 29. DIALOG generation

Generate two short dialogues for each new issue.
Planning supplies exactly two binding Hebrew speaker names and identifies their roles in the brief. Use three sentences to carry one scene from the catalog into the brief. Establish the opening situation, the detail that changes what the speakers say, and the result. Leave individual replies, tone and timing to the writer.
Choose a scene where the first answer gives the other person something to decide, clarify or respond to. If one dialogue concerns a procedure, favor a different reason to talk for the second. Start with eight turns. Add a turn only if it changes the exchange. Answer a question about quantity with an amount, carry forward facts already established and give a procedure one explanation. End on the last useful response.
During Hebrew review, locate the first answer that settles the question. If later turns repeat it, revise the exchange together and read the proposed changes in context. Keep the speakers, roles, turn order and count. A short reply may use the context of the preceding question.
Store every direct-speech turn as its own paragraph-array item.
Keep speaker identity stable; never relabel turns by array position to force alternation.
Missing or unknown labels, adjacent repeated speakers, and clear narration after a label trigger focused level retries.
The local narration check conservatively detects a known speaker name followed by a reporting/action verb at the start of speech.
Additional signals flag repeated sentences, selected questions that repeat a settled choice or answer, conflicting commitments and a switch from a promised delivery to a completed one without a time cue. If a question repeats a stated preference to keep something as it is, include a matching confirmation in the same repair. The prompt covers broader role consistency, gender, timing and answers.
For a usable edition with only localized wording or dialogue findings, use the next existing content attempt for a fresh no-web editing request. Supply the complete Hebrew text, the brief, the applicable constraints and the exact findings. Accept only the marked groups with their translations and original speaker labels. Keep the other passages and scenario unchanged. Recheck the whole edition and require a reduction in findings without new defects. For researched HISTORY, require fresh coverage of the frozen beat contract. Keep the previous usable draft if the edit fails. Structural failures still use the ordinary edition retry.
Before annotation repair, normalize repeated marks across unit boundaries and remove a repeated teaser at a safe boundary. Preserve intentional ellipses and translations. Flag incomplete comparisons and missing objects for correction within the same writing budget.
Remaining dialogue-style errors become logged warnings after bounded retries when the core public and factual contracts pass.

## 29a. SHORTS generation

Plan eleven independent short situations and adapt each in its own request with exactly one paragraph per level. Each brief supports exactly two or three complete sentences covering one tiny practical action or question and its immediate answer or result. Keep every valid item and plan one unrelated replacement at a time after failures, with at most eleven replacement cycles. Failed planning and adaptation cycles count toward the limit. Publish 1–11 valid items in planning order on one numbered SHORTS page, or omit the page when none pass while publishing the other stories. Record every published item—not merely the containing page—in generated-scenario history.

## 30. HISTORY generation

Both sourced discovery and selected-HISTORY research load `prompts/history-sources.md`. It supplies routes for military biographies, parliamentary and diplomatic records, journalism, heritage, design, recorded music, technology, and business history. Use relevant Israeli and international collections, primary documents, scholarly context, and independent reporting. Wikipedia can supply leads and basic, well-sourced background. Follow its footnotes and cite the underlying pages directly for the facts they support. Check disputed or surprising claims independently, and omit or qualify details that the sources do not support.

Every HISTORY brief identifies its Israeli or Jewish connection and concrete historical hook. Rank useful explanations of everyday practices, objects, work, and culture with memorable supported details above generic biographies and achievements lists. People remain eligible subjects. The first two passes stay Israel-focused; the final pass may use Jewish communities worldwide. Source location alone does not establish subject relevance.

Prefer up to twelve well-supported HISTORY screening candidates and normally select three.
Use a smaller pool when the research budget cannot support more.
Prefer precisely bounded historical developments in ordinary life over isolated posters, photographs, and poorly documented one-day events.
Use those archive objects as leads rather than requiring an entire article about one object. The first two passes use varied Israeli reference, library, state, cultural, official, municipal, educational, archival, and biographical leads without source-lane quotas. Families describe subjects but do not allocate slots. Retain reviewed reserves and deeply research only selected subjects. Each sufficient pack has 8–12 distinct factual beats with at least two defining facts marked required; reduced total research must not weaken evidence for an individual published HISTORY article.

## 31. Facts and generation

Language adaptation must not freely invent details for real stories. A factual brief must precede all CURRENT versions; a compact brief and distinct factual beats must precede new HISTORY versions. HISTORY adaptation develops those facts rather than describing the source or offering generic commentary about the subject. Every level of a newly researched HISTORY story must report coverage of all required beat IDs; missing coverage retries the adaptation and then prevents that edition's article from being published without blocking the rest of the issue. Word count remains non-blocking. Never hallucinate details, repeat facts, or add filler to meet a length target.

## 32. OpenAI API

Use the OpenAI API for sourced discovery and selection, sourced semantic duplicate review, selected-HISTORY research, generated-scenario planning, level adaptation, lexical segmentation, and Russian and English translations.
A normal issue makes up to three web-enabled discovery requests, each returning at most eighteen compact candidates.
The whole run allocates twenty-five built-in web-tool calls and requests at most eight per response.
Discovery can use up to seventeen calls while protecting eight calls for selected-HISTORY research and three calls for each later discovery pass.
With full use of each allowance, the three discovery passes receive eight, six, and three calls.
Unused allowances remain available to later requests; the third pass keeps its existing worldwide HISTORY fallback scope.
Actual usage above a requested allowance produces a logged budget warning and reduces later allowances.
The allocator stops new web requests once the remaining budget is exhausted; it cannot undo excess calls already reported by the API.
Unknown or interrupted web requests consume their reserved allowance, and budgeted web requests disable SDK retries.
Budget exhaustion stops further research, omits unresolved HISTORY subjects, and retains supported articles without expanding the generated allocation.
Factual and public-content contracts remain unchanged.
A separate no-web request plans the three EVERYDAY and two DIALOG stories, and another plans the eleven SHORTS items.
Each selected full topic, SHORTS item, and assigned verb receives one separate writing request per level.
Research and topic selection are shared across editions.
The ten verb seeds come directly from the daily catalog batch and do not need a planning call.
Verb writers choose everyday contexts around the assigned verb, independently of the publication date and holidays. The requests receive compact completed EVERYDAY, DIALOG, and individual SHORTS records from the same issue and edition.
Each later item also receives earlier completed verb bodies from that edition, without translations.
The writer chooses a goal, relationship, interaction, and outcome internally before composing the text.
The `verb_practice` domain and five-day rotation remain unchanged; planning-domain and pool quotas do not apply to verb items.
The private `_scenarioContextByLevel` seed field is narrowed to `_scenarioContext` for the requested edition before writing.
Only successful items enter the context, and private context is excluded from stored articles.
This reuses existing writing calls and adds current-issue input tokens, with no additional historical data, planning calls, or review calls.

Use `gpt-6-luna` with medium reasoning effort for discovery, research, planning, writing, translation and full writing retries. Use high for sourced duplicate review, Hebrew review, targeted text edits and separate annotation repairs. Supply the key through `OPENAI_API_KEY`; a local `OPENAI_MODEL` override may be used for tests or explicit experiments. Store the key only in a GitHub Actions secret or runtime environment. It must never enter Git, frontend assets, JSON content, HTML output, logs, or error messages.

API requests explicitly use the standard `default` service tier.
Each response is recorded before output parsing with phase, requested/returned model, input/cached-input/output/reasoning tokens, web-search calls, and estimated USD.
Reasoning is a subset of output and must not be counted twice.
`src/generation_usage.py` holds dated standard Luna rates from https://developers.openai.com/api/docs/pricing and applies the documented long-context multipliers.
Unknown models, unsupported service tiers, and missing counts yield unavailable estimates.
A run-scoped collector prints observed subtotals, unknown field counts, and unpriced request counts on every exit, including failure.
Request failures without response usage remain unmeasured.
SDK-internal retries and unreported cache-write charges cannot be reconstructed.
These logs estimate cost; they are not an invoice or spending cap.
No credentials, response bodies, or article content enter the usage collector, and no usage data enters published JSON.

In the target repository, `OPENAI_API_KEY` is configured as a secret in the GitHub Actions environment named `daily-hebrew-reading`. The issue-generation job explicitly declares that environment and pins `OPENAI_MODEL` to `gpt-6-luna` in the workflow.

## 33. Prompts

Keep editorial rules separate from application code. Maintain seven instruction groups, with the small frequency reference alongside adaptation:

- **Editorial:** CURRENT research, Language Value, political exclusions, interest, and HISTORY selection.
- **Deduplication:** binding semantic comparison of sourced candidates with prior-day and current-run sourced briefs.
- **Selected HISTORY research:** researched factual beats for only the selected subjects and any reserve replacements.
- **Everyday:** realistic situations, diversity, recent topics, and useful conversational vocabulary.
- **Dialog:** short, natural family and daily-life conversations.
- **Shorts:** compact independent ordinary-life situations collected on one page.
- **Adaptation:** Alef, Alef Plus, Bet wording progression, a small frequency-aware Hebrew reference, modern spoken Hebrew, lexical units, RU/EN translation, no filler, and a separate DIALOG-only literal structure example.

## 34. Automation

A GitHub Actions workflow is scheduled every 90 minutes, with the first two slots at 00:07 and 01:37 UTC each day. It also supports manual execution through `workflow_dispatch`, exposed in the repository's Actions tab as a **Run workflow** button. Every start checks GitHub Actions for an earlier active run of the same workflow and skips publication when one is active, including for manual appends and recovery. A shared concurrency group holds publication through GitHub Pages deployment to protect runs that pass the check simultaneously.

After admission, the diagnostic job checks the latest branch revision and logs the event name, schedule expression, runner UTC time, run identity, actors, ref, trigger, workflow and checkout SHAs, resolved target date, requested append count, and issue-existence decision. The overlap and diagnostic jobs receive no OpenAI credentials. An existing issue skips the remaining jobs before Python setup, dependency installation, tests, secrets, or AI calls, unless a manual run explicitly requests an append or recovery. When generation is needed, the workflow validates content and runs the unit tests on the inspected revision before calling OpenAI. It commits the generated-scenario history and issue JSON locally and validates and builds the site before pushing and deploying to GitHub Pages.

Before publishing generated content, the workflow fetches `master`. When `master` advances without content changes, it reapplies the generated commit and validates and rebuilds on the new revision before pushing. It allows up to three push attempts and stops if the branch history diverges or published content changes. The saved checkpoint remains available for recovery.

The manual run accepts an optional target date, resolved as the current UTC date when omitted, and a requested number of additional stories from 0–10, defaulting to 0.
When no issue exists for the target date, generation creates the normal complete issue regardless of the append input.
When an issue already exists, zero is a no-op and a positive explicit value preserves every existing story and adds that many new stories without replacing their content.
Append batches contain only EVERYDAY or DIALOG stories in any mix; the fixed new-issue counts do not apply.
The combined issue is stably reordered VERBS, SHORTS, EVERYDAY, DIALOG, CURRENT, HISTORY, preserving order within each type.
It recalculates issue metadata and navigation, updates generated-scenario history, validates the combined issue, and only then commits it.

Generation separates sourced discovery, sourced duplicate review, selected-HISTORY research, full generated planning, SHORTS planning, adaptation, Hebrew review and editing.
Writing receives shared topic context, frozen sourced briefs and required HISTORY beats, and only the requested level's guidance.
Fictional writers return metadata for the actual edition-specific scenario.
The reference includes attribution and license for its word-frequency basis, alongside editorial calibration examples.
Difficulty remains prompt-guided; Python does not score word difficulty or require increasing length.
Each adapted level must contain one final telling, with no appended alternative draft or restart of the same events after the outcome.
Before annotation, one final prose check covers distinct paragraph content, actions that happen once, complete sentences, natural dialogue replies, and the absence of blank paragraphs, placeholders, drafting comments, or appended corrections.
It also checks grammatical agreement, required prepositions, complete expressions, and consistent actions and roles within each article.
Use ordinary spoken Hebrew with familiar verbs, direct requests, and simple correct constructions.
Bet adds precision and connected sentences without forcing formal vocabulary.
Dialogue replies must answer the preceding turn and must not request repetition of information that has not been given.
CURRENT and HISTORY use accessible conversational explanations without invented speech or quotations.
Prose retries return one complete corrected version for each requested level.
These instructions preserve required facts and do not add Python trimming or rejection behavior.
Before content validation, generation removes empty units, repairs alphabetic separators, restores unambiguous missing dialogue colons, and restores missing terminal punctuation.
Valid levels are retained across retries, while segmentation repair is isolated from prose generation.
Generation-only dialogue and annotation checks guide bounded repairs and log unresolved quality defects.
Public structure, translation coverage, identity, and required factual coverage must still pass before the existing transactional write.

Each planning stage receives only its relevant compact forbidden records from the existing issue and previous fourteen days for HISTORY, or seven days for CURRENT and generated stories. `historyIssueContextDays` configures HISTORY separately and falls back to `recentIssueContextDays` when absent. The lower date bound is inclusive; target and future dates are excluded, while same-day exclusions come from the existing issue. Older issues and scenario records remain stored but are not sent as prompt exclusions. Sourced discovery defines a CURRENT duplicate as the same central subject and underlying event, action, announcement, change, project, or outcome; equivalent URLs, alternate coverage, cosmetic rewrites, later status reports, continuing consequences, changed statistics, and minor follow-ups remain duplicates within that window. For HISTORY, reuse of the same named primary subject—such as a street, building, archaeological site, institution, person, event, object, or custom—is a duplicate even when another source, period, excavation, archaeological layer, fact, or angle is used within the window. Generated planning defines a duplicate by the practical problem or goal, interaction, and resolution; an identical recent scenario ID is always a duplicate, while sharing only a domain or vocabulary is allowed. Forbidden records are comparison data, never search suggestions or templates.

For the normal five sourced slots, each discovery attempt returns up to eighteen compact candidates, with up to six CURRENT subjects and no minimum pool size.
Prefer up to twelve well-supported HISTORY leads within the available budget. CURRENT searches across Israeli local news, municipal resident updates, relevant gov.il notices, and suitable Israeli consumer, culture, food, education, and community reporting on every pass. The first two HISTORY passes search across Israel using any of the five documented discovery-route labels, including `otherArchive`; no route is mandatory. The third pass is a Jewish-history fallback outside Israel only for still-open HISTORY slots; it has no country quota and retains the internal `worldwideFallback` route label. The HISTORY pool has no family quotas; `place` is capped at two and `archaeology` at one to discourage generic tourist/excavation repetition. Selection takes the strongest surviving candidates in editorial order. Candidate-level failures remove only affected candidates; pool-mix findings become retry guidance.

The separate LLM reviewer must classify every surviving candidate exactly once from its compact brief and URLs, comparing underlying events and named historical subjects rather than wording. Its duplicate, empty-CURRENT, and nonlocal-CURRENT verdicts are binding and removed candidates are never selected, reserved, adapted, or published. Missing, malformed, or failed review coverage fails closed by discarding the unreviewed batch, but does not fail publication. The second discovery pass remains Israel-focused and must search new leads rather than alternate coverage, translations, updates, or renamed versions of rejected stories. Only HISTORY gets a replacement search outside Israel on the third and final pass, restricted to Jewish history and culture. All editorial, safety, source, and novelty rules remain active. A remaining sourced shortfall reduces issue size rather than expanding the generated allocation.

After selection, one batched web request researches the three chosen HISTORY subjects. Every sufficient pack contains 8–12 unique factual beats, with at least two defining facts required; a plot arc is optional. Generated planning creates exactly three EVERYDAY and two DIALOG briefs for a normal fresh issue. SHORTS planning targets eleven mini-situation briefs; each is adapted independently, valid items are retained through replacement attempts, and any valid items are collected on one page.

Retries are fresh Responses API requests containing compact retained records and exact validation feedback. They do not use `previous_response_id`, because inherited input remains billable and stale rejected output can anchor the correction. Before every OpenAI request, generation logs the complete phase-specific system and user prompt with role and phase markers. Python also rejects duplicate or near-duplicate slugs, briefs, canonicalized source URLs—including normal and `/amp` forms of the same article—and exact generated scenario IDs before adaptation. Generation runs are serialized so simultaneous scheduled or manual invocations cannot race and overwrite one another. A failed append leaves the existing issue unchanged.

The repository's default branch is `master`. An ordinary push to `master` does not generate an issue; it only validates, builds, and deploys the existing content. Generation commits also target `master`.

## 35. GitHub Pages

The target repository is `https://github.com/teomant/daily-hebrew-reading`, and the target project-site URL is `https://teomant.github.io/daily-hebrew-reading/`. Asset paths, content paths, links, and article URLs must all respect the `/daily-hebrew-reading/` base path.

## 36. Technology constraints

Keep the MVP simple. Prefer Python, HTML, CSS, vanilla JavaScript, JSON, GitHub Actions, and GitHub Pages. Do not add a database, backend, authentication, Docker, Kubernetes, Next.js, React, external hosting, or a CMS without a demonstrated need and explicit approval. The delivered site is entirely static.

## 37. Reliability

Before publishing generated content, validate at least:

- valid JSON;
- an ID and slug for every story;
- a non-empty article list for every edition declared by the issue;
- non-empty text;
- at least 75% contextual translation coverage per story level and configured translation language;
- valid source metadata when a story has sources;
- domain and scenario for EVERYDAY and DIALOG;
- no duplicate slugs or duplicate source stories;
- optional image metadata uses safe HTTPS URLs, refers to one of the story's source articles, includes an independently researched usage-rights/policy URL and factual rights label, and contains attribution plus alt text for the issue's translation locales.

If generation fails, do not publish a partial issue or damage earlier content. The existing site must remain available and the workflow must fail visibly.

## 38. Sample content

Include sample issue content so the frontend can be tested without an OpenAI API key.
Existing archived samples remain valid without SHORTS or DIALOG backfilling; newly generated issues use the six-type mix.
Archived issues do not require a VERBS backfill.
Do not present invented current news as factual reporting.

## 39. User experience

The product should feel like a small daily magazine for a full commute. A day page shows the date, story count, edition navigation links, and concise cards for locally relevant CURRENT, practical EVERYDAY, natural DIALOG, and relatable HISTORY entries. Opening one should provide a calm reading experience followed by a simple move to the next.

## 40. Product philosophy

The experience is a daily collection of short, interesting stories, real-life situations, and ordinary conversations through which the reader gradually understands more normal contemporary Hebrew. Language value wins over news importance; natural contemporary Hebrew wins over newspaper style; repetitive generated situations are replaced; and a text that would require filler is shortened.

## 41. Required MVP delivery

Deliver a complete MVP containing daily generation and safe same-day appends; CURRENT research and selection; HISTORY research; EVERYDAY, DIALOG, and grouped SHORTS generation with repetition protection; the three initial configurable Hebrew levels; extensible interface and translation locales; lexical annotation; Russian and English translations; Git-based content storage; validation; optional externally linked source images; static-site building; home, archive/day, and separate article pages; edition navigation and locale switches; hover/tap translations; sources; previous/next navigation; GitHub Actions; GitHub Pages deployment; sample content; basic tests; and a README.

After implementation, run tests, validate content, build the static site, inspect the principal pages, and fix discovered defects. The handoff report must state what was implemented, major decisions, successful checks, and manual GitHub configuration required from the repository owner.

## 42. Visual design approval gate

Before frontend implementation begins, prepare 3–4 distinct visual directions for owner review. Each direction must demonstrate the complete page family—home, archive, day, and article—as well as representative desktop and mobile states and the translation popover. The owner chooses a direction and may request adjustments; frontend work begins only after that approval.

The owner selected Direction 1, **Jerusalem Journal**, on 4 September 2026. The production frontend should carry forward its restrained editorial typography, warm paper background, deep teal structure, coral accent, fine rules, square controls, calm reading width, and source-image treatment. The prototype is a visual reference rather than production markup.

## Generation recovery

Each generator invocation saves a compact JSON and Markdown report under `build/generation-summary/YYYY-MM-DD` with the corresponding file extension.
The report includes generation status, run identity, targets, final article counts by edition and type, history subject IDs, discovery and research decisions, omissions, bounded diagnostic samples, research budgets, observed API usage, and estimated cost.
Reports exclude full prompts, full article bodies, and raw exception details.
List Hebrew review and editing requests with their reasoning tokens and estimated costs.
Diagnostic groups retain at most 20 events of 350 characters each and count further omitted events.
Handled generation failures still produce a report; interruption of the process can prevent report creation.
A report write failure must not invalidate saved content or replace the generation error.
GitHub Actions displays the Markdown on the run page and uploads both formats as a separate `generation-summary-YYYY-MM-DD` artifact for 90 days.
The report describes generation only; later validation, commit, and deployment have separate workflow outcomes.
Append counts describe the complete resulting issue.
Resume usage and cost describe only the current invocation, while budget counters include saved reservations.
Local invocations replace the report for that date; Actions artifacts belong to their respective runs.
Skipped generation and failures before generator startup have no report artifact.

Generation writes an atomic checkpoint to `build/generation-state/YYYY-MM-DD.json`.
Completed structured responses, source-provenance findings, research-budget counters, and final issue/index/history payloads survive a later failure.
The checkpoint contains no API keys or environment variables.
A normal invocation starts a fresh checkpoint; `--resume` explicitly reuses the saved run.
Resume checks the date, append count, model, configuration, prompts, and original content before using it.
Resume also checks the discovery budget policy; checkpoints from the former ten-call discovery policy are incompatible.
Changed content is rejected unless it matches the completed saved output.
Restored responses still pass the normal validation and do not incur new API requests.
The final payload is saved before the transactional content write so a later CLI or publishing failure does not require regeneration.
GitHub Actions uploads a seven-day recovery artifact after generation, including failed runs.
A manual run can supply `resume_run_id` with the original date and append count.
Only runs made with the checkpoint implementation have recovery artifacts.
See [the recovery procedure](editions.md#generation-recovery).

### Hebrew output safeguards

New adaptation titles, teasers, and body paragraphs must remain Hebrew.
Russian and English translations belong only in their translation fields.
A generation-only Cyrillic-script check triggers the existing bounded retries for the affected edition.
Cyrillic text cannot be retained as a dialogue-style warning.
This targeted check does not classify all languages and permits Latin names and abbreviations.
Successful editions remain intact, and archived content remains readable.
Local punctuation cleanup removes accidental doubled full stops and repeated question or exclamation marks, including adjacent separator units, while preserving ellipses.
The existing prose check now emphasizes missing letters and words, second-person gender, and the final paragraph’s language.
Grammar and editorial quality findings do not add a publication gate.
