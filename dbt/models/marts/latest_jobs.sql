{{ config(materialized='view', schema='marts') }}

SELECT *
FROM {{ ref('stg_normalized_jobs') }}
WHERE run_id = (
    SELECT run_id
    FROM {{ ref('latest_successful_run') }}
)