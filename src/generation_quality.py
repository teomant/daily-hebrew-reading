"""Generation-only annotation checks and atomic, text-preserving repairs."""
from __future__ import annotations

import copy
import re
from typing import Any

from .common import units_need_space, units_text
from .validation import _validate_units

REPLIES = {"אין בעיה", "תודה רבה", "בוקר טוב", "יום טוב", "כל הכבוד", "בסדר גמור"}
LABEL = re.compile(r"^[\u0590-\u05ff׳״'\" -]{1,30}:\s*")
WORD = re.compile(r"[^\W_]+(?:[׳״'־-][^\W_]+)*", re.UNICODE)


def hebrew_field_errors(level: dict[str, Any], path: str) -> list[str]:
    """Catch Cyrillic leakage in new Hebrew text, without inspecting translations."""
    groups = [("title", level.get("title")), ("teaser", level.get("teaser"))]
    paragraphs = level.get("paragraphs")
    if isinstance(paragraphs, list):
        groups.extend((f"paragraphs[{i}]", units) for i, units in enumerate(paragraphs))
    return [f"{path}.{field}: Cyrillic text in Hebrew field; rewrite this field in Hebrew"
            for field, units in groups if isinstance(units, list)
            and any(isinstance(unit, dict) and isinstance(unit.get("text"), str)
                    and re.search(r"[\u0400-\u052f]", unit["text"]) for unit in units)]


def normalize_punctuation(adaptations: list[dict[str, Any]]) -> int:
    """Clean marks across lexical boundaries before freezing the visible text."""
    changes = 0

    def clean(text: str) -> str:
        text = re.sub(r"(?<!\.)\.{2}(?!\.)", ".", text)
        text = re.sub(r"([?!])\1+", r"\1", text)
        return re.sub(r"(?<!\.)\.([?!])|([?!])\.(?!\.)", lambda m: m[1] or m[2], text)

    for adaptation in adaptations:
        for level in adaptation.get("levels", {}).values():
            if not isinstance(level, dict):
                continue
            paragraphs = level.get("paragraphs")
            groups = [level.get("title"), level.get("teaser")]
            if isinstance(paragraphs, list):
                groups.extend(paragraphs)
            for units in groups:
                if not isinstance(units, list):
                    continue
                # A separate mark can duplicate punctuation attached to a word.
                merged = []
                for unit in units:
                    if not isinstance(unit, dict) or not isinstance(unit.get("text"), str):
                        merged.append(unit)
                        continue
                    original = unit["text"]
                    unit["text"] = original.replace("。", ".").replace("．", ".")
                    previous = merged[-1] if merged and isinstance(merged[-1], dict) else None
                    if (previous and unit.get("type") == "separator"
                            and re.fullmatch(r"[.!?]+", unit["text"])
                            and str(previous.get("text", "")).endswith((".", "!", "?"))):
                        previous["text"] += unit["text"]
                        changes += 1
                    else:
                        merged.append(unit)
                        changes += original != unit["text"]
                units[:] = merged
                for unit in units:
                    if isinstance(unit, dict) and isinstance(unit.get("text"), str):
                        cleaned = clean(unit["text"])
                        changes += cleaned != unit["text"]
                        unit["text"] = cleaned
            changes += _remove_repeated_teaser(level.get("teaser"))
    return changes


def _remove_repeated_teaser(units: Any) -> bool:
    """Keep the first annotated sentence if the second repeats it or its long suffix."""
    if not isinstance(units, list) or any(not isinstance(u, dict) for u in units):
        return False
    text = units_text(units).strip()
    sentences = re.split(r"(?<=[.!?])\s+", text)
    if len(sentences) != 2:
        return False
    first, second = (WORD.findall(s) for s in sentences)
    if not _repeated_sentence(first, second):
        return False
    for end in range(1, len(units)):
        if units_text(units[:end]).strip() == sentences[0]:
            del units[end:]
            while units and units[-1]["text"].isspace():
                units.pop()
            return True
    return False


