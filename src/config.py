from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "data"
RAW_DIR = DATA_DIR / "raw"
PROCESSED_DIR = DATA_DIR / "processed"
DB_PATH = DATA_DIR / "investment_data.db"

DOMAINS = [
    "Client Master Data",
    "Securities Reference Data",
    "Positions",
    "Trades",
    "Share Prices",
    "Performance Returns",
]

REGIONS = ["Americas", "EMEA", "APAC"]
OWNERS = ["Client Data Ops", "Reference Data", "Portfolio Ops", "Trade Support", "Market Data", "Performance Ops"]
SOURCE_SYSTEMS = ["Aladdin", "SimCorp", "Bloomberg", "Markit", "Geneva", "Internal ETL"]
RUN_DATE = "2026-05-20"

def ensure_dirs() -> None:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
