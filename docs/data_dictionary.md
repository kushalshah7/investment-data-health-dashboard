# Data Dictionary

| Dataset | Grain | Owner | Refresh | Key Fields | Consumers |
| --- | --- | --- | --- | --- | --- |
| clients | One row per client mandate | Client Data Ops | Daily | client_id, region, owner_team, last_updated_at | Portfolio reporting, onboarding controls |
| securities | One row per listed security reference record | Reference Data | Intraday/Daily | security_id, isin, asset_class, currency, exchange | Positions, trades, price controls |
| positions | One row per client/security/portfolio/date | Portfolio Ops | Daily | position_id, client_id, security_id, quantity, market_value | Reconciliation, exposure reporting |
| trades | One row per trade booking | Trade Support | Intraday | trade_id, settlement_date, trade_status, source_system | Settlement monitoring, exception review |
| prices | One row per security/vendor/price date | Market Data | Daily | security_id, price_date, close_price, vendor | Valuation, reconciliation controls |
| performance | One row per portfolio/date return | Performance Ops | Daily | client_id, portfolio_id, daily_return, benchmark_return | Client reporting, return validation |

Processed outputs:

| Output | Purpose |
| --- | --- |
| data_quality_results.csv | Control-level RAG status, checked record counts, failures, owner, region, and run timestamp. |
| exception_backlog.csv | Actionable issues with owner, source system, age, SLA, root cause, and recommended action. |
| kpi_daily_snapshot.csv | Thirty-day quality score trend for executive storytelling. |
| reconciliation_breaks.csv | Position-to-price breaks with expected value and tolerance breach flags. |
