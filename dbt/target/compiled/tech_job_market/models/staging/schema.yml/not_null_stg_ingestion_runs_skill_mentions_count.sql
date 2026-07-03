
    
    



select skill_mentions_count
from "job_market"."dbt_staging"."stg_ingestion_runs"
where skill_mentions_count is null


