from __future__ import annotations

from collections import Counter, defaultdict
from typing import Any


def get_snapshot_date_from_job(job: dict[str, Any]) -> str | None:
    """Get snapshot date from a normalized job."""

    ingested_at = job.get("ingested_at")

    if isinstance(ingested_at, str) and len(ingested_at) >= 10:
        return ingested_at[:10]

    return None


def aggregate_daily_job_volume(
    jobs: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """Aggregate number of unique jobs by snapshot date and source."""

    seen_jobs: set[tuple[str, str, str]] = set()

    for job in jobs:
        snapshot_date = get_snapshot_date_from_job(job)
        source = job.get("source")
        job_id = job.get("job_id")

        if not snapshot_date or not source or not job_id:
            continue

        seen_jobs.add((snapshot_date, source, job_id))

    counter: Counter[tuple[str, str]] = Counter()

    for snapshot_date, source, _job_id in seen_jobs:
        counter[(snapshot_date, source)] += 1

    records = [
        {
            "snapshot_date": snapshot_date,
            "source": source,
            "jobs_count": jobs_count,
        }
        for (snapshot_date, source), jobs_count in counter.items()
    ]

    return sorted(records, key=lambda item: (item["snapshot_date"], item["source"]))


def aggregate_daily_skill_demand(
    jobs: list[dict[str, Any]],
    skill_mentions: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """
    Aggregate daily skill demand.

    A skill counts once per unique job per day.
    """

    total_jobs_by_date: Counter[str] = Counter()
    seen_jobs_by_date: set[tuple[str, str]] = set()

    for job in jobs:
        snapshot_date = get_snapshot_date_from_job(job)
        job_id = job.get("job_id")

        if not snapshot_date or not job_id:
            continue

        seen_jobs_by_date.add((snapshot_date, job_id))

    for snapshot_date, _job_id in seen_jobs_by_date:
        total_jobs_by_date[snapshot_date] += 1

    deduped_mentions: set[tuple[str, str, str, str, str]] = set()

    for mention in skill_mentions:
        snapshot_date = mention.get("snapshot_date")
        job_id = mention.get("job_id")
        source = mention.get("source")
        skill_name = mention.get("skill_name")
        skill_category = mention.get("skill_category")

        if not snapshot_date or not job_id or not source or not skill_name or not skill_category:
            continue

        deduped_mentions.add(
            (
                snapshot_date,
                job_id,
                source,
                skill_name,
                skill_category,
            )
        )

    jobs_by_skill: Counter[tuple[str, str, str]] = Counter()
    sources_by_skill: dict[tuple[str, str, str], set[str]] = defaultdict(set)

    for snapshot_date, _job_id, source, skill_name, skill_category in deduped_mentions:
        key = (snapshot_date, skill_name, skill_category)
        jobs_by_skill[key] += 1
        sources_by_skill[key].add(source)

    records: list[dict[str, Any]] = []

    for (snapshot_date, skill_name, skill_category), jobs_count in jobs_by_skill.items():
        total_jobs = total_jobs_by_date.get(snapshot_date, 0)
        pct_of_jobs = round(jobs_count / total_jobs, 4) if total_jobs else 0

        records.append(
            {
                "snapshot_date": snapshot_date,
                "skill_name": skill_name,
                "skill_category": skill_category,
                "jobs_count": jobs_count,
                "total_jobs": total_jobs,
                "pct_of_jobs": pct_of_jobs,
                "sources_count": len(sources_by_skill[(snapshot_date, skill_name, skill_category)]),
            }
        )

    return sorted(
        records,
        key=lambda item: (
            item["snapshot_date"],
            -item["jobs_count"],
            item["skill_name"],
        ),
    )


def aggregate_daily_skill_demand_by_source(
    skill_mentions: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """
    Aggregate daily skill demand by source.

    A skill counts once per unique job per source per day.
    """

    deduped_mentions: set[tuple[str, str, str, str, str]] = set()

    for mention in skill_mentions:
        snapshot_date = mention.get("snapshot_date")
        job_id = mention.get("job_id")
        source = mention.get("source")
        skill_name = mention.get("skill_name")
        skill_category = mention.get("skill_category")

        if not snapshot_date or not job_id or not source or not skill_name or not skill_category:
            continue

        deduped_mentions.add(
            (
                snapshot_date,
                source,
                job_id,
                skill_name,
                skill_category,
            )
        )

    counter: Counter[tuple[str, str, str, str]] = Counter()

    for snapshot_date, source, _job_id, skill_name, skill_category in deduped_mentions:
        counter[(snapshot_date, source, skill_name, skill_category)] += 1

    records = [
        {
            "snapshot_date": snapshot_date,
            "source": source,
            "skill_name": skill_name,
            "skill_category": skill_category,
            "jobs_count": jobs_count,
        }
        for (snapshot_date, source, skill_name, skill_category), jobs_count in counter.items()
    ]

    return sorted(
        records,
        key=lambda item: (
            item["snapshot_date"],
            item["source"],
            -item["jobs_count"],
            item["skill_name"],
        ),
    )


def build_gold_outputs(
    jobs: list[dict[str, Any]],
    skill_mentions: list[dict[str, Any]],
) -> dict[str, list[dict[str, Any]]]:
    """Build all local gold output tables."""

    return {
        "gold_daily_job_volume": aggregate_daily_job_volume(jobs),
        "gold_daily_skill_demand": aggregate_daily_skill_demand(
            jobs=jobs,
            skill_mentions=skill_mentions,
        ),
        "gold_daily_skill_demand_by_source": aggregate_daily_skill_demand_by_source(
            skill_mentions=skill_mentions,
        ),
    }