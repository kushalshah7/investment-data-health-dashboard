# Dashboard KPI Definitions

| KPI | Formula | Green | Amber | Red |
| --- | --- | --- | --- | --- |
| Overall Data Health Score | `100 - weighted failure rate` | >= 98% | 95%-97.99% | < 95% |
| Completeness | `1 - records with required nulls / records checked` | >= 98% | 95%-97.99% | < 95% |
| Freshness | `records loaded within cadence / records checked` | >= 98% | 95%-97.99% | < 95% |
| Validity | `valid records / records checked` | >= 99% | 97%-98.99% | < 97% |
| Reconciliation Break Rate | `breached positions / positions checked` | <= 1% | 1%-3% | > 3% |
| Open Exception SLA Breach | `open exceptions over SLA / open exceptions` | <= 5% | 5%-10% | > 10% |
| Duplicate Rate | `duplicate business keys / records checked` | <= 0.5% | 0.5%-1.5% | > 1.5% |

Severity indicates business impact. RAG status indicates whether the measured control result is within the accepted operating threshold.
