from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from uuid import uuid4


def generate_run_id() -> str:
    """Generate a unique run id for each ingestion execution."""

    timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    short_uuid = str(uuid4())[:8]

    return f"{timestamp}_{short_uuid}"


def build_bronze_path(
    source: str,
    run_id: str,
    base_path: str = "data/bronze",
    ingest_date: str | None = None,
) -> Path:
    """Build a partitioned local bronze path."""

    date_value = ingest_date or datetime.now(timezone.utc).date().isoformat()

    return (
        Path(base_path)
        / f"source={source}"
        / f"ingest_date={date_value}"
        / f"run_id={run_id}"
        / "jobs.json"
    )


def write_json(payload: dict[str, Any], output_path: Path) -> Path:
    """Write JSON payload to disk."""

    output_path.parent.mkdir(parents=True, exist_ok=True)

    with output_path.open("w", encoding="utf-8") as file:
        json.dump(payload, file, ensure_ascii=False, indent=2)

    return output_path