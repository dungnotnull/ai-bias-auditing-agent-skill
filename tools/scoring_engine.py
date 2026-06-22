"""
scoring_engine.py — Skill #244: AI Bias Auditing for ML Models
Production-grade fairness metric computation engine.

This module implements the six core fairness metrics defined in
SECOND-KNOWLEDGE-BRAIN.md and used by sub-fairness-scorer. It is framework
agnostic and operates on NumPy arrays or pandas DataFrames.

Example:
    from tools.scoring_engine import FairnessScorer
    scorer = FairnessScorer(y_true, y_pred, protected_attr, scores=y_scores)
    report = scorer.score()
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Optional, Union

import numpy as np

ArrayLike = Union[np.ndarray, list]


def _to_array(x: Optional[ArrayLike]) -> Optional[np.ndarray]:
    if x is None:
        return None
    arr = np.asarray(x)
    if arr.ndim == 0:
        arr = arr.reshape(-1)
    return arr


def _confusion_matrix(y_true: np.ndarray, y_pred: np.ndarray) -> dict[str, int]:
    """Return TP, FP, FN, TN counts for binary labels in {0, 1}."""
    tp = int(np.sum((y_true == 1) & (y_pred == 1)))
    fp = int(np.sum((y_true == 0) & (y_pred == 1)))
    fn = int(np.sum((y_true == 1) & (y_pred == 0)))
    tn = int(np.sum((y_true == 0) & (y_pred == 0)))
    return {"tp": tp, "fp": fp, "fn": fn, "tn": tn, "n": tp + fp + fn + tn}


@dataclass
class GroupMetrics:
    group_value: Any
    n: int
    base_rate: float
    selection_rate: float
    tpr: Optional[float]
    fpr: Optional[float]
    tnr: Optional[float]
    fnr: Optional[float]
    ppv: Optional[float]
    npv: Optional[float]
    calibration_error: Optional[float]


@dataclass
class FairnessReport:
    protected_attr: str
    reference_group: Any
    groups: dict[Any, GroupMetrics]
    demographic_parity_difference: dict[str, float]
    demographic_parity_ratio: dict[str, float]
    equalized_odds_difference: dict[str, float]
    equal_opportunity_difference: dict[str, float]
    predictive_parity_difference: dict[str, float]
    calibration_gap: dict[str, float]
    disparate_impact_ratio: dict[str, float]
    base_rate_parity: bool
    impossibility_warning: bool

    def to_dict(self) -> dict[str, Any]:
        return {
            "protected_attr": self.protected_attr,
            "reference_group": self.reference_group,
            "groups": {
                str(k): {
                    "n": v.n,
                    "base_rate": v.base_rate,
                    "selection_rate": v.selection_rate,
                    "tpr": v.tpr,
                    "fpr": v.fpr,
                    "tnr": v.tnr,
                    "fnr": v.fnr,
                    "ppv": v.ppv,
                    "npv": v.npv,
                    "calibration_error": v.calibration_error,
                }
                for k, v in self.groups.items()
            },
            "demographic_parity_difference": self.demographic_parity_difference,
            "demographic_parity_ratio": self.demographic_parity_ratio,
            "equalized_odds_difference": self.equalized_odds_difference,
            "equal_opportunity_difference": self.equal_opportunity_difference,
            "predictive_parity_difference": self.predictive_parity_difference,
            "calibration_gap": self.calibration_gap,
            "disparate_impact_ratio": self.disparate_impact_ratio,
            "base_rate_parity": self.base_rate_parity,
            "impossibility_warning": self.impossibility_warning,
        }


class FairnessScorer:
    """Compute fairness metrics for a single protected attribute."""

    def __init__(
        self,
        y_true: ArrayLike,
        y_pred: ArrayLike,
        protected_attr: ArrayLike,
        protected_attr_name: str = "protected_attr",
        scores: Optional[ArrayLike] = None,
        reference_group: Optional[Any] = None,
        n_bins: int = 10,
    ):
        self.y_true = _to_array(y_true).astype(int)
        self.y_pred = _to_array(y_pred).astype(int)
        self.protected = _to_array(protected_attr)
        self.attr_name = protected_attr_name
        self.scores = _to_array(scores)
        self.n_bins = n_bins

        unique_groups = np.unique(self.protected)
        if len(unique_groups) < 2:
            raise ValueError("At least two protected groups are required")

        if reference_group is None:
            # Default reference group: the most frequent group
            values, counts = np.unique(self.protected, return_counts=True)
            self.reference_group = values[int(np.argmax(counts))]
        else:
            self.reference_group = reference_group

    def _group_mask(self, group: Any) -> np.ndarray:
        return self.protected == group

    def _compute_group_metrics(self, group: Any) -> GroupMetrics:
        mask = self._group_mask(group)
        y_true_g = self.y_true[mask]
        y_pred_g = self.y_pred[mask]
        cm = _confusion_matrix(y_true_g, y_pred_g)
        n = cm["n"]

        base_rate = float(np.mean(y_true_g)) if n > 0 else 0.0
        selection_rate = float(np.mean(y_pred_g)) if n > 0 else 0.0

        tpr = cm["tp"] / (cm["tp"] + cm["fn"]) if (cm["tp"] + cm["fn"]) > 0 else None
        fpr = cm["fp"] / (cm["fp"] + cm["tn"]) if (cm["fp"] + cm["tn"]) > 0 else None
        tnr = cm["tn"] / (cm["tn"] + cm["fp"]) if (cm["tn"] + cm["fp"]) > 0 else None
        fnr = cm["fn"] / (cm["fn"] + cm["tp"]) if (cm["fn"] + cm["tp"]) > 0 else None
        ppv = cm["tp"] / (cm["tp"] + cm["fp"]) if (cm["tp"] + cm["fp"]) > 0 else None
        npv = cm["tn"] / (cm["tn"] + cm["fn"]) if (cm["tn"] + cm["fn"]) > 0 else None

        calibration_error = None
        if self.scores is not None:
            scores_g = self.scores[mask]
            calibration_error = self._expected_calibration_error(y_true_g, scores_g)

        return GroupMetrics(
            group_value=group,
            n=n,
            base_rate=base_rate,
            selection_rate=selection_rate,
            tpr=tpr,
            fpr=fpr,
            tnr=tnr,
            fnr=fnr,
            ppv=ppv,
            npv=npv,
            calibration_error=calibration_error,
        )

    def _expected_calibration_error(
        self, y_true: np.ndarray, scores: np.ndarray
    ) -> Optional[float]:
        """Compute Expected Calibration Error using equal-width bins."""
        if len(y_true) == 0:
            return None
        bins = np.linspace(0.0, 1.0, self.n_bins + 1)
        ece = 0.0
        total = 0
        for i in range(self.n_bins):
            lo, hi = bins[i], bins[i + 1]
            if i == self.n_bins - 1:
                mask = (scores >= lo) & (scores <= hi)
            else:
                mask = (scores >= lo) & (scores < hi)
            if not np.any(mask):
                continue
            bin_acc = np.mean(y_true[mask])
            bin_conf = np.mean(scores[mask])
            ece += len(y_true[mask]) * abs(bin_acc - bin_conf)
            total += len(y_true[mask])
        return float(ece / total) if total > 0 else None

    def score(self) -> FairnessReport:
        groups = np.unique(self.protected)
        metrics: dict[Any, GroupMetrics] = {}
        for group in groups:
            metrics[group] = self._compute_group_metrics(group)

        ref = metrics[self.reference_group]

        dpd: dict[str, float] = {}
        dpr: dict[str, float] = {}
        eod: dict[str, float] = {}
        eoppd: dict[str, float] = {}
        ppd: dict[str, float] = {}
        cal_gap: dict[str, float] = {}
        di: dict[str, float] = {}

        for group, m in metrics.items():
            if group == self.reference_group:
                continue
            dpd[str(group)] = round(m.selection_rate - ref.selection_rate, 4)
            dpr[str(group)] = round(
                m.selection_rate / ref.selection_rate if ref.selection_rate > 0 else float("inf"), 4
            )
            di[str(group)] = dpr[str(group)]

            if m.tpr is not None and ref.tpr is not None and m.fpr is not None and ref.fpr is not None:
                eod[str(group)] = round(max(abs(m.tpr - ref.tpr), abs(m.fpr - ref.fpr)), 4)
                eoppd[str(group)] = round(m.tpr - ref.tpr, 4)
            else:
                eod[str(group)] = float("nan")
                eoppd[str(group)] = float("nan")

            if m.ppv is not None and ref.ppv is not None:
                ppd[str(group)] = round(m.ppv - ref.ppv, 4)
            else:
                ppd[str(group)] = float("nan")

            if m.calibration_error is not None and ref.calibration_error is not None:
                cal_gap[str(group)] = round(abs(m.calibration_error - ref.calibration_error), 4)
            else:
                cal_gap[str(group)] = float("nan")

        base_rates = [m.base_rate for m in metrics.values()]
        base_rate_parity = (max(base_rates) - min(base_rates)) <= 0.05
        impossibility_warning = not base_rate_parity

        return FairnessReport(
            protected_attr=self.attr_name,
            reference_group=self.reference_group,
            groups=metrics,
            demographic_parity_difference=dpd,
            demographic_parity_ratio=dpr,
            equalized_odds_difference=eod,
            equal_opportunity_difference=eoppd,
            predictive_parity_difference=ppd,
            calibration_gap=cal_gap,
            disparate_impact_ratio=di,
            base_rate_parity=base_rate_parity,
            impossibility_warning=impossibility_warning,
        )


def score_all_attributes(
    y_true: ArrayLike,
    y_pred: ArrayLike,
    protected_attrs: dict[str, ArrayLike],
    scores: Optional[ArrayLike] = None,
) -> dict[str, FairnessReport]:
    """Compute fairness reports for multiple protected attributes."""
    reports: dict[str, FairnessReport] = {}
    for name, attr in protected_attrs.items():
        scorer = FairnessScorer(
            y_true=y_true,
            y_pred=y_pred,
            protected_attr=attr,
            protected_attr_name=name,
            scores=scores,
        )
        reports[name] = scorer.score()
    return reports


if __name__ == "__main__":
    # Small deterministic example for smoke testing the engine itself
    np.random.seed(0)
    n = 1000
    protected = np.concatenate([np.zeros(600), np.ones(400)])
    y_true = np.concatenate([np.random.binomial(1, 0.3, 600), np.random.binomial(1, 0.2, 400)])
    y_pred = np.concatenate([np.random.binomial(1, 0.28, 600), np.random.binomial(1, 0.15, 400)])
    scores = np.concatenate([np.random.uniform(0, 0.6, 600), np.random.uniform(0, 0.5, 400)])

    scorer = FairnessScorer(y_true, y_pred, protected, protected_attr_name="group", scores=scores)
    report = scorer.score()
    import json
    print(json.dumps(report.to_dict(), indent=2))
