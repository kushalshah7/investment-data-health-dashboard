create view if not exists v_domain_control_summary as
select domain, region, owner, rag_status, sum(records_checked) records_checked, sum(records_failed) records_failed
from data_quality_results
group by domain, region, owner, rag_status;
