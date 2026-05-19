-- Completeness, validity, uniqueness, freshness, and referential examples used by the Python engine.
select 'clients' as domain, count(*) as missing_client_names
from clients
where client_name is null;

select 'securities' as domain, count(*) as missing_isins
from securities
where isin is null;

select trade_id, count(*) as duplicate_count
from trades
group by trade_id
having count(*) > 1;
