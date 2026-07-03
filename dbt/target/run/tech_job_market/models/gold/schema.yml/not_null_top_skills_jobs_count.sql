
    
    select
      count(*) as failures,
      count(*) != 0 as should_warn,
      count(*) != 0 as should_error
    from (
      
    
  
    
    



select jobs_count
from "job_market"."dbt_marts"."top_skills"
where jobs_count is null



  
  
      
    ) dbt_internal_test