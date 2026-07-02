from __future__ import annotations

from collections import Counter
from pathlib import Path
from typing import Any


def get_total_jobs(job_volume_records: list[dict[str, Any]]) -> int:
    """Calculate total jobs from job volume records."""

    return sum(int(record.get("jobs_count", 0)) for record in job_volume_records)


def get_top_skills(
    skill_demand_records: list[dict[str, Any]],
    limit: int = 15,
) -> list[dict[str, Any]]:
    """Return top skills ordered by jobs_count."""

    return sorted(
        skill_demand_records,
        key=lambda item: (-int(item["jobs_count"]), item["skill_name"]),
    )[:limit]


def get_top_categories(
    skill_demand_records: list[dict[str, Any]],
    limit: int = 10,
) -> list[dict[str, Any]]:
    """Aggregate top skill categories by jobs_count."""

    counter: Counter[str] = Counter()

    for record in skill_demand_records:
        category = record.get("skill_category")

        if not category:
            continue

        counter[str(category)] += int(record.get("jobs_count", 0))

    return [
        {
            "skill_category": category,
            "jobs_count": jobs_count,
        }
        for category, jobs_count in counter.most_common(limit)
    ]


def format_pct(value: Any) -> str:
    """Format decimal percentage value."""

    try:
        return f"{float(value) * 100:.2f}%"
    except (TypeError, ValueError):
        return "0.00%"


def build_markdown_report(
    run_id: str,
    gold_outputs: dict[str, list[dict[str, Any]]],
) -> str:
    """Build a Markdown report from gold outputs."""

    job_volume = gold_outputs.get("gold_daily_job_volume", [])
    skill_demand = gold_outputs.get("gold_daily_skill_demand", [])
    skill_by_source = gold_outputs.get("gold_daily_skill_demand_by_source", [])

    total_jobs = get_total_jobs(job_volume)
    top_skills = get_top_skills(skill_demand)
    top_categories = get_top_categories(skill_demand)

    lines: list[str] = []

    lines.append("# Tech Job Market Intelligence Report")
    lines.append("")
    lines.append(f"**Run ID:** `{run_id}`")
    lines.append("")
    lines.append("## Summary")
    lines.append("")
    lines.append(f"- Total unique jobs analyzed: **{total_jobs}**")
    lines.append(f"- Skill demand records: **{len(skill_demand)}**")
    lines.append(f"- Skill demand by source records: **{len(skill_by_source)}**")
    lines.append("")

    lines.append("## Job Volume by Source")
    lines.append("")
    lines.append("| Snapshot Date | Source | Jobs Count |")
    lines.append("|---|---:|---:|")

    for record in job_volume:
        lines.append(
            "| "
            f"{record['snapshot_date']} | "
            f"{record['source']} | "
            f"{record['jobs_count']} |"
        )

    lines.append("")
    lines.append("## Top Skills")
    lines.append("")
    lines.append("| Rank | Skill | Category | Jobs Count | Total Jobs | % of Jobs | Sources |")
    lines.append("|---:|---|---|---:|---:|---:|---:|")

    for index, record in enumerate(top_skills, start=1):
        lines.append(
            "| "
            f"{index} | "
            f"{record['skill_name']} | "
            f"{record['skill_category']} | "
            f"{record['jobs_count']} | "
            f"{record['total_jobs']} | "
            f"{format_pct(record['pct_of_jobs'])} | "
            f"{record['sources_count']} |"
        )

    lines.append("")
    lines.append("## Top Skill Categories")
    lines.append("")
    lines.append("| Rank | Category | Jobs Count |")
    lines.append("|---:|---|---:|")

    for index, record in enumerate(top_categories, start=1):
        lines.append(
            "| "
            f"{index} | "
            f"{record['skill_category']} | "
            f"{record['jobs_count']} |"
        )

    lines.append("")
    lines.append("## Notes")
    lines.append("")
    lines.append(
        "- A skill is counted once per unique job per snapshot date, "
        "even if it appears multiple times in the same posting."
    )
    lines.append("- Skill detection uses a controlled dictionary with synonyms.")
    lines.append("- Raw data is preserved separately in the bronze layer.")

    return "\n".join(lines) + "\n"


def write_markdown_report(content: str, output_path: Path) -> Path:
    """Write Markdown report to disk."""

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(content, encoding="utf-8")

    return output_path