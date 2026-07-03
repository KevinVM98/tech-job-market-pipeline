
    
    select
      count(*) as failures,
      count(*) != 0 as should_warn,
      count(*) != 0 as should_error
    from (
      
    
  
    
    



select total_jobs
from "job_market"."dbt_marts"."top_skills"
where total_jobs is null



  
  
      
    ) dbt_internal_test