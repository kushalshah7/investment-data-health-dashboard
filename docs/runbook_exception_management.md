# Runbook: Exception Management

## Triage

1. Start in the Executive Overview and identify red domains or regions.
2. Open Exception Backlog and filter by owner, severity, and SLA breach.
3. Review root cause and recommended action.
4. Confirm whether the issue is a source delay, missing mapping, invalid value, duplicate key, or reconciliation break.

## Remediation

| Issue Type | Analyst Action |
| --- | --- |
| Completeness | Retrieve missing field from source owner or reference system. |
| Freshness | Confirm extract delivery and reload the latest file. |
| Validity | Correct invalid currency, date, price, return, or quantity values upstream. |
| Duplicate | Confirm golden business key and suppress or merge duplicate records. |
| Reconciliation | Compare quantity, price, currency, and valuation source before escalation. |
| Timeliness | Escalate failed or delayed settlement records to Trade Support. |

## Closure

An exception can be closed when the owner has documented the root cause, remediated the source issue, and the next control run returns green or accepted amber with evidence.
