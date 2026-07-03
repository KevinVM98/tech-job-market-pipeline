from __future__ import annotations

from pathlib import Path
from typing import Any

from ingestion.analytics.gold import build_gold_outputs
from ingestion.clients.arbeitnow import fetch_arbeitnow_jobs
from ingestion.clients.remoteok import fetch_remoteok_jobs
from ingestion.extractors.skills import extract_skill_mentions_for_jobs, load_skill_dictionary
from ingestion.loaders.csv_writer import write_csv
from ingestion.loaders.jsonl import write_jsonl
from ingestion.loaders.local_json import build_bronze_path, generate_run_id, write_json
from ingestion.loaders.postgres import get_connection, load_pipeline_outputs
from ingestion.normalization.arbeitnow import normalize_arbeitnow_jobs
from ingestion.normalization.common import utc_now_iso
from ingestion.normalization.remoteok import normalize_remoteok_jobs
from ingestion.reporting.skill_report import build_markdown_report, write_markdown_report


def build_normalized_path(source: str, run_id: str) -> Path:
    return Path("data/normalized") / f"source={source}" / f"run_id={run_id}" / "jobs.jsonl"


def build_skill_mentions_path(source: str, run_id: str) -> Path:
    return (
        Path("data/skill_mentions")
        / f"source={source}"
        / f"run_id={run_id}"
        / "job_skill_mentions.jsonl"
    )


def build_gold_path(table_name: str, run_id: str) -> Path:
    return Path("data/gold") / f"run_id={run_id}" / f"{table_name}.jsonl"


def build_report_path(run_id: str) -> Path:
    return Path("reports/generated") / f"run_id={run_id}" / "latest_skill_report.md"


def build_report_csv_path(table_name: str, run_id: str) -> Path:
    return Path("reports/generated") / f"run_id={run_id}" / f"{table_name}.csv"


def build_ingestion_run_record(
    run_id: str,
    source: str,
    started_at: str,
    finished_at: str,
    records_fetched: int,
    records_normalized: int,
    skill_mentions_count: int,
    status: str = "success",
    error_message: str | None = None,
) -> dict[str, Any]:
    return {
        "run_id": run_id,
        "source": source,
        "status": status,
        "started_at": started_at,
        "finished_at": finished_at,
        "records_fetched": records_fetched,
        "records_normalized": records_normalized,
        "skill_mentions_count": skill_mentions_count,
        "error_message": error_message,
    }


def ingest_source(
    source: str,
    payload: dict[str, Any],
    normalized_records: list[dict[str, Any]],
    skill_mentions: list[dict[str, Any]],
    run_id: str,
) -> None:
    bronze_path = build_bronze_path(
        source=source,
        run_id=run_id,
    )

    write_json(
        payload=payload,
        output_path=bronze_path,
    )

    normalized_path = build_normalized_path(
        source=source,
        run_id=run_id,
    )

    write_jsonl(
        records=normalized_records,
        output_path=normalized_path,
    )

    skill_mentions_path = build_skill_mentions_path(
        source=source,
        run_id=run_id,
    )

    write_jsonl(
        records=skill_mentions,
        output_path=skill_mentions_path,
    )

    print(f"{source} ingestion completed.")
    print(f"Raw records fetched: {payload['records_count']}")
    print(f"Normalized records written: {len(normalized_records)}")
    print(f"Skill mentions written: {len(skill_mentions)}")
    print(f"Bronze file written to: {bronze_path}")
    print(f"Normalized file written to: {normalized_path}")
    print(f"Skill mentions file written to: {skill_mentions_path}")
    print("-" * 80)


def write_gold_outputs(
    jobs: list[dict[str, Any]],
    skill_mentions: list[dict[str, Any]],
    run_id: str,
) -> dict[str, list[dict[str, Any]]]:
    gold_outputs = build_gold_outputs(
        jobs=jobs,
        skill_mentions=skill_mentions,
    )

    for table_name, records in gold_outputs.items():
        jsonl_output_path = build_gold_path(
            table_name=table_name,
            run_id=run_id,
        )

        write_jsonl(
            records=records,
            output_path=jsonl_output_path,
        )

        csv_output_path = build_report_csv_path(
            table_name=table_name,
            run_id=run_id,
        )

        write_csv(
            records=records,
            output_path=csv_output_path,
        )

        print(f"{table_name} written.")
        print(f"JSONL records written: {len(records)}")
        print(f"JSONL output path: {jsonl_output_path}")
        print(f"CSV output path: {csv_output_path}")
        print("-" * 80)

    return gold_outputs


