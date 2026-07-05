{{ config(materialized='view', schema='marts') }}

SELECT
    r.run_date,
    g.snapshot_date,
    g.skill_name,
    g.skill_category,
    g.jobs_count,
    g.total_jobs,
    g.pct_of_jobs,
    g.run_id
FROM job_market.gold_daily_skill_demand AS g
INNER JOIN {{ ref('daily_successful_runs') }} AS r
    ON g.run_id = r.run_id