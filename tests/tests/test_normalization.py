from ingestion.normalization.arbeitnow import normalize_arbeitnow_job
from ingestion.normalization.remoteok import normalize_remoteok_job


def test_normalize_remoteok_job():
    raw_job = {
        "id": "123",
        "position": "Data Engineer",
        "company": "Example Co",
        "location": "Worldwide",
        "description": "<p>Python and Airflow required.</p>",
        "tags": ["python", "airflow"],
        "url": "https://remoteok.com/remote-jobs/123",
        "epoch": 1710000000,
    }

    result = normalize_remoteok_job(raw_job)

    assert result["source"] == "remoteok"
    assert result["source_job_id"] == "123"
    assert result["title"] == "Data Engineer"
    assert result["company"] == "Example Co"
    assert result["location_text"] == "Worldwide"
    assert result["remote_type"] == "remote"
    assert result["description"] == "Python and Airflow required."
    assert result["tags"] == ["python", "airflow"]
    assert result["canonical_url"] == "https://remoteok.com/remote-jobs/123"
    assert result["job_id"] is not None
    assert result["content_hash"] is not None


def test_normalize_arbeitnow_job():
    raw_job = {
        "slug": "data-engineer-example",
        "title": "Data Engineer",
        "company_name": "Example GmbH",
        "location": "Berlin",
        "description": "<div>SQL and dbt required.</div>",
        "tags": ["sql", "dbt"],
        "url": "https://www.arbeitnow.com/jobs/data-engineer-example",
        "created_at": 1710000000,
        "remote": True,
    }

    result = normalize_arbeitnow_job(raw_job)

    assert result["source"] == "arbeitnow"
    assert result["source_job_id"] == "data-engineer-example"
    assert result["title"] == "Data Engineer"
    assert result["company"] == "Example GmbH"
    assert result["location_text"] == "Berlin"
    assert result["remote_type"] == "remote"
    assert result["description"] == "SQL and dbt required."
    assert result["tags"] == ["sql", "dbt"]
    assert result["canonical_url"] == "https://www.arbeitnow.com/jobs/data-engineer-example"
    assert result["job_id"] is not None
    assert result["content_hash"] is not None