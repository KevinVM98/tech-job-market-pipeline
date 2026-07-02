from __future__ import annotations

from pathlib import Path

from ingestion.clients.arbeitnow import fetch_arbeitnow_jobs
from ingestion.clients.remoteok import fetch_remoteok_jobs
from ingestion.loaders.jsonl import write_jsonl
from ingestion.loaders.local_json import build_bronze_path, generate_run_id, write_json
from ingestion.normalization.arbeitnow import normalize_arbeitnow_jobs
from ingestion.normalization.remoteok import normalize_remoteok_jobs


def build_normalized_path(source: str, run_id: str) -> Path:
    return Path("data/normalized") / f"source={source}" / f"run_id={run_id}" / "jobs.jsonl"


def ingest_source(
    source: str,
    payload: dict,
    normalized_records: list[dict],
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

    print(f"{source} ingestion completed.")
    print(f"Raw records fetched: {payload['records_count']}")
    print(f"Normalized records written: {len(normalized_records)}")
    print(f"Bronze file written to: {bronze_path}")
    print(f"Normalized file written to: {normalized_path}")
    print("-" * 80)


def main() -> None:
    run_id = generate_run_id()

    print("Starting job market ingestion.")
    print(f"Run ID: {run_id}")
    print("-" * 80)

    remoteok_payload = fetch_remoteok_jobs()
    remoteok_normalized = normalize_remoteok_jobs(remoteok_payload["records"])

    ingest_source(
        source="remoteok",
        payload=remoteok_payload,
        normalized_records=remoteok_normalized,
        run_id=run_id,
    )

    arbeitnow_payload = fetch_arbeitnow_jobs()
    arbeitnow_normalized = normalize_arbeitnow_jobs(arbeitnow_payload["records"])

    ingest_source(
        source="arbeitnow",
        payload=arbeitnow_payload,
        normalized_records=arbeitnow_normalized,
        run_id=run_id,
    )

    print("Job market ingestion completed.")


if __name__ == "__main__":
    main()