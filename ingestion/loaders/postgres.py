from __future__ import annotations

import os
from typing import Any

import psycopg
from dotenv import load_dotenv
from psycopg import Connection
from psycopg.types.json import Jsonb


def get_connection() -> Connection:
    """Create a Postgres connection using environment variables."""

    load_dotenv()

    return psycopg.connect(
        host=os.getenv("POSTGRES_HOST", "localhost"),
        port=os.getenv("POSTGRES_PORT", "5433"),
        dbname=os.getenv("POSTGRES_DB", "job_market"),
        user=os.getenv("POSTGRES_USER", "job_market_user"),
        password=os.getenv("POSTGRES_PASSWORD", "job_market_password"),
        autocommit=True,
    )


def init_schema(connection: Connection) -> None:
    """Create the initial Postgres schema and tables."""

    statements = [
        """
        CREATE SCHEMA IF NOT EXISTS job_market;
        """,
        """
        CREATE TABLE IF NOT EXISTS job_market.ingestion_runs (
            run_id TEXT NOT NULL,
            source TEXT NOT NULL,
            status TEXT NOT NULL,
            started_at TIMESTAMPTZ NOT NULL,
            finished_at TIMESTAMPTZ,
            records_fetched INTEGER NOT NULL DEFAULT 0,
            records_normalized INTEGER NOT NULL DEFAULT 0,
            skill_mentions_count INTEGER NOT NULL DEFAULT 0,
            error_message TEXT,
            loaded_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
            PRIMARY KEY (run_id, source)
        );
        """,
        """
        CREATE TABLE IF NOT EXISTS job_market.normalized_jobs (
            job_id TEXT NOT NULL,
            source TEXT NOT NULL,
            source_job_id TEXT,
            title TEXT,
            company TEXT,
            location_text TEXT,
            remote_type TEXT,
            description TEXT,
            tags JSONB NOT NULL DEFAULT '[]'::jsonb,
            canonical_url TEXT,
            created_at_source TEXT,
            ingested_at TEXT,
            content_hash TEXT,
            run_id TEXT NOT NULL,
            loaded_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
            PRIMARY KEY (job_id, run_id)
        );
        """,
        """
        CREATE TABLE IF NOT EXISTS job_market.job_skill_mentions (
            job_id TEXT NOT NULL,
            source TEXT NOT NULL,
            skill_name TEXT NOT NULL,
            skill_category TEXT NOT NULL,
            matched_synonym TEXT,
            matched_field TEXT,
            snapshot_date DATE NOT NULL,
            detected_at TEXT,
            run_id TEXT NOT NULL,
            loaded_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
            PRIMARY KEY (job_id, source, skill_name, snapshot_date, run_id)
        );
        """,
        """
        CREATE TABLE IF NOT EXISTS job_market.gold_daily_job_volume (
            snapshot_date DATE NOT NULL,
            source TEXT NOT NULL,
            jobs_count INTEGER NOT NULL,
            run_id TEXT NOT NULL,
            loaded_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
            PRIMARY KEY (snapshot_date, source, run_id)
        );
        """,
        """
        CREATE TABLE IF NOT EXISTS job_market.gold_daily_skill_demand (
            snapshot_date DATE NOT NULL,
            skill_name TEXT NOT NULL,
            skill_category TEXT NOT NULL,
            jobs_count INTEGER NOT NULL,
            total_jobs INTEGER NOT NULL,
            pct_of_jobs NUMERIC(10, 4) NOT NULL,
            sources_count INTEGER NOT NULL,
            run_id TEXT NOT NULL,
            loaded_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
            PRIMARY KEY (snapshot_date, skill_name, run_id)
        );
        """,
        """
        CREATE TABLE IF NOT EXISTS job_market.gold_daily_skill_demand_by_source (
            snapshot_date DATE NOT NULL,
            source TEXT NOT NULL,
            skill_name TEXT NOT NULL,
            skill_category TEXT NOT NULL,
            jobs_count INTEGER NOT NULL,
            run_id TEXT NOT NULL,
            loaded_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
            PRIMARY KEY (snapshot_date, source, skill_name, run_id)
        );
        """,
    ]

    with connection.cursor() as cursor:
        for statement in statements:
            cursor.execute(statement)


