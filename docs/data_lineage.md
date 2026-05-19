# Data Lineage

1. Source systems produce client, reference, position, trade, market data, and performance extracts.
2. `src/generate_synthetic_data.py` simulates those extracts as CSV files under `data/raw/`.
3. `src/load_database.py` loads the raw extracts into `data/investment_data.db`.
4. `src/quality_checks.py` reads the normalized datasets, runs Python controls, and writes processed dashboard outputs.
5. `app.py` loads processed outputs through `src/dashboard_data.py` and renders executive, control, exception, reconciliation, lineage, and run-history views.

```mermaid
flowchart LR
    A["Source Systems"] --> B["Raw CSV Extracts"]
    B --> C["SQLite Staging Tables"]
    C --> D["Python Data Quality Engine"]
    D --> E["KPI Snapshot Tables"]
    D --> F["Exception Backlog"]
    E --> G["Streamlit Dashboard"]
    F --> G
```

Domain lineage:

| Domain | Source | Control Stage | Dashboard Use |
| --- | --- | --- | --- |
| Client Master Data | Client onboarding and CRM extracts | Completeness and freshness checks | Region/owner filtering and client referential checks |
| Securities Reference Data | Reference data vendor and internal golden source | ISIN completeness, currency validity, duplicate detection | Worst-domain drill-down and security break context |
| Positions | Accounting and IBOR feeds | Quantity validity, referential integrity, market-value reconciliation | Reconciliation monitor |
| Trades | OMS/EMS and settlement feeds | Settlement timeliness, duplicate trade IDs, price validity | Exception backlog and control history |
| Share Prices | Market data vendors | Freshness and positive close price | Position-to-price reconciliation |
| Performance Returns | Performance engine extracts | Return-range validity | Domain health and executive trend |
