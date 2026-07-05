{{ config(materialized='view', schema='marts') }}

WITH run_status AS (
    SELECT
        run_id,
        DATE(MIN(started_at)) AS run_date,
        COUNT(*) AS source_count,
        COUNT(*) FILTER (WHERE status = 'success') AS successful_sources,
        MIN(started_at) AS started_at,
        MAX(finished_at) AS finished_at,
        SUM(records_fetched) AS records_fetched,
        SUM(records_normalized) AS records_normalized,
        SUM(skill_mentions_count) AS skill_mentions_count
    FROM {{ ref('stg_ingestion_runs') }}
    GROUP BY run_id
),

successful_runs AS (
    SELECT *
    FROM run_status
    WHERE source_count >= 2
      AND source_count = successful_sources
),

ranked_daily_runs AS (
    SELECT
        *,
        ROW_NUMBER() OVER (
            PARTITION BY run_date
            ORDER BY finished_at DESC
        ) AS daily_run_rank
    FROM successful_runs
)

SELECT
    run_id,
    run_date,
    source_count,
    successful_sources,
    started_at,
    finished_at,
    records_fetched,
    records_normalized,
    skill_mentions_count
FROM ranked_daily_runs
WHERE daily_run_rank = 1