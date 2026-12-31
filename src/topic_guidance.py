"""Rotate optional topic suggestions for the existing planning requests."""
from collections import Counter
from dataclasses import dataclass
from datetime import date
from random import Random


@dataclass(frozen=True)
class ScenarioTopic:
    group: str
    domain: str
    formats: tuple[str, ...]
    text: str


class ScenarioTopicRotation:
    def __init__(
        self,
        groups: dict,
        target: date,
        ranked_domains: dict[str, list[str]],
        existing_story_ids: tuple[str, ...] = (),
    ) -> None:
        self.domain_pool = {
            domain: pool for pool, domains in ranked_domains.items() for domain in domains
        }
        self.domain_rank = {
            domain: rank for domains in ranked_domains.values() for rank, domain in enumerate(domains)
        }
        self.domain_offers: Counter[str] = Counter()
        self.group_offers: Counter[str] = Counter()
        ordered_groups = list(groups.items())
        seed = f"{target}:{existing_story_ids}"
        Random(seed).shuffle(ordered_groups)
        self.available: list[ScenarioTopic] = []
        for name, group in ordered_groups:
            # A calendar offset repeats the same starter every len(topics) days.
            topics = list(group["topics"])
            Random(f"{seed}:{name}").shuffle(topics)
            self.available.extend(
                ScenarioTopic(name, group["domain"], tuple(group["formats"]), text)
                for text in topics
            )

    def guidance(self, slots: list[str], used_domains: set[str]) -> str:
        lines = []
        for index, story_format in enumerate(slots, 1):
            eligible_formats = ("everyday", "dialog") if story_format == "full story" else (story_format,)
            options: list[ScenarioTopic] = []
            option_pools = set()
            option_domains = set()
            for _ in range(3):
                candidates = (
                    topic for topic in self.available
                    if any(value in topic.formats for value in eligible_formats)
                )
                topic = min(
                    candidates,
                    key=lambda item: (
                        item.domain in option_domains,
                        item.domain in used_domains,
                        self.domain_pool.get(item.domain) in option_pools,
                        self.domain_offers[item.domain],
                        self.group_offers[item.group],
                        self.domain_rank.get(item.domain, 0),
                    ),
                    default=None,
                )
                if topic is None:
                    break
                self.available.remove(topic)
                self.domain_offers[topic.domain] += 1
                self.group_offers[topic.group] += 1
                option_domains.add(topic.domain)
                option_pools.add(self.domain_pool.get(topic.domain))
                options.append(topic)
            if options:
                alternatives = " | ".join(f"[{option.domain}] {option.text}" for option in options)
                lines.append(f"- {story_format.upper()} {index}: {alternatives}")
        if not lines:
            return ""
        return (
            "OPTIONAL SCENARIO STARTERS\n"
            "Each numbered line is one slot. Choose one activity from that line for the indicated format. "
            "Keep the chosen activity and its domain together. Do not fill two slots from the same line. "
            "If every option on a line repeats a recent plot, conflicts with a selected story or cannot support "
            "the format, choose a fresh practical goal and action for that slot. "
            "Give concrete, fresh activities priority over pool balance. Vary what people need to say "
            "or do across the batch. For SHORTS, use only one exchange "
            "or action and its immediate result. Return the usual brief and metadata for the actual scenario.\n"
            + "\n".join(lines)
        )


def history_search_guidance(
    catalog: dict,
    target: date,
    remaining: int,
    attempt: int,
    worldwide_fallback: bool,
) -> str:
    if not remaining:
        return ""
    scope = "diaspora" if worldwide_fallback else "israel"
    groups = [questions for questions in catalog.get(scope, {}).values() if questions]
    Random(f"{target}:{scope}").shuffle(groups)
    # Reserve four positions per pass so a smaller retry still gets fresh questions.
    per_pass = 4
    limit = min(per_pass, remaining + 1)
    focus = []
    if not worldwide_fallback:
        focus_groups = [
            (name, entries) for name, entries in catalog.get("israel_focus", {}).items() if entries
        ]
        first_group = target.toordinal() + 2 * attempt
        for offset in range(min((limit + 1) // 2, len(focus_groups))):
            name, entries = focus_groups[(first_group + offset) % len(focus_groups)]
            focus.append(Random(f"{target}:{name}").choice(entries))
    start = 0 if worldwide_fallback else attempt * per_pass
    questions = list(focus)
    if groups:
        for index in range(start, start + limit - len(focus)):
            cycle, group = divmod(index, len(groups))
            entries = groups[group]
            questions.append(entries[(target.toordinal() + cycle) % len(entries)])
    if not questions:
        return ""
    priority = f"Explore the first {len(focus)} of these early in the search. " if focus else ""
    return (
        "OPTIONAL HISTORY SEARCH QUESTIONS\n"
        f"{priority}Use these questions to vary HISTORY discovery queries within this pass's geographic scope. "
        "A documented anniversary near the issue date can suggest a lead, such as a founding, opening, "
        "first release, or broadcast. Verify the original event date and give stronger subjects priority "
        "wherever they fall on the calendar. "
        "Choose the named subject, place, and period from the evidence you find. Follow other promising "
        "leads when they offer a better documented and more distinctive story.\n- " + "\n- ".join(questions)
    )
