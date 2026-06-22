---
name: ai-bias-auditing-fairness-scorer
description: Computes multi-dimensional fairness metrics across all protected groups, benchmarks against EU AI Act and NIST AI RMF thresholds, explicitly handles impossibility theorem conflicts, and produces a Fairness Scorecard with an overall A–F grade
---

## Purpose

This sub-skill operationalizes the mathematical fairness literature into a structured scoring workflow. It computes six core fairness metrics for each protected group, benchmarks each metric against regulatory and research-derived thresholds, detects impossibility theorem conflicts when they arise, and synthesizes the results into a single **Fairness Scorecard** with an overall grade.

Critically, this sub-skill never oversimplifies by selecting a single "winner" metric. It presents the full multi-metric picture and explicitly flags when metrics are in mathematical tension — a pattern that is the norm rather than the exception in real-world ML systems (Chouldechova 2017, Kleinberg et al. 2016).

---

## Inputs

| Input | Source | Required |
|-------|--------|---------|
| Audit Scope Document | sub-profile-intake | Yes |
| Bias Taxonomy Report | sub-bias-detector | Yes |
| Model predictions (Ŷ) for each individual in test set | User-provided | Preferred |
| True labels (Y) for each individual in test set | User-provided | Preferred |
| Protected attribute values (A) for each individual | User-provided | Preferred |
| Predicted probability scores (s) for each individual | User-provided | Optional (needed for calibration) |

**If model output data is unavailable:** Switch to documentation review mode. Report only metrics that can be computed from available statistics, and clearly flag all others as "Not Computable — [reason]."

---

## Workflow

### Step 0: Evaluation Framework Selection (shared sub-skill)

Before computing any fairness metric, invoke **sub-evaluation-framework-selector**
with the Audit Scope Document to produce a **Framework Selection Record**.

1. Pass domain, risk level, jurisdiction, model type, and protected attributes.
2. Receive: primary metric, secondary metrics, thresholds, impossibility flag,
   and special-mode flags.
3. Use the Framework Selection Record to drive the rest of the scoring workflow.
4. If the framework selector is unavailable, fall back to the domain-to-metric
   mapping in SECOND-KNOWLEDGE-BRAIN.md Section 8.

### Step 1: Data Preparation and Group Identification

1. From the Audit Scope Document and the Framework Selection Record produced by
   sub-evaluation-framework-selector, identify all protected attributes and their group values
2. For each protected attribute, identify the reference group (typically: the majority group, or the group historically favored by the model)
3. Construct the confusion matrix for each group:
   | Group | TP | FP | FN | TN | n |
   |-------|----|----|----|----|---|
   | Reference | ... | ... | ... | ... | ... |
   | Protected_1 | ... | ... | ... | ... | ... |
4. Calculate base rates: P(Y=1 | A=a) for each group
5. Flag if base rates differ between groups (critical for impossibility theorem analysis)

### Step 1b: Invoke Shared Scoring Engine (sub-scoring-engine)

When numerical predictions and labels are available, invoke
**sub-scoring-engine** via `tools/scoring_engine.py` to compute all
per-group confusion-matrix metrics and fairness gaps in a single deterministic
pass. The resulting Fairness Report is used to populate the scorecard tables
below. If the Python environment is unavailable, compute the metrics manually
following the formulas in this document.

### Step 2: Compute Demographic Parity Metrics

**Mathematical Definition:**
- Demographic Parity holds when: P(Ŷ=1 | A=0) = P(Ŷ=1 | A=1)
- Demographic Parity Difference (DPD) = P(Ŷ=1 | A=1) − P(Ŷ=1 | A=0)
- Demographic Parity Ratio (DPR) = P(Ŷ=1 | A=1) / P(Ŷ=1 | A=0)

**Thresholds:**
- |DPD| ≤ 0.05 → Pass (NIST AI RMF MEASURE 2.5 guidance)
- DPR ≥ 0.80 → Pass (EEOC 4/5ths rule; legal threshold for disparate impact)

**Calculation:**
```
For each protected group A=1 vs. reference group A=0:
  selection_rate_protected = (TP_protected + FP_protected) / n_protected
  selection_rate_reference = (TP_reference + FP_reference) / n_reference
  DPD = selection_rate_protected - selection_rate_reference
  DPR = selection_rate_protected / selection_rate_reference
```

