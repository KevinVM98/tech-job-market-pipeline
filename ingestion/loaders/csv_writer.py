from __future__ import annotations

import csv
from pathlib import Path
from typing import Any


def write_csv(records: list[dict[str, Any]], output_path: Path) -> Path:
    """Write records to a CSV file."""

    output_path.parent.mkdir(parents=True, exist_ok=True)

    if not records:
        output_path.write_text("", encoding="utf-8")
        return output_path

    fieldnames = list(records[0].keys())

    with output_path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(records)

    return output_path