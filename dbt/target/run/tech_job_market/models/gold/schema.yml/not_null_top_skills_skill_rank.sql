
    
    select
      count(*) as failures,
      count(*) != 0 as should_warn,
      count(*) != 0 as should_error
    from (
      
    
  
    
    



select skill_rank
from "job_market"."dbt_marts"."top_skills"
where skill_rank is null



  
  
      
    ) dbt_internal_test