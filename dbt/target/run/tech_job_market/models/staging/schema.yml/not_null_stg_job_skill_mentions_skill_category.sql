
    
    select
      count(*) as failures,
      count(*) != 0 as should_warn,
      count(*) != 0 as should_error
    from (
      
    
  
    
    



select skill_category
from "job_market"."dbt_staging"."stg_job_skill_mentions"
where skill_category is null



  
  
      
    ) dbt_internal_test