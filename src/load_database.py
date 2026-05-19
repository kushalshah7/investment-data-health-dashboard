import sqlite3
import sys
from pathlib import Path

import pandas as pd

sys.path.append(str(Path(__file__).resolve().parents[1]))

from src.config import DB_PATH, RAW_DIR, ensure_dirs

TABLES = ["clients", "securities", "positions", "trades", "prices", "performance"]


def load() -> None:
    ensure_dirs()
    if DB_PATH.exists():
        DB_PATH.unlink()
    with sqlite3.connect(DB_PATH) as conn:
        for table in TABLES:
            pd.read_csv(RAW_DIR / f"{table}.csv").to_sql(table, conn, index=False, if_exists="replace")


if __name__ == "__main__":
    load()
