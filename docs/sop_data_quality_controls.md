# SOP: Data Quality Controls

## Objective

Maintain daily visibility into investment data health across client, security, position, trade, price, and performance datasets.

## Daily Procedure

1. Generate or receive source extracts.
2. Load extracts into SQLite staging with `python src/load_database.py`.
3. Run controls with `python src/quality_checks.py`.
4. Review red and amber checks in the dashboard.
5. Assign open exceptions to the owning operations team.
6. Re-run controls after remediation and retain evidence for governance review.

## Acceptance Criteria

| Control Type | Pass Standard | Escalation |
| --- | --- | --- |
| Completeness | Required fields populated at or above 98% | Red below 95% |
| Freshness | Latest load within expected cadence | Red more than two days late |
| Validity | Business values inside accepted ranges | Red below 97% valid |
| Reconciliation | Break rate at or below 1% | Red above 3% |
| Duplicate Rate | At or below 0.5% | Red above 1.5% |
| SLA Breach | At or below 5% open breached | Red above 10% |

## Ownership

Each control is mapped to an accountable team in `src/quality_checks.py`. Exceptions should remain open until the owner documents the root cause, completes remediation, and verifies the next control run.
