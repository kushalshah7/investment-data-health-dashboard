# Investment Data Health Dashboard

Python | SQL | Pandas | SQLite | Next.js | React | TypeScript | Data Quality | Investment Operations

## Resume Summary

- Built a Next.js investment data health dashboard tracking completeness, freshness, validity, reconciliation breaks, and exception backlog across clients, securities, positions, trades, prices, and performance data.
- Designed RAG-based KPI thresholds with regional drill-downs, owner mapping, SLA tracking, and clear data-quality definitions to support operational monitoring and escalation.
- Automated Python and SQL validation checks with refresh logs, exception summaries, and documented controls to reduce manual review effort and improve data governance readiness.

## Goal

Create a polished, demo-ready investment data management dashboard for monitoring the health of critical investment datasets. The project should look strong in a resume, live demo, and GitHub review. It should simulate the kind of work expected in an Investments Data Management internship: data validation, KPI definition, exception management, lineage, ownership, SOP controls, and dashboard storytelling.

The final app should answer:

- Which investment data domains are healthy, stale, incomplete, or failing controls?
- Which region, owner, source system, or asset class is driving data-quality issues?
- Which exceptions are open, aging, recurring, or breaching SLA?
- What controls exist for each dataset and when were they last run?
- What data lineage exists from source to dashboard consumer?

## Target Users

- Investment data management analysts
- Operations and reconciliation teams
- Data governance owners
- Portfolio reporting stakeholders
- Internship reviewers evaluating Python, SQL, dashboarding, and documentation skills

## Core Domains

The project should model six investment data domains:

1. Client master data
2. Securities reference data
3. Positions
4. Trades
5. Share prices / market data
6. Performance / returns

## Recommended Tech Stack

- Python 3.11+
- Pandas and NumPy for validation logic
- SQLite for local demo storage
- SQLAlchemy for database access
- Next.js, React, and TypeScript for the dashboard
- Responsive SVG/CSS visuals and drill-down tables
- Faker for synthetic data generation
- Pytest for validation tests
- Ruff or Black for formatting

Optional upgrades:

- DuckDB for analytics queries
- Great Expectations for formal data-quality checks
- Power BI version using exported CSV extracts
- GitHub Actions for test automation

## Project Structure

```text
investment-data-health-dashboard/
├── README.md
├── requirements.txt
├── package.json
├── data/
│   ├── raw/
│   │   ├── clients.csv
│   │   ├── securities.csv
│   │   ├── positions.csv
│   │   ├── trades.csv
│   │   ├── prices.csv
│   │   └── performance.csv
│   ├── processed/
│   │   ├── data_quality_results.csv
│   │   ├── exception_backlog.csv
│   │   └── kpi_daily_snapshot.csv
│   └── investment_data.db
├── docs/
│   ├── data_dictionary.md
│   ├── data_lineage.md
│   ├── sop_data_quality_controls.md
│   ├── dashboard_kpi_definitions.md
│   └── runbook_exception_management.md
├── sql/
│   ├── schema.sql
│   ├── data_quality_checks.sql
│   ├── reconciliation_queries.sql
│   └── dashboard_views.sql
├── src/
│   ├── __init__.py
│   ├── config.py
│   ├── generate_synthetic_data.py
│   ├── load_database.py
│   ├── quality_checks.py
│   ├── reconciliation.py
│   ├── kpi_engine.py
│   ├── dashboard_data.py
│   ├── app/
│   │   ├── layout.tsx
│   │   ├── page.tsx
│   │   └── globals.css
│   ├── components/
│   │   └── dashboard.tsx
│   └── lib/
│       ├── data.ts
│       └── types.ts
├── tests/
│   ├── test_quality_checks.py
│   ├── test_reconciliation.py
│   └── test_kpi_engine.py
└── .github/
    └── workflows/
        └── ci.yml
```

## Data Model

### clients

- client_id
- client_name
- region
- country
- onboarding_date
- client_status
- owner_team
- last_updated_at

