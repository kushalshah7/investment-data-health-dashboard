from pathlib import Path

from src.generate_synthetic_data import generate
from src.load_database import load
from src.quality_checks import run_quality_checks


def test_pipeline_creates_processed_outputs():
    generate(seed=7)
    load()
    run_quality_checks()
    for name in ["data_quality_results.csv", "exception_backlog.csv", "kpi_daily_snapshot.csv", "reconciliation_breaks.csv"]:
        assert Path("data/processed", name).exists()
