---
name: ai-bias-auditing-mitigation-advisor
description: Recommends tiered bias mitigation interventions (pre-processing, in-processing, post-processing) for each identified bias type and failing fairness metric, with fairness-accuracy trade-off estimates, implementation effort ratings, and a prioritized Mitigation Plan
---

## Purpose

This sub-skill translates the audit findings (Bias Taxonomy Report + Fairness Scorecard) into actionable remediation recommendations. It covers three tiers of intervention — pre-processing (fix the data), in-processing (fix the training), and post-processing (fix the outputs) — and for each recommendation provides: the specific algorithm or technique, the tool to use, the expected fairness gain, the expected accuracy cost, and the regulatory urgency.

The output is a prioritized **Mitigation Plan** — the actionable section of the final audit report that tells ML teams exactly what to do next.

---

## Inputs

| Input | Source | Required |
|-------|--------|---------|
| Fairness Scorecard | sub-fairness-scorer | Yes |
| Bias Taxonomy Report | sub-bias-detector | Yes |
| Audit Scope Document | sub-profile-intake | Yes |

---

## Workflow

### Step 1: Map Bias Types to Intervention Tiers

Use the following mapping to determine which intervention tier(s) are appropriate for each identified bias type:

| Bias Type | Primary Intervention Tier | Rationale |
|-----------|--------------------------|-----------|
| Historical/Societal | Pre-processing (reweighing, relabeling) | Bias is in training data labels; correct at data level |
| Measurement | Pre-processing (feature transformation, label correction) | Flawed measurement requires data-level fix |
| Aggregation | Pre-processing (stratified sampling) + In-processing (group-specific models) | Need representative subgroup data + possibly separate models |
| Evaluation | Pre-processing (benchmark replacement) | Fix the evaluation dataset |
| Deployment | Post-processing (threshold adjustment) + monitoring | Cannot retrain for deployment shift; adjust output or add monitoring |
| Representation | Pre-processing (oversampling, synthetic data augmentation) | Fix data imbalance before training |
| Automation | Process redesign (not an ML algorithm fix) | Requires human-in-the-loop design, training, and override mechanisms |

### Step 2: Map Failing Fairness Metrics to Algorithms

For each failing metric from the Fairness Scorecard, identify specific algorithms:

#### 2a. Demographic Parity Failures

**Pre-processing:**
- **Reweighing** (Kamiran & Calders, 2012): Assign higher/lower weights to training samples to equalize group selection rates
  - Tool: `aif360.algorithms.preprocessing.Reweighing`
  - Expected Fairness Gain: Demographic parity improvement of 20-60% (varies by data)
  - Expected Accuracy Cost: 0-5% reduction in overall accuracy
  - Effort: **Low** (no model retraining; weight adjustment only)
  - Citation: Kamiran, F., & Calders, T. (2012). Data preprocessing techniques for classification without discrimination. *KAIS*, 33(1), 1–33.

- **Disparate Impact Remover** (Feldman et al., 2015): Transform feature values to remove correlation with protected attributes while preserving rank ordering
  - Tool: `aif360.algorithms.preprocessing.DisparateImpactRemover`
  - Expected Fairness Gain: Significant DI ratio improvement; may fully satisfy 4/5ths rule
  - Expected Accuracy Cost: 2-8% reduction in accuracy (varies with repair_level parameter)
  - Effort: **Low-Medium** (data transformation; model retrain required)
  - Citation: Feldman, M., Friedler, S., Moeller, J., Scheidegger, C., & Venkatasubramanian, S. (2015). Certifying and removing disparate impact. *KDD 2015*.

**In-processing:**
- **Exponentiated Gradient with DemographicParity constraint** (Agarwal et al., 2018): Train a sequence of classifiers with demographic parity as a constraint; select the best trade-off on the Pareto frontier
  - Tool: `fairlearn.reductions.ExponentiatedGradient(constraints=DemographicParity())`
  - Expected Fairness Gain: Direct optimization of demographic parity; high effectiveness
  - Expected Accuracy Cost: 2-10% accuracy reduction (depends on data and constraint tolerance)
  - Effort: **Medium** (requires model retraining; hyperparameter tuning needed)
  - Citation: Agarwal, A., Beygelzimer, A., Dudík, M., Langford, J., & Wallach, H. (2018). A reductions approach to fair classification. *ICML 2018*. https://arxiv.org/abs/1803.02453

