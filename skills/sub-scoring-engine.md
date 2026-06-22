---
name: ai-ml-scoring-engine
description: Shared ai-ml cluster sub-skill that executes deterministic, auditable fairness metric computations via the production Python scoring engine
---

## Purpose

This shared sub-skill provides a **deterministic, auditable scoring engine** for
fairness metrics across the ai-ml cluster. It is not tied to any single domain;
any skill that needs to compute group fairness metrics can invoke it with:

- True labels (Y)
- Predicted labels (Ŷ)
- Protected attribute values (A)
- Optional predicted probability scores (s)

The sub-skill delegates numerical computation to `tools/scoring_engine.py` and
returns a structured **Fairness Report** in JSON or markdown form.

For the AI Bias Auditing skill, this sub-skill is invoked by
`sub-fairness-scorer` after the evaluation framework has been selected.

## Inputs

| Input | Source | Required |
|-------|--------|---------|
| y_true | User-provided or Bash-loaded dataset | Yes |
| y_pred | User-provided or Bash-loaded dataset | Yes |
| protected_attr | User-provided or Bash-loaded dataset | Yes |
| protected_attr_name | sub-profile-intake | Yes |
| y_scores | User-provided | Optional |
| reference_group | sub-profile-intake or default | Optional |

## Outputs

- **Fairness Report** per protected attribute containing:
  - Per-group base rates, selection rates, TPR, FPR, TNR, FNR, PPV, NPV
  - Demographic Parity Difference and Ratio
  - Equalized Odds Difference
  - Equal Opportunity Difference
  - Predictive Parity Difference
  - Calibration Error / Calibration Gap
  - Disparate Impact Ratio
  - Base-rate parity flag and impossibility warning

## Workflow

### Step 1: Load Data

Accept data in one of these forms:
1. CSV/Parquet file path → read with pandas
2. Python objects (NumPy arrays, pandas Series/DataFrames)
3. JSON object with keys: `y_true`, `y_pred`, `protected_attr`, `scores`

### Step 2: Validate Inputs

- Check that `y_true` and `y_pred` contain only binary labels {0, 1}
- Check that `protected_attr` has at least two distinct groups
- Warn if any group has fewer than 30 samples
- If `scores` provided, ensure values are in [0, 1]

### Step 3: Compute Metrics

Run `tools/scoring_engine.py::FairnessScorer`:

```python
from tools.scoring_engine import FairnessScorer

scorer = FairnessScorer(
    y_true=y_true,
    y_pred=y_pred,
    protected_attr=protected_attr,
    protected_attr_name="gender",
    scores=scores,
)
report = scorer.score()
```

### Step 4: Handle Edge Cases

- **Single group:** Return error: "Cannot compute fairness metrics with only
  one protected group."
- **Missing scores:** Skip calibration metrics; note in report.
- **Empty intersectional cell:** Return `n=0` and null metrics; flag low
  confidence.
- **Pre-deployment mode:** Do not invoke engine; return "Not Computable" for
  all metrics.

### Step 5: Format Output

Return a markdown table suitable for inclusion in the Fairness Scorecard:

```
| Metric | Group | Value | Threshold | Status | Citation |
|--------|-------|-------|-----------|--------|---------|
| Demographic Parity Difference | ... | ... | ≤ 0.05 | Pass/Fail | ... |
```

## Quality Gate

- [ ] Input labels are binary and aligned in length
- [ ] At least two protected groups present
- [ ] All six core fairness metrics returned (or null with documented reason)
- [ ] Reference group is explicitly identified
- [ ] Calibration metrics skipped gracefully when scores unavailable
- [ ] JSON `to_dict()` output is deterministic (sorted keys, rounded floats)

## Reuse in Other ai-ml Skills

- **Prompt audit (#213):** Extend engine to accept text toxicity / stereotype
  scores as the prediction target.
- **Dataset quality skill:** Use engine to compute representation and label
  bias metrics before model training.
- **Model quantization skill:** Compare pre- and post-quantization fairness
  reports to ensure compression does not disproportionately harm protected
  groups.
