from ingestion.reporting.skill_report import (
    build_markdown_report,
    get_top_categories,
    get_top_skills,
)


def test_get_top_skills_orders_by_jobs_count():
    records = [
        {
            "skill_name": "SQL",
            "skill_category": "Language",
            "jobs_count": 5,
        },
        {
            "skill_name": "Python",
            "skill_category": "Language",
            "jobs_count": 10,
        },
    ]

    result = get_top_skills(records)

    assert result[0]["skill_name"] == "Python"
    assert result[1]["skill_name"] == "SQL"


def test_get_top_categories_aggregates_jobs_count():
    records = [
        {
            "skill_name": "Python",
            "skill_category": "Language",
            "jobs_count": 10,
        },
        {
            "skill_name": "SQL",
            "skill_category": "Language",
            "jobs_count": 5,
        },
        {
            "skill_name": "AWS",
            "skill_category": "Cloud",
            "jobs_count": 7,
        },
    ]

    result = get_top_categories(records)

    assert result[0]["skill_category"] == "Language"
    assert result[0]["jobs_count"] == 15
    assert result[1]["skill_category"] == "Cloud"
    assert result[1]["jobs_count"] == 7


def test_build_markdown_report_contains_top_skill():
    gold_outputs = {
        "gold_daily_job_volume": [
            {
                "snapshot_date": "2026-07-02",
                "source": "remoteok",
                "jobs_count": 2,
            }
        ],
        "gold_daily_skill_demand": [
            {
                "snapshot_date": "2026-07-02",
                "skill_name": "Python",
                "skill_category": "Language",
                "jobs_count": 1,
                "total_jobs": 2,
                "pct_of_jobs": 0.5,
                "sources_count": 1,
            }
        ],
        "gold_daily_skill_demand_by_source": [
            {
                "snapshot_date": "2026-07-02",
                "source": "remoteok",
                "skill_name": "Python",
                "skill_category": "Language",
                "jobs_count": 1,
            }
        ],
    }

    report = build_markdown_report(
        run_id="test_run",
        gold_outputs=gold_outputs,
    )

    assert "# Tech Job Market Intelligence Report" in report
    assert "Python" in report
    assert "50.00%" in report