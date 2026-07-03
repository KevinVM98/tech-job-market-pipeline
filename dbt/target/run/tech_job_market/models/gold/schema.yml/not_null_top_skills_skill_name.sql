
    
    select
      count(*) as failures,
      count(*) != 0 as should_warn,
      count(*) != 0 as should_error
    from (
      
    
  
    
    



select skill_name
from "job_market"."dbt_marts"."top_skills"
where skill_name is null



  
  
      
    ) dbt_internal_test