### securities

- security_id
- isin
- ticker
- security_name
- asset_class
- currency
- exchange
- issuer
- reference_data_status
- last_updated_at

### positions

- position_id
- client_id
- security_id
- portfolio_id
- position_date
- quantity
- market_value
- currency
- source_system
- load_timestamp

### trades

- trade_id
- client_id
- security_id
- trade_date
- settlement_date
- buy_sell
- quantity
- price
- trade_status
- source_system
- load_timestamp

### prices

- price_id
- security_id
- price_date
- close_price
- currency
- vendor
- load_timestamp

### performance

- performance_id
- client_id
- portfolio_id
- performance_date
- daily_return
- benchmark_return
- source_system
- load_timestamp

### data_quality_results

- check_id
- domain
- check_name
- severity
- rag_status
- records_checked
- records_failed
- failure_rate
- owner
- region
- run_timestamp

### exception_backlog

- exception_id
- domain
- issue_type
- severity
- status
- owner
- region
- source_system
- opened_at
- age_days
- sla_days
- root_cause
- recommended_action

## Data Quality Checks

Implement these checks in Python and SQL:

- Completeness: required fields cannot be null.
- Freshness: latest load timestamp must be within expected cadence.
- Validity: dates, currencies, quantities, prices, and returns must be within allowed ranges.
- Uniqueness: business keys such as ISIN, trade_id, and position grain must not duplicate.
- Referential integrity: positions/trades/prices must link to valid clients and securities.
- Reconciliation: position market value should reconcile with quantity multiplied by latest price within tolerance.
- Timeliness: trades should settle within expected settlement windows.
- Exception SLA: open exceptions should be flagged as amber or red as they age.

## KPI Framework

Use RAG thresholds:

| KPI | Green | Amber | Red |
| --- | --- | --- | --- |
| Completeness | >= 98% | 95%-97.99% | < 95% |
| Freshness | <= 1 day late | 2 days late | > 2 days late |
| Validity | >= 99% valid | 97%-98.99% | < 97% |
| Reconciliation Break Rate | <= 1% | 1%-3% | > 3% |
| Open Exception SLA Breach | <= 5% | 5%-10% | > 10% |
| Duplicate Rate | <= 0.5% | 0.5%-1.5% | > 1.5% |

## Dashboard Requirements

The dashboard must be visually strong enough to display in an interview or resume portfolio.

### Visual Style

- Professional investment-operations design
- Clean white or deep navy background
- RAG status colors: green, amber, red
- Compact executive KPI cards
- Clear filters and drill-downs
- No cluttered charts
- Use interactive React dashboard controls and charts

### Required Pages

1. Executive Overview
2. Domain Health
3. Exception Backlog
4. Reconciliation Monitor
5. Data Lineage and Ownership
6. Control Run History

### Executive Overview

Include:

- Overall data health score
- Total records checked
- Open exceptions
- SLA breach count
- Worst-performing domain
- Latest refresh timestamp
- RAG status by domain
- Trend line of quality score over time

Suggested visuals:

- KPI cards
- RAG heatmap by domain and region
- Daily data quality score trend
- Exception severity donut chart
- Top five recurring issue types

### Domain Health

Include:

- Domain selector
- Completeness, freshness, validity, duplicates, and reconciliation KPIs
- Region breakdown
- Source-system comparison
- Failed controls table

Suggested visuals:

- Horizontal bar chart by KPI
- Heatmap by region and domain
- Control failure table with severity badges

### Exception Backlog

Include:

- Open, in-progress, resolved, and breached exceptions
- Age buckets
- Owner workload
- Root cause summary
- Recommended actions

Suggested visuals:

- Exception aging stacked bar
- Owner workload chart
- SLA breach table
- Root-cause Pareto chart

### Reconciliation Monitor

Include:

- Position-to-price reconciliation
- Trade settlement checks
- Position market value tolerance breaks
- Break amount and break count trends

Suggested visuals:

