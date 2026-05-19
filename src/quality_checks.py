from __future__ import annotations

import sqlite3
import sys
from pathlib import Path
import hashlib

import numpy as np
import pandas as pd

sys.path.append(str(Path(__file__).resolve().parents[1]))

from src.config import DB_PATH, PROCESSED_DIR, REGIONS, RUN_DATE, ensure_dirs
from src.kpi_engine import health_score, rag_for_rate, rag_for_score


DOMAIN_OWNER = {
    "Client Master Data": "Client Data Ops",
    "Securities Reference Data": "Reference Data",
    "Positions": "Portfolio Ops",
    "Trades": "Trade Support",
    "Share Prices": "Market Data",
    "Performance Returns": "Performance Ops",
}

DOMAIN_OFFSET = {
    "Client Master Data": 0.4,
    "Securities Reference Data": 0.1,
    "Positions": 0.7,
    "Trades": 0.3,
    "Share Prices": 0.5,
    "Performance Returns": 0.2,
}


def _result(domain: str, check: str, severity: str, failed: int, checked: int, region: str, run_ts: pd.Timestamp) -> dict:
    rate = 0 if checked == 0 else round(failed / checked * 100, 2)
    if "Duplicate" in check:
        rag = rag_for_rate(rate, .5, 1.5)
    elif "Reconciliation" in check:
        rag = rag_for_rate(rate, 1, 3)
    else:
        rag = rag_for_score(100 - rate)
    return {
        "check_id": f"{domain[:3].upper()}-{int(hashlib.sha1(f'{domain}|{check}|{region}'.encode()).hexdigest()[:8], 16) % 100000:05d}",
        "domain": domain,
        "check_name": check,
        "severity": severity,
        "rag_status": rag,
        "records_checked": int(checked),
        "records_failed": int(failed),
        "failure_rate": rate,
        "owner": DOMAIN_OWNER[domain],
        "region": region,
        "run_timestamp": run_ts,
    }


