# Tech Job Market Intelligence Pipeline

A local end-to-end data engineering project that collects job postings from public job board APIs, extracts demanded technical skills, stores the data in PostgreSQL, models analytics tables with dbt, and orchestrates the pipeline with Apache Airflow.

The goal of this project is to analyze technology demand in the job market through daily snapshots of job postings.

## Project Overview

This pipeline collects job postings from RemoteOK and Arbeitnow.

Each pipeline execution creates a new `run_id` and stores a snapshot of the job market at that point in time. The project supports both latest-run analysis and historical daily trend analysis.

## Tech Stack

| Area | Technology |
|---|---|
| Language | Python |
| Database | PostgreSQL |
| Transformation | dbt |
| Orchestration | Apache Airflow |
| Containers | Docker, Docker Compose |
| Data formats | JSON, JSONL, CSV |
| Data exploration | pgAdmin, SQL |
| Version control | Git, GitHub |

## Main Features

- API ingestion with Python
- Raw data storage in local files
- Normalized job records
- Skill extraction using a controlled skills dictionary
- PostgreSQL loading
- dbt staging and marts models
- dbt data quality tests
- Apache Airflow orchestration
- Daily scheduled pipeline execution
- pgAdmin-compatible database exploration

## Architecture

RemoteOK API and Arbeitnow API are ingested by a Python pipeline. The pipeline stores raw, normalized, skill mention, and gold-level outputs locally and loads analytical tables into PostgreSQL. dbt is used to build staging and marts models, while Airflow orchestrates the full workflow.

## Airflow DAG

The Airflow DAG is named `job_market_daily_pipeline`.

It runs three main tasks:

1. `init_postgres`
2. `run_ingestion_pipeline`
3. `run_dbt_build`

The DAG is scheduled to run daily.

## Data Model

Main PostgreSQL schema: `job_market`

Main tables:

- `ingestion_runs`
- `normalized_jobs`
- `job_skill_mentions`
- `gold_daily_job_volume`
- `gold_daily_skill_demand`
- `gold_daily_skill_demand_by_source`

dbt staging schema: `dbt_staging`

dbt marts schema: `dbt_marts`

Main marts:

- `latest_successful_run`
- `latest_skill_demand`
- `latest_jobs`
- `daily_successful_runs`
- `daily_skill_demand_history`
- `daily_job_volume_history`
- `daily_skill_demand_by_source_history`

## Snapshot Strategy

Each pipeline execution creates a new `run_id`.

The same job can appear in multiple runs if it is still available in the source API. This is intentional because the project is designed around daily snapshots.

The project supports three levels of analysis:

- Full historical data by `run_id`
- Latest successful pipeline run
- One successful run per day for historical daily analysis

## Local Setup

Create and activate a virtual environment:

`python -m venv .venv`

`.\.venv\Scripts\Activate.ps1`

Install dependencies:

`pip install -r requirements.txt`

Start PostgreSQL:

`docker compose up -d`

Initialize the database:

`python -m scripts.init_postgres`

Run the pipeline manually:

`python -m ingestion.main`

Run dbt:

`cd dbt`

`dbt build --profiles-dir .`

`cd ..`

## Running with Airflow

Start Airflow:

`docker compose -f docker-compose.airflow.yml up -d`

Airflow UI:

`http://localhost:8081`

Default login:

- Username: `airflow`
- Password: `airflow`

## Exploring with pgAdmin

Connect pgAdmin using:

- Host: `localhost`
- Port: `5433`
- Database: `job_market`
- Username: `job_market_user`
- Password: `job_market_password`

Important schemas:

- `job_market`
- `dbt_staging`
- `dbt_marts`

## Example Queries

Latest successful run:

`SELECT * FROM dbt_marts.latest_successful_run;`

Top skills in the latest run:

`SELECT skill_name, skill_category, jobs_count, total_jobs, pct_of_jobs FROM dbt_marts.latest_skill_demand ORDER BY jobs_count DESC LIMIT 30;`

Daily skill demand history:

`SELECT run_date, skill_name, skill_category, jobs_count, total_jobs, pct_of_jobs FROM dbt_marts.daily_skill_demand_history ORDER BY run_date DESC, jobs_count DESC LIMIT 50;`

## Data Quality

The project uses dbt tests to validate important fields such as:

- Non-null `run_id`
- Non-null job identifiers
- Accepted source values
- Non-null skill names
- Non-null metric values
- Unique daily successful runs

## Future Improvements

Planned improvements:

- Add a dashboard with Power BI or Streamlit
- Add cloud deployment
- Store raw and processed data in S3
- Use Terraform for cloud infrastructure
- Add a cloud data warehouse such as Redshift, BigQuery, or Snowflake
- Add CI checks with GitHub Actions
- Add job lifecycle tracking with `first_seen_at`, `last_seen_at`, and `is_active`

Possible advanced extensions:

- PySpark processing for larger-scale transformations
- Kafka-based event simulation for streaming ingestion
- Kubernetes deployment for container orchestration

## Project Purpose

This project demonstrates practical data engineering skills:

- API ingestion
- Batch data pipeline design
- Data modeling
- SQL analytics
- PostgreSQL warehousing
- dbt transformations and tests
- Airflow orchestration
- Docker-based local development
- Historical snapshot design