def _repeated_sentence(first: list[str], second: list[str]) -> bool:
    return bool(second) and (first == second or len(second) >= 5 and first[-len(second):] == second)


def wording_errors(text: str, path: str, *, field: str) -> list[str]:
    """Narrow signals for a rewrite. Never guess the missing words or change facts."""
    errors = []
    if field == "title" and re.search(r"\b(?:משנת|בשנת|לפי|בגלל|כדי|של|בין)\s*[.!?…]?$", text.strip()):
        errors.append(f"{path}: unfinished title; complete the phrase or remove the dangling word")
    if field == "teaser":
        sentences = [WORD.findall(s) for s in re.split(r"[.!?]+", text) if WORD.search(s)]
        if len(sentences) == 2 and _repeated_sentence(*sentences):
            errors.append(f"{path}: repeated teaser; return one sentence once")
    if re.search(r"\b(?:נראים|נראות|נראה|נראית) (?:כמעט )?אותו(?=[.!?…]|$)", text):
        errors.append(f"{path}: incomplete comparison; use דומים or complete אותו הדבר")
    if re.search(r"\bמספר [^.!?]{1,45}\b(?:אמור|צפוי) להכפיל(?=[.!?…]|$)", text):
        errors.append(f"{path}: missing object after להכפיל; use לגדול פי שניים if supported")
    if re.search(r'[.!?…][״”"]\s*\.', text):
        errors.append(f"{path}: repeated punctuation around a closing quotation mark")
    return errors


def dialogue_errors(turns: list[str], path: str) -> list[str]:
    """Flag repeated information and unmarked reversals of a speaker's own plan."""
    errors = []
    seen = set()
    plans = {}
    commitments = {}
    requested_delivery = None
    for index, turn in enumerate(turns, 1):
        speaker, speech = turn.split(":", 1)
        for sentence in re.split(r"[.!?…]+", speech):
            words = WORD.findall(sentence)
            if len(words) >= 4 and tuple(words) in seen:
                errors.append(f"{path}: repeated sentence in turn {index}; give a new response")
            seen.add(tuple(words))
        if re.search(r"\b(?:למחרת|אחר כך|אחרי זה|כעבור|חזרתי|חזרנו|בפעם הבאה)\b", speech):
            plans.clear()
            commitments.clear()
            requested_delivery = None
        previous = plans.get(speaker)
        if requested_delivery and requested_delivery[0] != speaker:
            previous = previous or requested_delivery[1]
        completed = re.search(r"\b(?:הבאתי|הבאנו|הנה (?:השקית|התיק|הארגז))\b", speech)
        if previous and completed:
            errors.append(f"{path}: turns {previous} and {index} switch from a promised delivery "
                          "to a completed one; establish what is here now or mark the time change")
        if re.search(r"\b(?:תביאי|תביא|תביאו)\b", speech):
            requested_delivery = (speaker, index)
        if re.search(r"\b(?:אביא|נביא)\b", speech) and not completed:
            plans[speaker] = index
        # A second speaker claiming the very same action can signal a role swap.
        for action in re.findall(r"\b(א(?:כניס|שלח|שאיר|קח|ביא|חזיר|שלם|מסור) את [א-ת]{3,})\b", speech):
            if action in commitments and commitments[action] != speaker:
                errors.append(f"{path}: turn {index} changes who will perform {action}; check roles")
            commitments[action] = speaker
    return errors