**Citation:** Calders, T., & Verwer, S. (2010). Three naive Bayes approaches for discrimination-free classification. *Data Mining and Knowledge Discovery*, 21(2), 277–292.

**Limitation note:** Demographic parity does not require equal accuracy — a model that gives everyone the same (wrong) outcome satisfies demographic parity. It is the appropriate primary metric when the base rate truly should be equal across groups (e.g., arbitrary discrimination), but problematic when base rates legitimately differ.

### Step 3: Compute Equalized Odds Metrics

**Mathematical Definition:**
- Equalized Odds holds when: P(Ŷ=1 | Y=y, A=0) = P(Ŷ=1 | Y=y, A=1) for y ∈ {0, 1}
- This requires equal True Positive Rate (TPR) AND equal False Positive Rate (FPR) across groups

**Metrics:**
- TPR_group = TP_group / (TP_group + FN_group)
- FPR_group = FP_group / (FP_group + TN_group)
- Equalized Odds Difference (EOD) = max(|TPR_A0 − TPR_A1|, |FPR_A0 − FPR_A1|)

**Threshold:**
- |TPR_A0 − TPR_A1| ≤ 0.05 AND |FPR_A0 − FPR_A1| ≤ 0.05 → Pass

**Citation:** Hardt, M., Price, E., & Srebro, N. (2016). Equality of opportunity in supervised learning. *NeurIPS 2016*. https://arxiv.org/abs/1610.02413

**Domain relevance:** Equalized Odds is especially important in high-stakes domains where both false positives and false negatives have significant consequences for different groups (criminal justice: FP = wrongful detention; FN = missed dangerous individual; hiring: FP = cost of hiring unqualified candidate; FN = denial of opportunity to qualified candidate).

### Step 4: Compute Equal Opportunity Metric

**Mathematical Definition:**
- Equal Opportunity holds when: P(Ŷ=1 | Y=1, A=0) = P(Ŷ=1 | Y=1, A=1)
- i.e., all qualified individuals, regardless of protected attribute, have an equal probability of being correctly identified

**Metric:**
- Equal Opportunity Difference (EOppD) = TPR_A1 − TPR_A0

**Threshold:**
- |EOppD| ≤ 0.05 → Pass

**Citation:** Hardt, M., Price, E., & Srebro, N. (2016). *NeurIPS 2016*. https://arxiv.org/abs/1610.02413

**Domain relevance:** Equal Opportunity is particularly appropriate for hiring and admissions contexts where the primary concern is not denying opportunity to qualified members of protected groups (false negatives). It is less demanding than full equalized odds as it does not constrain FPR.

### Step 5: Compute Predictive Parity Metric

**Mathematical Definition:**
- Predictive Parity holds when: P(Y=1 | Ŷ=1, A=0) = P(Y=1 | Ŷ=1, A=1)
- i.e., the precision (Positive Predictive Value / PPV) is equal across groups
- When the model says "positive outcome likely," that prediction is equally accurate for all groups

**Metric:**
- PPV_group = TP_group / (TP_group + FP_group)
- Predictive Parity Difference (PPD) = PPV_A1 − PPV_A0

**Threshold:**
- |PPD| ≤ 0.05 → Pass

**Citation:** Chouldechova, A. (2017). Fair prediction with disparate impact: A study of bias in recidivism prediction instruments. *Big Data*, 5(2), 153–163. https://doi.org/10.1089/big.2016.0047