def load_outputs_to_postgres(
    normalized_jobs: list[dict[str, Any]],
    skill_mentions: list[dict[str, Any]],
    gold_outputs: dict[str, list[dict[str, Any]]],
    ingestion_runs: list[dict[str, Any]],
    run_id: str,
) -> None:
    with get_connection() as connection:
        load_counts = load_pipeline_outputs(
            connection=connection,
            normalized_jobs=normalized_jobs,
            skill_mentions=skill_mentions,
            gold_outputs=gold_outputs,
            ingestion_runs=ingestion_runs,
            run_id=run_id,
        )

    print("Postgres load completed.")
    for table_name, rows_loaded in load_counts.items():
        print(f"{table_name}: {rows_loaded} rows loaded")
    print("-" * 80)


def main() -> None:
    run_id = generate_run_id()
    skills = load_skill_dictionary()

    all_normalized_jobs: list[dict[str, Any]] = []
    all_skill_mentions: list[dict[str, Any]] = []
    ingestion_run_records: list[dict[str, Any]] = []

    print("Starting job market ingestion.")
    print(f"Run ID: {run_id}")
    print(f"Skills loaded: {len(skills)}")
    print("-" * 80)

    remoteok_started_at = utc_now_iso()
    remoteok_payload = fetch_remoteok_jobs()
    remoteok_normalized = normalize_remoteok_jobs(remoteok_payload["records"])
    remoteok_skill_mentions = extract_skill_mentions_for_jobs(
        jobs=remoteok_normalized,
        skills=skills,
    )
    remoteok_finished_at = utc_now_iso()

    ingest_source(
        source="remoteok",
        payload=remoteok_payload,
        normalized_records=remoteok_normalized,
        skill_mentions=remoteok_skill_mentions,
        run_id=run_id,
    )

    ingestion_run_records.append(
        build_ingestion_run_record(
            run_id=run_id,
            source="remoteok",
            started_at=remoteok_started_at,
            finished_at=remoteok_finished_at,
            records_fetched=remoteok_payload["records_count"],
            records_normalized=len(remoteok_normalized),
            skill_mentions_count=len(remoteok_skill_mentions),
        )
    )

    all_normalized_jobs.extend(remoteok_normalized)
    all_skill_mentions.extend(remoteok_skill_mentions)

    arbeitnow_started_at = utc_now_iso()
    arbeitnow_payload = fetch_arbeitnow_jobs()
    arbeitnow_normalized = normalize_arbeitnow_jobs(arbeitnow_payload["records"])
    arbeitnow_skill_mentions = extract_skill_mentions_for_jobs(
        jobs=arbeitnow_normalized,
        skills=skills,
    )
    arbeitnow_finished_at = utc_now_iso()

    ingest_source(
        source="arbeitnow",
        payload=arbeitnow_payload,
        normalized_records=arbeitnow_normalized,
        skill_mentions=arbeitnow_skill_mentions,
        run_id=run_id,
    )

    ingestion_run_records.append(
        build_ingestion_run_record(
            run_id=run_id,
            source="arbeitnow",
            started_at=arbeitnow_started_at,
            finished_at=arbeitnow_finished_at,
            records_fetched=arbeitnow_payload["records_count"],
            records_normalized=len(arbeitnow_normalized),
            skill_mentions_count=len(arbeitnow_skill_mentions),
        )
    )

    all_normalized_jobs.extend(arbeitnow_normalized)
    all_skill_mentions.extend(arbeitnow_skill_mentions)

    gold_outputs = write_gold_outputs(
        jobs=all_normalized_jobs,
        skill_mentions=all_skill_mentions,
        run_id=run_id,
    )

    report_content = build_markdown_report(
        run_id=run_id,
        gold_outputs=gold_outputs,
    )

    report_path = build_report_path(run_id)

    write_markdown_report(
        content=report_content,
        output_path=report_path,
    )

    print("Markdown report written.")
    print(f"Report path: {report_path}")
    print("-" * 80)

    load_outputs_to_postgres(
        normalized_jobs=all_normalized_jobs,
        skill_mentions=all_skill_mentions,
        gold_outputs=gold_outputs,
        ingestion_runs=ingestion_run_records,
        run_id=run_id,
    )

    print("Job market ingestion completed.")


if __name__ == "__main__":
    main()