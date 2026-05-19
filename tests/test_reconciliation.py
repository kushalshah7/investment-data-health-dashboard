import pandas as pd

from src.reconciliation import breach_rate


def test_breach_rate():
    rows = pd.DataFrame({"breach": [True, False, True, False]})
    assert breach_rate(rows) == 50


def test_empty_breach_rate():
    assert breach_rate(pd.DataFrame()) == 0
