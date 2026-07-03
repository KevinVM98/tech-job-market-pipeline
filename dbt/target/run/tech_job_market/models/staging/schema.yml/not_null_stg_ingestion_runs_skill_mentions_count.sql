
    
    select
      count(*) as failures,
      count(*) != 0 as should_warn,
      count(*) != 0 as should_error
    from (
      
    
  
    
    



select skill_mentions_count
from "job_market"."dbt_staging"."stg_ingestion_runs"
where skill_mentions_count is null



  
  
      
    ) dbt_internal_test