{{ config(materialized='view', schema='marts') }}

SELECT
    r.run_date,
    g.snapshot_date,
    g.source,
    g.jobs_count,
    g.run_id
FROM job_market.gold_daily_job_volume AS g
INNER JOIN {{ ref('daily_successful_runs') }} AS r
    ON g.run_id = r.run_id