#### 2b. Equalized Odds / Equal Opportunity Failures

**In-processing:**
- **Exponentiated Gradient with EqualizedOdds constraint** (Agarwal et al., 2018):
  - Tool: `fairlearn.reductions.ExponentiatedGradient(constraints=EqualizedOdds())`
  - Expected Fairness Gain: Direct constraint satisfaction; high effectiveness
  - Expected Accuracy Cost: 3-15% (stronger constraint than demographic parity)
  - Effort: **Medium**
  - Citation: Agarwal et al. (2018). *ICML 2018*.

- **Adversarial Debiasing** (Zhang et al., 2018): Train a classifier to maximize predictive accuracy while an adversary tries to predict the protected attribute from the predictions
  - Tool: `aif360.algorithms.inprocessing.AdversarialDebiasing`
  - Expected Fairness Gain: Moderate to high; effective for equalized odds
  - Expected Accuracy Cost: 1-8%
  - Effort: **High** (requires neural network architecture; longer training)
  - Citation: Zhang, B.H., Lemoine, B., & Mitchell, M. (2018). Mitigating unwanted biases with adversarial learning. *AIES 2018*. https://doi.org/10.1145/3278721.3278779

- **Prejudice Remover** (Kamishima et al., 2012): Add fairness-aware regularization term to logistic regression objective
  - Tool: `aif360.algorithms.inprocessing.PrejudiceRemover`
  - Expected Fairness Gain: Moderate
  - Expected Accuracy Cost: 2-7%
  - Effort: **Medium** (limited to logistic regression models)
  - Citation: Kamishima, T., Akaho, S., Asoh, H., & Sakuma, J. (2012). Fairness-aware classifier with prejudice remover regularizer. *ECML PKDD 2012*.

**Post-processing:**
- **Threshold Optimizer** (Hardt et al., 2016): Derive group-specific decision thresholds that satisfy equalized odds or equal opportunity while maximizing overall accuracy
  - Tool: `fairlearn.postprocessing.ThresholdOptimizer(constraints="equalized_odds")`
  - Expected Fairness Gain: Can exactly satisfy equalized odds / equal opportunity constraint
  - Expected Accuracy Cost: Small (optimal given the fairness constraint)
  - Effort: **Low** (no model retraining; threshold search only)
  - Citation: Hardt, M., Price, E., & Srebro, N. (2016). Equality of opportunity in supervised learning. *NeurIPS 2016*.

- **Calibrated Equalized Odds Postprocessing** (Pleiss et al., 2017): Mix the group-specific probability scores to equalize FPR and FNR while maintaining calibration
  - Tool: `aif360.algorithms.postprocessing.CalibratedEqOddsPostprocessing`
  - Expected Fairness Gain: High for equalized odds; partially maintains calibration
  - Expected Accuracy Cost: 1-5%
  - Effort: **Low-Medium**
  - Citation: Pleiss, G., Raghavan, M., Wu, F., Kleinberg, J., & Weinberger, K.Q. (2017). On fairness and calibration. *NeurIPS 2017*.

#### 2c. Predictive Parity Failures

**Post-processing:**
- **Reject Option Classification** (Kamiran et al., 2012): For predictions near the decision boundary, flip decisions to favor the unprivileged group
  - Tool: `aif360.algorithms.postprocessing.RejectOptionClassification`
  - Expected Fairness Gain: Moderate improvement in predictive parity
  - Expected Accuracy Cost: Small (only near-threshold cases affected)
  - Effort: **Low**
  - Citation: Kamiran, F., Karim, A., & Zhang, X. (2012). Decision theory for discrimination-aware classification. *ICDM 2012*.

#### 2d. Representation Bias (Training Data Imbalance)

**Pre-processing:**
- **Oversampling (SMOTE)**: Generate synthetic samples for underrepresented groups
  - Tool: `imblearn.over_sampling.SMOTE` (apply per protected group)
  - Expected Fairness Gain: Significant for representation bias; moderate for downstream metrics
  - Expected Accuracy Cost: Potential overfitting if oversampled class is too small; monitor validation
  - Effort: **Low-Medium**
  - Note: Use group-stratified SMOTE to avoid generating synthetic samples that cross group boundaries

