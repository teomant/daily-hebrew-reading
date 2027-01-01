from __future__ import annotations

import copy
from contextlib import redirect_stdout
from io import StringIO
import os
import re
import shutil
import sys
import tempfile
import unittest
import json
from datetime import date
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

from src.common import ROOT, normalized_url, read_json, units_text
from src.generate_issue import (
    ADAPTATION_BATCH_SIZE,
    CURRENT_TARGET,
    DEFAULT_OPENAI_MODEL,
    DIALOG_TARGET,
    EVERYDAY_TARGET,
    FULL_STORY_POOL_TARGETS,
    GENERATED_SCENARIO_DOMAINS,
    GENERATED_SCENARIO_POOLS,
    HISTORY_BEAT_CONTRACT_KEY,
    PROVENANCE_ERRORS_KEY,
    HISTORY_TARGET,
    SHORTS_POOL_TARGETS,
    SHORTS_TARGET,
    _adaptation_batch_schema,
    _adaptation_content_errors,
    _call_openai,
    _compact_story_record,
    _current_candidate_errors,
    _duplicate_findings,
    _duplicate_review_findings,
    _duplicate_review_schema,
    _existing_exclusions,
    _forbidden_story_records,
    _generated_story_target,
    _generated_planning_request,
    _generated_pool_counts,
    _generated_domain_findings,
    _history_adaptation_errors,
    _history_research_batch_schema,
    _history_research_record_errors,
    _history_research_request,
    _ordered_issue_stories,
    _pop_history_reserve,
    _rank_generated_domains,
    _repair_alphabetic_separator_units,
    _repair_dialog_labels,
    _requested_pool_counts,
    _remove_redundant_sources,
    _restore_terminal_punctuation,
    _recent_history,
    _recent_issue_context,
    _safe_log_text,
    _seed_batch_schema,
    _seed_errors,
    _select_sourced_candidates,
    _sourced_candidate_batch_schema,
    _sourced_candidate_to_seed,
    _sourced_candidate_mix_errors,
    _sourced_discovery_request,
    _sourced_duplicate_review_request,
    _shorts_page,
    _short_planning_request,
    _transactional_write,
    _updated_history,
    _validated_history_research,
    generate,
    main,
)
from src.validation import validate_issue, validate_repository
from src.generation_quality import segmentation_errors
from src.topic_guidance import ScenarioTopicRotation

from tests.legacy_support import read_legacy_view as read_json
from tests.legacy_support import generate_legacy_view as generate


def adaptation_payload(
    story_id: str,
    levels: dict,
    covered_ids: list[str] | None = None,
) -> dict:
    # Old sample issues have coarse annotation. Synthetic successful API fixtures
    # use per-word targets; translations here are placeholders, not language data.
    levels = copy.deepcopy(levels)
    for level in levels.values():
        for units in [level["title"], level["teaser"], *level["paragraphs"]]:
            if not segmentation_errors(units):
                continue
            replacement = []
            for unit in units:
                if unit["type"] == "separator":
                    replacement.append(unit)
                    continue
                for part in re.findall(r"\s+|[^\s.,!?…:;]+|[.,!?…:;]", unit["text"]):
                    item = copy.deepcopy(unit)
                    item["text"] = part
                    if part.isspace() or part in ".,!?…:;":
                        item["type"] = "separator"
                        item["translations"] = {key: "" for key in item["translations"]}
                    replacement.append(item)
            units[:] = replacement
    return {
        "id": story_id,
        "levels": levels,
        "coveredStoryBeatIds": {
            level_id: list(covered_ids or [])
            for level_id in levels
        },
    }


def copy_test_directory(root: Path, directory: str) -> None:
    if directory != "content":
        shutil.copytree(ROOT / directory, root / directory)
        return
    from src.common import load_level_config, write_json
    from src.editions import build_index

    issue = read_json(ROOT / "tests/fixtures/legacy-issue.json")
    day = issue["date"]
    write_json(root / "content" / f"{day}.json", issue)
    write_json(root / "content/index.json", build_index({day: issue}, load_level_config()))
    write_json(root / "content/everyday-history.json",
               _updated_history({"items": []}, issue["stories"], day))


def lexical_unit(text: str, unit_type: str = "word") -> dict:
    translated = "" if unit_type == "separator" else "translation"
    return {
        "text": text,
        "type": unit_type,
        "translations": {"ru": translated, "en": translated},
    }


def valid_dialog_levels() -> dict:
    turns = [
        "נועה: אתה כבר בדרך?",
        "דני: כן, אני מגיע בעוד עשר דקות.",
        "נועה: אתה רוצה שאחכה ליד הכניסה?",
        "דני: כן, זה יהיה לי נוח.",
        "נועה: בסדר. אני אקנה מים בינתיים.",
        "דני: תודה. חסר לנו עוד משהו?",
        "נועה: לא, יש לנו כל מה שצריך.",
        "דני: מצוין. נתראה עוד מעט.",
    ]
    level = {
        "title": [lexical_unit("שיחה קצרה")],
        "teaser": [lexical_unit("שני חברים קובעים איפה להיפגש.")],
        "paragraphs": [[lexical_unit(turn)] for turn in turns],
    }
    return {level_id: copy.deepcopy(level) for level_id in ("alef", "alefPlus", "bet")}


def without_translation_coverage(levels: dict, locale: str = "ru") -> dict:
    result = copy.deepcopy(levels)
    for level in result.values():
        groups = [level.get("title"), level.get("teaser"), *level.get("paragraphs", [])]
        for units in groups:
            if not isinstance(units, list):
                continue
            for unit in units:
                if isinstance(unit, dict) and isinstance(unit.get("translations"), dict):
                    unit["translations"][locale] = ""
    return result


def history_research_record(story_id: str, status: str = "sufficient") -> dict:
    if status == "insufficient":
        return {
            "id": story_id,
            "status": "insufficient",
            "reason": "The available pages do not support a complete historical sequence.",
            "sources": [],
            "storyBeats": [],
        }
    source_urls = [
        f"https://research.example.com/{story_id}/one",
        f"https://research.example.org/{story_id}/two",
    ]
    roles = ["setup", "action", "turningPoint", "outcome", "detail", "action", "consequence", "detail"]
    return {
        "id": story_id,
        "status": "sufficient",
        "reason": "Two sources support a complete historical sequence.",
        "sources": [
            {"publisher": "Research Archive", "title": f"Source {index} for {story_id}", "url": url}
            for index, url in enumerate(source_urls)
        ],
        "storyBeats": [{
            "id": f"b{index + 1}",
            "role": role,
            "text": f"The subject completed concrete supported historical development number {index + 1} in sequence.",
            "required": index < 4,
            "supportingSourceUrls": [source_urls[index % 2]],
        } for index, role in enumerate(roles)],
    }


