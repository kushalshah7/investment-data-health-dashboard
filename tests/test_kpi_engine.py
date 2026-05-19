from src.kpi_engine import health_score, rag_for_rate, rag_for_score


def test_rag_for_score_thresholds():
    assert rag_for_score(98) == "Green"
    assert rag_for_score(96) == "Amber"
    assert rag_for_score(94.99) == "Red"


def test_rate_thresholds_are_lower_is_better():
    assert rag_for_rate(0.5, 1, 3) == "Green"
    assert rag_for_rate(2.5, 1, 3) == "Amber"
    assert rag_for_rate(4, 1, 3) == "Red"


def test_health_score_caps_at_zero():
    assert health_score(2.4) == 97.6
    assert health_score(130) == 0
