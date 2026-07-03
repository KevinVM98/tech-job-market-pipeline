
  create view "job_market"."dbt_staging"."stg_job_skill_mentions__dbt_tmp"
    
    
  as (
    with source as (

    select
        job_id,
        source,
        skill_name,
        skill_category,
        matched_synonym,
        matched_field,
        snapshot_date,
        detected_at,
        run_id,
        loaded_at
    from job_market.job_skill_mentions

)

select *
from source
  );