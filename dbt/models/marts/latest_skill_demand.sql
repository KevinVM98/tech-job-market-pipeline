{{ config(materialized='view', schema='marts') }}

SELECT
    snapshot_date,
    skill_name,
    skill_category,
    jobs_count,
    total_jobs,
    pct_of_jobs,
    run_id
FROM job_market.gold_daily_skill_demand
WHERE run_id = (
    SELECT run_id
    FROM {{ ref('latest_successful_run') }}
)