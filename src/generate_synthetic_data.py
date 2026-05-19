from __future__ import annotations

import numpy as np
import pandas as pd
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1]))

from src.config import RAW_DIR, RUN_DATE, ensure_dirs


def _dates(days: int, n: int, rng: np.random.Generator) -> pd.Series:
    base = pd.Timestamp(RUN_DATE)
    return pd.Series(base - pd.to_timedelta(rng.integers(0, days, n), unit="D"))


def generate(seed: int = 42) -> None:
    ensure_dirs()
    rng = np.random.default_rng(seed)
    regions = np.array(["Americas", "EMEA", "APAC"])
    countries = {"Americas": ["US", "CA", "BR"], "EMEA": ["GB", "DE", "FR"], "APAC": ["IN", "SG", "JP"]}
    asset_classes = np.array(["Equity", "Fixed Income", "ETF", "Derivative", "Cash"])
    currencies = np.array(["USD", "EUR", "GBP", "INR", "JPY", "SGD"])

    clients = pd.DataFrame({
        "client_id": [f"C{i:04d}" for i in range(1, 181)],
        "client_name": [f"Client Mandate {i:03d}" for i in range(1, 181)],
        "region": rng.choice(regions, 180, p=[0.36, 0.34, 0.30]),
        "onboarding_date": _dates(2600, 180, rng).dt.date,
        "client_status": rng.choice(["Active", "Active", "Active", "Dormant", "Pending"], 180),
        "owner_team": rng.choice(["Client Data Ops", "Portfolio Ops", "Data Governance"], 180),
        "last_updated_at": _dates(20, 180, rng),
    })
    clients["country"] = [rng.choice(countries[r]) for r in clients["region"]]
    clients.loc[rng.choice(clients.index, 7, replace=False), "client_name"] = None
    clients.to_csv(RAW_DIR / "clients.csv", index=False)

    securities = pd.DataFrame({
        "security_id": [f"S{i:05d}" for i in range(1, 421)],
        "isin": [f"US{i:010d}" for i in range(1, 421)],
        "ticker": [f"TK{i:04d}" for i in range(1, 421)],
        "security_name": [f"Investment Security {i:04d}" for i in range(1, 421)],
        "asset_class": rng.choice(asset_classes, 420),
        "currency": rng.choice(currencies, 420),
        "exchange": rng.choice(["NYSE", "LSE", "NSE", "TSE", "XETRA", "SGX"], 420),
        "issuer": [f"Issuer {i % 75:02d}" for i in range(1, 421)],
        "reference_data_status": rng.choice(["Approved", "Approved", "Under Review", "Rejected"], 420),
        "last_updated_at": _dates(35, 420, rng),
    })
    securities.loc[rng.choice(securities.index, 18, replace=False), "isin"] = None
    securities.loc[rng.choice(securities.index, 4, replace=False), "currency"] = "XXX"
    securities = pd.concat([securities, securities.iloc[:3]], ignore_index=True)
    securities.to_csv(RAW_DIR / "securities.csv", index=False)

    client_ids = clients["client_id"].to_numpy()
    security_ids = securities["security_id"].drop_duplicates().to_numpy()
    positions = pd.DataFrame({
        "position_id": [f"P{i:06d}" for i in range(1, 2401)],
        "client_id": rng.choice(client_ids, 2400),
        "security_id": rng.choice(security_ids, 2400),
        "portfolio_id": [f"PF{rng.integers(1, 95):03d}" for _ in range(2400)],
        "position_date": pd.Timestamp(RUN_DATE).date(),
        "quantity": rng.normal(5000, 1800, 2400).round(2),
        "market_value": rng.normal(275000, 95000, 2400).round(2),
        "currency": rng.choice(currencies, 2400),
        "source_system": rng.choice(["Aladdin", "SimCorp", "Geneva"], 2400),
        "load_timestamp": _dates(4, 2400, rng),
    })
    positions.loc[rng.choice(positions.index, 16, replace=False), "security_id"] = "S99999"
    positions.loc[rng.choice(positions.index, 12, replace=False), "quantity"] *= -1
    positions.to_csv(RAW_DIR / "positions.csv", index=False)

    trades = pd.DataFrame({
        "trade_id": [f"T{i:06d}" for i in range(1, 1451)],
        "client_id": rng.choice(client_ids, 1450),
        "security_id": rng.choice(security_ids, 1450),
        "trade_date": _dates(30, 1450, rng).dt.date,
        "buy_sell": rng.choice(["Buy", "Sell"], 1450),
        "quantity": rng.normal(1200, 420, 1450).round(2),
        "price": rng.normal(88, 22, 1450).round(4),
        "trade_status": rng.choice(["Booked", "Settled", "Matched", "Failed"], 1450, p=[.23, .51, .20, .06]),
        "source_system": rng.choice(["Aladdin", "SimCorp", "Markit"], 1450),
        "load_timestamp": _dates(4, 1450, rng),
    })
    trades["settlement_date"] = pd.to_datetime(trades["trade_date"]) + pd.to_timedelta(rng.integers(1, 6, len(trades)), unit="D")
    trades.loc[rng.choice(trades.index, 9, replace=False), "price"] = -1
    trades = pd.concat([trades, trades.iloc[:5]], ignore_index=True)
    trades.to_csv(RAW_DIR / "trades.csv", index=False)

    prices = pd.DataFrame({
        "price_id": [f"PX{i:06d}" for i in range(1, 1501)],
        "security_id": rng.choice(security_ids, 1500),
        "price_date": _dates(8, 1500, rng).dt.date,
        "close_price": rng.normal(92, 25, 1500).round(4),
        "currency": rng.choice(currencies, 1500),
        "vendor": rng.choice(["Bloomberg", "Refinitiv", "ICE", "Markit"], 1500),
        "load_timestamp": _dates(5, 1500, rng),
    })
    prices.loc[rng.choice(prices.index, 15, replace=False), "close_price"] = 0
    prices.to_csv(RAW_DIR / "prices.csv", index=False)

    performance = pd.DataFrame({
        "performance_id": [f"R{i:06d}" for i in range(1, 901)],
        "client_id": rng.choice(client_ids, 900),
        "portfolio_id": [f"PF{rng.integers(1, 95):03d}" for _ in range(900)],
        "performance_date": _dates(20, 900, rng).dt.date,
        "daily_return": rng.normal(.0008, .012, 900).round(5),
        "benchmark_return": rng.normal(.0006, .010, 900).round(5),
        "source_system": rng.choice(["Aladdin", "PerformanceHub", "Internal ETL"], 900),
        "load_timestamp": _dates(4, 900, rng),
    })
    performance.loc[rng.choice(performance.index, 8, replace=False), "daily_return"] = .42
    performance.to_csv(RAW_DIR / "performance.csv", index=False)


if __name__ == "__main__":
    generate()
