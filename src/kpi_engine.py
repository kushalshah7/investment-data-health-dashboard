from __future__ import annotations


def rag_for_score(score: float, green: float = 98, amber: float = 95) -> str:
    if score >= green:
        return "Green"
    if score >= amber:
        return "Amber"
    return "Red"


def rag_for_rate(rate: float, green: float, amber: float) -> str:
    if rate <= green:
        return "Green"
    if rate <= amber:
        return "Amber"
    return "Red"


def health_score(failure_rate: float) -> float:
    return round(max(0.0, 100.0 - failure_rate), 2)
