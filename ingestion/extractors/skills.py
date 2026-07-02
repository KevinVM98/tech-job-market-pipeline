from __future__ import annotations

import csv
import re
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Any

from ingestion.normalization.common import utc_now_iso

DEFAULT_SKILLS_DICTIONARY_PATH = Path("dbt/seeds/skills_dictionary.csv")


@dataclass(frozen=True)
class SkillDefinition:
    skill_name: str
    category: str
    synonyms: tuple[str, ...]


def load_skill_dictionary(
    path: Path = DEFAULT_SKILLS_DICTIONARY_PATH,
) -> list[SkillDefinition]:
    """Load active skills from the skills dictionary CSV."""

    skills: list[SkillDefinition] = []

    with path.open("r", encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)

        for row in reader:
            is_active = row.get("is_active", "").strip().lower() == "true"

            if not is_active:
                continue

            skill_name = row["skill_name"].strip()
            category = row["category"].strip()

            raw_synonyms = row.get("synonyms", "")
            synonyms = tuple(
                synonym.strip().lower()
                for synonym in raw_synonyms.split("|")
                if synonym.strip()
            )

            if skill_name.lower() not in synonyms:
                synonyms = (skill_name.lower(), *synonyms)

            skills.append(
                SkillDefinition(
                    skill_name=skill_name,
                    category=category,
                    synonyms=synonyms,
                )
            )

    return skills


def build_skill_pattern(synonym: str) -> re.Pattern[str]:
    """
    Build a regex pattern for a skill synonym.

    The custom boundaries avoid matching:
    - SQL inside NoSQL
    - S3 inside CSS3
    - Git inside digital

    Normal punctuation such as commas, periods and parentheses should still work.
    """

    escaped = re.escape(synonym.lower())

    return re.compile(
        rf"(?<![a-zA-Z0-9+#]){escaped}(?![a-zA-Z0-9+#])",
        flags=re.IGNORECASE,
    )


def find_matched_synonym(text: str | None, skill: SkillDefinition) -> str | None:
    """Return the first matched synonym for a skill, if present."""

    if not text:
        return None

    normalized_text = str(text).lower()

    for synonym in sorted(skill.synonyms, key=len, reverse=True):
        pattern = build_skill_pattern(synonym)

        if pattern.search(normalized_text):
            return synonym

    return None


def get_snapshot_date(job: dict[str, Any]) -> str:
    """Get snapshot date from ingested_at, falling back to today's date."""

    ingested_at = job.get("ingested_at")

    if isinstance(ingested_at, str) and len(ingested_at) >= 10:
        return ingested_at[:10]

    return date.today().isoformat()


def get_search_fields(job: dict[str, Any]) -> list[tuple[str, str | None]]:
    """Return fields used for skill matching."""

    tags = job.get("tags")

    if isinstance(tags, list):
        tags_text = " ".join(str(tag) for tag in tags)
    else:
        tags_text = str(tags) if tags else None

    return [
        ("title", job.get("title")),
        ("tags", tags_text),
        ("description", job.get("description")),
    ]


def extract_skills_from_job(
    job: dict[str, Any],
    skills: list[SkillDefinition],
) -> list[dict[str, Any]]:
    """
    Extract skills from one normalized job.

    One skill is emitted at most once per job.
    """

    mentions: list[dict[str, Any]] = []
    search_fields = get_search_fields(job)
    snapshot_date = get_snapshot_date(job)

    for skill in skills:
        for field_name, field_value in search_fields:
            matched_synonym = find_matched_synonym(field_value, skill)

            if not matched_synonym:
                continue

            mentions.append(
                {
                    "job_id": job.get("job_id"),
                    "source": job.get("source"),
                    "skill_name": skill.skill_name,
                    "skill_category": skill.category,
                    "matched_synonym": matched_synonym,
                    "matched_field": field_name,
                    "snapshot_date": snapshot_date,
                    "detected_at": utc_now_iso(),
                }
            )

            break

    return mentions


def extract_skill_mentions_for_jobs(
    jobs: list[dict[str, Any]],
    skills: list[SkillDefinition],
) -> list[dict[str, Any]]:
    """Extract skill mentions from multiple normalized jobs."""

    mentions: list[dict[str, Any]] = []

    for job in jobs:
        mentions.extend(extract_skills_from_job(job, skills))

    return mentions