def segmentation_errors(units: list[dict[str, Any]], *, title: bool = False, dialog: bool = False) -> list[str]:
    errors = []
    text = units_text(units)
    spans = []
    offset = 0
    for index, unit in enumerate(units):
        if index and units_need_space(units[index - 1], unit):
            offset += 1
        value = unit["text"]
        spans.append((offset, offset + len(value), unit))
        offset += len(value)
        if unit["type"] != "separator" and len(value.split()) > 4:
            errors.append("lexical unit exceeds four words")
    start = 0
    label = LABEL.match(text) if dialog else None
    if label:
        start = label.end()
    for boundary in re.finditer(r"[.!?…]+(?:[\"׳״')\]}]*)", text):
        end = boundary.start()
        owners = [unit for left, right, unit in spans
                  if unit["type"] != "separator" and WORD.search(text[max(left, start):min(right, end)])
                  and max(left, start) < min(right, end)]
        sentence = text[start:end].strip().strip('"׳״()[] ')
        if len(owners) == 1 and len(WORD.findall(sentence)) >= 2:
            unit = owners[0]
            name_only = unit["type"] == "properNoun" and len(unit["text"].split()) <= 4 and not re.search(r"[.!?…]", unit["text"].rstrip('.!?…'))
            if not name_only and sentence not in REPLIES:
                errors.append("complete sentence is one lexical unit")
        start = boundary.end()
    return list(dict.fromkeys(errors))


def affected_groups(story: dict[str, Any]) -> list[dict[str, Any]]:
    result = []
    for level_id, level in story["levels"].items():
        context = "\n".join(units_text(p) for p in level["paragraphs"])
        groups = [("title", level["title"]), ("teaser", level["teaser"])]
        groups.extend((f"paragraphs/{i}", units) for i, units in enumerate(level["paragraphs"]))
        for field, units in groups:
            errors = segmentation_errors(units, title=field == "title", dialog=story["type"] == "dialog" and field.startswith("paragraphs/"))
            if errors:
                result.append({"id": f"{level_id}/{field}", "level": level_id, "field": field,
                               "text": units_text(units), "context": context, "errors": errors})
    return result


def repair_schema(groups: list[dict[str, Any]], unit_schema: dict[str, Any]) -> dict[str, Any]:
    return {
        "type": "object", "properties": {"repairs": {
            "type": "array", "minItems": len(groups), "maxItems": len(groups),
            "items": {"type": "object", "properties": {
                "id": {"type": "string", "enum": [g["id"] for g in groups]},
                "units": {"type": "array", "items": unit_schema, "minItems": 1},
            }, "required": ["id", "units"], "additionalProperties": False},
        }}, "required": ["repairs"], "additionalProperties": False,
    }


def apply_repairs(story: dict[str, Any], groups: list[dict[str, Any]], payload: dict[str, Any], locales: list[str]) -> tuple[dict[str, Any] | None, list[str]]:
    repairs = payload.get("repairs") if isinstance(payload, dict) else None
    if not isinstance(repairs, list) or any(not isinstance(r, dict) for r in repairs):
        return None, ["expected repair records"]
    ids = [r.get("id") for r in repairs]
    expected = {g["id"] for g in groups}
    if any(not isinstance(key, str) for key in ids) or len(ids) != len(expected) or set(ids) != expected:
        return None, ["repair must return each requested group exactly once"]
    candidate = copy.deepcopy(story)
    originals = {g["id"]: g for g in groups}
    errors: list[str] = []
    for repair in repairs:
        group = originals[repair["id"]]
        units = repair.get("units")
        structural: list[str] = []
        _validate_units(units, group["id"], locales, structural)
        if structural:
            errors.extend(structural)
            continue
        if units_text(units) != group["text"]:
            errors.append(f"{group['id']}: repair changed frozen Hebrew")
        for unit in units:
            if unit["type"] == "separator" and any(c.isalpha() for c in unit["text"]):
                errors.append(f"{group['id']}: language-bearing separator")
        field = group["field"]
        level = candidate["levels"][group["level"]]
        if field.startswith("paragraphs/"):
            level["paragraphs"][int(field.split("/")[1])] = units
        else:
            level[field] = units
    if errors:
        return None, errors
    remaining = affected_groups(candidate)
    if remaining:
        return None, [f"{g['id']}: {'; '.join(g['errors'])}" for g in remaining]
    return candidate, []