- **Optimized Preprocessing** (Calmon et al., 2017): Probabilistically transform dataset to reduce both discrimination and individual distortion
  - Tool: `aif360.algorithms.preprocessing.OptimPreproc`
  - Expected Fairness Gain: High for representation + measurement bias combined
  - Expected Accuracy Cost: 1-5%
  - Effort: **Medium-High**
  - Citation: Calmon, F., et al. (2017). Optimized pre-processing for discrimination prevention. *NeurIPS 2017*.

#### 2e. Proxy Variable Mitigation

**Pre-processing:**
- **Feature exclusion**: Remove confirmed high-risk proxy variables from model features
  - Expected Fairness Gain: Eliminates direct proxy channel; does not address all bias
  - Expected Accuracy Cost: Varies widely (depends on predictive power of the proxy feature)
  - Effort: **Low** (feature removal)
  - Note: Confirm with domain experts that the feature's predictive value can be replaced before removing

- **Learning Fair Representations (LFR)** (Zemel et al., 2013): Encode inputs into a fair intermediate representation that loses information about protected attributes while preserving other relevant information
  - Tool: `aif360.algorithms.preprocessing.LFR`
  - Expected Fairness Gain: High (removes protected attribute information from representation)
  - Expected Accuracy Cost: 3-10%
  - Effort: **High** (requires neural encoder training)
  - Citation: Zemel, R., Wu, Y., Swersky, K., Pitassi, T., & Dwork, C. (2013). Learning fair representations. *ICML 2013*.

#### 2f. Automation Bias Mitigation

**Process Redesign (Non-Algorithmic):**
- Mandatory uncertainty display: Show model confidence scores and confidence intervals to decision-makers
- Structured override mechanism: Require decision-makers to document reason for following/overriding model recommendation
- Bias-awareness training: Train decision-makers on automation bias and group performance disparities
- Counterfactual comparison: For each model decision, show decision-maker: "If this individual's [protected attribute] were [other value], the model would predict [X]"
- Audit trail: Log all decisions with protected attribute distribution statistics for ongoing monitoring

Note: There is no ML algorithm that addresses automation bias — it requires organizational process change.

### Step 3: Fairness-Accuracy Trade-off Analysis

For each recommended intervention, estimate the trade-off:

```
TRADE-OFF MATRIX (Illustrative; calibrate against SECOND-KNOWLEDGE-BRAIN research)

Intervention                          | Fairness Gain | Accuracy Cost | Effort
──────────────────────────────────────|──────────────|──────────────|───────
Reweighing (AIF360)                  | Medium-High   | Low (0-5%)   | Low
Threshold Optimizer (Fairlearn)       | High          | Low (0-3%)   | Low
Reject Option Classification (AIF360) | Medium        | Low (0-2%)   | Low
DisparateImpactRemover (AIF360)       | High          | Medium (2-8%)| Low-Med
Calibrated EqOdds (AIF360)           | High          | Low-Med      | Low-Med
Exponentiated Gradient (Fairlearn)    | High          | Medium (3-10%)| Medium
Prejudice Remover (AIF360)            | Medium        | Medium (2-7%)| Medium
Adversarial Debiasing (AIF360)        | High          | Low-Med (1-8%)| High
LFR (AIF360)                          | High          | Medium-High  | High
OptimPreproc (AIF360)                 | High          | Medium (1-5%)| High
```

Present as a table with the specific values estimated for this model context.

### Step 4: Priority Scoring

For each recommended intervention, calculate priority score:

```
Priority Score = (Regulatory Urgency [1-5]) × (Expected Fairness Gain [1-5]) ÷ (Implementation Effort [1-5])

Regulatory Urgency:
  5 = EU AI Act non-compliance / EEOC violation risk (DI Ratio < 0.80)
  4 = Significant regulatory concern (metric failure in high-risk domain)
  3 = Moderate regulatory concern (metric failure; regulatory guidance exists)
  2 = Best practice recommendation (metric passes threshold but below ideal)
  1 = Proactive improvement (metric passes; improvement for future-proofing)

Expected Fairness Gain:
  5 = Expected to bring failing metric to pass
  4 = Expected significant improvement (>50% reduction in metric gap)
  3 = Moderate improvement expected (25-50% reduction)
  2 = Small improvement expected (<25% reduction)
  1 = Minimal direct impact on the specific metric

Implementation Effort:
  5 = Very high (new model architecture, 3+ months)
  4 = High (model retrain + significant engineering, 1-3 months)
  3 = Medium (model retrain, 2-4 weeks)
  2 = Low-medium (data transformation + retrain, 1-2 weeks)
  1 = Low (threshold/weight change only, <1 week)
```

