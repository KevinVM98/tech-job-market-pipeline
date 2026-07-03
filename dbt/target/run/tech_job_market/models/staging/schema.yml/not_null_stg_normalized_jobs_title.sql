
    
    select
      count(*) as failures,
      count(*) != 0 as should_warn,
      count(*) != 0 as should_error
    from (
      
    
  
    
    



select title
from "job_market"."dbt_staging"."stg_normalized_jobs"
where title is null



  
  
      
    ) dbt_internal_test