**Domain relevance:** Predictive parity is emphasized by tool developers (e.g., Northpointe's defense of COMPAS) as it ensures that a given risk score means the same thing regardless of group membership. It is appropriate when the tool is primarily being used to assign risk scores, and when decision-makers need to trust the score equally across groups.

### Step 6: Compute Calibration

**Mathematical Definition:**
- Calibration holds when: P(Y=1 | Ŷ=s, A=a) = s for all s ∈ [0,1] and all groups a
- i.e., if the model says 70% probability, 70% of individuals with that score in each group actually have the positive outcome

**Metric:**
- Expected Calibration Error (ECE) per group: divide predictions into 10 bins by predicted probability; compute average |bin_accuracy − bin_confidence| weighted by bin size
- Calibration Gap = |ECE_A0 − ECE_A1|

**Threshold:**
- ECE_group ≤ 0.05 for all groups → Pass
- |Calibration Gap| ≤ 0.02 → No differential calibration bias

**Citation:** Pleiss, G., Raghavan, M., Wu, F., Kleinberg, J., & Weinberger, K.Q. (2017). On fairness and calibration. *NeurIPS 2017*. https://arxiv.org/abs/1709.02012

### Step 7: Compute Disparate Impact Ratio (EEOC Standard)

Already computed in sub-bias-detector; include in scorecard for regulatory completeness.

**Threshold:** DI Ratio ≥ 0.80 → Pass (EEOC 4/5ths rule)

### Step 8: Impossibility Theorem Analysis

**Critical Step — Do Not Skip.**

1. **Check base rate parity:** Is P(Y=1 | A=0) ≈ P(Y=1 | A=1)?
   - If YES (base rates approximately equal): All metrics can theoretically be satisfied simultaneously. Note this as favorable context.
   - If NO (base rates substantially differ): Proceed to impossibility analysis.

2. **Chouldechova Impossibility Check (2017):**
   - When base rates differ between groups, it is mathematically impossible for a non-trivial classifier to simultaneously satisfy:
     - Calibration (equal PPV for equal scores)
     - Equal TPR (Equal Opportunity)
     - Equal FPR (part of Equalized Odds)
   - State: "Because base rates differ between [Group A] (P(Y=1) = X%) and [Group B] (P(Y=1) = Y%), the model cannot simultaneously satisfy calibration AND equalized odds. A choice must be made."
   - Cite: Chouldechova, A. (2017). *Big Data*, 5(2), 153–163.

3. **Kleinberg et al. Impossibility Check (2016):**
   - When base rates differ, well-calibrated risk scores cannot simultaneously equalize FPR and FNR across groups.
   - Cite: Kleinberg, J., Mullainathan, S., & Raghavan, M. (2016). Inherent trade-offs in the fair determination of risk scores. *ITCS 2017*. https://arxiv.org/abs/1609.05807

4. **Recommended metric hierarchy for this domain:**
   - **Hiring/Credit:** Prioritize Equal Opportunity (prevent false negatives for protected groups); note trade-off with predictive parity
   - **Healthcare:** Prioritize Equalized Odds (both false positives and false negatives have clinical consequences)
   - **Criminal Justice:** Calibration + Equal Opportunity at minimum; note Chouldechova impossibility if base rates differ
   - **Other:** Recommend stakeholder consultation to choose primary metric based on values

5. **State the practical implication:** "The organization must make a principled, documented choice about which fairness criterion to prioritize. This choice has ethical and legal implications and should be made with legal counsel, affected community input, and senior leadership approval."

### Step 9: Apply Regulatory Thresholds

For each metric, benchmark against regulatory standards:

| Metric | EU AI Act Threshold | NIST AI RMF Threshold | EEOC Standard |
|--------|--------------------|-----------------------|---------------|
| Demographic Parity Difference | Not specified; "fair" required | ≤ 0.05 recommended | DI Ratio ≥ 0.80 |
| Equalized Odds Difference | Not specified; "accuracy" by group required (Art. 15) | ≤ 0.05 recommended | Not specified |
| Equal Opportunity Difference | Not specified | ≤ 0.05 recommended | Not specified |
| Predictive Parity Difference | Not specified | ≤ 0.05 recommended | Not specified |
| Calibration Error (by group) | Implicit in Art. 15 accuracy requirement | ≤ 0.05 per group | Not specified |
| Disparate Impact Ratio | Not specified numerically | Not specified numerically | ≥ 0.80 (4/5ths rule) |

**Note:** The EU AI Act does not specify exact numerical thresholds — it requires "appropriate" bias testing and documentation. NIST AI RMF 0.05 thresholds are guidance-level recommendations from MEASURE 2.5. Organizations should consult legal counsel for jurisdiction-specific compliance determinations.

### Step 10: Assign Overall Fairness Grade

**Grading Rubric:**

| Grade | Criteria |
|-------|---------|
| **A** | All 6 metrics pass for all protected groups; no regulatory violations; no critical bias in Bias Taxonomy Report |
| **B** | 1-2 metrics fail for 1 protected group by small margin (≤0.03 above threshold); no regulatory violations; low-moderate severity bias types |
| **C** | 2-4 metric failures across protected groups; regulatory concern (DI Ratio < 0.80 for one group); moderate severity bias (rating 3) |
| **D** | 4+ metric failures; regulatory non-compliance likely (DI Ratio < 0.80 for multiple groups; Art. 15 EU AI Act concern); high severity bias (rating 4) |
| **F** | Severe metric failures across multiple groups; clear regulatory non-compliance; critical bias types (rating 5); deployment not recommended without substantial remediation |

**Weighted Score Approach (alternative to letter grade):**
```
Fairness Score (0-100) = 
  (Demographic Parity pass × 15) +
  (Equalized Odds pass × 20) +
  (Equal Opportunity pass × 20) +
  (Predictive Parity pass × 15) +
  (Calibration pass × 15) +
  (Disparate Impact Ratio pass × 15)
  [All evaluated across all protected groups; partial credit for near-threshold performance]
```

### Step 11: Compile Fairness Scorecard

```
FAIRNESS SCORECARD
──────────────────
Based on: Audit Scope Document + Bias Taxonomy Report
Analyst: sub-fairness-scorer

FAIRNESS METRICS BY PROTECTED GROUP
  | Metric | Group | Value | Threshold | Status |
  |--------|-------|-------|-----------|--------|
  | Demographic Parity Difference | [Group] | [value] | ≤ 0.05 | Pass/Fail |
  | Demographic Parity Ratio | [Group] | [value] | ≥ 0.80 | Pass/Fail |
  | Equalized Odds Difference | [Group] | [value] | ≤ 0.05 | Pass/Fail |
  | Equal Opportunity Difference | [Group] | [value] | ≤ 0.05 | Pass/Fail |
  | Predictive Parity Difference | [Group] | [value] | ≤ 0.05 | Pass/Fail |
  | Calibration Error (group) | [Group] | [value] | ≤ 0.05 | Pass/Fail |

IMPOSSIBILITY THEOREM ANALYSIS
  Base Rate Parity: [Equal / Unequal — by how much]
  Conflicts Detected: [Chouldechova (calibration vs. equalized odds) / Kleinberg (FPR-FNR) / None]
  Recommended Primary Metric for This Domain: [metric + rationale]
  Trade-off Implication: [Plain English explanation]

REGULATORY COMPLIANCE SNAPSHOT
  EU AI Act Art. 10 (data quality/bias testing): [Pass/Concern/Fail]
  EU AI Act Art. 15 (accuracy by group): [Pass/Concern/Fail]
  EEOC 4/5ths Rule (all groups): [Pass/Fail]
  NIST AI RMF MEASURE 2.5/2.7: [Aligned/Partially/Not Aligned]

OVERALL FAIRNESS GRADE: [A / B / C / D / F]
  Rationale: [2-3 sentences explaining the grade]
  Confidence Level: [High / Medium / Low — based on data availability]
  Data Limitations: [Any caveats on metric reliability]
```

---

## Outputs

- **Fairness Scorecard** (passed to sub-mitigation-advisor and included in final report)
- Numerical values for all 6 fairness metrics per protected group
- Impossibility theorem analysis
- Regulatory compliance snapshot
- Overall fairness grade (A–F)

---

## Quality Gate

Before passing the Fairness Scorecard to sub-mitigation-advisor, verify:

- [ ] sub-evaluation-framework-selector invoked and Framework Selection Record used
- [ ] sub-scoring-engine invoked (or manual equivalent documented) when model outputs are available
- [ ] All 6 fairness metrics computed for all protected groups (or data unavailability documented per metric)
- [ ] Each metric threshold is sourced from a specific regulatory or peer-reviewed citation (not an ad hoc choice)
- [ ] Base rate parity check completed
- [ ] Impossibility theorem analysis completed (not skipped even if no conflict found — explicitly state "no conflict detected")
- [ ] Regulatory compliance snapshot covers all applicable frameworks from Audit Scope Document
- [ ] Fairness grade is consistent with individual metric scores (no unjustified overrides)
- [ ] Confidence level and data limitations clearly stated
- [ ] If data was unavailable for any metric, pre-deployment guidance substituted and clearly labeled
