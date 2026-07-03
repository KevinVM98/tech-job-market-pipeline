
    
    

with all_values as (

    select
        source as value_field,
        count(*) as n_records

    from "job_market"."dbt_staging"."stg_normalized_jobs"
    group by source

)

select *
from all_values
where value_field not in (
    'remoteok','arbeitnow'
)