class GenerationTests(unittest.TestCase):
    def setUp(self):
        # These tests isolate topic planning and the established repair helper.
        # tests.test_editions exercises independent edition orchestration itself.
        from src.generate_issue import _adapt_story
        patcher = patch("src.generate_issue._adapt_editions", side_effect=_adapt_story)
        patcher.start()
        self.addCleanup(patcher.stop)
        review = patch("src.generate_issue._review_new_articles")
        review.start()
        self.addCleanup(review.stop)

    def test_default_issue_mix_matches_the_product_contract(self) -> None:
        site = read_json(ROOT / "config" / "site.json")
        self.assertEqual(site["defaultIssueStoryCount"], 12)
        self.assertEqual(
            (CURRENT_TARGET, HISTORY_TARGET, EVERYDAY_TARGET, DIALOG_TARGET, SHORTS_TARGET),
            (2, 3, 3, 2, 11),
        )

    def test_adaptation_processes_one_story_per_request(self) -> None:
        self.assertEqual(ADAPTATION_BATCH_SIZE, 1)

    def test_amp_article_urls_normalize_to_the_canonical_article(self) -> None:
        canonical = "https://www.timesofisrael.com/example-article/"
        amp = "https://www.timesofisrael.com/example-article/amp/"
        self.assertEqual(normalized_url(canonical), normalized_url(amp))

    def test_adaptation_schema_allows_one_line_per_dialog_turn(self) -> None:
        schema = _adaptation_batch_schema(
            [{"id": "family-dialog", "type": "dialog"}],
            [{"id": "alef"}],
            ["ru", "en"],
            ["ru", "en"],
        )
        paragraphs = (
            schema["properties"]["adaptations"]["items"]
            ["properties"]["levels"]["properties"]["alef"]
            ["properties"]["paragraphs"]
        )
        self.assertEqual(paragraphs["minItems"], 8)
        self.assertEqual(paragraphs["maxItems"], 12)

        non_dialog_schema = _adaptation_batch_schema(
            [{"id": "ordinary-story", "type": "everyday"}],
            [{"id": "alef"}],
            ["ru", "en"],
            ["ru", "en"],
        )
        non_dialog_paragraphs = (
            non_dialog_schema["properties"]["adaptations"]["items"]
            ["properties"]["levels"]["properties"]["alef"]
            ["properties"]["paragraphs"]
        )
        self.assertEqual(non_dialog_paragraphs["minItems"], 2)

        for story_type in ("current", "everyday", "history"):
            with self.subTest(story_type=story_type):
                prose_schema = _adaptation_batch_schema(
                    [{"id": "sourced-story", "type": story_type}],
                    [{"id": level_id} for level_id in ("alef", "alefPlus", "bet")],
                    ["ru", "en"],
                    ["ru", "en"],
                )
                level_properties = (
                    prose_schema["properties"]["adaptations"]["items"]
                    ["properties"]["levels"]["properties"]
                )
                for level_id, level_schema in level_properties.items():
                    prose_paragraphs = level_schema["properties"]["paragraphs"]
                    self.assertEqual(prose_paragraphs["minItems"], 2)
                    self.assertEqual(prose_paragraphs["maxItems"], 12)

        short_schema = _adaptation_batch_schema(
            [{"id": "queue-question", "type": "everyday", "_shortItem": True}],
            [{"id": "alef"}],
            ["ru", "en"],
            ["ru", "en"],
        )
        short_paragraphs = (
            short_schema["properties"]["adaptations"]["items"]
            ["properties"]["levels"]["properties"]["alef"]
            ["properties"]["paragraphs"]
        )
        self.assertEqual(short_paragraphs["minItems"], 1)
        self.assertEqual(short_paragraphs["maxItems"], 1)

        prompt = (ROOT / "prompts" / "adaptation.md").read_text(encoding="utf-8")
        self.assertIn("8–12 short turns", prompt)
        self.assertIn("exactly one complete speaker turn", prompt)
        self.assertIn("separate line", prompt)
        self.assertIn("Never place two speaker labels", prompt)
        dialog_example = (ROOT / "prompts" / "dialog-adaptation.md").read_text(encoding="utf-8")
        self.assertIn("BAD", dialog_example)
        self.assertIn("GOOD", dialog_example)
        self.assertIn("8–12 items", dialog_example)
        self.assertIn("Do not count words", prompt)
        self.assertIn("Do not pad to a word", read_json(ROOT / "config" / "reading-levels.json")["levels"][0]["guidance"])
        self.assertIn("Publishing a usable article is the goal", prompt)
        self.assertIn("BAD: one meaningful unit", prompt)
        self.assertIn("GOOD: four units", prompt)
        self.assertIn("coveredStoryBeatIds", prompt)
        coverage = schema["properties"]["adaptations"]["items"]["properties"]["coveredStoryBeatIds"]
        self.assertEqual(coverage["properties"]["alef"]["maxItems"], 0)
        self.assertNotIn("uniqueItems", coverage["properties"]["alef"])

    def test_new_dialog_validation_requires_actual_alternating_speech(self) -> None:
        seed = {"id": "friends-meet", "type": "dialog"}
        levels = [{"id": level_id} for level_id in ("alef", "alefPlus", "bet")]
        adaptation = adaptation_payload(seed["id"], valid_dialog_levels())
        self.assertEqual(_adaptation_content_errors([seed], [adaptation], levels), [])

        narrated = copy.deepcopy(adaptation)
        for level in narrated["levels"].values():
            level["paragraphs"] = [
                [lexical_unit(f"נועה ודני דיברו על התוכנית {index}.")]
                for index in range(8)
            ]
        errors = _adaptation_content_errors([seed], [narrated], levels)
        self.assertTrue(any("every DIALOG paragraph" in error for error in errors), errors)

        two_speakers_in_one_turn = copy.deepcopy(adaptation)
        two_speakers_in_one_turn["levels"]["alef"]["paragraphs"][0] = [
            lexical_unit("נועה: אתה בדרך? דני: כן, אני כבר מגיע.")
        ]
        errors = _adaptation_content_errors([seed], [two_speakers_in_one_turn], levels)
        self.assertTrue(any("invalid turns 1" in error for error in errors), errors)

        ordinary_colon = copy.deepcopy(adaptation)
        ordinary_colon["levels"]["alef"]["paragraphs"][0] = [
            lexical_unit("נועה: יש לי רעיון: נלך לפארק.")
        ]
        self.assertEqual(_adaptation_content_errors([seed], [ordinary_colon], levels), [])

        too_short = copy.deepcopy(adaptation)
        too_short["levels"]["alef"]["paragraphs"] = too_short["levels"]["alef"]["paragraphs"][:4]
        errors = _adaptation_content_errors([seed], [too_short], levels)
        self.assertTrue(any("got 4" in error for error in errors), errors)

        inconsistent = copy.deepcopy(adaptation)
        inconsistent["levels"]["alefPlus"]["paragraphs"][1] = [lexical_unit("יעל: כן, אני מגיעה.")]
        errors = _adaptation_content_errors([seed], [inconsistent], levels)
        self.assertTrue(any("speaker names must stay consistent" in error for error in errors), errors)

        repeated = copy.deepcopy(adaptation)
        repeated["levels"]["bet"]["paragraphs"][1] = [lexical_unit("נועה: כן, אחכה כאן.")]
        errors = _adaptation_content_errors([seed], [repeated], levels)
        self.assertTrue(any("must alternate speakers" in error for error in errors), errors)

    def test_new_adaptation_repairs_only_missing_terminal_punctuation(self) -> None:
        levels = valid_dialog_levels()
        levels["alef"]["teaser"] = [lexical_unit('היא שאלה "אתה מגיע?"')]
        levels["alef"]["paragraphs"][0] = [
            lexical_unit("נועה: אני כבר בדרך"),
            lexical_unit("   ", "separator"),
        ]
        levels["alef"]["paragraphs"][1] = [lexical_unit("דני: באמת!")]
        adaptation = adaptation_payload("friends-meet", levels)

        restored = _restore_terminal_punctuation([adaptation], ["ru", "en"])

        self.assertEqual(restored, 1)
        self.assertEqual(units_text(adaptation["levels"]["alef"]["teaser"]), 'היא שאלה "אתה מגיע?"')
        self.assertEqual(units_text(adaptation["levels"]["alef"]["paragraphs"][0]), "נועה: אני כבר בדרך.")
        self.assertEqual(units_text(adaptation["levels"]["alef"]["paragraphs"][1]), "דני: באמת!")
        added = adaptation["levels"]["alef"]["paragraphs"][0][-1]
        self.assertEqual(added, {
            "text": ".",
            "type": "separator",
            "translations": {"ru": "", "en": ""},
        })

    def test_new_adaptation_rejects_alphabetic_separator_units(self) -> None:
        seed = {"id": "friends-meet", "type": "dialog"}
        levels = [{"id": level_id} for level_id in ("alef", "alefPlus", "bet")]
        adaptation = adaptation_payload(seed["id"], valid_dialog_levels())
        adaptation["levels"]["alef"]["paragraphs"][0].insert(0, lexical_unit("של", "separator"))

        errors = _adaptation_content_errors([seed], [adaptation], levels)

        self.assertTrue(any("separator units may contain only punctuation" in error for error in errors), errors)

    def test_alphabetic_separator_units_are_repaired_before_validation(self) -> None:
        adaptation = adaptation_payload("daily-example", valid_dialog_levels())
        paragraph = adaptation["levels"]["alef"]["paragraphs"][0]
        paragraph[0:0] = [lexical_unit("ו", "separator"), lexical_unit("בית")]
        adaptation["levels"]["alef"]["teaser"].insert(0, lexical_unit("של", "separator"))

        repaired = _repair_alphabetic_separator_units([adaptation])

        self.assertEqual(repaired, 2)
        self.assertEqual(paragraph[0]["text"], "ובית")
        self.assertEqual(adaptation["levels"]["alef"]["teaser"][0]["type"], "word")
        self.assertFalse(any(
            unit["type"] == "separator" and any(character.isalpha() for character in unit["text"])
            for level in adaptation["levels"].values()
            for units in [level["title"], level["teaser"], *level["paragraphs"]]
            for unit in units
        ))

    def test_dialog_label_repair_never_assigns_an_unknown_identity(self) -> None:
        levels = valid_dialog_levels()
        seed = {"id": "friends-meet", "type": "dialog", "everydayMeta": {"dialogSpeakers": ["נועה", "דני"]}}
        adaptation = adaptation_payload(seed["id"], levels)
        for level in adaptation["levels"].values():
            level["paragraphs"][0] = [lexical_unit("אני כבר בדרך.")]
            level["paragraphs"][1] = [lexical_unit("דני"), lexical_unit("שלום.")]
        repaired = _repair_dialog_labels([seed], [adaptation], ["ru", "en"])
        self.assertEqual(repaired, 3)
        self.assertEqual(units_text(adaptation["levels"]["alef"]["paragraphs"][0]), "אני כבר בדרך.")
        self.assertTrue(units_text(adaptation["levels"]["alef"]["paragraphs"][1]).startswith("דני:"))
        errors = _adaptation_content_errors([seed], [adaptation], [{"id": key} for key in levels])
        self.assertTrue(any("invalid turns 1" in error for error in errors))

    def test_annotation_errors_are_deferred_to_targeted_segmentation_repair(self) -> None:
        seed = {"id": "school-news", "type": "current"}
        levels = [{"id": level_id} for level_id in ("alef", "alefPlus", "bet")]
        adaptation = adaptation_payload(seed["id"], valid_dialog_levels())
        adaptation["levels"]["alef"]["paragraphs"][0] = [
            lexical_unit("המשטרה עצרה שלושה חשודים אחרי סדרת פריצות לבתי ספר באזור לכיש.")
        ]

        errors = _adaptation_content_errors([seed], [adaptation], levels)

        self.assertEqual(errors, [])
        self.assertTrue(segmentation_errors(adaptation["levels"]["alef"]["paragraphs"][0]))

    def test_short_item_requires_two_or_three_complete_sentences_per_level(self) -> None:
        seed = {"id": "queue-question", "type": "everyday", "_shortItem": True}
        levels = {
            level_id: {
                "title": [lexical_unit("שאלה בתור")],
                "teaser": [lexical_unit("שאלה קצרה.")],
                "paragraphs": [[lexical_unit("אני שואל מי האחרון. האיש ליד הדלת עונה לי.")]],
            }
            for level_id in ("alef", "alefPlus", "bet")
        }
        adaptation = adaptation_payload(seed["id"], levels)
        configured_levels = [{"id": level_id} for level_id in levels]
        self.assertEqual(_adaptation_content_errors([seed], [adaptation], configured_levels), [])

        adaptation["levels"]["alef"]["paragraphs"] = [[lexical_unit("אני שואל מי האחרון.")]]
        adaptation["levels"]["bet"]["paragraphs"] = [[
            lexical_unit("אני מגיע לתור. אני שואל מי האחרון. האיש עונה לי. אני עומד אחריו.")
        ]]
        errors = _adaptation_content_errors([seed], [adaptation], configured_levels)
        self.assertEqual(len([error for error in errors if "SHORTS item" in error]), 2)

    def test_recent_issue_context_uses_only_previous_three_days(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            content_dir = Path(temporary)
            for issue_date in ("2026-09-01", "2026-09-02", "2026-09-04", "2026-09-05"):
                payload = {
                    "stories": [{
                        "id": f"story-{issue_date}",
                        "type": "current",
                        "category": "city",
                        "brief": f"Brief for {issue_date}",
                        "sources": [{"url": f"https://example.com/{issue_date}"}],
                    }]
                }
                (content_dir / f"{issue_date}.json").write_text(json.dumps(payload), encoding="utf-8")
            context = _recent_issue_context(content_dir, date.fromisoformat("2026-09-05"), 3)
            week_context = _recent_issue_context(content_dir, date.fromisoformat("2026-09-09"), 7)
        self.assertEqual([item["date"] for item in context], ["2026-09-04", "2026-09-02"])
        self.assertEqual([item["date"] for item in week_context], ["2026-09-05", "2026-09-04", "2026-09-02"])
        site = read_json(ROOT / "config" / "site.json")
        self.assertEqual(site["recentIssueContextDays"], 7)
        self.assertEqual(site["historyIssueContextDays"], 14)
        self.assertEqual(site["everydayHistoryDays"], 7)
        self.assertEqual(context[0]["stories"][0]["sourceUrls"], ["https://example.com/2026-09-04"])
        self.assertEqual(context[0]["stories"][0]["type"], "current")

    def test_history_context_has_separate_inclusive_fourteen_day_window(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            content_dir = Path(temporary)
            for day in (3, 4, 10, 11, 18, 19):
                issue_date = f"2026-10-{day:02}"
                payload = {"stories": [
                    {"id": f"{kind}-{day}", "type": kind, "brief": f"{kind} on {day}", "sources": []}
                    for kind in ("history", "current", "everyday", "dialog", "shorts")
                ]}
                (content_dir / f"{issue_date}.json").write_text(json.dumps(payload), encoding="utf-8")
            context = _recent_issue_context(content_dir, date(2026, 10, 18), 7, 14)
            default_context = _recent_issue_context(content_dir, date(2026, 10, 18), 7)
        self.assertEqual([issue["date"] for issue in context], ["2026-10-11", "2026-10-10", "2026-10-04"])
        self.assertEqual([story["id"] for story in context[1]["stories"]], ["history-10"])
        self.assertEqual([story["id"] for story in context[2]["stories"]], ["history-4"])
        self.assertEqual(len(context[0]["stories"]), 5)
        self.assertEqual([issue["date"] for issue in default_context], ["2026-10-11"])

    def test_phase_prompts_receive_only_relevant_forbidden_records(self) -> None:
        existing = read_json(ROOT / "tests/fixtures/legacy-issue.json")
        exclusions = _existing_exclusions(existing)
        self.assertEqual(set(exclusions), {"stories"})
        self.assertEqual(set(exclusions["stories"][0]), {"id", "type", "brief", "sourceUrls"})
        previous = [{
            "date": "2026-09-05",
            "stories": [{
                "id": "previous-story",
                "type": "current",
                "brief": "A previous story that must not be repeated.",
                "sourceUrls": ["https://example.com/previous-story"],
            }, {
                "id": "previous-dialog",
                "type": "dialog",
                "brief": "Two relatives decide when to leave home.",
                "sourceUrls": [],
            }],
        }]
        sourced = _forbidden_story_records(exclusions, previous, {"current", "history"})
        generated = _forbidden_story_records(exclusions, previous, {"everyday", "dialog"})
        self.assertTrue(all(record["type"] in {"current", "history"} for record in sourced))
        self.assertTrue(all(record["type"] in {"everyday", "dialog"} for record in generated))

        request = _sourced_discovery_request("2026-09-06", 4, 2, sourced, [])
        self.assertIn("FORBIDDEN SOURCED STORIES", request)
        self.assertIn("A previous story that must not be repeated.", request)
        self.assertIn("https://example.com/previous-story", request)
        self.assertIn("NOVELTY CONTRACT", request)
        self.assertIn("same central entity or subject and the same underlying event", request)
        self.assertIn("same street, building, archaeological site", request)
        self.assertIn("different source, excavation report, historical period", request)
        self.assertIn("later status report, continuing consequence", request)
        self.assertNotIn("previous-dialog", request)
        self.assertNotIn("Configured reading levels", request)
        self.assertNotIn("Required translation locales", request)

    def test_sourced_discovery_prioritizes_israeli_collections_before_worldwide_fallback(self) -> None:
        request = _sourced_discovery_request(
            "2026-09-07",
            4,
            2,
            [],
            [],
            ["duplicate source URL: https://example.com/old"],
        )
        self.assertIn("begin from the target date", request)
        self.assertIn("Do not formulate searches from forbidden", request)
        self.assertIn("up to 18 distinct screening candidates", request)
        self.assertIn("up to 6 genuine CURRENT candidates and up to 12 well-supported HISTORY", request)
        self.assertIn("Work within the supplied web-tool allowance", request)
        self.assertIn("whole country", request)
        self.assertIn("do not default to Jerusalem", request)
        self.assertIn("HISTORY does not need a connection to the target date", request)
        self.assertIn("No family has a quota or fixed daily slot", request)
        self.assertIn("today's startup, high-tech unicorn", request)
        self.assertIn("newly published obituary", request)
        self.assertIn("A museum qualifies when", request)
        self.assertIn("generic park-preservation", request)
        self.assertIn("at most one `archaeology`", request)
        self.assertIn("first surviving candidates are selected", request)
        self.assertIn("fewer candidates, including zero, are valid", request)
        self.assertIn("continuing the search", request)
        self.assertIn("final rejection pass", request)
        self.assertIn("RETRY ISRAEL-FOCUSED SOURCE SEARCH", request)
        self.assertNotIn("FINAL HISTORY WORLDWIDE FALLBACK SEARCH", request)
        self.assertIn("National Library of Israel", request)
        self.assertIn("Historical Jewish Press", request)
        self.assertIn("Israel State Archives", request)
        self.assertIn("National Photo Collection", request)
        self.assertIn("PikiWiki Israel", request)
        self.assertIn("Israel Film Archive", request)
        self.assertIn("Project Ben-Yehuda", request)
        self.assertIn("No discovery lane has a quota", request)
        self.assertIn("`otherArchive`", request)
        self.assertIn("Do not research or return story beats", request)
        self.assertIn("do not use ordinal placeholders", request)
        current_only = _sourced_discovery_request("2026-09-07", 2, 0, [], [])
        self.assertIn("fewer, including zero, is valid", current_only)
        self.assertNotIn("Build at least 12 Israel-focused HISTORY", current_only)

        first_attempt = _sourced_discovery_request("2026-09-07", 4, 2, [], [])
        self.assertNotIn("RETRY ISRAEL-FOCUSED SOURCE SEARCH", first_attempt)
        self.assertNotIn("FINAL HISTORY WORLDWIDE FALLBACK SEARCH", first_attempt)
        worldwide = _sourced_discovery_request(
            "2026-09-07",
            4,
            2,
            [],
            [],
            ["Israeli candidates exhausted"],
            True,
        )
        self.assertIn("FINAL HISTORY WORLDWIDE FALLBACK SEARCH", worldwide)
        self.assertIn("restricted to Jewish history and culture outside Israel", worldwide)
        self.assertNotIn("at least six countries or regions", worldwide)
        self.assertIn("Search worldwide only for remaining HISTORY slots", worldwide)
        self.assertIn("Keep CURRENT searches within Israel", worldwide)
        self.assertIn("mynet city and regional editions", worldwide)
        self.assertIn("gov.il ministry", worldwide)
        self.assertIn("Do not re-query, rename, translate, update", worldwide)
        self.assertIn("`discoverySource` = `worldwideFallback`", worldwide)
        self.assertNotIn("12 `wikimedia`", worldwide)
        current_final = _sourced_discovery_request("2026-09-07", 2, 0, [], [], ["No local story"], True)
        self.assertNotIn("FINAL HISTORY WORLDWIDE FALLBACK SEARCH", current_final)
        self.assertIn("RETRY ISRAEL-FOCUSED SOURCE SEARCH", current_final)

        schema = _sourced_candidate_batch_schema(
            ["current", "history"],
            ["wikimedia", "nationalLibraryPress", "stateVisualArchives", "cultureArchives", "otherArchive"],
        )
        stories = schema["properties"]["stories"]
        self.assertEqual(stories["minItems"], 0)
        self.assertEqual(stories["maxItems"], 18)
        variants = {
            variant["properties"]["type"]["enum"][0]: variant
            for variant in stories["items"]["anyOf"]
        }
        self.assertEqual(
            set(variants["current"]["properties"]),
            {"id", "type", "category", "historyFamily", "discoverySource", "brief", "sources"},
        )
        self.assertNotIn("storyBeats", variants["current"]["required"])
        self.assertEqual(
            set(variants["history"]["properties"]),
            {"id", "type", "category", "historyFamily", "discoverySource", "brief", "sources"},
        )
        self.assertNotIn("storyBeats", variants["history"]["required"])
        self.assertEqual(variants["current"]["properties"]["sources"]["minItems"], 1)
        self.assertNotIn("minItems", variants["history"]["properties"]["sources"])
        self.assertEqual(variants["current"]["properties"]["discoverySource"]["enum"], ["current"])
        self.assertEqual(
            set(variants["history"]["properties"]["discoverySource"]["enum"]),
            {"wikimedia", "nationalLibraryPress", "stateVisualArchives", "cultureArchives", "otherArchive"},
        )
        candidate = {
            "id": "new-library-hours",
            "type": "current",
            "category": "culture",
            "historyFamily": "current",
            "discoverySource": "current",
            "brief": "A town library extends its opening hours.",
            "sources": [{"publisher": "Local", "title": "Longer hours", "url": "https://example.com/library"}],
        }
        seed = _sourced_candidate_to_seed(candidate, "2026-09-17")
        self.assertEqual(seed["slug"], "new-library-hours-2026-09-17")
        self.assertEqual(seed["historyFamily"], "current")
        self.assertIsNone(seed["everydayMeta"])
        self.assertIsNone(seed["image"])
        self.assertNotIn("storyBeats", seed)

        ordinal_candidate = {**candidate, "id": "current-01"}
        ordinal_seed = _sourced_candidate_to_seed(ordinal_candidate, "2026-09-17")
        self.assertEqual(ordinal_seed["id"], "current-01-2026-09-17")
        self.assertEqual(
            _duplicate_findings(
                [ordinal_seed],
                None,
                [{
                    "id": "current-01",
                    "slug": "current-01",
                    "brief": "A different subject from an earlier issue.",
                    "sources": [],
                }],
            )[1],
            set(),
        )
        repaired_seed = _sourced_candidate_to_seed(
            {**candidate, "id": ordinal_seed["id"]},
            "2026-09-17",
        )
        self.assertEqual(repaired_seed["id"], ordinal_seed["id"])

        history_candidate = {
            **candidate,
            "id": "factory-history",
            "type": "history",
            "historyFamily": "israeliIndustry",
            "discoverySource": "wikimedia",
        }
        history_seed = _sourced_candidate_to_seed(history_candidate, "2026-09-17")
        self.assertNotIn("storyBeats", history_seed)

        research_request = _history_research_request("2026-09-17", [history_seed])
        self.assertIn("Deeply research each selected HISTORY subject", research_request)
        self.assertIn('"discoverySource": "wikimedia"', research_request)
        self.assertIn("Search Hebrew and English", research_request)
        self.assertIn("Source links are optional", research_request)
        self.assertIn("empty source list is valid", research_request)
        self.assertIn("8–12 concrete", research_request)
        self.assertIn("currently running exhibition", research_request)
        research_schema = _history_research_batch_schema([history_seed["id"]])
        research_items = research_schema["properties"]["stories"]
        self.assertEqual(research_items["minItems"], 1)
        sufficient_schema, insufficient_schema = research_items["items"]["anyOf"]
        beat_schema = sufficient_schema["properties"]["storyBeats"]["items"]
        self.assertEqual(
            sufficient_schema["properties"]["storyBeats"]["minItems"],
            8,
        )
        self.assertEqual(
            insufficient_schema["properties"]["storyBeats"]["maxItems"],
            0,
        )
        self.assertNotIn("minItems", beat_schema["properties"]["supportingSourceUrls"])
        self.assertEqual(
            set(beat_schema["required"]),
            {"id", "role", "text", "required", "supportingSourceUrls"},
        )

        source_urls = ["https://example.com/factory-one", "https://example.org/factory-two"]
        roles = ["setup", "action", "turningPoint", "outcome", "detail", "action", "consequence", "detail"]
        research_record = {
            "id": history_seed["id"],
            "status": "sufficient",
            "reason": "The sources support a complete production story.",
            "sources": [
                {"publisher": "Archive", "title": f"Factory source {index}", "url": url}
                for index, url in enumerate(source_urls)
            ],
            "storyBeats": [{
                "id": f"b{index + 1}",
                "role": role,
                "text": f"The factory completed concrete supported development number {index + 1} during its production change.",
                "required": role in {"setup", "action", "turningPoint", "outcome"} and index < 4,
                "supportingSourceUrls": [source_urls[index % 2]],
            } for index, role in enumerate(roles)],
        }
        self.assertEqual(_history_research_record_errors(research_record), [])
        thematic = copy.deepcopy(research_record)
        for index, beat in enumerate(thematic["storyBeats"]):
            beat["role"] = "detail"
            beat["required"] = index < 2
        self.assertEqual(_history_research_record_errors(thematic), [])
        thematic["storyBeats"][1]["required"] = False
        self.assertTrue(any("at least two defining factual beats" in error for error in _history_research_record_errors(thematic)))
        valid, unresolved, errors = _validated_history_research([research_record], [history_seed["id"]])
        self.assertEqual(set(valid), {history_seed["id"]})
        self.assertEqual(unresolved, [])
        self.assertEqual(errors, [])

        source_free = copy.deepcopy(research_record)
        source_free["sources"] = []
        for beat in source_free["storyBeats"]:
            beat["supportingSourceUrls"] = []
        self.assertEqual(_history_research_record_errors(source_free), [])
        valid, unresolved, errors = _validated_history_research([source_free], [history_seed["id"]])
        self.assertEqual(set(valid), {history_seed["id"]})
        self.assertEqual(unresolved, [])
        self.assertEqual(errors, [])

        duplicate_results = [research_record, copy.deepcopy(research_record)]
        valid, unresolved, errors = _validated_history_research(duplicate_results, [history_seed["id"]])
        self.assertEqual(valid, {})
        self.assertEqual(unresolved, [history_seed["id"]])
        self.assertTrue(any("exactly once" in error for error in errors))

        static_prompt = (ROOT / "prompts" / "editorial.md").read_text(encoding="utf-8")
        self.assertIn("strict recent-subject exclusion", static_prompt)
        self.assertIn("archaeological layer", static_prompt)
        self.assertIn("continuing consequence", static_prompt)
        self.assertIn("final worldwide fallback", static_prompt)
        self.assertIn("National Library of Israel", static_prompt)
        self.assertIn("discoverySource", static_prompt)
        self.assertIn("This is screening, not deep research", static_prompt)
        self.assertIn("currently running exhibition", static_prompt)

    def test_history_selection_uses_editorial_order_without_family_slots(self) -> None:
        current = [
            {
                "id": f"current-{index}",
                "type": "current",
                "historyFamily": "current",
                "discoverySource": "current",
            }
            for index in range(6)
        ]
        families = (
            ["event"] * 2
            + ["culture"] * 3
            + ["israeliIndustry"] * 3
            + ["person"] * 3
            + ["place"]
        )
        history = [
            {
                "id": f"history-{index}",
                "type": "history",
                "historyFamily": family,
                "discoverySource": (
                    "wikimedia" if index < 6 else
                    "nationalLibraryPress" if index < 9 else
                    "stateVisualArchives" if index < 11 else
                    "cultureArchives"
                ),
            }
            for index, family in enumerate(families)
        ]
        candidates = [*current, *history[:12]]
        self.assertEqual(
            _sourced_candidate_mix_errors(
                candidates,
                ["current", "history"],
                {"wikimedia", "nationalLibraryPress", "stateVisualArchives", "cultureArchives"},
            ),
            [],
        )
        all_other_archive = [*current, *[{**story, "discoverySource": "otherArchive"} for story in history]]
        self.assertEqual(
            _sourced_candidate_mix_errors(all_other_archive, ["current", "history"], {"otherArchive"}),
            [],
        )
        more_history = [{**story, "id": f"extra-{story['id']}"} for story in history[:6]]
        self.assertEqual(
            _sourced_candidate_mix_errors(
                [*history, *more_history],
                ["current", "history"],
                {"wikimedia", "nationalLibraryPress", "stateVisualArchives", "cultureArchives"},
            ),
            [],
        )

        selected = _select_sourced_candidates([], candidates, 2, 3)
        selected_history = [story for story in selected if story["type"] == "history"]
        selected_families = [story["historyFamily"] for story in selected_history]
        self.assertEqual(len([story for story in selected if story["type"] == "current"]), 2)
        self.assertEqual(len(selected_history), 3)
        self.assertEqual(selected_families, ["event", "event", "culture"])

        place_heavy = [
            {"id": f"place-{index}", "type": "history", "historyFamily": "place"}
            for index in range(3)
        ] + [{"id": "cultural-work", "type": "history", "historyFamily": "culture"}]
        selected_places = _select_sourced_candidates([], place_heavy, 0, 3)
        self.assertEqual([story["id"] for story in selected_places], ["place-0", "place-1", "cultural-work"])

    def test_history_candidate_mix_rejects_place_heavy_pool(self) -> None:
        current = [
            {
                "id": f"current-{index}",
                "type": "current",
                "historyFamily": "current",
                "discoverySource": "current",
            }
            for index in range(6)
        ]
        families = (
            ["place"] * 4
            + ["archaeology"] * 2
            + ["event"] * 2
            + ["culture"] * 2
            + ["israeliIndustry"]
            + ["person"]
        )
        history = [
            {"id": f"history-{index}", "type": "history", "historyFamily": family}
            for index, family in enumerate(families)
        ]

        errors = _sourced_candidate_mix_errors([*current, *history], ["current", "history"])

        self.assertFalse(any("needs at least" in error for error in errors))
        self.assertIn("HISTORY candidate pool may contain at most 2 place stories", errors)
        self.assertIn("HISTORY candidate pool may contain at most 1 archaeology story", errors)

    def test_issue_order_puts_generated_material_first_without_rewriting_stories(self) -> None:
        stories = [
            {"id": "news", "type": "current"},
            {"id": "daily-one", "type": "everyday"},
            {"id": "history", "type": "history"},
            {"id": "dialog", "type": "dialog"},
            {"id": "shorts", "type": "shorts"},
            {"id": "daily-two", "type": "everyday"},
        ]
        ordered = _ordered_issue_stories(stories)
        self.assertEqual(
            [story["id"] for story in ordered],
            ["shorts", "daily-one", "daily-two", "dialog", "news", "history"],
        )
        self.assertIs(ordered[1], stories[1])
        self.assertEqual(stories[0]["id"], "news")

    def test_generated_story_target_never_replaces_missing_sourced_slots(self) -> None:
        self.assertEqual(_generated_story_target(15, 11, False), 4)
        self.assertEqual(_generated_story_target(15, 7, False), 5)
        self.assertEqual(_generated_story_target(3, 0, False), 3)
        self.assertEqual(_generated_story_target(6, 6, False), 0)
        self.assertEqual(_generated_story_target(8, 99, True), 8)

    def test_history_reserves_preserve_israeli_before_worldwide_order(self) -> None:
        reserves = [{
            "id": "israeli-industry-reserve",
            "type": "history",
            "historyFamily": "israeliIndustry",
            "discoverySource": "nationalLibraryPress",
        }, {
            "id": "worldwide-industry-reserve",
            "type": "history",
            "historyFamily": "israeliIndustry",
            "discoverySource": "worldwideFallback",
        }]

        first = _pop_history_reserve(reserves, [])
        second = _pop_history_reserve(reserves, [first])

        self.assertEqual(first["id"], "israeli-industry-reserve")
        self.assertEqual(second["id"], "worldwide-industry-reserve")

        limited_reserves = [
            {"id": "third-place", "type": "history", "historyFamily": "place"},
            {"id": "other-person", "type": "history", "historyFamily": "person"},
        ]
        already_selected = [{"historyFamily": "place"}, {"historyFamily": "place"}]
        self.assertEqual(_pop_history_reserve(limited_reserves, already_selected)["id"], "other-person")

    def test_llm_duplicate_review_requires_and_enforces_one_verdict_per_candidate(self) -> None:
        candidates = [{
            "id": "mahane-yehuda-infrastructure-revamp",
            "slug": "mahane-yehuda-infrastructure-revamp",
            "type": "current",
            "brief": "Mahane Yehuda market will be renovated street by street.",
            "sources": [{
                "publisher": "Publisher",
                "title": "Market renovation",
                "url": "https://example.com/market-renovation",
            }],
        }, {
            "id": "new-bus-route",
            "slug": "new-bus-route",
            "type": "current",
            "brief": "A new bus route connects two towns.",
            "sources": [],
        }]
        forbidden = [{
            "id": "mahane-yehuda-market-modernizes",
            "type": "current",
            "brief": "Mahane Yehuda is receiving a gradual market revamp.",
            "sourceUrls": ["https://example.com/older-market-story"],
        }]
        request = _sourced_duplicate_review_request(forbidden, [], candidates)
        self.assertIn("same underlying story", request)
        self.assertIn("mahane-yehuda-market-modernizes", request)
        self.assertIn("mahane-yehuda-infrastructure-revamp", request)

        schema = _duplicate_review_schema([story["id"] for story in candidates])
        verdicts = schema["properties"]["verdicts"]
        self.assertEqual(verdicts["minItems"], 2)
        self.assertEqual(verdicts["maxItems"], 2)
        self.assertIn("isEmptyCurrent", verdicts["items"]["required"])
        self.assertIn("isNonLocalCurrent", verdicts["items"]["required"])

        duplicate_indexes, findings = _duplicate_review_findings({"verdicts": [{
            "candidateId": "mahane-yehuda-infrastructure-revamp",
            "isDuplicate": True,
            "isEmptyCurrent": False,
            "isNonLocalCurrent": False,
            "matchedStoryId": "mahane-yehuda-market-modernizes",
            "reason": "same named market renovation project",
        }, {
            "candidateId": "new-bus-route",
            "isDuplicate": False,
            "isEmptyCurrent": False,
            "isNonLocalCurrent": False,
            "matchedStoryId": None,
            "reason": "different subject and event",
        }]}, candidates)
        self.assertEqual(duplicate_indexes, {0})
        self.assertIn("same named market renovation project", findings[0])

        with self.assertRaisesRegex(RuntimeError, "exactly once"):
            _duplicate_review_findings({"verdicts": [{
                "candidateId": "new-bus-route",
                "isDuplicate": False,
                "isEmptyCurrent": False,
                "isNonLocalCurrent": False,
                "matchedStoryId": None,
                "reason": "unique",
            }]}, candidates)

    def test_current_review_rejects_a_no_story_candidate(self) -> None:
        candidates = [
            {"id": "empty-current", "type": "current", "brief": "No suitable news story was found."},
            {"id": "real-notice", "type": "current", "brief": "The city changed the library opening hours."},
        ]
        verdicts = [{
            "candidateId": candidate["id"],
            "isDuplicate": False,
            "isEmptyCurrent": index == 0,
            "isNonLocalCurrent": False,
            "matchedStoryId": None,
            "reason": "no actual event" if index == 0 else "real practical change",
        } for index, candidate in enumerate(candidates)]

        rejected, findings = _duplicate_review_findings({"verdicts": verdicts}, candidates)

        self.assertEqual(rejected, {0})
        self.assertIn("no actual current story", findings[0])
        self.assertEqual(_sourced_candidate_batch_schema(["current"])["properties"]["stories"]["minItems"], 0)
        self.assertEqual(_sourced_candidate_batch_schema(["current", "history"])["properties"]["stories"]["minItems"], 0)

    def test_current_review_rejects_an_overseas_story(self) -> None:
        candidates = [{"id": "foreign-price-change", "type": "current"}]
        review = {"verdicts": [{
            "candidateId": "foreign-price-change",
            "isDuplicate": False,
            "isEmptyCurrent": False,
            "isNonLocalCurrent": True,
            "matchedStoryId": None,
            "reason": "the central price change happened overseas",
        }]}
        rejected, findings = _duplicate_review_findings(review, candidates)
        self.assertEqual(rejected, {0})
        self.assertIn("not an Israeli local story", findings[0])

    def test_current_seed_needs_a_source_after_cleanup(self) -> None:
        seed = _sourced_candidate_to_seed({
            "id": "library-hours-change",
            "type": "current",
            "category": "city",
            "historyFamily": "current",
            "discoverySource": "current",
            "brief": "The library changed its opening hours for local visitors.",
            "sources": [],
        }, "2026-10-02")

        self.assertEqual(_current_candidate_errors(seed), ["CURRENT candidate needs a usable source after source cleanup"])
        seed["sources"] = [{"publisher": "Library", "title": "Opening hours", "url": "https://example.com/hours"}]
        self.assertEqual(_current_candidate_errors(seed), [])
        removed, _ = _remove_redundant_sources([seed], None, ["https://example.com/hours"])
        self.assertEqual(removed, 1)
        self.assertEqual(_current_candidate_errors(seed), ["CURRENT candidate needs a usable source after source cleanup"])

    def test_generated_planning_forbids_exact_recent_scenarios(self) -> None:
        request = _generated_planning_request(
            _rank_generated_domains({}, date(2026, 9, 7)),
            6,
            3,
            3,
            False,
            [],
            [{
                "date": "2026-09-06",
                "storyId": "pharmacy-prescription-delay",
                "domain": "pharmacy",
                "scenario": "pharmacy_prescription_not_ready",
            }],
            [],
        )
        self.assertIn("only EVERYDAY and DIALOG", request)
        self.assertIn("Do not use web search", request)
        self.assertIn("<forbidden_scenario_records>", request)
        self.assertIn('"scenario": "pharmacy_prescription_not_ready"', request)
        self.assertIn("An identical `scenario` value is always a duplicate", request)
        self.assertIn("Changing its identifier, names, setting details, wording, or story type", request)
        self.assertIn("TOPIC POOLS AND STORY VALUE", request)
        self.assertIn("Recent history may reuse a broad domain", request)
        self.assertIn("not a fixed or exhaustive list", request)
        self.assertIn("banking_credit", request)
        self.assertIn("government_documents", request)
        self.assertIn("food_cooking", request)
        self.assertIn("travel_day_trips", request)
        self.assertIn("must not assert current Israeli rules", request)
        self.assertNotIn("positive cooperative activity", request)
        self.assertNotIn("canonical HTTPS", request)
        self.assertNotIn("Configured reading levels", request)

    def test_generated_pool_targets_prioritize_practical_domains_and_retry_overfill(self) -> None:
        self.assertEqual(set(GENERATED_SCENARIO_DOMAINS), {
            domain for domains in GENERATED_SCENARIO_POOLS.values() for domain in domains
        })
        self.assertEqual(len(GENERATED_SCENARIO_DOMAINS), len(set(GENERATED_SCENARIO_DOMAINS)))
        self.assertTrue({"food_cooking", "travel_day_trips"} <= set(GENERATED_SCENARIO_POOLS["experience"]))
        self.assertEqual(_requested_pool_counts(FULL_STORY_POOL_TARGETS, [], 5), FULL_STORY_POOL_TARGETS)
        self.assertEqual(_requested_pool_counts(SHORTS_POOL_TARGETS, [], 11), SHORTS_POOL_TARGETS)
        self.assertEqual(FULL_STORY_POOL_TARGETS, {"essential": 2, "routine": 3})
        self.assertEqual(SHORTS_POOL_TARGETS, {"essential": 5, "routine": 6})

        retained = [
            {"everydayMeta": {"domain": domain}}
            for domain in ("banking_credit", "bills_taxes", "government_documents", "supermarket_queues")
        ]
        self.assertEqual(_generated_pool_counts(retained), {"essential": 3, "routine": 1, "experience": 0})
        self.assertEqual(
            _requested_pool_counts(FULL_STORY_POOL_TARGETS, retained, 1),
            {"essential": 0, "routine": 1},
        )
        retry_request = _generated_planning_request(
            _rank_generated_domains({}, date(2026, 10, 9)),
            1, 1, 0, False, [], [], [], retained_generated=retained,
        )
        self.assertIn('aim for {"essential": 0, "routine": 1}', retry_request)
        retained.append({"everydayMeta": {"domain": "food_cooking"}})
        self.assertEqual(
            _requested_pool_counts(FULL_STORY_POOL_TARGETS, retained, 1),
            {"essential": 0, "routine": 1},
        )
        # Extra fallback slots still use positive targets after all quotas are met.
        filled = retained + [{"everydayMeta": {"domain": "shopping_returns"}}] * 2
        extra = _requested_pool_counts(FULL_STORY_POOL_TARGETS, filled, 2)
        self.assertEqual(sum(extra.values()), 2)
        self.assertNotIn("experience", extra)

    def test_append_has_no_fixed_pool_quota_and_shorts_allow_optional_experiences(self) -> None:
        ranked_domains = _rank_generated_domains({}, date(2026, 10, 9))
        append_request = _generated_planning_request(
            ranked_domains, 2, 0, 0, True, [], [], [],
        )
        self.assertIn("there is no fixed pool quota", append_request)
        self.assertNotIn("normal five-story issue targets", append_request)
        shorts_request = _short_planning_request(ranked_domains, 11, [], [], [])
        self.assertIn('target {"essential": 5, "routine": 6}', shorts_request)
        self.assertIn("food_cooking", shorts_request)
        self.assertIn("optional alternatives to the pool targets", shorts_request)

    def test_topic_ranking_uses_distinct_issue_days_in_the_previous_four_weeks(self) -> None:
        history = {"items": [
            {"date": "2026-11-01", "domain": "community_activities"},
            {"date": "2026-11-02", "domain": "creative_hobbies"},
            {"date": "2026-11-06", "domain": "food_cooking"},
            {"date": "2026-11-07", "domain": "food_cooking"},
            *[{"date": "2026-11-10", "domain": "books_reading", "edition": edition}
              for edition in ("alef", "alefPlus", "bet")],
            {"date": "2026-11-29", "domain": "arts_events"},
            {"date": "2026-11-30", "domain": "community_activities"},
            {"date": "2026-12-01", "domain": "community_activities"},
        ]}
        ranked = _rank_generated_domains(history, date(2026, 11, 30))["experience"]
        used_domains = {
            "community_activities", "creative_hobbies", "books_reading", "food_cooking", "arts_events",
        }
        self.assertEqual([domain for domain in ranked if domain in used_domains], [
            "community_activities", "creative_hobbies", "books_reading", "food_cooking", "arts_events",
        ])

    def test_eight_day_spacing_does_not_repeat_the_same_hobby_starter(self) -> None:
        catalog = read_json(ROOT / "config/scenario-topics.json")
        group = {"workshops_and_hobbies": catalog["workshops_and_hobbies"]}
        starters = []
        for day in (15, 23, 31):
            target = date(2026, 12, day)
            ranked = _rank_generated_domains({}, target)
            rotation = ScenarioTopicRotation(group, target, ranked)
            first = rotation.guidance(["everyday"], set())
            starters.append(first.splitlines()[-1])
            self.assertEqual(first, ScenarioTopicRotation(group, target, ranked).guidance(["everyday"], set()))
            self.assertNotEqual(first, rotation.guidance(["everyday"], set()))
        self.assertEqual(len(set(starters)), 3)

    def test_dialog_scenes_stay_together_and_out_of_other_formats(self) -> None:
        target = date(2027, 1, 2)
        ranked = _rank_generated_domains({}, target)
        groups = read_json(ROOT / "config/scenario-topics.json")
        scenes = read_json(ROOT / "config/dialog-topics.json")
        self.assertEqual({group["domain"] for group in groups.values()}, set(GENERATED_SCENARIO_DOMAINS))
        self.assertTrue(all("dialog" not in group["formats"] for group in groups.values()))
        self.assertTrue(set(scenes) <= set(GENERATED_SCENARIO_DOMAINS))
        rotation = ScenarioTopicRotation(groups, target, ranked, dialog_topics=scenes)
        lines = rotation.guidance(["everyday", "dialog", "shorts"], set()).splitlines()
        everyday, dialog, shorts = lines[-3:]
        self.assertNotIn("Start:", everyday + shorts)
        options = dialog.split(": ", 1)[1].split(" | ")
        self.assertEqual(len(options), 3)
        for option in options:
            domain, text = option[1:].split("] ", 1)
            self.assertIn(text, [
                f"Start: {scene['start']}. Direction: {scene['direction']}. Result: {scene['result']}."
                for scene in scenes[domain]
            ])
        retry = rotation.guidance(["dialog"], set()).splitlines()[-1]
        self.assertTrue(all(option not in retry for option in options))
        for line in rotation.guidance(["full story"] * 3, set()).splitlines()[-3:]:
            self.assertIn("[EVERYDAY ", line)
            self.assertIn("[DIALOG ", line)
            for option in line.split(": ", 1)[1].split(" | "):
                self.assertEqual(option.startswith("[DIALOG "), "Start:" in option)

    def test_topic_guidance_accounts_for_existing_and_retained_scenarios_across_formats(self) -> None:
        ranked_domains = _rank_generated_domains({}, date(2026, 11, 30))
        full_story = {"everydayMeta": {"domain": "arts_events"}}
        full_request = _generated_planning_request(
            ranked_domains, 1, 0, 0, True, [], [], [], feedback=["retry"],
            retained_generated=[full_story], existing_scenarios=[{"domain": "books_reading"}],
        )
        shorts_request = _short_planning_request(
            ranked_domains, 1, [], [], [], feedback=["retry"],
            retained_full_stories=[full_story], retained_shorts=[{"everydayMeta": {"domain": "books_reading"}}],
        )
        for request in (full_request, shorts_request):
            guidance = request.split("PREFERRED GENERATED DOMAINS\n", 1)[1].split("\nPrefer", 1)[0]
            self.assertNotIn("arts_events", guidance)
            self.assertNotIn("books_reading", guidance)
            self.assertIn("sports_recreation", guidance)
            self.assertIn("Choose a different narrow activity", request)
            self.assertNotIn("2026-11-30", request)
        self.assertIn("at least one full story in an underused experience domain", full_request)

    def test_generated_domain_diversity_keeps_first_story_per_current_issue_domain(self) -> None:
        def generated(story_id: str, domain: str) -> dict:
            return {
                "id": story_id,
                "type": "everyday",
                "everydayMeta": {"domain": domain},
            }

        errors, indexes = _generated_domain_findings(
            [
                generated("new-work-story", "work_pay"),
                generated("bank-story", "banking_credit"),
                generated("another-bank-story", "banking_credit"),
            ],
            [generated("existing-work-story", "work_pay")],
        )

        self.assertEqual(indexes, {0, 2})
        self.assertEqual(len(errors), 2)
        self.assertIn("current issue", errors[0])

    def test_new_issue_rejects_a_previous_day_story_before_adaptation(self) -> None:
        site = read_json(ROOT / "config" / "site.json")
        levels = read_json(ROOT / "config" / "reading-levels.json")["levels"]
        previous_story = read_json(ROOT / "tests/fixtures/legacy-issue.json")["stories"][0]
        seed = {
            key: copy.deepcopy(value)
            for key, value in previous_story.items()
            if key != "levels"
        }
        seed["id"] = seed["slug"] = "ingenuity-flight-story-with-new-date"
        recent_stories = [{
            "id": previous_story["id"],
            "brief": previous_story["brief"],
            "sourceUrls": [source["url"] for source in previous_story["sources"]],
        }]
        errors = _seed_errors(
            [seed],
            "2026-09-07",
            [level["id"] for level in levels],
            site["translationLocales"],
            site,
            levels,
            None,
            1,
            1,
            recent_stories,
        )
        self.assertTrue(any("duplicate source URL" in error for error in errors), errors)
        self.assertTrue(any("near-duplicate story briefs" in error for error in errors), errors)

    def test_append_seed_schema_only_accepts_everyday_or_dialog(self) -> None:
        schema = _seed_batch_schema(3, 3, [], ["ru", "en"], ["ru", "en"], ["everyday", "dialog"])
        story_types = schema["properties"]["stories"]["items"]["properties"]["type"]["enum"]
        self.assertEqual(story_types, ["everyday", "dialog"])
        domain_schema = (
            schema["properties"]["stories"]["items"]["properties"]["everydayMeta"]
            ["anyOf"][0]["properties"]["domain"]
        )
        self.assertEqual(domain_schema["enum"], GENERATED_SCENARIO_DOMAINS)

    def test_recent_scenario_history_is_compact_for_prompt_context(self) -> None:
        history = {
            "items": [{
                "date": "2026-09-05",
                "storyId": "late-delivery",
                "domain": "delivery",
                "scenario": "late_delivery",
                "lexicalThemes": ["waiting", "complaints"],
                "targetVocabulary": ["עדיין לא", "מתי בערך"],
            }],
        }
        recent = _recent_history(history, date.fromisoformat("2026-09-06"), 30)
        self.assertEqual(
            recent,
            [{
                "date": "2026-09-05",
                "storyId": "late-delivery",
                "domain": "delivery",
                "scenario": "late_delivery",
            }],
        )

    def test_python_rejects_an_exact_recent_scenario(self) -> None:
        story = copy.deepcopy(read_json(ROOT / "tests/fixtures/legacy-issue.json")["stories"][1])
        story.pop("levels")
        story["id"] = story["slug"] = "different-story-id"
        story["brief"] = "A different-looking brief uses the same recent scenario identifier."
        scenario = story["everydayMeta"]["scenario"]
        errors, indexes = _duplicate_findings(
            [story],
            None,
            [{"storyId": "old-story", "scenario": scenario}],
        )
        self.assertEqual(indexes, {0})
        self.assertIn(f"duplicate generated scenario: {scenario}", errors)
        self.assertEqual(_compact_story_record(story)["scenario"], scenario)

    def test_compact_sourced_record_omits_history_story_beats(self) -> None:
        story = copy.deepcopy(read_json(ROOT / "tests/fixtures/legacy-issue.json")["stories"][2])
        story["storyBeats"] = [f"Supported historical development {index}." for index in range(6)]
        record = _compact_story_record(story)
        self.assertNotIn("storyBeats", record)
        self.assertEqual(set(record), {"id", "type", "brief", "sourceUrls"})

    def test_new_issue_does_not_require_fixed_story_type_counts(self) -> None:
        site = read_json(ROOT / "config" / "site.json")
        levels = read_json(ROOT / "config" / "reading-levels.json")["levels"]
        briefs = [
            "A city adds a late bus on a busy route.",
            "A supermarket changes how reusable bags are sold.",
            "A neighborhood library opens a tool-lending shelf.",
            "A cafe introduces advance pickup for breakfast orders.",
            "A local pool extends its evening opening hours.",
            "A clinic introduces appointment reminders by text message.",
            "A railway station changes its passenger pickup area.",
            "A market offers a collection point for used batteries.",
            "A community center opens registration for cooking classes.",
            "A bus company adds clearer signs at a central stop.",
        ]
        seeds = [
            {
                "id": f"story-{index}",
                "slug": f"story-{index}",
                "type": "current",
                "category": "city",
                "brief": brief,
                "everydayMeta": None,
                "sources": [],
                "image": None,
            }
            for index, brief in enumerate(briefs)
        ]
        errors = _seed_errors(
            seeds,
            "2026-09-05",
            [level["id"] for level in levels],
            site["translationLocales"],
            site,
            levels,
            None,
            8,
            12,
        )
        self.assertEqual(errors, [])

    def test_duplicate_findings_identify_only_rejected_slots(self) -> None:
        stories = [
            {
                "id": "unique-bus-change",
                "slug": "unique-bus-change",
                "brief": "A bus route adds a new evening stop near a neighborhood clinic.",
                "sources": [],
            },
            {
                "id": "unique-bus-change-details",
                "slug": "unique-bus-change-details",
                "brief": "A bus route adds a new evening stop near a neighborhood clinic.",
                "sources": [],
            },
            {
                "id": "different-cafe-order",
                "slug": "different-cafe-order",
                "brief": "A customer changes a cafe pickup time before leaving work.",
                "sources": [],
            },
        ]
        errors, indexes = _duplicate_findings(stories, None)
        self.assertTrue(errors)
        self.assertEqual(indexes, {1})

    def test_new_issue_accepts_the_standard_story_mix_before_shorts_page(self) -> None:
        site = read_json(ROOT / "config" / "site.json")
        levels = read_json(ROOT / "config" / "reading-levels.json")["levels"]
        story_types = ["current"] * 2 + ["everyday"] * 3 + ["dialog"] * 2 + ["history"] * 3
        briefs = [
            "A city adds a late bus on a busy route.",
            "A supermarket changes how reusable bags are sold.",
            "A neighborhood library opens a tool-lending shelf.",
            "A cafe introduces advance pickup for breakfast orders.",
            "A parent replaces a missing item from a school bag.",
            "A tenant arranges a convenient time for a repair visit.",
            "Two relatives decide what groceries to buy for dinner.",
            "A couple agrees how to divide errands before guests arrive.",
            "An old train station becomes a community building.",
            "A familiar market street gets its modern name.",
            "A botanist helps establish a protected wildflower reserve.",
            "A desert park opens a historic caravan route to visitors.",
            "A textile manufacturer develops durable work clothes for a growing local market.",
            "A composer brings a new style of popular music to radio audiences.",
            "An educator establishes evening classes for working adults.",
        ]
        seeds = []
        for index, (story_type, brief) in enumerate(zip(story_types, briefs[:10], strict=True)):
            generated = story_type in {"everyday", "dialog"}
            seeds.append(
                {
                    "id": f"story-{index}",
                    "slug": f"story-{index}",
                    "type": story_type,
                    "category": "everyday" if generated else "history" if story_type == "history" else "city",
                    "brief": brief,
                    "everydayMeta": {
                        "domain": f"domain-{index}",
                        "scenario": f"scenario_{index}",
                        "lexicalThemes": ["plans"],
                        "targetVocabulary": ["להחליט"],
                        "dialogSpeakers": ["נועה", "דני"] if story_type == "dialog" else [],
                    } if generated else None,
                    "sources": [],
                    "image": None,
                }
            )
        errors = _seed_errors(
            seeds,
            "2026-09-07",
            [level["id"] for level in levels],
            site["translationLocales"],
            site,
            levels,
            None,
            10,
            10,
        )
        self.assertEqual(errors, [])

    def test_full_issue_append_allows_any_generated_story_type_mix(self) -> None:
        site = read_json(ROOT / "config" / "site.json")
        levels = read_json(ROOT / "config" / "reading-levels.json")["levels"]
        existing = read_json(ROOT / "tests/fixtures/legacy-issue.json")
        template = next(story for story in existing["stories"] if story["type"] == "everyday")
        briefs = [
            "Two siblings decide who will collect a package before the shop closes.",
            "A neighborhood opens a shaded place to wait for the bus.",
            "An old bakery sign is restored and returned to its original street.",
        ]
        story_types = ["dialog", "everyday", "dialog"]
        seeds = []
        for index, (brief, story_type) in enumerate(zip(briefs, story_types, strict=True)):
            seed = {key: copy.deepcopy(value) for key, value in template.items() if key != "levels"}
            seed["id"] = seed["slug"] = f"append-story-{index}"
            seed["type"] = story_type
            seed["brief"] = brief
            seed["everydayMeta"]["scenario"] = f"append_scenario_{index}"
            seeds.append(seed)
        errors = _seed_errors(
            seeds,
            existing["date"],
            existing["availableLevels"],
            existing["translationLocales"],
            site,
            levels,
            existing,
            3,
            3,
        )
        self.assertEqual(errors, [])

        seeds[1]["type"] = "current"
        seeds[1]["everydayMeta"] = None
        errors = _seed_errors(
            seeds,
            existing["date"],
            existing["availableLevels"],
            existing["translationLocales"],
            site,
            levels,
            existing,
            3,
            3,
        )
        self.assertTrue(any("append stories must be EVERYDAY or DIALOG" in error for error in errors), errors)

    def test_dialog_is_recorded_in_scenario_history(self) -> None:
        story = {
            "id": "family-dinner-dialog",
            "type": "dialog",
            "everydayMeta": {
                "domain": "family",
                "scenario": "choose_dinner",
                "lexicalThemes": ["plans"],
                "targetVocabulary": ["מה בא לך"],
            },
        }
        history = _updated_history({"schemaVersion": 1, "items": []}, [story], "2026-09-07")
        self.assertEqual(history["items"][0]["storyId"], "family-dinner-dialog")

    def test_independently_adapted_short_items_are_collected_on_one_valid_page(self) -> None:
        site = read_json(ROOT / "config" / "site.json")
        levels = read_json(ROOT / "config" / "reading-levels.json")["levels"]
        template = next(
            story for story in read_json(ROOT / "tests/fixtures/legacy-issue.json")["stories"]
            if story["type"] == "everyday"
        )
        short_stories = []
        for index in range(10):
            story = copy.deepcopy(template)
            story["id"] = story["slug"] = f"short-situation-{index}"
            story["brief"] = f"A customer asks one small practical question in ordinary situation number {index}."
            story["everydayMeta"]["scenario"] = f"short_situation_{index}"
            story["everydayMeta"]["dialogSpeakers"] = []
            for level in story["levels"].values():
                level["paragraphs"] = [level["paragraphs"][0]]
            short_stories.append(story)

        page = _shorts_page(
            short_stories,
            "2026-09-07",
            [level["id"] for level in levels],
            site["translationLocales"],
        )
        self.assertIsNotNone(page)
        issue = {
            "schemaVersion": 1,
            "date": "2026-09-07",
            "availableLevels": [level["id"] for level in levels],
            "translationLocales": site["translationLocales"],
            "stories": [page],
        }
        self.assertEqual(validate_issue(issue, site, levels), [])
        history = _updated_history({"schemaVersion": 1, "items": []}, [page], "2026-09-07")
        self.assertEqual(len(history["items"]), 10)
        one_item_page = _shorts_page(
            short_stories[:1], "2026-09-07", [level["id"] for level in levels], site["translationLocales"]
        )
        self.assertIsNotNone(one_item_page)
        self.assertEqual(validate_issue({**issue, "stories": [one_item_page]}, site, levels), [])

    def test_short_failures_keep_successes_and_refill_or_publish_partial_page(self) -> None:
        for replacements_work, expected_count in ((True, 11), (False, 8), ("none", 0)):
            with self.subTest(replacements_work=replacements_work):
                with tempfile.TemporaryDirectory() as temporary:
                    root = Path(temporary)
                    for directory in ("config", "prompts", "content"):
                        copy_test_directory(root, directory)
                    site_path = root / "config" / "site.json"
                    site = read_json(site_path)
                    site.update({
                        "defaultIssueStoryCount": 2,
                        "minimumIssueStoryCount": 1,
                        "maximumIssueStoryCount": 2,
                    })
                    site_path.write_text(json.dumps(site), encoding="utf-8")
                    template = next(
                        story for story in read_json(ROOT / "tests/fixtures/legacy-issue.json")["stories"]
                        if story["type"] == "everyday"
                    )
                    briefs = [
                        "A customer finds the last person in the supermarket queue.",
                        "A patient describes a sore ankle at the clinic desk.",
                        "A traveler asks where to board a bus to the beach.",
                        "A tenant reports that the kitchen tap is leaking.",
                        "A parent asks the school office how to report an absence.",
                        "A cook checks whether the dough needs more water.",
                        "A pet owner asks when the veterinary appointment begins.",
                        "A customer asks which counter accepts a parcel return.",
                        "A worker checks whether last week's hours appear on the payslip.",
                        "A hiker asks where the marked trail starts.",
                        "A resident asks which document is needed at the office.",
                        "A rider asks why the fare machine did not accept a card.",
                        "A neighbor checks when the shared laundry room is free.",
                        "A diner asks whether a restaurant dish contains nuts.",
                    ]

                    def seed(number: int) -> dict:
                        result = {key: copy.deepcopy(value) for key, value in template.items() if key != "levels"}
                        result["id"] = result["slug"] = f"short-errand-{number}"
                        result["brief"] = briefs[number] if number < len(briefs) else "A resident reports a broken doorbell to the building caretaker."
                        result["sources"] = []
                        result["image"] = None
                        result["everydayMeta"]["scenario"] = f"distinct_errand_{number}"
                        result["everydayMeta"]["domain"] = GENERATED_SCENARIO_DOMAINS[number % len(GENERATED_SCENARIO_DOMAINS)]
                        result["everydayMeta"]["dialogSpeakers"] = []
                        return result

                    def adaptation(story_id: str, valid_short: bool) -> dict:
                        levels = copy.deepcopy(template["levels"])
                        for level in levels.values():
                            level["paragraphs"] = [[lexical_unit(
                                "אני שואל שאלה. הוא עונה לי." if valid_short else "אני שואל שאלה."
                            )]]
                        return {"adaptations": [adaptation_payload(story_id, levels)]}

                    replacement_number = 11
                    calls = []

                    def fake_call(model, instructions, request, schema, *, use_web_search, phase):
                        nonlocal replacement_number
                        calls.append(phase)
                        if phase.startswith("Generated planning"):
                            return {"stories": [seed(100)]}
                        if phase.startswith("SHORTS planning"):
                            self.assertIn("OPTIONAL SCENARIO STARTERS", request)
                            self.assertIn("- SHORTS 11:", request)
                            return {"stories": [seed(index) for index in range(11)]}
                        if phase.startswith("SHORTS replacement"):
                            self.assertIn("- SHORTS 1:", request)
                            if replacements_work is not True:
                                raise RuntimeError("simulated planning failure")
                            result = seed(replacement_number)
                            replacement_number += 1
                            return {"stories": [result]}
                        story_id = schema["properties"]["adaptations"]["items"]["properties"]["id"]["enum"][0]
                        if story_id == "short-errand-100":
                            return {"adaptations": [adaptation_payload(story_id, template["levels"])]}
                        number = int(story_id.rsplit("-", 1)[1])
                        return adaptation(story_id, replacements_work != "none" and number not in {1, 4, 7})

                    with (
                        patch.dict(os.environ, {"OPENAI_MODEL": "test-model"}),
                        patch("src.generate_issue.CURRENT_TARGET", 0),
                        patch("src.generate_issue.HISTORY_TARGET", 0),
                        patch("src.generate_issue.EVERYDAY_TARGET", 1),
                        patch("src.generate_issue.DIALOG_TARGET", 0),
                        patch("src.generate_issue._call_openai", side_effect=fake_call),
                    ):
                        issue = generate(root, "2099-01-01", 0)

                    shorts_pages = [story for story in issue["stories"] if story["type"] == "shorts"]
                    self.assertEqual(len(shorts_pages), 1 if expected_count else 0)
                    if shorts_pages:
                        shorts = shorts_pages[0]
                        self.assertEqual(len(shorts["shortItems"]), expected_count)
                        self.assertEqual(shorts["shortItems"][0]["id"], "short-errand-0")
                        self.assertEqual(shorts["shortItems"][-1]["id"],
                                         "short-errand-13" if replacements_work is True else "short-errand-10")
                    self.assertEqual(sum(phase.startswith("SHORTS replacement") for phase in calls),
                                     3 if replacements_work is True else 33)
                    self.assertEqual(len(read_json(root / "content" / "everyday-history.json")["items"]),
                                     1 + 3 * (expected_count + 1))

    def test_append_rejects_a_rephrased_existing_topic(self) -> None:
        site = read_json(ROOT / "config" / "site.json")
        levels = read_json(ROOT / "config" / "reading-levels.json")["levels"]
        existing = copy.deepcopy(read_json(ROOT / "tests/fixtures/legacy-issue.json"))
        existing["stories"][0]["brief"] = (
            "Several desalination plants shut down after murky seawater raised turbidity, "
            "while authorities asked residents to reduce irrigation and save water at home."
        )
        seed = copy.deepcopy(existing["stories"][0])
        seed["id"] = seed["slug"] = "save-water-after-plant-shutdowns"
        seed["brief"] = (
            "Authorities asked residents to save water at home and reduce irrigation after "
            "murky seawater raised turbidity and shut down several desalination plants."
        )
        seed["sources"] = []
        seed["image"] = None
        seed.pop("levels")
        errors = _seed_errors(
            [seed],
            existing["date"],
            existing["availableLevels"],
            existing["translationLocales"],
            site,
            levels,
            existing,
            1,
            1,
        )
        self.assertTrue(any("near-duplicate story" in error for error in errors), errors)

    def test_log_text_escapes_control_characters(self) -> None:
        self.assertEqual(
            _safe_log_text("https://example.com/path\n::error::spoof\x1b\u2028\u202e"),
            "https://example.com/path\\x0a::error::spoof\\x1b\\u2028\\u202e",
        )

    def test_api_accepts_null_web_search_sources(self) -> None:
        output = {"stories": [{"sources": [{"url": "https://example.com/real"}]}]}
        response = SimpleNamespace(
            output_text=json.dumps(output),
            model_dump=lambda: {"output": [{
                "type": "web_search_call",
                "action": {"sources": None, "url": "https://example.com/real"},
            }]},
        )
        openai = Mock()
        openai.return_value.responses.create.return_value = response
        with (
            patch.dict(sys.modules, {"openai": SimpleNamespace(OpenAI=openai)}),
            patch("src.generate_issue._log_prompt") as log_prompt,
        ):
            self.assertEqual(_call_openai("test-model", "instructions", "request", {}), output)
        log_prompt.assert_called_once_with("OpenAI request", "instructions", "request")

    def test_api_marks_unverified_sources_for_discarding(self) -> None:
        output = {"stories": [{"sources": [{"url": "https://example.com/invented"}]}]}
        response = SimpleNamespace(
            output_text=json.dumps(output),
            model_dump=lambda: {"output": [{"type": "web_search_call", "action": {"sources": [{"url": "https://example.com/real"}]}}]},
        )
        openai = Mock()
        openai.return_value.responses.create.return_value = response
        with patch.dict(sys.modules, {"openai": SimpleNamespace(OpenAI=openai)}):
            result = _call_openai("test-model", "instructions", "request", {})
        self.assertEqual(result[PROVENANCE_ERRORS_KEY], ["https://example.com/invented"])
        openai.assert_called_once_with(max_retries=2, timeout=300.0)

    def test_luna_requests_use_medium_by_default_and_high_for_review(self) -> None:
        response = SimpleNamespace(
            output_text=json.dumps({"stories": []}),
            model_dump=lambda: {"output": []},
        )
        openai = Mock()
        openai.return_value.responses.create.return_value = response
        with patch.dict(sys.modules, {"openai": SimpleNamespace(OpenAI=openai)}):
            for search in (True, False):
                _call_openai(DEFAULT_OPENAI_MODEL, "instructions", "request", {}, use_web_search=search)
                parameters = openai.return_value.responses.create.call_args.kwargs
                self.assertEqual(parameters["model"], "gpt-6-luna")
                self.assertEqual(parameters["reasoning"], {"effort": "medium"})
                self.assertEqual("tools" in parameters, search)
            _call_openai(DEFAULT_OPENAI_MODEL, "instructions", "request", {},
                         use_web_search=False, reasoning_effort="high")
            self.assertEqual(openai.return_value.responses.create.call_args.kwargs["reasoning"], {"effort": "high"})

    def test_redundant_sources_are_removed_when_a_unique_source_remains(self) -> None:
        def source(url: str) -> dict:
            return {"publisher": "Example", "title": "Example article", "url": url}

        stories = [
            {
                "sources": [
                    source("https://example.com/shared"),
                    source("https://example.com/shared/"),
                ],
                "image": None,
            },
            {
                "sources": [
                    source("https://example.com/shared?utm_source=test"),
                    source("https://example.com/unique"),
                    {"publisher": "", "title": "Broken", "url": "https://example.com/broken"},
                ],
                "image": {
                    "sourceUrl": "https://example.com/shared",
                    "url": "https://cdn.example.com/removed.jpg",
                    "rightsUrl": "https://example.com/removed-rights",
                },
            },
        ]
        removed_sources, removed_images = _remove_redundant_sources(
            stories,
            None,
            ["https://example.com/shared"],
        )
        self.assertEqual((removed_sources, removed_images), (4, 1))
        self.assertEqual(stories[0]["sources"], [])
        self.assertEqual([source["url"] for source in stories[1]["sources"]], ["https://example.com/unique"])
        self.assertIsNone(stories[1]["image"])

    def test_api_marks_unverified_image_for_discarding(self) -> None:
        output = {
            "stories": [{
                "sources": [{"url": "https://example.com/article"}],
                "image": {
                    "url": "https://cdn.example.com/unverified.jpg",
                    "rightsUrl": "https://example.com/rights",
                },
            }]
        }
        response = SimpleNamespace(
            output_text=json.dumps(output),
            model_dump=lambda: {"output": [{"type": "web_search_call", "action": {"sources": [
                {"url": "https://example.com/article"},
                {"url": "https://example.com/rights"},
            ]}}]},
        )
        openai = Mock()
        openai.return_value.responses.create.return_value = response
        with patch.dict(sys.modules, {"openai": SimpleNamespace(OpenAI=openai)}):
            result = _call_openai("test-model", "instructions", "request", {})
        self.assertEqual(result[PROVENANCE_ERRORS_KEY], ["https://cdn.example.com/unverified.jpg"])

    def test_transaction_rolls_back_if_promotion_fails(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            first = root / "first.json"
            second = root / "second.json"
            first.write_text('{"old": 1}\n', encoding="utf-8")
            second.write_text('{"old": 2}\n', encoding="utf-8")
            before = {first: first.read_bytes(), second: second.read_bytes()}
            real_replace = os.replace
            promotion_count = 0

            def fail_second_promotion(source: object, destination: object) -> None:
                nonlocal promotion_count
                if Path(destination) in before:
                    promotion_count += 1
                    if promotion_count == 2:
                        raise OSError("simulated promotion failure")
                real_replace(source, destination)

            with patch("src.generate_issue.os.replace", side_effect=fail_second_promotion):
                with self.assertRaises(OSError):
                    _transactional_write({first: {"new": 1}, second: {"new": 2}})
            self.assertEqual(first.read_bytes(), before[first])
            self.assertEqual(second.read_bytes(), before[second])

    def test_new_issue_runs_three_isolated_prompt_stages(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            for directory in ("config", "i18n", "prompts", "content"):
                copy_test_directory(root, directory)
            site_path = root / "config" / "site.json"
            site_config = read_json(site_path)
            site_config.update({
                "defaultIssueStoryCount": 15,
                "minimumIssueStoryCount": 13,
                "maximumIssueStoryCount": 16,
            })
            site_path.write_text(json.dumps(site_config), encoding="utf-8")
            levels_path = root / "config" / "reading-levels.json"
            level_config = read_json(levels_path)
            for level in level_config["levels"]:
                level["minimumWords"] = 1
            levels_path.write_text(json.dumps(level_config), encoding="utf-8")
            sample = read_json(root / "content" / "2024-01-26.json")
            templates = {story["type"]: story for story in sample["stories"]}
            sourced_specs = [
                ("coastal-evening-trains", "current", "A rail operator adds late evening trains on a coastal route after commuters request more options."),
                ("northern-weekend-market", "current", "A northern town opens a weekend produce market where residents can buy directly from nearby farms."),
                ("clinic-lab-hours", "current", "A health clinic extends walk-in laboratory hours so working patients can arrive after their shifts."),
                ("reusable-produce-crates", "current", "Several supermarkets introduce reusable produce crates and explain the deposit return process to shoppers."),
                ("postal-bus-route-history", "history", "An early postal bus route connected small communities and carried both letters and passengers."),
                ("ata-textile-factory-history", "history", "A textile manufacturer built a local factory and made durable work clothes for a growing market."),
                ("community-educator-history", "history", "An educator established evening classes that let working adults continue their studies."),
                ("early-hebrew-theater-history", "history", "A theater company developed Hebrew stage productions for new audiences in several cities."),
                ("popular-poet-history", "history", "A poet developed a direct style whose songs and poems reached a broad public."),
                ("food-manufacturer-history", "history", "A food manufacturer expanded from a small workshop into a familiar national brand."),
                ("radio-music-program-history", "history", "A radio music program introduced listeners to performers who shaped local popular culture."),
            ]
            generated_specs = [
                ("neighbor-reports-water-leak", "everyday", "A resident reports a water leak to the building committee, describes where it is, and confirms who will contact a repair worker."),
                ("parent-reports-school-absence", "dialog", "A parent asks the school office how to report a child's absence, clarifies where to send the notice, and confirms the next step."),
                ("tailor-shortens-trousers", "everyday", "A customer asks a tailor to shorten trousers, checks the pickup day, and confirms the price."),
                ("employee-corrects-work-hours", "dialog", "An employee asks a manager to correct recorded work hours, explains the discrepancy, and confirms who will update the record."),
            ]

            def make_seed(story_id: str, story_type: str, brief: str, index: int) -> tuple[dict, dict]:
                template_type = story_type if story_type in templates else "everyday"
                template = copy.deepcopy(templates[template_type])
                seed = {key: value for key, value in template.items() if key != "levels"}
                seed["id"] = seed["slug"] = story_id
                seed["type"] = story_type
                seed["brief"] = brief
                seed["sources"] = []
                seed["image"] = None
                if story_type in {"current", "history"}:
                    seed["id"] = seed["slug"] = f"{story_id}-2099-01-01"
                    seed["everydayMeta"] = None
                    seed["historyFamily"] = "current" if story_type == "current" else [
                        "event",
                        "israeliIndustry",
                        "person",
                        "culture",
                        "person",
                        "israeliIndustry",
                        "culture",
                    ][index - 4]
                    seed["discoverySource"] = "current" if story_type == "current" else [
                        "wikimedia",
                        "nationalLibraryPress",
                        "stateVisualArchives",
                        "cultureArchives",
                        "wikimedia",
                        "nationalLibraryPress",
                        "wikimedia",
                    ][index - 4]
                    if story_type in {"current", "history"}:
                        seed["sources"] = [{
                            "publisher": "Sourced Story",
                            "title": f"Source for {story_id}",
                            "url": f"https://example.com/{story_id}",
                        }]
                else:
                    seed["everydayMeta"]["scenario"] = f"isolated_stage_scenario_{index}"
                    seed["everydayMeta"]["domain"] = [
                        "neighbors_building",
                        "school_childcare",
                        "shopping_returns",
                        "work_pay",
                    ][index - len(sourced_specs)]
                covered_ids = ["b1", "b2", "b3", "b4"] if story_type == "history" else None
                adaptation_levels = valid_dialog_levels() if story_type == "dialog" else template["levels"]
                return seed, adaptation_payload(seed["id"], adaptation_levels, covered_ids)

            pairs = [
                make_seed(story_id, story_type, brief, index)
                for index, (story_id, story_type, brief) in enumerate([*sourced_specs, *generated_specs])
            ]
            sourced = [seed for seed, _ in pairs[:len(sourced_specs)]]
            generated = [seed for seed, _ in pairs[len(sourced_specs):]]
            adaptations = [adaptation for _, adaptation in pairs]
            adaptations_by_id = {adaptation["id"]: adaptation for adaptation in adaptations}
            selected_seed_order = [*sourced, *generated]
            history_research = {
                "stories": [history_research_record(seed["id"]) for seed in sourced if seed["type"] == "history"]
            }
            history_research["stories"][0]["sources"] = [{
                "publisher": "Malformed Archive",
                "title": "Malformed source that must be discarded",
                "url": "https://research.example.com/malformed\n",
            }]
            for beat in history_research["stories"][0]["storyBeats"]:
                beat["supportingSourceUrls"] = ["https://research.example.com/malformed\n"]
            duplicate_history = copy.deepcopy(sourced[-2])
            unique_review = lambda stories: {"verdicts": [{
                "candidateId": story["id"],
                "isDuplicate": False,
                "isEmptyCurrent": False,
                "isNonLocalCurrent": False,
                "matchedStoryId": None,
                "reason": "different subject and event",
            } for story in stories]}
            call = Mock(side_effect=[
                {"stories": [*sourced[:-1], duplicate_history, copy.deepcopy(duplicate_history)]},
                unique_review(sourced[:-1]),
                {"stories": [sourced[-1]]},
                unique_review([sourced[-1]]),
                history_research,
                {"stories": generated},
                *[
                    {"adaptations": [adaptations_by_id[seed["id"]]]}
                    for seed in selected_seed_order
                ],
            ])
            with (
                patch.dict(os.environ, {"OPENAI_MODEL": "test-model"}),
                patch("src.generate_issue.SOURCED_CANDIDATE_COUNT", 12),
                patch("src.generate_issue.CURRENT_CANDIDATE_TARGET", 4),
                patch("src.generate_issue.HISTORY_CANDIDATE_TARGET", 8),
                patch("src.generate_issue.CURRENT_TARGET", 4),
                patch("src.generate_issue.HISTORY_TARGET", 7),
                patch("src.generate_issue.EVERYDAY_TARGET", 2),
                patch("src.generate_issue.DIALOG_TARGET", 2),
                patch("src.generate_issue._call_openai", call),
            ):
                result = generate(root, "2099-01-01", 3)

            self.assertEqual(call.call_count, 21)
            self.assertEqual(call.call_args_list[0].kwargs["phase"], "Sourced discovery attempt 1/3")
            self.assertTrue(call.call_args_list[0].kwargs["use_web_search"])
            self.assertIn("# Sourced discovery instructions", call.call_args_list[0].args[1])
            self.assertIn("OPTIONAL HISTORY SEARCH QUESTIONS", call.call_args_list[0].args[2])
            self.assertIn("# Frequent Hebrew wording reference", next(
                request.args[1] for request in call.call_args_list
                if request.kwargs["phase"].startswith("Adaptation batch")
            ))
            self.assertNotIn("# Everyday-story instructions", call.call_args_list[0].args[1])
            self.assertEqual(call.call_args_list[1].kwargs["phase"], "Sourced discovery attempt 1/3 duplicate review")
            self.assertFalse(call.call_args_list[1].kwargs["use_web_search"])
            self.assertEqual(call.call_args_list[1].kwargs["reasoning_effort"], "high")
            self.assertIn("# Sourced-story duplicate review", call.call_args_list[1].args[1])
            self.assertEqual(call.call_args_list[2].kwargs["phase"], "Sourced discovery attempt 2/3")
            self.assertTrue(call.call_args_list[2].kwargs["use_web_search"])
            self.assertIn("RETRY FEEDBACK", call.call_args_list[2].args[2])
            self.assertIn("ALREADY SELECTED SOURCED STORIES", call.call_args_list[2].args[2])
            self.assertEqual(call.call_args_list[3].kwargs["phase"], "Sourced discovery attempt 2/3 duplicate review")
            self.assertFalse(call.call_args_list[3].kwargs["use_web_search"])
            self.assertEqual(call.call_args_list[4].kwargs["phase"], "HISTORY research round 1")
            self.assertTrue(call.call_args_list[4].kwargs["use_web_search"])
            self.assertIn("# Selected HISTORY research instructions", call.call_args_list[4].args[1])
            for index in (0, 2, 4):
                self.assertIn("# HISTORY source guide", call.call_args_list[index].args[1])
                self.assertIn("https://www.posenlibrary.com/", call.call_args_list[index].args[1])
                self.assertIn("https://jfc.org.il/en/compilation/", call.call_args_list[index].args[1])
            for index in (1, 3, 5, 6):
                self.assertNotIn("# HISTORY source guide", call.call_args_list[index].args[1])
            self.assertEqual(call.call_args_list[5].kwargs["phase"], "Generated planning attempt 1/3")
            self.assertFalse(call.call_args_list[5].kwargs["use_web_search"])
            self.assertNotIn("# Sourced discovery instructions", call.call_args_list[5].args[1])
            self.assertIn("# Everyday-story instructions", call.call_args_list[5].args[1])
            self.assertIn("OPTIONAL SCENARIO STARTERS", call.call_args_list[5].args[2])
            self.assertIn("- DIALOG ", call.call_args_list[5].args[2])
            self.assertIn("- EVERYDAY ", call.call_args_list[5].args[2])
            self.assertEqual(call.call_args_list[6].kwargs["phase"], "Adaptation batch 1/15, attempt 1/2")
            self.assertIn("# Adaptation and annotation instructions", call.call_args_list[6].args[1])
            self.assertEqual(call.call_args_list[10].kwargs["phase"], "Adaptation batch 5/15, attempt 1/2")
            self.assertIn("_storyBeatContract", call.call_args_list[10].args[2])
            self.assertNotIn("# Binding DIALOG structure example", call.call_args_list[17].args[1])
            self.assertIn("# Binding DIALOG structure example", call.call_args_list[18].args[1])
            self.assertEqual(len(result["stories"]), 15)
            result_types = [story["type"] for story in result["stories"]]
            self.assertEqual(result_types.count("current"), 4)
            self.assertEqual(result_types.count("history"), 7)
            self.assertEqual(result_types.count("everyday"), 2)
            self.assertEqual(result_types.count("dialog"), 2)
            self.assertTrue(all("historyFamily" not in story for story in result["stories"]))
            self.assertTrue(all("discoverySource" not in story for story in result["stories"]))
            self.assertTrue(all("storyBeats" in story for story in result["stories"] if story["type"] == "history"))
            self.assertTrue(any(
                story["type"] == "history" and story["sources"] == []
                for story in result["stories"]
            ))
            self.assertTrue(all(HISTORY_BEAT_CONTRACT_KEY not in story for story in result["stories"]))
            self.assertTrue(all("storyBeats" not in story for story in result["stories"] if story["type"] == "current"))

    def test_existing_day_appends_without_overwriting(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            for directory in ("config", "i18n", "prompts", "content"):
                copy_test_directory(root, directory)
            original = read_json(root / "content" / "2024-01-26.json")
            new_story = copy.deepcopy(original["stories"][1])
            new_story["id"] = new_story["slug"] = "changed-train-platform"
            new_story["brief"] = "A commuter finds that a train will leave from another platform, asks a staff member for directions, and reaches it on time."
            new_story["everydayMeta"]["domain"] = "public_transport"
            new_story["everydayMeta"]["scenario"] = "changed_train_platform"
            seed = {key: value for key, value in new_story.items() if key != "levels"}
            for level in new_story["levels"].values():
                level["title"].append({"text": "", "type": "separator", "translations": {"ru": "", "en": ""}})
            adaptation = adaptation_payload(new_story["id"], new_story["levels"])
            with patch.dict(os.environ, {"OPENAI_MODEL": "test-model"}), patch(
                "src.generate_issue._call_openai",
                side_effect=[{"stories": [seed]}, {"adaptations": [adaptation]}],
            ):
                result = generate(root, "2024-01-26", 1)
            self.assertEqual(result["stories"][0]["id"], original["stories"][1]["id"])
            self.assertEqual(result["stories"][1]["id"], "changed-train-platform")
            self.assertEqual({story["id"] for story in result["stories"]}, {story["id"] for story in original["stories"]} | {"changed-train-platform"})
            self.assertEqual(len(result["stories"]), 4)
            self.assertTrue(all(unit["text"] for level in result["stories"][1]["levels"].values() for unit in level["title"]))
            self.assertEqual(validate_repository(root), [])

    def test_failed_sourced_duplicate_review_discards_batch_without_failing_issue(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            for directory in ("config", "i18n", "prompts", "content"):
                copy_test_directory(root, directory)
            site_path = root / "config" / "site.json"
            site = read_json(site_path)
            site.update({
                "defaultIssueStoryCount": 1,
                "minimumIssueStoryCount": 1,
                "maximumIssueStoryCount": 1,
            })
            site_path.write_text(json.dumps(site), encoding="utf-8")

            issue = read_json(root / "content" / "2024-01-26.json")
            sourced_template = next(story for story in issue["stories"] if story["type"] == "current")
            sourced_seed = {
                key: copy.deepcopy(value)
                for key, value in sourced_template.items()
                if key != "levels"
            }
            sourced_seed.update({
                "id": "new-town-library-hours",
                "slug": "new-town-library-hours",
                "brief": "A town library extends its afternoon opening hours.",
                "historyFamily": "current",
                "sources": [{
                    "publisher": "Town Library",
                    "title": "New opening hours",
                    "url": "https://example.com/new-town-library-hours",
                }],
                "image": None,
            })

            generated_template = next(story for story in issue["stories"] if story["type"] == "everyday")
            generated_seed = {
                key: copy.deepcopy(value)
                for key, value in generated_template.items()
                if key != "levels"
            }
            generated_seed.update({
                "id": "family-chooses-balcony-chair",
                "slug": "family-chooses-balcony-chair",
                "brief": "Two relatives measure a balcony and choose where to put one new chair.",
                "sources": [],
                "image": None,
            })
            generated_seed["everydayMeta"]["scenario"] = "family_measures_balcony_for_chair"
            adaptation = adaptation_payload(generated_seed["id"], generated_template["levels"])
            call = Mock(side_effect=[
                {"stories": [sourced_seed]},
                RuntimeError("duplicate review unavailable"),
                RuntimeError("retry search unavailable"),
                RuntimeError("worldwide fallback unavailable"),
                {"stories": [generated_seed]},
                {"adaptations": [adaptation]},
            ])
            with (
                patch.dict(os.environ, {"OPENAI_MODEL": "test-model"}),
                patch("src.generate_issue.SOURCED_CANDIDATE_COUNT", 1),
                patch("src.generate_issue._call_openai", call),
            ):
                result = generate(root, "2099-01-01", 3)

            self.assertEqual(call.call_args_list[1].kwargs["phase"], "Sourced discovery attempt 1/3 duplicate review")
            self.assertEqual(call.call_args_list[2].kwargs["phase"], "Sourced discovery attempt 2/3")
            self.assertEqual(call.call_args_list[3].kwargs["phase"], "Sourced discovery attempt 3/3")
            self.assertEqual([story["id"] for story in result["stories"]], [generated_seed["id"]])
            self.assertEqual(validate_repository(root), [])

    def test_history_selection_does_not_require_distinct_families(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            for directory in ("config", "i18n", "prompts", "content"):
                copy_test_directory(root, directory)
            site_path = root / "config" / "site.json"
            site = read_json(site_path)
            site.update({
                "defaultIssueStoryCount": 2,
                "minimumIssueStoryCount": 2,
                "maximumIssueStoryCount": 2,
            })
            site_path.write_text(json.dumps(site), encoding="utf-8")
            levels_path = root / "config" / "reading-levels.json"
            level_config = read_json(levels_path)
            for level in level_config["levels"]:
                level["minimumWords"] = 1
            levels_path.write_text(json.dumps(level_config), encoding="utf-8")

            template = next(
                story
                for story in read_json(root / "content" / "2024-01-26.json")["stories"]
                if story["type"] == "history"
            )

            def candidate(story_id: str, subject: str, brief: str, family: str = "person") -> dict:
                return {
                    "id": story_id,
                    "type": "history",
                    "category": "history",
                    "historyFamily": family,
                    "brief": brief,
                    "sources": [{
                        "publisher": "Education Archive",
                        "title": f"The work of {subject}",
                        "url": f"https://example.com/{story_id}",
                    }],
                }

            candidates = [
                candidate(
                    "evening-school-founder",
                    "One educator",
                    "An educator opened evening arithmetic lessons and expanded the school for working adults.",
                ),
                candidate(
                    "nature-club-organizer",
                    "A field biologist",
                    "A field biologist organized neighborhood nature clubs and trained volunteer guides.",
                ),
            ]
            def unique_review(items: list[dict]) -> dict:
                return {"verdicts": [{
                    "candidateId": f"{item['id']}-2099-01-01",
                    "isDuplicate": False,
                    "isEmptyCurrent": False,
                    "isNonLocalCurrent": False,
                    "matchedStoryId": None,
                    "reason": "different historical subject",
                } for item in items]}

            selected_ids = [
                "evening-school-founder-2099-01-01",
                "nature-club-organizer-2099-01-01",
            ]
            adaptations = [
                adaptation_payload(story_id, template["levels"], ["b1", "b2", "b3", "b4"])
                for story_id in selected_ids
            ]
            call = Mock(side_effect=[
                {"stories": candidates},
                unique_review(candidates),
                {"stories": [history_research_record(story_id) for story_id in selected_ids]},
                *[{"adaptations": [adaptation]} for adaptation in adaptations],
            ])
            with (
                patch.dict(os.environ, {"OPENAI_MODEL": "test-model"}),
                patch("src.generate_issue.CURRENT_TARGET", 0),
                patch("src.generate_issue.HISTORY_TARGET", 2),
                patch("src.generate_issue.SOURCED_CANDIDATE_COUNT", 2),
                patch("src.generate_issue.HISTORY_CANDIDATE_TARGET", 2),
                patch("src.generate_issue._call_openai", call),
            ):
                result = generate(root, "2099-01-01", 3)

            self.assertEqual(call.call_count, 5)
            self.assertEqual(call.call_args_list[1].kwargs["phase"], "Sourced discovery attempt 1/3 duplicate review")
            self.assertEqual(call.call_args_list[2].kwargs["phase"], "HISTORY research round 1")
            self.assertEqual(call.call_args_list[3].kwargs["phase"], "Adaptation batch 1/2, attempt 1/2")
            self.assertEqual(call.call_args_list[4].kwargs["phase"], "Adaptation batch 2/2, attempt 1/2")
            self.assertEqual([story["id"] for story in result["stories"]], selected_ids)
            self.assertTrue(all(story["type"] == "history" for story in result["stories"]))
            self.assertEqual(validate_repository(root), [])

    def test_insufficient_history_research_keeps_using_reviewed_reserves(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            for directory in ("config", "i18n", "prompts", "content"):
                copy_test_directory(root, directory)
            site_path = root / "config" / "site.json"
            site = read_json(site_path)
            site.update({
                "defaultIssueStoryCount": 1,
                "minimumIssueStoryCount": 1,
                "maximumIssueStoryCount": 1,
            })
            site_path.write_text(json.dumps(site), encoding="utf-8")
            levels_path = root / "config" / "reading-levels.json"
            level_config = read_json(levels_path)
            for level in level_config["levels"]:
                level["minimumWords"] = 1
            levels_path.write_text(json.dumps(level_config), encoding="utf-8")

            template = next(
                story
                for story in read_json(root / "content" / "2024-01-26.json")["stories"]
                if story["type"] == "history"
            )
            selected_candidate = {
                "id": "factory-survives-supply-crisis",
                "type": "history",
                "category": "history",
                "brief": "A factory changed its production after a supply crisis threatened its main product.",
                "historyFamily": "israeliIndustry",
                "discoverySource": "wikimedia",
                "sources": [{
                    "publisher": "Factory Archive",
                    "title": "How the factory changed production",
                    "url": "https://example.com/factory-supply-crisis",
                }],
            }
            reserve_candidate = {
                "id": "workwear-factory-expansion",
                "type": "history",
                "category": "history",
                "brief": "A workwear factory expanded production after redesigning its durable clothing line.",
                "historyFamily": "israeliIndustry",
                "discoverySource": "nationalLibraryPress",
                "sources": [{
                    "publisher": "Industry Archive",
                    "title": "The workwear factory expansion",
                    "url": "https://example.org/workwear-factory",
                }],
            }
            second_reserve_candidate = {
                "id": "ceramics-factory-new-kiln",
                "type": "history",
                "category": "history",
                "brief": "A ceramics factory installed a new kiln and reorganized how local workers produced household goods.",
                "historyFamily": "israeliIndustry",
                "discoverySource": "stateVisualArchives",
                "sources": [{
                    "publisher": "Industry Collection",
                    "title": "The ceramics factory kiln",
                    "url": "https://example.net/ceramics-factory",
                }],
            }
            selected_id = "factory-survives-supply-crisis-2099-01-01"
            reserve_id = "workwear-factory-expansion-2099-01-01"
            second_reserve_id = "ceramics-factory-new-kiln-2099-01-01"
            review = {"verdicts": [{
                "candidateId": candidate_id,
                "isDuplicate": False,
                "isEmptyCurrent": False,
                "isNonLocalCurrent": False,
                "matchedStoryId": None,
                "reason": "unique historical subject",
            } for candidate_id in (selected_id, reserve_id, second_reserve_id)]}
            adaptation = adaptation_payload(
                second_reserve_id,
                template["levels"],
                ["b1", "b2", "b3", "b4"],
            )
            call = Mock(side_effect=[
                {"stories": [selected_candidate, reserve_candidate, second_reserve_candidate]},
                review,
                {"stories": [history_research_record(selected_id, "insufficient")]},
                {"stories": [history_research_record(reserve_id, "insufficient")]},
                {"stories": [history_research_record(second_reserve_id)]},
                {"adaptations": [adaptation]},
            ])
            with (
                patch.dict(os.environ, {"OPENAI_MODEL": "test-model"}),
                patch("src.generate_issue.CURRENT_TARGET", 0),
                patch("src.generate_issue.HISTORY_TARGET", 1),
                patch("src.generate_issue.SOURCED_CANDIDATE_COUNT", 3),
                patch("src.generate_issue.HISTORY_CANDIDATE_TARGET", 3),
                patch("src.generate_issue._call_openai", call),
            ):
                result = generate(root, "2099-01-01", 3)

            self.assertEqual(call.call_args_list[2].kwargs["phase"], "HISTORY research round 1")
            self.assertIn(selected_id, call.call_args_list[2].args[2])
            self.assertEqual(call.call_args_list[3].kwargs["phase"], "HISTORY research round 2")
            retry_request = call.call_args_list[3].args[2]
            selected_subjects = retry_request.split(
                "<selected_history_subjects>", 1
            )[1].split("</selected_history_subjects>", 1)[0]
            self.assertIn(reserve_id, selected_subjects)
            self.assertNotIn(selected_id, selected_subjects)
            self.assertEqual(call.call_args_list[4].kwargs["phase"], "HISTORY research round 3")
            final_request = call.call_args_list[4].args[2]
            final_subjects = final_request.split(
                "<selected_history_subjects>", 1
            )[1].split("</selected_history_subjects>", 1)[0]
            self.assertIn(second_reserve_id, final_subjects)
            self.assertNotIn(reserve_id, final_subjects)
            self.assertEqual(result["stories"][0]["id"], second_reserve_id)
            self.assertEqual(len(result["stories"][0]["storyBeats"]), 8)
            self.assertEqual(validate_repository(root), [])

    def test_two_failed_history_research_requests_abort_instead_of_generating_replacements(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            for directory in ("config", "i18n", "prompts", "content"):
                copy_test_directory(root, directory)
            site_path = root / "config" / "site.json"
            site = read_json(site_path)
            site.update({
                "defaultIssueStoryCount": 1,
                "minimumIssueStoryCount": 1,
                "maximumIssueStoryCount": 1,
            })
            site_path.write_text(json.dumps(site), encoding="utf-8")
            candidate = {
                "id": "factory-supply-change",
                "type": "history",
                "category": "history",
                "historyFamily": "israeliIndustry",
                "brief": "A factory reorganized production when its original raw material became unavailable.",
                "sources": [{
                    "publisher": "Industry Archive",
                    "title": "Factory production changes",
                    "url": "https://example.com/factory-production",
                }],
            }
            story_id = "factory-supply-change-2099-01-01"
            review = {"verdicts": [{
                "candidateId": story_id,
                "isDuplicate": False,
                "isEmptyCurrent": False,
                "isNonLocalCurrent": False,
                "matchedStoryId": None,
                "reason": "unique historical subject",
            }]}
            call = Mock(side_effect=[
                {"stories": [candidate]},
                review,
                RuntimeError("research unavailable"),
                RuntimeError("research still unavailable"),
            ])
            with (
                patch.dict(os.environ, {"OPENAI_MODEL": "test-model"}),
                patch("src.generate_issue.CURRENT_TARGET", 0),
                patch("src.generate_issue.HISTORY_TARGET", 1),
                patch("src.generate_issue.SOURCED_CANDIDATE_COUNT", 1),
                patch("src.generate_issue.HISTORY_CANDIDATE_TARGET", 1),
                patch("src.generate_issue._call_openai", call),
            ):
                with self.assertRaisesRegex(RuntimeError, "HISTORY research failed twice consecutively"):
                    generate(root, "2099-01-01", 3)

            self.assertEqual(call.call_count, 4)
            self.assertEqual(call.call_args_list[2].kwargs["phase"], "HISTORY research round 1")
            self.assertEqual(call.call_args_list[3].kwargs["phase"], "HISTORY research round 2")

    def test_history_reserve_can_replace_a_different_family(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            for directory in ("config", "i18n", "prompts", "content"):
                copy_test_directory(root, directory)
            site_path = root / "config" / "site.json"
            site = read_json(site_path)
            site.update({
                "defaultIssueStoryCount": 1,
                "minimumIssueStoryCount": 1,
                "maximumIssueStoryCount": 1,
            })
            site_path.write_text(json.dumps(site), encoding="utf-8")
            sample = read_json(root / "content" / "2024-01-26.json")
            history_template = next(story for story in sample["stories"] if story["type"] == "history")
            selected_candidate = {
                "id": "theater-company-tour",
                "type": "history",
                "category": "history",
                "historyFamily": "culture",
                "brief": "A theater company reorganized its productions and toured them for new regional audiences.",
                "sources": [{
                    "publisher": "Theater Archive",
                    "title": "The touring company",
                    "url": "https://example.com/theater-company",
                }],
            }
            different_family_reserve = {
                "id": "evening-school-founder",
                "type": "history",
                "category": "history",
                "historyFamily": "person",
                "brief": "An educator opened evening lessons and expanded them for adults who worked during the day.",
                "sources": [{
                    "publisher": "Education Archive",
                    "title": "The evening school founder",
                    "url": "https://example.org/evening-school-founder",
                }],
            }
            selected_id = "theater-company-tour-2099-01-01"
            reserve_id = "evening-school-founder-2099-01-01"
            review = {"verdicts": [{
                "candidateId": candidate_id,
                "isDuplicate": False,
                "isEmptyCurrent": False,
                "isNonLocalCurrent": False,
                "matchedStoryId": None,
                "reason": "unique historical subject",
            } for candidate_id in (selected_id, reserve_id)]}
            adaptation = adaptation_payload(reserve_id, history_template["levels"], ["b1", "b2", "b3", "b4"])
            call = Mock(side_effect=[
                {"stories": [selected_candidate, different_family_reserve]},
                review,
                {"stories": [history_research_record(selected_id, "insufficient")]},
                {"stories": [history_research_record(reserve_id)]},
                {"adaptations": [adaptation]},
            ])
            with (
                patch.dict(os.environ, {"OPENAI_MODEL": "test-model"}),
                patch("src.generate_issue.CURRENT_TARGET", 0),
                patch("src.generate_issue.HISTORY_TARGET", 1),
                patch("src.generate_issue.SOURCED_CANDIDATE_COUNT", 2),
                patch("src.generate_issue.HISTORY_CANDIDATE_TARGET", 2),
                patch("src.generate_issue._call_openai", call),
            ):
                result = generate(root, "2099-01-01", 3)

            phases = [request.kwargs["phase"] for request in call.call_args_list]
            self.assertIn("HISTORY research round 2", phases)
            self.assertEqual(result["stories"][0]["id"], reserve_id)
            self.assertEqual(validate_repository(root), [])

    def test_history_adaptation_requires_beat_coverage_but_not_minimum_length(self) -> None:
        issue = read_json(ROOT / "tests/fixtures/legacy-issue.json")
        template = next(story for story in issue["stories"] if story["type"] == "history")
        research = history_research_record("researched-history")
        seed = {
            "id": "researched-history",
            "type": "history",
            HISTORY_BEAT_CONTRACT_KEY: research["storyBeats"],
        }
        levels = [{"id": level_id, "minimumWords": 10_000} for level_id in template["levels"]]
        adaptation = adaptation_payload(
            seed["id"],
            template["levels"],
            ["b1", "b2", "b3"],
        )

        errors = _history_adaptation_errors([seed], [adaptation], levels)
        self.assertTrue(any("missing required story beat IDs: b4" in error for error in errors), errors)
        self.assertFalse(any("HISTORY body has" in error for error in errors), errors)

        duplicate_coverage = adaptation_payload(
            seed["id"],
            template["levels"],
            ["b1", "b2", "b3", "b4", "b4"],
        )
        duplicate_errors = _history_adaptation_errors([seed], [duplicate_coverage], levels)
        self.assertTrue(any("duplicate covered story beat IDs" in error for error in duplicate_errors))

        permissive_levels = [{"id": level_id, "minimumWords": 1} for level_id in template["levels"]]
        complete = adaptation_payload(
            seed["id"],
            template["levels"],
            ["b1", "b2", "b3", "b4"],
        )
        self.assertEqual(_history_adaptation_errors([seed], [complete], permissive_levels), [])
        self.assertEqual(
            _history_adaptation_errors(
                [{"id": "current-story", "type": "current"}],
                [adaptation_payload("current-story", template["levels"])],
                levels,
            ),
            [],
        )

    def test_duplicate_seed_is_replaced_with_an_ai_story(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            for directory in ("config", "i18n", "prompts", "content"):
                copy_test_directory(root, directory)
            original = read_json(root / "content" / "2024-01-26.json")
            duplicate_seed = {
                key: copy.deepcopy(value)
                for key, value in original["stories"][1].items()
                if key != "levels"
            }
            replacement = copy.deepcopy(original["stories"][1])
            replacement["id"] = replacement["slug"] = "changed-family-shopping-list"
            replacement["brief"] = (
                "Two relatives compare the shopping list, remove an unnecessary item, "
                "and agree who will visit the supermarket."
            )
            replacement["type"] = "dialog"
            replacement["everydayMeta"]["domain"] = "shopping_returns"
            replacement["everydayMeta"]["scenario"] = "revise_shared_shopping_list"
            replacement_seed = {
                key: copy.deepcopy(value)
                for key, value in replacement.items()
                if key != "levels"
            }
            adaptation = adaptation_payload(replacement["id"], valid_dialog_levels())
            call = Mock(side_effect=[
                {"stories": [duplicate_seed]},
                {"stories": [replacement_seed]},
                {"adaptations": [adaptation]},
            ])
            with patch.dict(os.environ, {"OPENAI_MODEL": "test-model"}), patch(
                "src.generate_issue._call_openai",
                call,
            ):
                result = generate(root, "2024-01-26", 1)
            self.assertEqual(call.call_count, 3)
            self.assertIn("RETRY FEEDBACK", call.call_args_list[1].args[2])
            self.assertIn("Generate unrelated replacements", call.call_args_list[1].args[2])
            replacement_schema = call.call_args_list[1].args[3]
            replacement_types = replacement_schema["properties"]["stories"]["items"]["properties"]["type"]["enum"]
            self.assertEqual(replacement_types, ["everyday", "dialog"])
            self.assertFalse(call.call_args_list[1].kwargs["use_web_search"])
            self.assertEqual(result["stories"][1]["id"], "changed-family-shopping-list")

    def test_failed_adaptation_request_retries_without_research(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            for directory in ("config", "i18n", "prompts", "content"):
                copy_test_directory(root, directory)
            original = read_json(root / "content" / "2024-01-26.json")
            new_story = copy.deepcopy(original["stories"][1])
            new_story["id"] = new_story["slug"] = "changed-train-platform"
            new_story["brief"] = "A commuter follows a platform change and reaches the train on time."
            new_story["everydayMeta"]["domain"] = "public_transport"
            new_story["everydayMeta"]["scenario"] = "changed_train_platform"
            seed = {key: value for key, value in new_story.items() if key != "levels"}
            adaptation = adaptation_payload(new_story["id"], new_story["levels"])
            call = Mock(side_effect=[
                {"stories": [seed]},
                RuntimeError("OpenAI generation failed (APIConnectionError)"),
                {"adaptations": [adaptation]},
            ])
            with patch.dict(os.environ, {"OPENAI_MODEL": "test-model"}), patch(
                "src.generate_issue._call_openai",
                call,
            ):
                result = generate(root, "2024-01-26", 1)
            self.assertEqual(call.call_count, 3)
            self.assertEqual(call.call_args_list[0].kwargs["phase"], "Generated planning attempt 1/3")
            self.assertFalse(call.call_args_list[0].kwargs["use_web_search"])
            self.assertEqual(call.call_args_list[1].kwargs["phase"], "Adaptation batch 1/1, attempt 1/2")
            self.assertEqual(call.call_args_list[2].kwargs["phase"], "Adaptation batch 1/1, attempt 2/2")
            generated_instructions = call.call_args_list[0].args[1]
            adaptation_instructions = call.call_args_list[1].args[1]
            self.assertNotIn("# Sourced discovery instructions", generated_instructions)
            self.assertIn("# Everyday-story instructions", generated_instructions)
            self.assertIn("# Dialogue instructions", generated_instructions)
            self.assertNotIn("# Adaptation and annotation instructions", generated_instructions)
            self.assertIn("# Adaptation and annotation instructions", adaptation_instructions)
            self.assertNotIn("# Sourced discovery instructions", adaptation_instructions)
            self.assertIn("one written Hebrew word", adaptation_instructions)
            self.assertIn("Never put a complete sentence", adaptation_instructions)
            self.assertIn("never emit forms such as `ב העיר`", adaptation_instructions)
            self.assertIn("authoritative facts", adaptation_instructions)
            self.assertIn("required defining facts", adaptation_instructions)
            self.assertIn("# Frequent Hebrew wording reference", adaptation_instructions)
            self.assertEqual(result["stories"][1]["id"], "changed-train-platform")

    def test_invalid_article_is_omitted_and_later_articles_continue(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            for directory in ("config", "i18n", "prompts", "content"):
                copy_test_directory(root, directory)
            original = read_json(root / "content" / "2024-01-26.json")
            base = original["stories"][1]

            invalid_story = copy.deepcopy(base)
            invalid_story["id"] = invalid_story["slug"] = "locksmith-after-lost-apartment-key"
            invalid_story["brief"] = (
                "A tenant loses an apartment key, calls a locksmith, and verifies the replacement before paying."
            )
            invalid_story["everydayMeta"].update({
                "domain": "home_repair",
                "scenario": "locksmith_after_lost_apartment_key",
            })
            valid_story = copy.deepcopy(base)
            valid_story["id"] = valid_story["slug"] = "garden-center-damaged-plant-exchange"
            valid_story["brief"] = (
                "A customer returns a damaged plant to a garden center and agrees on a healthier replacement."
            )
            valid_story["everydayMeta"].update({
                "domain": "shopping",
                "scenario": "garden_center_damaged_plant_exchange",
            })
            seeds = [
                {key: copy.deepcopy(value) for key, value in story.items() if key != "levels"}
                for story in (invalid_story, valid_story)
            ]
            invalid_adaptation = adaptation_payload(
                invalid_story["id"],
                without_translation_coverage(invalid_story["levels"]),
            )
            valid_adaptation = adaptation_payload(valid_story["id"], valid_story["levels"])
            call = Mock(side_effect=[
                {"stories": seeds},
                {"adaptations": [copy.deepcopy(invalid_adaptation)]},
                {"adaptations": [copy.deepcopy(invalid_adaptation)]},
                {"adaptations": [valid_adaptation]},
            ])

            output = StringIO()
            with patch.dict(os.environ, {"OPENAI_MODEL": "test-model"}), patch(
                "src.generate_issue._call_openai",
                call,
            ), redirect_stdout(output):
                result = generate(root, "2024-01-26", 2)

            self.assertIsNotNone(result)
            result_ids = [story["id"] for story in result["stories"]]
            self.assertNotIn(invalid_story["id"], result_ids)
            self.assertIn(valid_story["id"], result_ids)
            self.assertIn("omitting story locksmith-after-lost-apartment-key", output.getvalue())
            history = read_json(root / "content" / "everyday-history.json")["items"]
            self.assertFalse(any(item["storyId"] == invalid_story["id"] for item in history))
            self.assertTrue(any(item["storyId"] == valid_story["id"] for item in history))
            self.assertEqual(validate_repository(root), [])

    def test_all_invalid_append_leaves_existing_content_unchanged(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            for directory in ("config", "i18n", "prompts", "content"):
                copy_test_directory(root, directory)
            issue_path = root / "content" / "2024-01-26.json"
            history_path = root / "content" / "everyday-history.json"
            index_path = root / "content" / "index.json"
            original = read_json(issue_path)
            new_story = copy.deepcopy(original["stories"][1])
            new_story["id"] = new_story["slug"] = "invalid-tailor-alteration"
            new_story["brief"] = "A customer requests a clothing alteration and agrees on a pickup time with the tailor."
            new_story["everydayMeta"].update({
                "domain": "shopping",
                "scenario": "tailor_alteration_and_pickup_time",
            })
            seed = {key: copy.deepcopy(value) for key, value in new_story.items() if key != "levels"}
            invalid_adaptation = adaptation_payload(
                new_story["id"],
                without_translation_coverage(new_story["levels"]),
            )
            before = {
                path: path.read_bytes()
                for path in (issue_path, history_path, index_path)
            }
            call = Mock(side_effect=[
                {"stories": [seed]},
                RuntimeError("OpenAI generation failed (APIConnectionError)"),
                {"adaptations": [invalid_adaptation]},
            ])

            with patch.dict(os.environ, {"OPENAI_MODEL": "test-model"}), patch(
                "src.generate_issue._call_openai",
                call,
            ):
                result = generate(root, "2024-01-26", 1)

            self.assertEqual(result, original)
            self.assertEqual(call.call_count, 3)
            for path, contents in before.items():
                self.assertEqual(path.read_bytes(), contents)

    def test_final_adaptation_request_failure_remains_fatal(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            for directory in ("config", "i18n", "prompts", "content"):
                copy_test_directory(root, directory)
            original = read_json(root / "content" / "2024-01-26.json")
            new_story = copy.deepcopy(original["stories"][1])
            new_story["id"] = new_story["slug"] = "failed-second-request"
            new_story["brief"] = "A customer arranges a repair visit after an appliance stops working at home."
            new_story["everydayMeta"].update({
                "domain": "home_repair",
                "scenario": "appliance_repair_visit_arrangement",
            })
            seed = {key: copy.deepcopy(value) for key, value in new_story.items() if key != "levels"}
            invalid_adaptation = adaptation_payload(
                new_story["id"],
                without_translation_coverage(new_story["levels"]),
            )
            call = Mock(side_effect=[
                {"stories": [seed]},
                {"adaptations": [invalid_adaptation]},
                RuntimeError("OpenAI generation failed (APIConnectionError)"),
            ])

            with patch.dict(os.environ, {"OPENAI_MODEL": "test-model"}), patch(
                "src.generate_issue._call_openai",
                call,
            ):
                with self.assertRaisesRegex(RuntimeError, "APIConnectionError"):
                    generate(root, "2024-01-26", 1)

    def test_fresh_issue_with_no_valid_articles_writes_nothing(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            for directory in ("config", "i18n", "prompts", "content"):
                copy_test_directory(root, directory)
            site = read_json(root / "config" / "site.json")
            site.update({
                "defaultIssueStoryCount": 1,
                "minimumIssueStoryCount": 1,
                "maximumIssueStoryCount": 1,
            })
            base = read_json(root / "content" / "2024-01-26.json")["stories"][1]
            new_story = copy.deepcopy(base)
            new_story["id"] = new_story["slug"] = "invalid-new-issue-story"
            new_story["brief"] = "A resident reports a broken hallway light and agrees when the technician should visit."
            new_story["everydayMeta"].update({
                "domain": "housing",
                "scenario": "broken_hallway_light_repair_visit",
            })
            seed = {key: copy.deepcopy(value) for key, value in new_story.items() if key != "levels"}
            invalid_adaptation = adaptation_payload(
                new_story["id"],
                without_translation_coverage(new_story["levels"]),
            )
            call = Mock(side_effect=[
                {"stories": [seed]},
                {"adaptations": [copy.deepcopy(invalid_adaptation)]},
                {"adaptations": [copy.deepcopy(invalid_adaptation)]},
            ])
            issue_path = root / "content" / "2099-01-01.json"
            history_before = (root / "content" / "everyday-history.json").read_bytes()
            index_before = (root / "content" / "index.json").read_bytes()

            with patch.dict(os.environ, {"OPENAI_MODEL": "test-model"}), patch(
                "src.generate_issue.load_site_config",
                return_value=site,
            ), patch("src.generate_issue.CURRENT_TARGET", 0), patch(
                "src.generate_issue.HISTORY_TARGET",
                0,
            ), patch("src.generate_issue._call_openai", call):
                result = generate(root, "2099-01-01", 3)

            self.assertIsNone(result)
            self.assertFalse(issue_path.exists())
            self.assertEqual((root / "content" / "everyday-history.json").read_bytes(), history_before)
            self.assertEqual((root / "content" / "index.json").read_bytes(), index_before)

    def test_main_reports_success_for_separate_editions(self) -> None:
        output = StringIO()
        issue = {"schemaVersion": 2, "date": "2099-01-01", "editions": {
            "alef": {"stories": [{}, {}]}, "bet": {"stories": [{}]},
        }}
        with patch.dict(os.environ, {"OPENAI_API_KEY": "test-key", "OPENAI_MODEL": "test-model"}), patch(
            "src.generate_issue.generate", return_value=issue,
        ), patch.object(
            sys, "argv", ["generate_issue", "--date", "2099-01-01", "--root", str(ROOT)],
        ), redirect_stdout(output):
            exit_code = main()

        self.assertEqual(exit_code, 0)
        self.assertIn("Prepared 2099-01-01 (alef: 2 articles, bet: 1 articles) using test-model.", output.getvalue())

    def test_main_reports_success_when_no_valid_articles_remain(self) -> None:
        output = StringIO()
        with patch.dict(os.environ, {"OPENAI_API_KEY": "test-key"}, clear=True), patch(
            "src.generate_issue.generate",
            return_value=None,
        ), patch.object(
            sys,
            "argv",
            ["generate_issue", "--date", "2099-01-01", "--root", str(ROOT)],
        ), redirect_stdout(output):
            exit_code = main()
            selected_model = os.environ["OPENAI_MODEL"]

        self.assertEqual(exit_code, 0)
        self.assertEqual(selected_model, DEFAULT_OPENAI_MODEL)
        self.assertIn("no issue was created", output.getvalue())

    def test_adaptation_accepts_empty_translation_above_coverage_threshold(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            for directory in ("config", "i18n", "prompts", "content"):
                copy_test_directory(root, directory)
            original = read_json(root / "content" / "2024-01-26.json")
            new_story = copy.deepcopy(original["stories"][1])
            new_story["id"] = new_story["slug"] = "changed-office-meeting"
            new_story["brief"] = "A colleague asks to move a meeting and the team agrees on another time."
            new_story["everydayMeta"]["domain"] = "work"
            new_story["everydayMeta"]["scenario"] = "reschedule_office_meeting"
            seed = {key: value for key, value in new_story.items() if key != "levels"}
            levels = copy.deepcopy(new_story["levels"])
            levels["alef"]["title"][0]["translations"]["ru"] = ""
            adaptation = adaptation_payload(new_story["id"], levels)
            call = Mock(side_effect=[
                {"stories": [seed]},
                {"adaptations": [copy.deepcopy(adaptation)]},
                {"adaptations": [copy.deepcopy(adaptation)]},
            ])
            with patch.dict(os.environ, {"OPENAI_MODEL": "test-model"}), patch(
                "src.generate_issue._call_openai",
                call,
            ):
                result = generate(root, "2024-01-26", 1)
            self.assertEqual(call.call_count, 2)
            appended = next(story for story in result["stories"] if story["id"] == new_story["id"])
            self.assertEqual(appended["levels"]["alef"]["title"][0]["translations"]["ru"], "")
            self.assertEqual(validate_repository(root), [])

    def test_append_keeps_an_old_issues_levels_after_config_expands(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            for directory in ("config", "i18n", "prompts", "content"):
                copy_test_directory(root, directory)
            levels_path = root / "config" / "reading-levels.json"
            levels_payload = read_json(levels_path)
            new_level = copy.deepcopy(levels_payload["levels"][-1])
            new_level.update({"id": "gimel", "label": "ג", "name": "Gimel"})
            levels_payload["levels"].append(new_level)
            levels_path.write_text(json.dumps(levels_payload), encoding="utf-8")
            original = read_json(root / "content" / "2024-01-26.json")
            new_story = copy.deepcopy(original["stories"][1])
            new_story["id"] = new_story["slug"] = "pharmacy-closing-time"
            new_story["brief"] = "A customer notices the pharmacy is about to close, calls ahead, and arrives in time to collect a reserved item."
            new_story["everydayMeta"]["domain"] = "pharmacy"
            new_story["everydayMeta"]["scenario"] = "collect_before_closing"
            seed = {key: value for key, value in new_story.items() if key != "levels"}
            adaptation = adaptation_payload(new_story["id"], new_story["levels"])
            with patch.dict(os.environ, {"OPENAI_MODEL": "test-model"}), patch(
                "src.generate_issue._call_openai",
                side_effect=[{"stories": [seed]}, {"adaptations": [adaptation]}],
            ):
                result = generate(root, "2024-01-26", 1)
            self.assertEqual(result["availableLevels"], ["alef", "alefPlus", "bet"])
            self.assertNotIn("gimel", result["stories"][-1]["levels"])

    def test_invalid_generated_plan_is_retried_before_adaptation(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            for directory in ("config", "i18n", "prompts", "content"):
                copy_test_directory(root, directory)
            original = read_json(root / "content" / "2024-01-26.json")
            new_story = copy.deepcopy(original["stories"][1])
            new_story["id"] = new_story["slug"] = "new-cafe-order"
            new_story["brief"] = "A customer changes a cafe order before the staff starts preparing it."
            new_story["everydayMeta"]["domain"] = "cafe"
            new_story["everydayMeta"]["scenario"] = "change_order_before_preparation"
            valid_seed = {key: value for key, value in new_story.items() if key != "levels"}
            invalid_seed = {**valid_seed, "slug": "Not a valid slug"}
            adaptation = adaptation_payload(new_story["id"], new_story["levels"])
            call = Mock(side_effect=[
                {"stories": [invalid_seed]},
                {"stories": [valid_seed]},
                {"adaptations": [adaptation]},
            ])
            with patch.dict(os.environ, {"OPENAI_MODEL": "test-model"}), patch(
                "src.generate_issue._call_openai",
                call,
            ):
                result = generate(root, "2024-01-26", 1)
            self.assertEqual(call.call_count, 3)
            self.assertIn("expected lowercase ASCII kebab-case", call.call_args_list[1].args[2])
            self.assertEqual(result["stories"][1]["id"], "new-cafe-order")


if __name__ == "__main__":
    unittest.main()