Rank recommendations by Priority Score descending.

### Step 5: Compliance Pathway Mapping

For each recommendation, map to the specific regulatory requirement it addresses:

| Recommendation | EU AI Act Article | NIST AI RMF Function | EEOC Standard |
|----------------|------------------|---------------------|---------------|
| Reweighing | Art. 10 (data quality) | MEASURE 2.5, MANAGE 2.2 | Supports 4/5ths defense |
| Threshold Optimizer | Art. 15 (accuracy by group) | MEASURE 2.7, MANAGE 2.2 | Directly improves DI ratio |
| ... | ... | ... | ... |

### Step 6: Implementation Roadmap

**Immediate (0-30 days):**
- All "Low Effort" interventions that address regulatory violations
- Process redesign items (automation bias)
- Documentation updates required for compliance

**Short-term (1-3 months):**
- "Medium Effort" model retrain interventions
- Benchmark dataset updates (evaluation bias)
- Ongoing monitoring setup

**Long-term (3-12 months):**
- "High Effort" architectural changes (adversarial debiasing, LFR)
- Training data collection improvements (representation bias long-term fix)
- Intersectional analysis as data grows

### Step 7: Compile Mitigation Plan

```
MITIGATION PLAN
───────────────
Based on: Fairness Scorecard + Bias Taxonomy Report
Analyst: sub-mitigation-advisor

PRIORITY INTERVENTIONS (ranked by Priority Score)

Priority 1: [Intervention Name]
  Tier: [Pre / In / Post-processing]
  Addresses: [bias type and/or failing metric]
  Tool: [specific tool/class]
  Expected Fairness Gain: [estimate]
  Expected Accuracy Cost: [estimate]
  Effort: [Low / Medium / High]
  Regulatory Urgency: [Critical / High / Medium / Low]
  Regulatory Articles Addressed: [list]
  Implementation Steps: [brief numbered steps]
  Citation: [Author, year, URL]

[Repeat for each recommendation, in priority order]

PERFORMANCE/FAIRNESS TRADE-OFF TABLE
  [Table of all interventions with fairness gain vs. accuracy cost]

AUTOMATION BIAS PROCESS RECOMMENDATIONS
  [Non-algorithmic process changes; if automation bias flagged]

IMPLEMENTATION ROADMAP
  Immediate (0-30 days): [actions]
  Short-term (1-3 months): [actions]
  Long-term (3-12 months): [actions]

RESIDUAL RISKS AFTER MITIGATION
  [Bias types or metrics that are unlikely to be fully resolved even after recommended interventions]
  [Note: if impossibility theorem prevents full resolution, state this explicitly]
```

---

## Outputs

- **Mitigation Plan** (included in final audit report Section 4)
- Priority-ranked intervention list
- Performance/fairness trade-off table
- Implementation roadmap
- Regulatory compliance pathway per recommendation

---

## Quality Gate

Before passing the Mitigation Plan to the main harness for synthesis, verify:

- [ ] At least one intervention recommended for each identified bias type from Bias Taxonomy Report
- [ ] At least one intervention recommended for each failing metric from Fairness Scorecard
- [ ] Each recommendation cites an authoritative source (peer-reviewed paper or toolkit documentation)
- [ ] Each recommendation has: Tier, Tool, Expected Fairness Gain, Expected Accuracy Cost, Effort, Regulatory Urgency
- [ ] Priority scores computed and interventions ranked
- [ ] Trade-off table is complete
- [ ] Implementation roadmap is realistic (Low effort = immediate; High effort = long-term)
- [ ] Automation bias addressed if flagged in Audit Scope Document (process recommendation, not just algorithmic)
- [ ] Residual risks after mitigation are explicitly acknowledged
- [ ] If impossibility theorem prevents full resolution of a metric conflict, this is stated explicitly rather than promising unachievable full compliance
