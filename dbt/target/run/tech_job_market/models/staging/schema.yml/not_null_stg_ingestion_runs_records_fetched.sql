
    
    select
      count(*) as failures,
      count(*) != 0 as should_warn,
      count(*) != 0 as should_error
    from (
      
    
  
    
    



select records_fetched
from "job_market"."dbt_staging"."stg_ingestion_runs"
where records_fetched is null



  
  
      
    ) dbt_internal_test