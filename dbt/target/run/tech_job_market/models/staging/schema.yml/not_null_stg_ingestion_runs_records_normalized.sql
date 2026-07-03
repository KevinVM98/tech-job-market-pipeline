
    
    select
      count(*) as failures,
      count(*) != 0 as should_warn,
      count(*) != 0 as should_error
    from (
      
    
  
    
    



select records_normalized
from "job_market"."dbt_staging"."stg_ingestion_runs"
where records_normalized is null



  
  
      
    ) dbt_internal_test