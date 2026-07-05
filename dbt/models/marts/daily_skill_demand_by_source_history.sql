{{ config(materialized='view', schema='marts') }}

SELECT
    r.run_date,
    g.snapshot_date,
    g.source,
    g.skill_name,
    g.skill_category,
    g.jobs_count,
    v.jobs_count AS total_jobs,
    ROUND(
        (g.jobs_count::numeric / NULLIF(v.jobs_count, 0)) * 100,
        2
    ) AS pct_of_jobs,
    g.run_id
FROM job_market.gold_daily_skill_demand_by_source AS g
INNER JOIN {{ ref('daily_successful_runs') }} AS r
    ON g.run_id = r.run_id
LEFT JOIN job_market.gold_daily_job_volume AS v
    ON g.run_id = v.run_id
   AND g.snapshot_date = v.snapshot_date
   AND g.source = v.source