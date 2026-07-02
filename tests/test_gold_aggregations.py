from ingestion.analytics.gold import (
    aggregate_daily_job_volume,
    aggregate_daily_skill_demand,
    aggregate_daily_skill_demand_by_source,
)


def test_aggregate_daily_job_volume_counts_unique_jobs_by_source():
    jobs = [
        {
            "job_id": "job_1",
            "source": "remoteok",
            "ingested_at": "2026-07-02T10:00:00+00:00",
        },
        {
            "job_id": "job_2",
            "source": "remoteok",
            "ingested_at": "2026-07-02T10:00:00+00:00",
        },
        {
            "job_id": "job_3",
            "source": "arbeitnow",
            "ingested_at": "2026-07-02T10:00:00+00:00",
        },
    ]

    result = aggregate_daily_job_volume(jobs)

    assert result == [
        {
            "snapshot_date": "2026-07-02",
            "source": "arbeitnow",
            "jobs_count": 1,
        },
        {
            "snapshot_date": "2026-07-02",
            "source": "remoteok",
            "jobs_count": 2,
        },
    ]


def test_aggregate_daily_skill_demand_deduplicates_skill_per_job():
    jobs = [
        {
            "job_id": "job_1",
            "source": "remoteok",
            "ingested_at": "2026-07-02T10:00:00+00:00",
        },
        {
            "job_id": "job_2",
            "source": "remoteok",
            "ingested_at": "2026-07-02T10:00:00+00:00",
        },
        {
            "job_id": "job_3",
            "source": "arbeitnow",
            "ingested_at": "2026-07-02T10:00:00+00:00",
        },
    ]

    skill_mentions = [
        {
            "job_id": "job_1",
            "source": "remoteok",
            "skill_name": "Python",
            "skill_category": "Language",
            "snapshot_date": "2026-07-02",
        },
        {
            "job_id": "job_1",
            "source": "remoteok",
            "skill_name": "Python",
            "skill_category": "Language",
            "snapshot_date": "2026-07-02",
        },
        {
            "job_id": "job_2",
            "source": "remoteok",
            "skill_name": "Python",
            "skill_category": "Language",
            "snapshot_date": "2026-07-02",
        },
        {
            "job_id": "job_3",
            "source": "arbeitnow",
            "skill_name": "SQL",
            "skill_category": "Language",
            "snapshot_date": "2026-07-02",
        },
    ]

    result = aggregate_daily_skill_demand(
        jobs=jobs,
        skill_mentions=skill_mentions,
    )

    python_record = next(item for item in result if item["skill_name"] == "Python")
    sql_record = next(item for item in result if item["skill_name"] == "SQL")

    assert python_record["jobs_count"] == 2
    assert python_record["total_jobs"] == 3
    assert python_record["pct_of_jobs"] == 0.6667
    assert python_record["sources_count"] == 1

    assert sql_record["jobs_count"] == 1
    assert sql_record["total_jobs"] == 3
    assert sql_record["pct_of_jobs"] == 0.3333
    assert sql_record["sources_count"] == 1


def test_aggregate_daily_skill_demand_by_source():
    skill_mentions = [
        {
            "job_id": "job_1",
            "source": "remoteok",
            "skill_name": "Python",
            "skill_category": "Language",
            "snapshot_date": "2026-07-02",
        },
        {
            "job_id": "job_2",
            "source": "remoteok",
            "skill_name": "Python",
            "skill_category": "Language",
            "snapshot_date": "2026-07-02",
        },
        {
            "job_id": "job_3",
            "source": "arbeitnow",
            "skill_name": "Python",
            "skill_category": "Language",
            "snapshot_date": "2026-07-02",
        },
    ]

    result = aggregate_daily_skill_demand_by_source(skill_mentions)

    arbeitnow_record = next(item for item in result if item["source"] == "arbeitnow")
    remoteok_record = next(item for item in result if item["source"] == "remoteok")

    assert arbeitnow_record["skill_name"] == "Python"
    assert arbeitnow_record["jobs_count"] == 1

    assert remoteok_record["skill_name"] == "Python"
    assert remoteok_record["jobs_count"] == 2