- Break amount trend
- Tolerance breach scatter plot
- Top securities by break amount
- Drill-down table

### Data Lineage and Ownership

Include:

- Source system to ingestion to transform to dashboard flow
- Dataset owners
- Refresh cadence
- Downstream consumers
- Control points

Suggested visual:

```mermaid
flowchart LR
    A["Source Systems"] --> B["Raw CSV Extracts"]
    B --> C["SQLite Staging Tables"]
    C --> D["Python Data Quality Engine"]
    D --> E["KPI Snapshot Tables"]
    E --> F["Next.js React Dashboard"]
    D --> G["Exception Backlog"]
    G --> F
```

## Documentation Requirements

Create the following documentation files:

- `docs/data_dictionary.md`: field definitions, owners, data types, refresh cadence, downstream consumers.
- `docs/data_lineage.md`: source to dashboard lineage for every domain.
- `docs/sop_data_quality_controls.md`: control objective, acceptance criteria, owner, SLA, exception handling.
- `docs/dashboard_kpi_definitions.md`: exact KPI formulas and RAG thresholds.
- `docs/runbook_exception_management.md`: how an analyst should investigate and close exceptions.

## Implementation Plan

### Phase 1: Data Generation

- Generate realistic synthetic investment data.
- Include deliberate data-quality issues such as stale prices, missing ISINs, duplicate trades, invalid currencies, unmatched securities, and aging exceptions.
- Save raw CSV files under `data/raw/`.

### Phase 2: Database Build

- Create SQLite schema.
- Load raw CSVs into normalized tables.
- Create dashboard views for faster app queries.

### Phase 3: Quality Engine

- Implement Python checks for completeness, validity, freshness, uniqueness, reconciliation, and SLA breaches.
- Save outputs to `data_quality_results` and `exception_backlog`.

### Phase 4: React Dashboard

- Build a Next.js dashboard with sidebar navigation.
- Add filters for region, domain, owner, severity, and date range.
- Use responsive React charts, metric cards, tables, and drill-down views.
- Make the app visually polished and easy to present.

### Phase 5: Tests and CI

- Add unit tests for each validation rule.
- Add tests for KPI threshold classification.
- Add GitHub Actions workflow to run tests on every push.

## Success Criteria

- `python src/generate_synthetic_data.py` creates all raw datasets.
- `python src/load_database.py` builds the SQLite database.
- `python src/quality_checks.py` produces quality results and exception backlog.
- `npm run dev` launches a polished Next.js dashboard.
- Dashboard contains working filters, interactive React controls, charts, and drill-down tables.
- README, data dictionary, lineage, SOP, KPI definitions, and runbook are complete.
- Tests pass with `pytest`.

## Example Dashboard KPIs

- Overall Data Health Score: 94.2%
- Records Checked: 1,250,000
- Open Exceptions: 386
- SLA Breaches: 42
- Worst Domain: Securities Reference Data
- Freshness Breaches: 18
- Reconciliation Break Rate: 2.4%
- Critical Issues: 11

## Suggested Demo Script

1. Run `npm run dev` and open `http://127.0.0.1:3000`.
2. Show the executive health score.
3. Filter to one region and explain how RAG thresholds highlight risk.
4. Drill into Securities Reference Data and show missing ISIN or stale reference data issues.
5. Open Exception Backlog and explain SLA breach prioritization.
6. Show Reconciliation Monitor and explain position-to-price tolerance checks.
7. Open the documentation folder and show the data dictionary, lineage, and SOP controls.

## Running Locally

```bash
python3 -m pip install -r requirements.txt
npm install
npm run prepare:data
npm run dev
```

Open `http://127.0.0.1:3000`.

Validation:

```bash
pytest -q
npm run build
```

## Why This Project Fits Investment Data Management

This project directly maps to investment data operations work: data health monitoring, controls, lineage, data dictionary ownership, exception management, reconciliation, dashboarding, and SOP documentation. It demonstrates Python, SQL, analytics, governance, and stakeholder communication in one project.
