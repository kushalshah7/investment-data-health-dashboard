from __future__ import annotations

import pandas as pd

from src.config import PROCESSED_DIR


def load_dashboard_data() -> dict[str, pd.DataFrame]:
    return {
        "quality": pd.read_csv(PROCESSED_DIR / "data_quality_results.csv", parse_dates=["run_timestamp"]),
        "exceptions": pd.read_csv(PROCESSED_DIR / "exception_backlog.csv", parse_dates=["opened_at"]),
        "kpi": pd.read_csv(PROCESSED_DIR / "kpi_daily_snapshot.csv", parse_dates=["snapshot_date"]),
        "recon": pd.read_csv(PROCESSED_DIR / "reconciliation_breaks.csv"),
    }


def filtered(data: dict[str, pd.DataFrame], regions: list[str], domains: list[str], owners: list[str]) -> dict[str, pd.DataFrame]:
    quality = data["quality"]
    exceptions = data["exceptions"]
    kpi = data["kpi"]
    recon = data["recon"]
    if regions:
        quality = quality[quality["region"].isin(regions)]
        exceptions = exceptions[exceptions["region"].isin(regions)]
        recon = recon[recon["region"].isin(regions)]
    if domains:
        quality = quality[quality["domain"].isin(domains)]
        exceptions = exceptions[exceptions["domain"].isin(domains)]
        kpi = kpi[kpi["domain"].isin(domains)]
    if owners:
        quality = quality[quality["owner"].isin(owners)]
        exceptions = exceptions[exceptions["owner"].isin(owners)]
    return {"quality": quality, "exceptions": exceptions, "kpi": kpi, "recon": recon}
