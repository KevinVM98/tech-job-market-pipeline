from __future__ import annotations

from datetime import datetime

from airflow import DAG
from airflow.operators.bash import BashOperator


with DAG(
    dag_id="job_market_daily_pipeline",
    description="Run the Tech Job Market Intelligence pipeline and dbt build.",
    start_date=datetime(2026, 1, 1),
    schedule_interval="0 14 * * *",
    catchup=False,
    max_active_runs=1,
    tags=["data-engineering", "job-market", "dbt"],
) as dag:
    init_postgres = BashOperator(
        task_id="init_postgres",
        bash_command="cd /opt/airflow/project && python -m scripts.init_postgres",
    )

    run_ingestion_pipeline = BashOperator(
        task_id="run_ingestion_pipeline",
        bash_command="cd /opt/airflow/project && python -m ingestion.main",
    )

    run_dbt_build = BashOperator(
        task_id="run_dbt_build",
        bash_command="cd /opt/airflow/project/dbt && dbt build --profiles-dir .",
    )

    init_postgres >> run_ingestion_pipeline >> run_dbt_build