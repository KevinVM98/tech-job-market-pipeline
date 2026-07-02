from ingestion.extractors.skills import SkillDefinition, extract_skills_from_job


def test_extracts_skills_from_description():
    job = {
        "job_id": "job_1",
        "source": "remoteok",
        "title": "Data Engineer",
        "tags": [],
        "description": "We use Python, Apache Airflow, dbt and Snowflake.",
        "ingested_at": "2026-07-02T10:00:00+00:00",
    }

    skills = [
        SkillDefinition("Python", "Language", ("python",)),
        SkillDefinition("Airflow", "Orchestration", ("apache airflow", "airflow")),
        SkillDefinition("dbt", "Transformation", ("dbt", "data build tool")),
        SkillDefinition("Snowflake", "Warehouse", ("snowflake",)),
    ]

    result = extract_skills_from_job(job, skills)

    skill_names = {item["skill_name"] for item in result}

    assert skill_names == {"Python", "Airflow", "dbt", "Snowflake"}


def test_deduplicates_skill_per_job():
    job = {
        "job_id": "job_1",
        "source": "remoteok",
        "title": "Python Data Engineer",
        "tags": ["python"],
        "description": "Python Python Python required.",
        "ingested_at": "2026-07-02T10:00:00+00:00",
    }

    skills = [
        SkillDefinition("Python", "Language", ("python",)),
    ]

    result = extract_skills_from_job(job, skills)

    assert len(result) == 1
    assert result[0]["skill_name"] == "Python"
    assert result[0]["matched_field"] == "title"


def test_detects_skill_from_tags():
    job = {
        "job_id": "job_1",
        "source": "arbeitnow",
        "title": "Backend Engineer",
        "tags": ["docker", "kubernetes"],
        "description": "Build backend services.",
        "ingested_at": "2026-07-02T10:00:00+00:00",
    }

    skills = [
        SkillDefinition("Docker", "DevOps", ("docker",)),
        SkillDefinition("Kubernetes", "DevOps", ("kubernetes", "k8s")),
    ]

    result = extract_skills_from_job(job, skills)

    skill_names = {item["skill_name"] for item in result}

    assert skill_names == {"Docker", "Kubernetes"}


def test_does_not_match_sql_inside_nosql():
    job = {
        "job_id": "job_1",
        "source": "remoteok",
        "title": "Database Engineer",
        "tags": [],
        "description": "Experience with NoSQL databases is required.",
        "ingested_at": "2026-07-02T10:00:00+00:00",
    }

    skills = [
        SkillDefinition("SQL", "Language", ("sql",)),
    ]

    result = extract_skills_from_job(job, skills)

    assert result == []


def test_snapshot_date_comes_from_ingested_at():
    job = {
        "job_id": "job_1",
        "source": "remoteok",
        "title": "Analytics Engineer",
        "tags": [],
        "description": "dbt required.",
        "ingested_at": "2026-07-02T10:00:00+00:00",
    }

    skills = [
        SkillDefinition("dbt", "Transformation", ("dbt",)),
    ]

    result = extract_skills_from_job(job, skills)

    assert result[0]["snapshot_date"] == "2026-07-02"