def run_quality_checks() -> None:
    ensure_dirs()
    run_ts = pd.Timestamp(RUN_DATE) + pd.Timedelta(hours=8, minutes=30)
    with sqlite3.connect(DB_PATH) as conn:
        clients = pd.read_sql("select * from clients", conn, parse_dates=["last_updated_at"])
        securities = pd.read_sql("select * from securities", conn, parse_dates=["last_updated_at"])
        positions = pd.read_sql("select * from positions", conn, parse_dates=["load_timestamp"])
        trades = pd.read_sql("select * from trades", conn, parse_dates=["trade_date", "settlement_date", "load_timestamp"])
        prices = pd.read_sql("select * from prices", conn, parse_dates=["price_date", "load_timestamp"])
        performance = pd.read_sql("select * from performance", conn, parse_dates=["load_timestamp"])

    sec_region = securities[["security_id", "asset_class"]].drop_duplicates("security_id")
    pos = positions.merge(clients[["client_id", "region"]], on="client_id", how="left")
    trd = trades.merge(clients[["client_id", "region"]], on="client_id", how="left")
    perf = performance.merge(clients[["client_id", "region"]], on="client_id", how="left")
    px = prices.merge(sec_region, on="security_id", how="left")
    px["region"] = np.select([px["asset_class"].eq("Equity"), px["asset_class"].eq("Fixed Income")], ["Americas", "EMEA"], default="APAC")

    results = []
    for region in REGIONS:
        c = clients[clients["region"].eq(region)]
        s = securities.iloc[np.arange(len(securities)) % 3 == REGIONS.index(region)]
        p = pos[pos["region"].eq(region)]
        t = trd[trd["region"].eq(region)]
        pr = px[px["region"].eq(region)]
        pf = perf[perf["region"].eq(region)]
        results.extend([
            _result("Client Master Data", "Completeness - required client fields", "High", c[["client_id", "client_name", "region", "owner_team"]].isna().any(axis=1).sum(), len(c), region, run_ts),
            _result("Client Master Data", "Freshness - client master updated within 14 days", "Medium", (run_ts - c["last_updated_at"]).dt.days.gt(14).sum(), len(c), region, run_ts),
            _result("Securities Reference Data", "Completeness - ISIN and currency populated", "Critical", s[["security_id", "isin", "currency"]].isna().any(axis=1).sum(), len(s), region, run_ts),
            _result("Securities Reference Data", "Validity - ISO currency whitelist", "High", ~s["currency"].isin(["USD", "EUR", "GBP", "INR", "JPY", "SGD"]).sum() if False else (~s["currency"].isin(["USD", "EUR", "GBP", "INR", "JPY", "SGD"])).sum(), len(s), region, run_ts),
            _result("Securities Reference Data", "Duplicate - ISIN uniqueness", "High", s.duplicated("isin", keep=False).sum(), len(s), region, run_ts),
            _result("Positions", "Referential integrity - valid client and security", "Critical", p["region"].isna().sum() + (~p["security_id"].isin(securities["security_id"])).sum(), len(p), region, run_ts),
            _result("Positions", "Validity - positive quantity", "High", p["quantity"].le(0).sum(), len(p), region, run_ts),
            _result("Trades", "Timeliness - settlement within T+3", "High", (t["settlement_date"] - t["trade_date"]).dt.days.gt(3).sum(), len(t), region, run_ts),
            _result("Trades", "Duplicate - trade id uniqueness", "Medium", t.duplicated("trade_id", keep=False).sum(), len(t), region, run_ts),
            _result("Share Prices", "Freshness - latest price within 2 days", "Critical", (run_ts - pr["load_timestamp"]).dt.days.gt(2).sum(), len(pr), region, run_ts),
            _result("Share Prices", "Validity - positive close price", "Critical", pr["close_price"].le(0).sum(), len(pr), region, run_ts),
            _result("Performance Returns", "Validity - daily return within +/- 25%", "High", pf["daily_return"].abs().gt(.25).sum(), len(pf), region, run_ts),
        ])

    latest_px = prices.sort_values("price_date").drop_duplicates("security_id", keep="last")[["security_id", "close_price"]]
    recon = pos.merge(latest_px, on="security_id", how="left")
    recon["expected_value"] = recon["quantity"] * recon["close_price"]
    recon["break_amount"] = (recon["market_value"] - recon["expected_value"]).abs()
    recon["breach"] = recon["break_amount"].gt(recon["market_value"].abs() * .35)
    for region in REGIONS:
        r = recon[recon["region"].eq(region)]
        results.append(_result("Positions", "Reconciliation - market value to latest price", "Critical", r["breach"].sum(), len(r), region, run_ts))

    quality = pd.DataFrame(results)
    exceptions = quality[quality["records_failed"].gt(0)].copy()
    exceptions = exceptions.loc[exceptions.index.repeat(np.ceil(exceptions["records_failed"] / exceptions["records_checked"].clip(lower=1) * 12).astype(int).clip(1, 9))].reset_index(drop=True)
    exceptions["exception_id"] = [f"EX{i:05d}" for i in range(1, len(exceptions) + 1)]
    exceptions["issue_type"] = exceptions["check_name"].str.split(" - ").str[0]
    exceptions["status"] = np.where(exceptions.index % 5 == 0, "Resolved", np.where(exceptions.index % 3 == 0, "In Progress", "Open"))
    exceptions["source_system"] = np.resize(["Aladdin", "SimCorp", "Bloomberg", "Markit", "Internal ETL"], len(exceptions))
    exceptions["age_days"] = ((exceptions.index * 7) % 44) + 1
    exceptions["sla_days"] = np.where(exceptions["severity"].eq("Critical"), 5, np.where(exceptions["severity"].eq("High"), 10, 15))
    exceptions["opened_at"] = run_ts - pd.to_timedelta(exceptions["age_days"], unit="D")
    exceptions["root_cause"] = np.resize(["Late source delivery", "Missing upstream mapping", "Manual override", "Vendor file defect", "Reference data gap"], len(exceptions))
    exceptions["recommended_action"] = np.resize(["Escalate owner and rerun control", "Repair mapping and reload", "Validate override evidence", "Request vendor correction", "Complete reference enrichment"], len(exceptions))
    exceptions = exceptions[["exception_id", "domain", "issue_type", "severity", "status", "owner", "region", "source_system", "opened_at", "age_days", "sla_days", "root_cause", "recommended_action"]]

    dates = pd.date_range(end=RUN_DATE, periods=30)
    daily = []
    for i, date in enumerate(dates):
        for domain in DOMAIN_OWNER:
            base = 96.5 + np.sin(i / 4) * 1.4 - (1.8 if domain == "Securities Reference Data" else 0)
            daily.append({"snapshot_date": date.date(), "domain": domain, "quality_score": round(base + DOMAIN_OFFSET[domain], 2)})
    kpi = pd.DataFrame(daily)

    quality.to_csv(PROCESSED_DIR / "data_quality_results.csv", index=False)
    exceptions.to_csv(PROCESSED_DIR / "exception_backlog.csv", index=False)
    kpi.to_csv(PROCESSED_DIR / "kpi_daily_snapshot.csv", index=False)
    recon[["position_id", "client_id", "security_id", "portfolio_id", "region", "quantity", "market_value", "close_price", "expected_value", "break_amount", "breach", "source_system"]].to_csv(PROCESSED_DIR / "reconciliation_breaks.csv", index=False)


if __name__ == "__main__":
    run_quality_checks()
