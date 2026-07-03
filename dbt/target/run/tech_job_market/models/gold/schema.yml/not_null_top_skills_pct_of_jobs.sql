
    
    select
      count(*) as failures,
      count(*) != 0 as should_warn,
      count(*) != 0 as should_error
    from (
      
    
  
    
    



select pct_of_jobs
from "job_market"."dbt_marts"."top_skills"
where pct_of_jobs is null



  
  
      
    ) dbt_internal_test