def check_connection(connection: Connection) -> str:
    """Return the current Postgres version."""

    with connection.cursor() as cursor:
        cursor.execute("SELECT version();")
        result = cursor.fetchone()

    if result is None:
        return "Postgres connection worked, but no version was returned."

    return str(result[0])


def load_ingestion_runs(
    connection: Connection,
    records: list[dict[str, Any]],
) -> int:
    """Load ingestion run metadata into Postgres."""

    if not records:
        return 0

    rows = [
        (
            record.get("run_id"),
            record.get("source"),
            record.get("status"),
            record.get("started_at"),
            record.get("finished_at"),
            record.get("records_fetched", 0),
            record.get("records_normalized", 0),
            record.get("skill_mentions_count", 0),
            record.get("error_message"),
        )
        for record in records
    ]

    statement = """
        INSERT INTO job_market.ingestion_runs (
            run_id,
            source,
            status,
            started_at,
            finished_at,
            records_fetched,
            records_normalized,
            skill_mentions_count,
            error_message
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        ON CONFLICT (run_id, source)
        DO UPDATE SET
            status = EXCLUDED.status,
            finished_at = EXCLUDED.finished_at,
            records_fetched = EXCLUDED.records_fetched,
            records_normalized = EXCLUDED.records_normalized,
            skill_mentions_count = EXCLUDED.skill_mentions_count,
            error_message = EXCLUDED.error_message;
    """

    with connection.cursor() as cursor:
        cursor.executemany(statement, rows)

    return len(rows)


def load_normalized_jobs(
    connection: Connection,
    records: list[dict[str, Any]],
    run_id: str,
) -> int:
    """Load normalized jobs into Postgres."""

    if not records:
        return 0

    rows = [
        (
            record.get("job_id"),
            record.get("source"),
            record.get("source_job_id"),
            record.get("title"),
            record.get("company"),
            record.get("location_text"),
            record.get("remote_type"),
            record.get("description"),
            Jsonb(record.get("tags") or []),
            record.get("canonical_url"),
            record.get("created_at_source"),
            record.get("ingested_at"),
            record.get("content_hash"),
            run_id,
        )
        for record in records
    ]

    statement = """
        INSERT INTO job_market.normalized_jobs (
            job_id,
            source,
            source_job_id,
            title,
            company,
            location_text,
            remote_type,
            description,
            tags,
            canonical_url,
            created_at_source,
            ingested_at,
            content_hash,
            run_id
        )
        VALUES (
            %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s
        )
        ON CONFLICT (job_id, run_id)
        DO UPDATE SET
            title = EXCLUDED.title,
            company = EXCLUDED.company,
            location_text = EXCLUDED.location_text,
            remote_type = EXCLUDED.remote_type,
            description = EXCLUDED.description,
            tags = EXCLUDED.tags,
            canonical_url = EXCLUDED.canonical_url,
            created_at_source = EXCLUDED.created_at_source,
            ingested_at = EXCLUDED.ingested_at,
            content_hash = EXCLUDED.content_hash;
    """

    with connection.cursor() as cursor:
        cursor.executemany(statement, rows)

    return len(rows)


def load_skill_mentions(
    connection: Connection,
    records: list[dict[str, Any]],
    run_id: str,
) -> int:
    """Load job skill mentions into Postgres."""

    if not records:
        return 0

    rows = [
        (
            record.get("job_id"),
            record.get("source"),
            record.get("skill_name"),
            record.get("skill_category"),
            record.get("matched_synonym"),
            record.get("matched_field"),
            record.get("snapshot_date"),
            record.get("detected_at"),
            run_id,
        )
        for record in records
    ]

    statement = """
        INSERT INTO job_market.job_skill_mentions (
            job_id,
            source,
            skill_name,
            skill_category,
            matched_synonym,
            matched_field,
            snapshot_date,
            detected_at,
            run_id
        )
        VALUES (
            %s, %s, %s, %s, %s, %s, %s, %s, %s
        )
        ON CONFLICT (job_id, source, skill_name, snapshot_date, run_id)
        DO UPDATE SET
            matched_synonym = EXCLUDED.matched_synonym,
            matched_field = EXCLUDED.matched_field,
            detected_at = EXCLUDED.detected_at;
    """

    with connection.cursor() as cursor:
        cursor.executemany(statement, rows)

    return len(rows)


