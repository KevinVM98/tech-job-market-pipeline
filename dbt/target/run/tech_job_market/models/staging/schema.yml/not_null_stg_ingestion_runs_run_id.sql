
    
    select
      count(*) as failures,
      count(*) != 0 as should_warn,
      count(*) != 0 as should_error
    from (
      
    
  
    
    



select run_id
from "job_market"."dbt_staging"."stg_ingestion_runs"
where run_id is null



  
  
      
    ) dbt_internal_test