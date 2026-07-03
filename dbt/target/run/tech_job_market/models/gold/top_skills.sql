
  create view "job_market"."dbt_marts"."top_skills__dbt_tmp"
    
    
  as (
    with skill_demand as (

    select
        snapshot_date,
        skill_name,
        skill_category,
        jobs_count,
        total_jobs,
        pct_of_jobs,
        sources_count,
        run_id,
        loaded_at
    from job_market.gold_daily_skill_demand

),

ranked as (

    select
        *,
        row_number() over (
            partition by snapshot_date, run_id
            order by jobs_count desc, skill_name asc
        ) as skill_rank
    from skill_demand

)

select *
from ranked
where skill_rank <= 20
  );