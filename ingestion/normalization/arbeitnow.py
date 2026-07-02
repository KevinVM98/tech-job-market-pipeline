from __future__ import annotations

from typing import Any

from ingestion.normalization.common import (
    build_job_id,
    clean_html,
    make_hash,
    normalize_tags,
    normalize_text,
    parse_unix_timestamp,
    utc_now_iso,
)


def normalize_remote_type(value: Any) -> str | None:
    """Normalize Arbeitnow remote field."""

    if value is True:
        return "remote"

    if value is False:
        return "onsite_or_hybrid"

    return None


def normalize_arbeitnow_job(job: dict[str, Any]) -> dict[str, Any]:
    """Normalize a single Arbeitnow job into the unified schema."""

    source = "arbeitnow"

    source_job_id = normalize_text(job.get("slug"))
    title = normalize_text(job.get("title"))
    company = normalize_text(job.get("company_name"))
    location_text = normalize_text(job.get("location"))
    description = clean_html(job.get("description"))
    tags = normalize_tags(job.get("tags"))
    canonical_url = normalize_text(job.get("url"))

    created_at_source = parse_unix_timestamp(job.get("created_at"))

    remote_type = normalize_remote_type(job.get("remote"))

    job_id = build_job_id(
        source=source,
        source_job_id=source_job_id,
        canonical_url=canonical_url,
    )

    content_hash = make_hash(
        title,
        company,
        location_text,
        description,
        tags,
        canonical_url,
    )

    return {
        "source": source,
        "source_job_id": source_job_id,
        "job_id": job_id,
        "title": title,
        "company": company,
        "location_text": location_text,
        "remote_type": remote_type,
        "description": description,
        "tags": tags,
        "canonical_url": canonical_url,
        "created_at_source": created_at_source,
        "ingested_at": utc_now_iso(),
        "content_hash": content_hash,
    }


def normalize_arbeitnow_jobs(jobs: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Normalize a list of Arbeitnow jobs."""

    return [normalize_arbeitnow_job(job) for job in jobs]