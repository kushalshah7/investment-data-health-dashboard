from __future__ import annotations

import pandas as pd


def breach_rate(reconciliation_rows: pd.DataFrame) -> float:
    if reconciliation_rows.empty:
        return 0.0
    return round(reconciliation_rows["breach"].mean() * 100, 2)
