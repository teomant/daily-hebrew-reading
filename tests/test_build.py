from __future__ import annotations

import copy
import json
import tempfile
import unittest
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse

from src.build_site import build, build_article, build_day, build_home, render_units
from src.common import ROOT, load_level_config, load_locales, load_site_config, units_text
from src.common import read_json as read_content_json
from src.editions import edition_index, edition_issue

from tests.legacy_support import read_legacy_view as read_json


class LinkCollector(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.links: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = dict(attrs)
        attribute = "href" if tag in {"a", "link"} else "src" if tag in {"img", "script"} else None
        if attribute and values.get(attribute):
            self.links.append(values[attribute] or "")


class BuildTests(unittest.TestCase):
    def test_missing_separator_units_get_readable_spaces(self) -> None:
        units = [
            {"text": "בנק", "type": "word", "translations": {}},
            {"text": "ישראל", "type": "properNoun", "translations": {}},
            {"text": "מוריד", "type": "word", "translations": {}},
            {"text": "ל", "type": "separator", "translations": {}},
            {"text": "3.25%", "type": "word", "translations": {}},
        ]
        self.assertEqual(units_text(units), "בנק ישראל מוריד ל3.25%")
        self.assertIn("</button> <button", render_units(units, interactive=True))

    def test_whitespace_inside_clickable_units_is_rendered_between_buttons(self) -> None:
        units = [
            {"text": "ירושלים ", "type": "properNoun", "translations": {"ru": "Иерусалим"}},
            {"text": "מצילה ", "type": "word", "translations": {"ru": "спасает"}},
            {"text": "אוכל", "type": "word", "translations": {"ru": "еду"}},
        ]
        rendered = render_units(units, interactive=True)
        self.assertIn(">ירושלים</button> <button", rendered)
        self.assertIn(">מצילה</button> <button", rendered)
        self.assertNotIn(">ירושלים </button>", rendered)

    def test_home_does_not_keep_image_column_without_an_image(self) -> None:
        issue = copy.deepcopy(read_json(ROOT / "tests/fixtures/legacy-issue.json"))
        issue["stories"][0]["image"] = None
        rendered = build_home(issue, read_json(ROOT / "content" / "index.json"), load_site_config(), load_level_config(), load_locales())
        self.assertIn('class="home-hero"', rendered)
        self.assertNotIn('class="home-hero has-image"', rendered)

    def test_home_lists_the_complete_issue(self) -> None:
        issue = copy.deepcopy(read_json(ROOT / "tests/fixtures/legacy-issue.json"))
        template = issue["stories"][1]
        for index in range(3):
            story = copy.deepcopy(template)
            story["id"] = story["slug"] = f"extra-story-{index}"
            issue["stories"].append(story)
        rendered = build_home(issue, read_json(ROOT / "content" / "index.json"), load_site_config(), load_level_config(), load_locales())
        self.assertIn('data-story-index="5"', rendered)

    def test_home_offers_a_random_article_from_the_edition_archive_without_schedule_claims(self) -> None:
        edition = "alef"
        site = {**load_site_config(), "edition": edition}
        index = edition_index(read_content_json(ROOT / "content" / "index.json"), edition)
        issues = {
            item["date"]: edition_issue(read_content_json(ROOT / "content" / f"{item['date']}.json"), edition)
            for item in index["dates"]
        }
        latest = issues[index["dates"][0]["date"]]
        rendered = build_home(
            latest,
            index,
            site,
            load_level_config(),
            load_locales(),
            issues,
        )
        runtime_json = rendered.split('<script id="dhr-data" type="application/json">', 1)[1].split("</script>", 1)[0]
        random_articles = json.loads(runtime_json)["payload"]["randomArticles"]

        self.assertIn("data-random-article", rendered)
        self.assertIn("Случайная статья", rendered)
        self.assertEqual(random_articles, [
            f"/daily-hebrew-reading/alef/{day}/{story['slug']}/"
            for day, issue in issues.items()
            for story in issue["stories"]
        ])
        self.assertNotIn("40–50", rendered)
        self.assertNotIn("01:37 UTC", rendered)
        self.assertNotIn("footer.schedule", rendered)

    def test_article_pagination_offers_a_random_article_other_than_the_current_one(self) -> None:
        issue = read_json(ROOT / "tests/fixtures/legacy-issue.json")
        current_path = "/daily-hebrew-reading/2024-01-26/late-furniture-delivery/"
        other_day_path = "/daily-hebrew-reading/2026-09-09/israel-whatsapp-blocks-legal-claim/"
        rendered = build_article(
            issue,
            1,
            load_site_config(),
            load_level_config(),
            load_locales(),
            [current_path, other_day_path],
        )
        runtime_json = rendered.split('<script id="dhr-data" type="application/json">', 1)[1].split("</script>", 1)[0]
        random_articles = json.loads(runtime_json)["payload"]["randomArticles"]

        self.assertIn('class="article-random"', rendered)
        self.assertIn("data-random-article", rendered)
        self.assertIn("Случайная статья", rendered)
        self.assertEqual(rendered.count("data-story-target="), 2)
        self.assertEqual(random_articles, [other_day_path])
        self.assertNotIn(current_path, random_articles)

    def test_everyday_story_is_disclosed_as_ai_generated(self) -> None:
        issue = read_json(ROOT / "tests/fixtures/legacy-issue.json")
        rendered = build_home(issue, read_json(ROOT / "content" / "index.json"), load_site_config(), load_level_config(), load_locales())
        self.assertIn("ПОЛНОСТЬЮ СОЗДАНО ИИ", rendered)

    def test_dialog_has_its_own_type_and_ai_disclosure(self) -> None:
        issue = copy.deepcopy(read_json(ROOT / "tests/fixtures/legacy-issue.json"))
        issue["stories"][1]["type"] = "dialog"
        rendered = build_home(issue, read_json(ROOT / "content" / "index.json"), load_site_config(), load_level_config(), load_locales())
        self.assertIn("DIALOG", rendered)
        self.assertIn("ПОЛНОСТЬЮ СОЗДАНО ИИ", rendered)

    def test_shorts_page_renders_numbered_items_and_ai_disclosure(self) -> None:
        issue = copy.deepcopy(read_json(ROOT / "tests/fixtures/legacy-issue.json"))
        story = issue["stories"][1]
        story["type"] = "shorts"
        story["everydayMeta"] = None
        story["shortItems"] = [
            {
                "id": f"short-item-{index}",
                "brief": f"A small ordinary interaction for short item number {index}.",
                "everydayMeta": {
                    "domain": "services_appointments",
                    "scenario": f"short_item_{index}",
                    "lexicalThemes": ["questions"],
                    "targetVocabulary": ["איפה"],
                    "dialogSpeakers": [],
                },
            }
            for index in range(10)
        ]
        for level in story["levels"].values():
            level["paragraphs"] = [copy.deepcopy(level["paragraphs"][0]) for _ in range(10)]

        rendered = build_article(
            issue,
            1,
            load_site_config(),
            load_level_config(),
            load_locales(),
        )

        self.assertIn('class="hebrew-article shorts-list"', rendered)
        self.assertEqual(rendered.count('class="short-item"'), 10)
        self.assertIn("КОРОТКО", rendered)
        self.assertIn("ПОЛНОСТЬЮ СОЗДАНО ИИ", rendered)

    def test_old_issue_builds_when_a_new_level_becomes_default(self) -> None:
        issue = read_json(ROOT / "tests/fixtures/legacy-issue.json")
        site = {**load_site_config(), "defaultReadingLevel": "gimel"}
        levels = [*load_level_config(), {"id": "gimel", "label": "ג", "name": "Gimel", "approximateCefr": "B1", "learnerWordsPerMinute": 75}]
        rendered = build_day(issue, site, levels, load_locales())
        self.assertIn('data-edition="alef"', rendered)
        self.assertNotIn('data-edition="gimel"', rendered)

    def test_build_creates_every_page_with_project_paths(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            output = build(ROOT, Path(temporary) / "site")
            expected = [
                "index.html",
                "archive/index.html",
                "2026-12-01/index.html",
                "2026-12-01/patient-describes-a-small-hand-injury/index.html",
                "2026-12-01/resident-chooses-a-neighborhood-book-club-book/index.html",
                "2026-12-01/cat-owner-clarifies-a-veterinary-visit/index.html",
                "assets/styles.css",
                "assets/app.js",
                "assets/fonts/GveretLevin-Regular.ttf",
                "assets/fonts/GveretLevin-OFL.txt",
            ]
            for relative in expected:
                self.assertTrue((output / relative).is_file(), relative)
            home = (output / "index.html").read_text(encoding="utf-8")
            article = (output / "alef" / expected[3]).read_text(encoding="utf-8")
            styles = (output / "assets/styles.css").read_text(encoding="utf-8")
            self.assertIn('/daily-hebrew-reading/assets/styles.css', home)
            self.assertIn('id="interface-locale"', home)
            self.assertIn('id="hebrew-font"', article)
            self.assertIn('value="handwriting" data-i18n="font.handwriting">Прописной', article)
            self.assertIn('class="font-control"', article)
            self.assertIn('data-font-choice="print" aria-pressed="true"', article)
            self.assertIn('data-font-choice="handwriting" aria-pressed="false"', article)
            self.assertNotIn('class="font-control"', home)
            self.assertIn('url("fonts/GveretLevin-Regular.ttf")', styles)
            self.assertIn('class="lexeme"', article)
            self.assertIn('.article-heading h1,.article-dek{text-align:right}', styles)
            self.assertIn('.lexeme{text-align:inherit;direction:inherit}', styles)
            self.assertNotIn("OPENAI_API_KEY", home + article)

            prefix = "/daily-hebrew-reading/"
            for html_path in output.rglob("*.html"):
                collector = LinkCollector()
                collector.feed(html_path.read_text(encoding="utf-8"))
                for link in collector.links:
                    parsed = urlparse(link)
                    if parsed.scheme or parsed.netloc or not parsed.path.startswith(prefix):
                        continue
                    relative = parsed.path.removeprefix(prefix)
                    target = output / relative
                    if parsed.path.endswith("/"):
                        target /= "index.html"
                    self.assertTrue(target.is_file(), f"broken internal link in {html_path}: {link}")


if __name__ == "__main__":
    unittest.main()