def load_gold_daily_job_volume(
    connection: Connection,
    records: list[dict[str, Any]],
    run_id: str,
) -> int:
    """Load daily job volume gold records."""

    if not records:
        return 0

    rows = [
        (
            record.get("snapshot_date"),
            record.get("source"),
            record.get("jobs_count"),
            run_id,
        )
        for record in records
    ]

    statement = """
        INSERT INTO job_market.gold_daily_job_volume (
            snapshot_date,
            source,
            jobs_count,
            run_id
        )
        VALUES (%s, %s, %s, %s)
        ON CONFLICT (snapshot_date, source, run_id)
        DO UPDATE SET
            jobs_count = EXCLUDED.jobs_count;
    """

    with connection.cursor() as cursor:
        cursor.executemany(statement, rows)

    return len(rows)


def load_gold_daily_skill_demand(
    connection: Connection,
    records: list[dict[str, Any]],
    run_id: str,
) -> int:
    """Load daily skill demand gold records."""

    if not records:
        return 0

    rows = [
        (
            record.get("snapshot_date"),
            record.get("skill_name"),
            record.get("skill_category"),
            record.get("jobs_count"),
            record.get("total_jobs"),
            record.get("pct_of_jobs"),
            record.get("sources_count"),
            run_id,
        )
        for record in records
    ]

    statement = """
        INSERT INTO job_market.gold_daily_skill_demand (
            snapshot_date,
            skill_name,
            skill_category,
            jobs_count,
            total_jobs,
            pct_of_jobs,
            sources_count,
            run_id
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        ON CONFLICT (snapshot_date, skill_name, run_id)
        DO UPDATE SET
            skill_category = EXCLUDED.skill_category,
            jobs_count = EXCLUDED.jobs_count,
            total_jobs = EXCLUDED.total_jobs,
            pct_of_jobs = EXCLUDED.pct_of_jobs,
            sources_count = EXCLUDED.sources_count;
    """

    with connection.cursor() as cursor:
        cursor.executemany(statement, rows)

    return len(rows)


def load_gold_daily_skill_demand_by_source(
    connection: Connection,
    records: list[dict[str, Any]],
    run_id: str,
) -> int:
    """Load daily skill demand by source gold records."""

    if not records:
        return 0

    rows = [
        (
            record.get("snapshot_date"),
            record.get("source"),
            record.get("skill_name"),
            record.get("skill_category"),
            record.get("jobs_count"),
            run_id,
        )
        for record in records
    ]

    statement = """
        INSERT INTO job_market.gold_daily_skill_demand_by_source (
            snapshot_date,
            source,
            skill_name,
            skill_category,
            jobs_count,
            run_id
        )
        VALUES (%s, %s, %s, %s, %s, %s)
        ON CONFLICT (snapshot_date, source, skill_name, run_id)
        DO UPDATE SET
            skill_category = EXCLUDED.skill_category,
            jobs_count = EXCLUDED.jobs_count;
    """

    with connection.cursor() as cursor:
        cursor.executemany(statement, rows)

    return len(rows)


def load_pipeline_outputs(
    connection: Connection,
    normalized_jobs: list[dict[str, Any]],
    skill_mentions: list[dict[str, Any]],
    gold_outputs: dict[str, list[dict[str, Any]]],
    ingestion_runs: list[dict[str, Any]],
    run_id: str,
) -> dict[str, int]:
    """Load all pipeline outputs into Postgres."""

    init_schema(connection)

    return {
        "ingestion_runs": load_ingestion_runs(
            connection=connection,
            records=ingestion_runs,
        ),
        "normalized_jobs": load_normalized_jobs(
            connection=connection,
            records=normalized_jobs,
            run_id=run_id,
        ),
        "job_skill_mentions": load_skill_mentions(
            connection=connection,
            records=skill_mentions,
            run_id=run_id,
        ),
        "gold_daily_job_volume": load_gold_daily_job_volume(
            connection=connection,
            records=gold_outputs["gold_daily_job_volume"],
            run_id=run_id,
        ),
        "gold_daily_skill_demand": load_gold_daily_skill_demand(
            connection=connection,
            records=gold_outputs["gold_daily_skill_demand"],
            run_id=run_id,
        ),
        "gold_daily_skill_demand_by_source": load_gold_daily_skill_demand_by_source(
            connection=connection,
            records=gold_outputs["gold_daily_skill_demand_by_source"],
            run_id=run_id,
        ),
    }