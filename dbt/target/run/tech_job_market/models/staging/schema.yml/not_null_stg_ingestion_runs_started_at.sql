
    
    select
      count(*) as failures,
      count(*) != 0 as should_warn,
      count(*) != 0 as should_error
    from (
      
    
  
    
    



select started_at
from "job_market"."dbt_staging"."stg_ingestion_runs"
where started_at is null



  
  
      
    ) dbt_internal_test