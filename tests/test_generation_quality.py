from __future__ import annotations

import copy
import json
import os
import unittest
from unittest.mock import Mock, patch

from src.common import ROOT, read_json, units_text
from src.editions import to_editions
from src.generate_issue import (_adapt_story, _adaptation_content_errors, _compact_story_record,
    _duplicate_findings, _existing_exclusions, _recent_history, _recent_issue_context, _review_new_articles,
    _shorts_page, _updated_history)
from src.generation_quality import (affected_groups, apply_repairs, dialogue_errors, hebrew_field_errors,
    join_conjunctions, normalize_punctuation, segmentation_errors)
from src.verbs import verb_seed
from src.validation import validate_issue
from tests.test_generation import adaptation_payload, lexical_unit, valid_dialog_levels
from datetime import date
import tempfile
from pathlib import Path


def words(text: str) -> list[dict]:
    import re
    return [lexical_unit(part, "separator" if part in '.!?…:;' else "word")
            for part in re.findall(r"[^\s.!?…:;]+|[.!?…:;]", text)]

from tests.legacy_support import read_legacy_view as read_json


class QualityTests(unittest.TestCase):
    def setUp(self):
        self.site = read_json(ROOT / 'config/site.json')
        self.levels = read_json(ROOT / 'config/reading-levels.json')['levels']
        self.story = copy.deepcopy(next(s for s in read_json(ROOT / 'tests/fixtures/legacy-issue.json')['stories'] if s['type'] == 'everyday'))
        self.story['levels'] = adaptation_payload(self.story['id'], self.story['levels'])['levels']
        self.seed = {k: v for k, v in self.story.items() if k != 'levels'}

    def adapt(self, call):
        with patch.dict(os.environ, {'OPENAI_MODEL': 'test-model'}), patch('src.generate_issue._call_openai', call):
            return _adapt_story(self.seed, '2099-01-01', self.levels, ['ru', 'en'], self.site, ['ru', 'en'], 'instructions', 'Adaptation test')

    def review(self, issue, call):
        with patch.dict(os.environ, {'OPENAI_MODEL': 'gpt-6-luna'}), patch('src.generate_issue._call_openai', call):
            _review_new_articles(issue, self.levels, self.site, [], 'editor instructions')

    def test_editor_reads_clean_dialogue_and_returns_feedback_for_a_separate_edit(self):
        story = {**self.story, 'type': 'dialog', 'levels': adaptation_payload(
            self.seed['id'], valid_dialog_levels())['levels']}
        story['everydayMeta']['dialogSpeakers'] = ['נועה', 'דני']
        turns = story['levels']['alef']['paragraphs']
        turns[5] = words('דני: אני רוצה לקבל מידע על מה שחסר לנו.')
        self.assertEqual(_adaptation_content_errors([story], [story], self.levels), [])
        issue = to_editions({'schemaVersion': 1, 'date': '2026-12-30', 'translationLocales': ['ru', 'en'],
                             'availableLevels': ['alef', 'bet'], 'stories': [story]})
        expected = copy.deepcopy(issue)
        replacement = words('דני: חסר לנו משהו?')
        expected['editions']['alef']['stories'][0]['content']['paragraphs'][5] = replacement
        feedback = {'verdict': 'polish', 'reason': 'Stiff speech', 'edits': [
            {'field': 'paragraphs/5', 'reason': 'Sounds like a report', 'replacement': 'דני: חסר לנו משהו?'}]}
        call = Mock(side_effect=[{story['id']: feedback},
            {'repairs': [{'id': 'alef/paragraphs/5', 'units': replacement}]},
            {story['id']: {'verdict': 'ready', 'reason': 'Natural exchange', 'edits': []}}])
        self.review(issue, call)
        self.assertEqual(issue, expected)
        self.assertEqual(call.call_count, 3)
        review, edit, _ = call.call_args_list
        self.assertEqual(review.args[1], 'editor instructions')
        text = json.loads(review.args[2])['articles'][story['id']]['text']
        self.assertEqual(text['paragraphs/7'], units_text(turns[7]))
        self.assertEqual(json.loads(edit.args[2])['fullText'], text)
        self.assertIn('Sounds like a report', edit.args[2])
        self.assertIn('חסר לנו משהו?', edit.args[2])
        for request in call.call_args_list:
            self.assertFalse(request.kwargs['use_web_search'])
            self.assertEqual(request.kwargs['reasoning_effort'], 'high')

    def test_bad_review_or_incomplete_rewrite_keeps_the_article(self):
        issue = to_editions({'schemaVersion': 1, 'date': '2026-12-30', 'translationLocales': ['ru', 'en'],
                             'availableLevels': ['alef'], 'stories': [self.story]})
        original = copy.deepcopy(issue)
        review = {self.story['id']: {'verdict': 'rewrite', 'reason': 'Stiff prose', 'edits': [
            {'field': f'paragraphs/{i}', 'reason': 'Stiff', 'replacement': 'אני כאן.'}
            for i in range(len(self.story['levels']['alef']['paragraphs']))]}}
        for responses in ([RuntimeError('offline')], [{}], [review, RuntimeError('offline')],
                          [review, {'repairs': []}], [review, {'repairs': [
                              {'id': 'alef/paragraphs/0', 'units': words('אני כאן.')}]}]):
            call = Mock(side_effect=responses)
            self.review(issue, call)
            self.assertEqual(issue, original)
            self.assertEqual(call.call_count, len(responses))

    def test_sentence_spans_include_separate_punctuation_and_dialog_labels(self):
        for units in ([lexical_unit('אני הולך הביתה.')],
                      [lexical_unit('אני הולך הביתה'), lexical_unit('.', 'separator')],
                      [lexical_unit('דנה', 'properNoun'), lexical_unit(':', 'separator'), lexical_unit('אני בבית. הוא בחוץ.')],
                      [lexical_unit('"אני בבית."')]):
            self.assertTrue(segmentation_errors(units, dialog=True), units)
        self.assertEqual(segmentation_errors(words('אני בבית. הוא בחוץ.')), [])
        self.assertEqual(segmentation_errors([lexical_unit('תודה רבה!')]), [])
        self.assertEqual(segmentation_errors([lexical_unit('שלום.')]), [])
        self.assertEqual(segmentation_errors([lexical_unit('תל אביב', 'properNoun'), lexical_unit('.', 'separator')]), [])
        self.assertTrue(segmentation_errors([lexical_unit('תל אביב. באר שבע.', 'properNoun')]))
        self.assertTrue(segmentation_errors([lexical_unit('אחד שניים שלושה ארבעה חמישה', 'properNoun')]))

    def test_cyrillic_in_hebrew_fields_retries_only_affected_level(self):
        first = adaptation_payload(self.seed['id'], self.story['levels'])
        first['levels']['bet']['paragraphs'][-1] = words('הילדים למדו. Со временем этот уклад менялся.')
        second = adaptation_payload(self.seed['id'], {'bet': self.story['levels']['bet']})
        call = Mock(side_effect=[{'adaptations': [first]}, {'adaptations': [second]}])
        result = self.adapt(call)
        self.assertEqual(result['levels']['alef'], first['levels']['alef'])
        self.assertIn('Cyrillic text in Hebrew field', call.call_args_list[1].args[2])
        self.assertEqual(call.call_args_list[1].args[3]['properties']['adaptations']['items']
                         ['properties']['levels']['required'], ['bet'])
        self.assertEqual(call.call_count, 2)

    def test_foreign_text_cannot_use_dialogue_style_warning_fallback(self):
        self.seed['type'] = 'dialog'
        self.seed['everydayMeta']['dialogSpeakers'] = ['נועה', 'דני']
        adaptation = adaptation_payload(self.seed['id'], valid_dialog_levels())
        for value in adaptation['levels'].values():
            value['paragraphs'][0] = words('נועה: Это русский текст.')
        call = Mock(side_effect=lambda *a, **k: {'adaptations': [copy.deepcopy(adaptation)]})
        self.assertIsNone(self.adapt(call))
        self.assertEqual(call.call_count, 3)

    def test_language_guard_checks_text_only_including_title_and_teaser(self):
        value = copy.deepcopy(self.story['levels']['alef'])
        value['title'] = words('WhatsApp בבית')
        self.assertEqual(hebrew_field_errors(value, 'test'), [])
        for field in ('title', 'teaser'):
            broken = copy.deepcopy(value)
            broken[field] = words('Русский текст')
            self.assertTrue(hebrew_field_errors(broken, 'test'))

    def test_repeated_teaser_and_mixed_marks_across_units(self):
        teaser = words('רינה ואחותה בוחרות שולחן בבית קפה, כדי שהעגלה לא תחסום את המעבר.')
        first = copy.deepcopy(teaser)
        teaser.extend(words('רינה ואחותה בוחרות שולחן בבית קפה כדי שהעגלה לא תחסום את המעבר'))
        teaser.append(lexical_unit('。.', 'separator'))
        paragraph = [lexical_unit('הן מכילות חלב.', 'expression'), lexical_unit('.', 'separator')]
        value = {'teaser': teaser, 'paragraphs': [paragraph, words('הוא חושב...')]}
        batch = [{'levels': {'alef': value}}]
        normalize_punctuation(batch)
        self.assertEqual(teaser, first)
        self.assertEqual(units_text(paragraph), 'הן מכילות חלב.')
        self.assertEqual(units_text(value['paragraphs'][1]), 'הוא חושב...')
        self.assertEqual(normalize_punctuation(batch), 0)

    def test_targeted_rewrites_detect_switches_but_allow_explicit_time_cues(self):
        seed = {'id': 'library', 'type': 'dialog'}
        adaptation = adaptation_payload(seed['id'], valid_dialog_levels())
        level = adaptation['levels']['alef']
        level['teaser'] = words('הם נראים כמעט אותו.')
        turns = level['paragraphs']
        turns[4] = words('נועה: אביא את הספרים מחר.')
        turns[6] = words('נועה: הבאתי את הספרים.')
        errors = _adaptation_content_errors([seed], [adaptation], self.levels)
        self.assertTrue(any('promised delivery' in e for e in errors))
        self.assertTrue(any('incomplete comparison' in e for e in errors))
        turns[6] = words('נועה: חזרתי. הבאתי את הספרים.')
        level['teaser'] = words('הם נראים כמעט אותו הדבר.')
        self.assertEqual(_adaptation_content_errors([seed], [adaptation], self.levels), [])
        turns[5] = words('דני: אביא את הספרים.')
        self.assertTrue(any('check roles' in e for e in _adaptation_content_errors([seed], [adaptation], self.levels)))
        turns[4] = words('נועה: יש לי ספרים בספרדית.')
        turns[5] = words('דני: תביאי את השאר בשקית קטנה.')
        turns[6] = words('נועה: הבאתי אותם היום.')
        self.assertTrue(any('promised delivery' in e for e in _adaptation_content_errors([seed], [adaptation], self.levels)))

    def test_wording_checks_preserve_usable_non_dialogue_after_retries(self):
        adaptation = adaptation_payload(self.seed['id'], self.story['levels'])
        adaptation['levels']['alef']['teaser'] = words('מספר המיטות בבית החולים אמור להכפיל.')
        errors = _adaptation_content_errors([self.seed], [adaptation], self.levels)
        self.assertTrue(any('missing object' in e for e in errors))
        retry = {'repairs': [{'id': 'alef/teaser', 'units': words('מספר המיטות בבית החולים אמור להכפיל.')}]}
        call = Mock(side_effect=[{'adaptations': [adaptation]}, retry])
        result = self.adapt(call)
        self.assertEqual(call.call_count, 2)
        self.assertEqual(result['levels'], adaptation['levels'])

    def test_verb_repair_checks_meaning_even_when_spelling_is_correct(self):
        self.seed = verb_seed({'rank': 26, 'verb': 'לרצות', 'meaning': 'want'}, '2099-01-01')
        first = adaptation_payload(self.seed['id'], self.story['levels'])
        for value in first['levels'].values():
            value['paragraphs'] = [words('מותר לרצות קצת שקט.')]
        wrong = words('אני לא רוצה לרצות את כולם.')
        wrong[3]['translations'] = {'en': 'to please', 'ru': 'угождать'}
        first['levels']['alefPlus']['paragraphs'] = [wrong]
        replacement = words('מותר לרצות קצת שקט. אני יוצאת למרפסת.')
        replacement[1]['translations'] = {'en': 'to want', 'ru': 'хотеть'}
        call = Mock(side_effect=[{'adaptations': [first]},
            {'repairs': [{'id': 'alefPlus/paragraphs/0', 'units': replacement}]}])
        result = self.adapt(call)
        self.assertEqual(call.call_count, 2)
        self.assertIn('must mean want', call.call_args_list[1].args[2])
        self.assertEqual(result['levels']['alefPlus']['paragraphs'], [replacement])
        self.assertEqual(result['levels']['alef'], first['levels']['alef'])

    def test_join_conjunction_preserves_both_glosses_and_leaves_letter_names(self):
        prefix = lexical_unit('ו')
        prefix['translations'] = {'en': 'and', 'ru': 'и'}
        day = lexical_unit('ביום חמישי', 'expression')
        day['translations'] = {'en': 'on Thursday', 'ru': 'в четверг'}
        space = lexical_unit(' ', 'separator')
        units = [lexical_unit('שלישי'), lexical_unit(',', 'separator'), space, prefix, space, day]
        self.assertEqual(join_conjunctions(units), 1)
        self.assertEqual(units_text(units), 'שלישי, וביום חמישי')
        self.assertEqual(units[-1]['translations'], {'en': 'and on Thursday', 'ru': 'и в четверг'})
        self.assertEqual(join_conjunctions(units), 0)
        self.assertEqual(join_conjunctions(words('האות ו מופיעה כאן.')), 0)

    def test_question_repeats_an_expressed_preference(self):
        turns = ['דנה: חשוב לי רק ששאר המשמרות יישארו כמו שהן.',
                 'אמיר: ברור. שאר המשמרות בלוח מתאימות לך כמו שהן?',
                 'דנה: כן, הן מתאימות לי. צריך לשנות רק את משמרות הבוקר.']
        targets = {}
        dialogue_errors(turns, 'bet', targets=targets)
        self.assertEqual(list(targets), ['paragraphs/1', 'paragraphs/2'])
        turns[1] = 'אמיר: סגור. באיזו שעה את יכולה להתחיל ביום שלישי?'
        turns[2] = 'דנה: בשמונה, אחרי שאני לוקחת את הילדים לבית הספר.'
        self.assertEqual(dialogue_errors(turns, 'bet'), [])

    def test_dialogue_repair_uses_full_context_and_only_replaces_the_flagged_turn(self):
        self.seed['type'] = 'dialog'
        self.seed['everydayMeta']['dialogSpeakers'] = ['נועה', 'דני']
        first = adaptation_payload(self.seed['id'], valid_dialog_levels())
        turns = first['levels']['alef']['paragraphs']
        turns[0] = words('נועה: אפשר לשים בה שקדים וקשיו?')
        turns[5] = words('דני: כן. איזה אגוזים תרצי?')
        replacement = words('דני: כמה מכל סוג?')
        repair = {'repairs': [{'id': 'alef/paragraphs/5', 'units': replacement}]}
        call = Mock(side_effect=[{'adaptations': [first]}, repair])
        result = self.adapt(call)
        self.assertEqual(call.call_count, 2)
        request = json.loads(call.call_args_list[1].args[2])
        self.assertEqual([target['id'] for target in request['targets']], ['alef/paragraphs/5'])
        self.assertEqual(request['fullText']['paragraphs/0'], units_text(turns[0]))
        self.assertEqual(request['fullText']['paragraphs/6'], units_text(turns[6]))
        self.assertFalse(call.call_args_list[1].kwargs['use_web_search'])
        self.assertEqual(call.call_args_list[1].kwargs['reasoning_effort'], 'high')
        expected = copy.deepcopy(first['levels'])
        expected['alef']['paragraphs'][5] = replacement
        self.assertEqual(result['levels'], expected)

    def test_invalid_dialogue_repair_keeps_original_within_attempt_limit(self):
        self.seed['type'] = 'dialog'
        self.seed['everydayMeta']['dialogSpeakers'] = ['נועה', 'דני']
        first = adaptation_payload(self.seed['id'], valid_dialog_levels())
        turns = first['levels']['alef']['paragraphs']
        turns[4] = words('נועה: יש מקום לשבת בלי להפריע לאנשים שעוברים.')
        turns[5] = words('דני: המעבר נשאר פתוח?')
        wrong_speaker = {'repairs': [{'id': 'alef/paragraphs/5', 'units': words('נועה: יופי.')}]}
        new_error = {'repairs': [{'id': 'alef/paragraphs/5', 'units': words('דני: דני קיבל פתק.')}]}
        call = Mock(side_effect=[{'adaptations': [first]}, wrong_speaker, new_error])
        result = self.adapt(call)
        self.assertEqual(call.call_count, 3)
        self.assertEqual(result['levels'], first['levels'])

    def test_pattern_comparison_uses_recent_metadata_across_formats(self):
        pattern = {'goal': 'Return a lost item', 'interaction': 'Check the name on the tag',
                   'outcome': 'Leave it with the owner', 'relationship': 'neighbors'}
        self.seed['everydayMeta']['storyPattern'] = pattern
        recent = [{'storyId': 'short-item', 'storyPattern': {**pattern, 'relationship': 'friends'}}]
        errors, rejected = _duplicate_findings([self.seed], None, recent)
        self.assertEqual(rejected, {0})
        self.assertIn('duplicate story pattern', errors[0])
        recent[0]['storyPattern']['outcome'] = 'Find out it is a present'
        self.assertEqual(_duplicate_findings([self.seed], None, recent), ([], set()))

    def test_repeated_punctuation_is_cleaned_without_changing_words_or_ellipses(self):
        value = {'title': words('מנוחה'), 'teaser': words('אני נח..'),
                 'paragraphs': [words('הוא יושב.. הוא נח?? הוא חושב... הוא קם…')],
                 }
        original_translations = copy.deepcopy(value['paragraphs'][0][0]['translations'])
        normalize_punctuation([{'levels': {'alef': value}}])
        self.assertEqual(units_text(value['teaser']), 'אני נח.')
        self.assertEqual(units_text(value['paragraphs'][0]), 'הוא יושב. הוא נח? הוא חושב... הוא קם…')
        self.assertEqual(value['paragraphs'][0][0]['translations'], original_translations)

    def test_repair_is_atomic_and_preserves_exact_text(self):
        self.story['levels']['alef']['teaser'] = [lexical_unit('אני הולך הביתה.')]
        groups = affected_groups(self.story)
        before = copy.deepcopy(self.story)
        repair = {'repairs': [{'id': groups[0]['id'], 'units': words(groups[0]['text'])}]}
        repaired, errors = apply_repairs(self.story, groups, repair, ['ru', 'en'])
        self.assertEqual(errors, [])
        self.assertEqual(units_text(repaired['levels']['alef']['teaser']), 'אני הולך הביתה.')
        self.assertEqual(self.story, before)
        repair['repairs'][0]['units'] = words('אני הולך לחנות.')
        self.assertIsNone(apply_repairs(self.story, groups, repair, ['ru', 'en'])[0])
        repair['repairs'] *= 2
        self.assertIsNone(apply_repairs(self.story, groups, repair, ['ru', 'en'])[0])

    def test_level_retry_retains_successes_and_requests_only_failed_level(self):
        first = adaptation_payload(self.seed['id'], self.story['levels'])
        for group in [first['levels']['alef']['title'], first['levels']['alef']['teaser'], *first['levels']['alef']['paragraphs']]:
            for unit in group:
                unit['translations']['ru'] = ''
        second = adaptation_payload(self.seed['id'], {'alef': self.story['levels']['alef']})
        call = Mock(side_effect=[{'adaptations': [first]}, {'adaptations': [second]}])
        result = self.adapt(call)
        self.assertIsNotNone(result)
        self.assertEqual(result['levels']['bet'], first['levels']['bet'])
        level_schema = call.call_args_list[1].args[3]['properties']['adaptations']['items']['properties']['levels']
        self.assertEqual(level_schema['required'], ['alef'])
        self.assertNotIn('"id": "bet"', call.call_args_list[1].args[2])
        self.assertEqual(call.call_count, 2)

    def test_missing_level_is_retried_without_replacing_successes(self):
        first = adaptation_payload(self.seed['id'], {key: val for key, val in self.story['levels'].items() if key != 'alef'})
        second = adaptation_payload(self.seed['id'], {'alef': self.story['levels']['alef']})
        self.assertIsNotNone(self.adapt(Mock(side_effect=[{'adaptations': [first]}, {'adaptations': [second]}])))
        # Unexpected levels must not overwrite retained output.
        second['levels']['bet'] = copy.deepcopy(self.story['levels']['bet'])
        self.assertIsNone(self.adapt(Mock(side_effect=[{'adaptations': [first]}, {'adaptations': [second]}])))

    def test_annotation_repair_only_sends_failed_groups_and_has_one_attempt(self):
        first = adaptation_payload(self.seed['id'], self.story['levels'])
        first['levels']['alef']['teaser'] = [lexical_unit('אני הולך הביתה.')]
        repair = {'repairs': [{'id': 'alef/teaser', 'units': words('אני הולך הביתה.')}]}
        call = Mock(side_effect=[{'adaptations': [first]}, repair])
        result = self.adapt(call)
        self.assertIsNotNone(result)
        self.assertEqual(result['levels']['bet'], first['levels']['bet'])
        request = json.loads(call.call_args_list[1].args[2])
        self.assertEqual([g['id'] for g in request['groups']], ['alef/teaser'])
        self.assertEqual(set(request['contextByLevel']), {'alef'})
        self.assertFalse(call.call_args_list[1].kwargs['use_web_search'])
        self.assertEqual(call.call_args_list[1].kwargs['reasoning_effort'], 'high')
        for failed in ({'repairs': []}, RuntimeError('unavailable')):
            call = Mock(side_effect=[{'adaptations': [first]}, failed])
            retained = self.adapt(call)
            self.assertIsNotNone(retained)
            self.assertEqual(retained["levels"], first["levels"])
            self.assertEqual(call.call_count, 2)

    def test_unknown_speakers_and_labeled_narration_are_rejected(self):
        seed = {'id': 'dialog-test', 'type': 'dialog', 'everydayMeta': {'dialogSpeakers': ['נועה', 'דני']}}
        adaptation = adaptation_payload(seed['id'], valid_dialog_levels())
        adaptation['levels']['alef']['paragraphs'][0] = words('נועה: נועה קיבלה פתק.')
        errors = _adaptation_content_errors([seed], [adaptation], self.levels)
        self.assertTrue(any('narrated DIALOG turn 1' in e for e in errors))
        adaptation['levels']['alef']['paragraphs'][0] = words('יעל: אני כאן.')
        self.assertTrue(any('planned names' in e for e in _adaptation_content_errors([seed], [adaptation], self.levels)))

    def test_usable_dialogue_is_retained_after_bounded_style_retries(self):
        self.seed['type'] = 'dialog'
        self.seed['everydayMeta']['dialogSpeakers'] = ['נועה', 'דני']
        adaptation = adaptation_payload(self.seed['id'], valid_dialog_levels())
        for level in adaptation['levels'].values():
            level['paragraphs'][0] = words('נועה: נועה קיבלה פתק.')
        call = Mock(return_value={'adaptations': [adaptation]})
        retained = self.adapt(call)
        self.assertIsNotNone(retained)
        self.assertEqual(retained["levels"], adaptation["levels"])
        self.assertEqual(call.call_count, 3)

    def test_style_warning_does_not_discard_successful_annotation_repair(self):
        self.seed['type'] = 'dialog'
        self.seed['everydayMeta']['dialogSpeakers'] = ['נועה', 'דני']
        adaptation = adaptation_payload(self.seed['id'], valid_dialog_levels())
        for level in adaptation['levels'].values():
            level['paragraphs'][0] = words('נועה: נועה קיבלה פתק.')
        adaptation['levels']['alef']['teaser'] = [lexical_unit('אני הולך הביתה.')]
        repair = {'repairs': [{'id': 'alef/teaser', 'units': words('אני הולך הביתה.')}]}
        call = Mock(side_effect=[{'adaptations': [adaptation]} for _ in range(3)] + [repair])
        retained = self.adapt(call)
        self.assertIsNotNone(retained)
        self.assertGreater(len(retained['levels']['alef']['teaser']), 1)
        self.assertEqual(units_text(retained['levels']['alef']['paragraphs'][0]), 'נועה: נועה קיבלה פתק.')

    def test_patterns_and_short_briefs_survive_history_and_append_context(self):
        pattern = dict(goal='Share a task', relationship='Two siblings', interaction='Cooperate', outcome='Finish together')
        self.story['everydayMeta']['storyPattern'] = pattern
        page = _shorts_page([self.story], '2099-01-01', [l['id'] for l in self.levels], ['ru', 'en'])
        history = _updated_history({'items': []}, [page], '2099-01-01')
        self.assertEqual(history['items'][0]['storyPattern'], pattern)
        self.assertEqual(_recent_history(history, date(2099, 1, 2), 7)[0]['brief'], self.story['brief'])
        record = _existing_exclusions({'stories': [page]})['stories'][0]
        self.assertEqual(record['storyPattern'], pattern)
        self.assertEqual(record['brief'], self.story['brief'])
        self.assertEqual(_compact_story_record(self.story)['storyPattern'], pattern)
        with tempfile.TemporaryDirectory() as folder:
            Path(folder, '2099-01-01.json').write_text(json.dumps({'stories': [page]}))
            self.assertEqual(_recent_issue_context(Path(folder), date(2099, 1, 2), 7)[0]['stories'][0]['storyPattern'], pattern)
        self.assertEqual(affected_groups(page), [])
        issue = {'schemaVersion': 1, 'date': '2099-01-01', 'availableLevels': list(self.story['levels']), 'translationLocales': ['ru', 'en'], 'stories': [self.story]}
        self.assertEqual(validate_issue(issue, self.site, self.levels), [])
        self.story['everydayMeta']['storyPattern']['goal'] = ''
        self.assertTrue(any('storyPattern' in e for e in validate_issue(issue, self.site, self.levels)))
        self.story['everydayMeta'].pop('storyPattern')
        self.assertEqual(validate_issue(issue, self.site, self.levels), [])
