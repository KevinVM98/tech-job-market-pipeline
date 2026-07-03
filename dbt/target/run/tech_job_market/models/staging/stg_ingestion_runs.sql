
  create view "job_market"."dbt_staging"."stg_ingestion_runs__dbt_tmp"
    
    
  as (
    with source as (

    select
        run_id,
        source,
        status,
        started_at,
        finished_at,
        records_fetched,
        records_normalized,
        skill_mentions_count,
        error_message,
        loaded_at
    from job_market.ingestion_runs

)

select *
from source
  );