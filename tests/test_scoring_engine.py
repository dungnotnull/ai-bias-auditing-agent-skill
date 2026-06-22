"""
test_scoring_engine.py — unit tests for tools/scoring_engine.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

import numpy as np
from tools.scoring_engine import FairnessScorer, score_all_attributes


def test_perfectly_fair_classifier():
    n = 1000
    protected = np.concatenate([np.zeros(500), np.ones(500)])
    # Identical label/prediction distribution for both groups
    half = np.random.binomial(1, 0.5, 500)
    y_true = np.concatenate([half, half])
    y_pred = y_true.copy()
    scores = np.full(n, 0.5)

    scorer = FairnessScorer(
        y_true, y_pred, protected, protected_attr_name="gender", scores=scores
    )
    report = scorer.score()

    assert report.protected_attr == "gender"
    assert all(abs(v) < 1e-9 for v in report.demographic_parity_difference.values())
    assert all(abs(v - 1.0) < 1e-9 for v in report.demographic_parity_ratio.values())
    assert all(abs(v) < 1e-9 for v in report.equalized_odds_difference.values())
    assert all(abs(v) < 1e-9 for v in report.equal_opportunity_difference.values())
    assert all(abs(v) < 1e-9 for v in report.predictive_parity_difference.values())
    assert report.base_rate_parity
    assert not report.impossibility_warning
    print("PASS: perfectly fair classifier")


def test_single_group_raises():
    try:
        FairnessScorer([0, 1, 0], [0, 1, 1], ["A", "A", "A"], protected_attr_name="group")
        raise AssertionError("Expected ValueError for single group")
    except ValueError:
        print("PASS: single group raises ValueError")


def test_multiple_attributes():
    n = 500
    gender = np.concatenate([np.zeros(250), np.ones(250)])
    age = np.concatenate([np.zeros(200), np.ones(300)])
    y_true = np.random.binomial(1, 0.4, n)
    y_pred = np.random.binomial(1, 0.4, n)
    reports = score_all_attributes(
        y_true, y_pred, {"gender": gender, "age": age}
    )
    assert "gender" in reports
    assert "age" in reports
    print("PASS: multiple protected attributes")


if __name__ == "__main__":
    test_perfectly_fair_classifier()
    test_single_group_raises()
    test_multiple_attributes()
    print("All scoring engine tests passed.")
