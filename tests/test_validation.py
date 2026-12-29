from __future__ import annotations

import copy
import unittest

from src.common import ROOT, load_level_config, load_site_config, read_json
from src.validation import validate_issue, validate_repository

from tests.legacy_support import read_legacy_view as read_json


class ValidationTests(unittest.TestCase):
    def test_sample_repository_is_valid(self) -> None:
        self.assertEqual(validate_repository(ROOT), [])

    def test_missing_translation_is_rejected(self) -> None:
        issue = copy.deepcopy(read_json(ROOT / "tests/fixtures/legacy-issue.json"))
        del issue["stories"][0]["levels"]["alef"]["title"][0]["translations"]["en"]
        errors = validate_issue(issue, load_site_config(), load_level_config())
        self.assertTrue(any("missing ['en']" in error for error in errors), errors)

    def test_empty_translation_is_allowed(self) -> None:
        issue = copy.deepcopy(read_json(ROOT / "tests/fixtures/legacy-issue.json"))
        issue["stories"][0]["levels"]["alef"]["title"][0]["translations"]["en"] = ""
        errors = validate_issue(issue, load_site_config(), load_level_config())
        self.assertEqual(errors, [])

    def test_short_adaptation_does_not_fail_validation(self) -> None:
        issue = copy.deepcopy(read_json(ROOT / "tests/fixtures/legacy-issue.json"))
        story = issue["stories"][0]
        for level in story["levels"].values():
            first_unit = copy.deepcopy(level["paragraphs"][0][0])
            level["paragraphs"] = [[copy.deepcopy(first_unit)] for _ in range(4)]
        for configured_level in load_level_config():
            self.assertNotIn("minimumWords", configured_level)
            self.assertNotIn("targetWords", configured_level)
            self.assertNotIn("maximumWords", configured_level)
        errors = validate_issue(issue, load_site_config(), load_level_config())
        self.assertEqual(errors, [])

    def test_translation_coverage_below_seventy_five_percent_is_rejected(self) -> None:
        issue = copy.deepcopy(read_json(ROOT / "tests/fixtures/legacy-issue.json"))
        level = issue["stories"][0]["levels"]["alef"]
        for units in [level["title"], level["teaser"], *level["paragraphs"]]:
            for unit in units:
                if unit["type"] != "separator":
                    unit["translations"]["en"] = ""
        errors = validate_issue(issue, load_site_config(), load_level_config())
        self.assertTrue(any("expected at least 75%" in error for error in errors), errors)

    def test_sourced_story_may_have_no_source(self) -> None:
        issue = copy.deepcopy(read_json(ROOT / "tests/fixtures/legacy-issue.json"))
        issue["stories"][0]["sources"] = []
        issue["stories"][0]["image"] = None
        errors = validate_issue(issue, load_site_config(), load_level_config())
        self.assertEqual(errors, [])

    def test_archived_history_may_omit_story_beats_but_present_beats_are_validated(self) -> None:
        issue = copy.deepcopy(read_json(ROOT / "tests/fixtures/legacy-issue.json"))
        story = issue["stories"][2]
        self.assertEqual(story["type"], "history")
        self.assertNotIn("storyBeats", story)
        self.assertEqual(validate_issue(issue, load_site_config(), load_level_config()), [])

        story["storyBeats"] = [f"Concrete English development {index}." for index in range(6)]
        self.assertEqual(validate_issue(issue, load_site_config(), load_level_config()), [])

        story["storyBeats"] = ["Only one beat is not enough."]
        errors = validate_issue(issue, load_site_config(), load_level_config())
        self.assertTrue(any("expected 6–12 ordered factual beats" in error for error in errors), errors)

        story["storyBeats"] = [f"Concrete English development {index}." for index in range(12)]
        self.assertEqual(validate_issue(issue, load_site_config(), load_level_config()), [])

    def test_story_beats_are_history_only_and_must_be_english(self) -> None:
        issue = copy.deepcopy(read_json(ROOT / "tests/fixtures/legacy-issue.json"))
        issue["stories"][0]["storyBeats"] = [f"Current beat {index}." for index in range(6)]
        errors = validate_issue(issue, load_site_config(), load_level_config())
        self.assertTrue(any("only HISTORY stories" in error for error in errors), errors)

        del issue["stories"][0]["storyBeats"]
        issue["stories"][2]["storyBeats"] = ["עובדה היסטורית a"] * 6
        errors = validate_issue(issue, load_site_config(), load_level_config())
        self.assertTrue(any("expected English research material" in error for error in errors), errors)

        issue["stories"][2]["storyBeats"] = ["A concrete historical development happened here."] * 6
        errors = validate_issue(issue, load_site_config(), load_level_config())
        self.assertTrue(any("duplicate factual beat" in error for error in errors), errors)

    def test_dialog_uses_scenario_metadata_and_has_no_sources(self) -> None:
        issue = copy.deepcopy(read_json(ROOT / "tests/fixtures/legacy-issue.json"))
        story = issue["stories"][1]
        story["type"] = "dialog"
        errors = validate_issue(issue, load_site_config(), load_level_config())
        self.assertEqual(errors, [])

        story["sources"] = copy.deepcopy(issue["stories"][0]["sources"])
        errors = validate_issue(issue, load_site_config(), load_level_config())
        self.assertTrue(any("DIALOG stories cannot have sources" in error for error in errors), errors)

    def test_source_url_with_control_characters_is_rejected(self) -> None:
        for unsafe_suffix in ("\n::error::spoof", "\u0085spoof", "\u2028spoof", "\u202espoof"):
            with self.subTest(unsafe_suffix=repr(unsafe_suffix)):
                issue = copy.deepcopy(read_json(ROOT / "tests/fixtures/legacy-issue.json"))
                issue["stories"][0]["sources"][0]["url"] += unsafe_suffix
                errors = validate_issue(issue, load_site_config(), load_level_config())
                self.assertTrue(any("expected a valid HTTPS URL" in error for error in errors), errors)

    def test_equivalent_source_urls_are_duplicates(self) -> None:
        for suffix in ("/", "?utm_source=duplicate-test"):
            with self.subTest(suffix=suffix):
                issue = copy.deepcopy(read_json(ROOT / "tests/fixtures/legacy-issue.json"))
                first_url = issue["stories"][0]["sources"][0]["url"]
                issue["stories"][2]["sources"][0]["url"] = first_url + suffix
                errors = validate_issue(issue, load_site_config(), load_level_config())
                self.assertTrue(any("duplicate source URL" in error for error in errors), errors)

    def test_rephrased_topic_is_rejected_with_a_different_source(self) -> None:
        issue = copy.deepcopy(read_json(ROOT / "tests/fixtures/legacy-issue.json"))
        issue["stories"][0]["brief"] = (
            "Jerusalem plans a street-by-street infrastructure revamp of Mahane Yehuda market "
            "so businesses can keep operating during deliveries, repairs, and construction."
        )
        duplicate = copy.deepcopy(issue["stories"][0])
        duplicate["id"] = duplicate["slug"] = "mahane-yehuda-renovation"
        duplicate["brief"] = (
            "Businesses at Jerusalem's Mahane Yehuda market can keep operating while a major "
            "infrastructure renovation proceeds street by street around deliveries and repairs."
        )
        duplicate["sources"][0]["url"] = "https://example.com/a-different-report"
        duplicate["image"] = None
        issue["stories"].append(duplicate)
        errors = validate_issue(issue, load_site_config(), load_level_config())
        self.assertTrue(any("near-duplicate story topic" in error for error in errors), errors)

    def test_hebrew_internal_brief_is_rejected(self) -> None:
        issue = copy.deepcopy(read_json(ROOT / "tests/fixtures/legacy-issue.json"))
        issue["stories"][0]["brief"] = "זהו תקציר פנימי בעברית שלא ניתן להשוות לתקצירים באנגלית."
        errors = validate_issue(issue, load_site_config(), load_level_config())
        self.assertTrue(any("internal brief must be written in English" in error for error in errors), errors)

    def test_near_duplicate_story_slug_is_rejected(self) -> None:
        issue = copy.deepcopy(read_json(ROOT / "tests/fixtures/legacy-issue.json"))
        original = issue["stories"][0]
        original["id"] = original["slug"] = "whatsapp-school-contact-rules"
        duplicate = copy.deepcopy(issue["stories"][1])
        duplicate["id"] = duplicate["slug"] = "whatsapp-teacher-contact-rules"
        issue["stories"].append(duplicate)
        errors = validate_issue(issue, load_site_config(), load_level_config())
        self.assertTrue(any("near-duplicate story ID" in error for error in errors), errors)


if __name__ == "__main__":
    unittest.main()
