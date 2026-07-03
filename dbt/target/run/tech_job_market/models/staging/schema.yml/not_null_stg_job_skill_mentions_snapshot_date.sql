
    
    select
      count(*) as failures,
      count(*) != 0 as should_warn,
      count(*) != 0 as should_error
    from (
      
    
  
    
    



select snapshot_date
from "job_market"."dbt_staging"."stg_job_skill_mentions"
where snapshot_date is null



  
  
      
    ) dbt_internal_test