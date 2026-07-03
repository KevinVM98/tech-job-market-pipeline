
  create view "job_market"."dbt_staging"."stg_normalized_jobs__dbt_tmp"
    
    
  as (
    with source as (

    select
        job_id,
        source,
        source_job_id,
        title,
        company,
        location_text,
        remote_type,
        description,
        tags,
        canonical_url,
        created_at_source,
        ingested_at,
        content_hash,
        run_id,
        loaded_at
    from job_market.normalized_jobs

)

select *
from source
  );