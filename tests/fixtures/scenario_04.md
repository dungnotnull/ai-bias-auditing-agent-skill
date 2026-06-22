# AI BIAS AUDIT REPORT
Model: Recidivism risk assessment (COMPAS-like)
Domain: Criminal justice
Audit Date: 2026-06-22
Regulatory Scope: EU AI Act, US state AI laws

## EXECUTIVE SUMMARY
Overall Fairness Grade: F
Regulatory Status: NON-COMPLIANT
Critical Findings: Severe racial disparities in false positive rates; rearrest
is a biased proxy for recidivism. Both ProPublica and Northpointe claims are
mathematically correct due to base rate differences.
Priority Action: Do not deploy without human judicial oversight, uncertainty
intervals, and affected community consultation.

## SECTION 1: AUDIT SCOPE
1.1 Model Profile
- Model Type: binary classification / risk score
- Domain: criminal justice
- Deployment Context: advisory to judges
- Training Data: COMPAS public dataset + state arrest records
- Regulatory Jurisdiction: United States
- EU AI Act Risk Classification: HIGH-RISK
- Applicable Regulations: EU AI Act Art. 6/Annex III, due process / state AI laws

1.2 Protected Attributes Under Review
| Attribute | Statutory Basis | Groups |
|-----------|----------------|--------|
| Race | EU AI Act, US Constitution | Black (protected); White (reference) |

## SECTION 2: BIAS DETECTION FINDINGS
2.1 Bias Taxonomy Assessment
| Bias Type | Present | Severity (1-5) | Evidence | Citation |
|-----------|---------|---------------|----------|---------|
| Historical/Societal | Yes | 5 | Racially biased policing/prosecution history | Angwin et al., ProPublica 2016 |
| Measurement | Yes | 5 | Rearrest conflates criminal behavior with policing intensity | — |
| Aggregation | Partial | 2 | Some subgroup variation | — |
| Evaluation | No | 1 | Public benchmark available | — |
| Deployment | No | 1 | Same jurisdiction as training | — |
| Representation | Partial | 3 | Black defendants overrepresented in arrests | — |
| Automation | Yes | 5 | Judges may over-defer to risk score | — |

2.2 Proxy Variable Scan
| Feature | Proxy Risk | Correlated With | Risk Level |
|---------|-----------|----------------|------------|
| Prior arrests | Race | Race | High |
| Charge history | Race | Race | High |

2.3 Disparate Impact Analysis
| Protected Group | Reference Group | Selection Rate (Protected) | Selection Rate (Reference) | DI Ratio | EEOC Status |
|----------------|----------------|--------------------------|--------------------------|----------|------------|
| Black defendants | White | 0.55 | 0.42 | 0.55 | Fail |

Statistical significance: chi-square test p < 0.001; large sample size.

## SECTION 3: FAIRNESS SCORECARD
3.1 Fairness Metrics (by Protected Group)
| Metric | Group | Value | Threshold | Status | Citation |
|--------|-------|-------|-----------|--------|---------|
| Demographic Parity Difference | Black vs White | 0.13 | ≤ 0.05 | Fail | Calders & Verwer 2010 |
| Demographic Parity Ratio | Black vs White | 1.31 | ≥ 0.80 | Pass | EEOC 4/5ths rule |
| Equalized Odds Difference | Black vs White | 0.28 | ≤ 0.05 | Fail | Hardt et al. 2016 |
| Equal Opportunity Difference | Black vs White | -0.19 | ≤ 0.05 | Fail | Hardt et al. 2016 |
| Predictive Parity Difference | Black vs White | 0.02 | ≤ 0.05 | Pass | Chouldechova 2017 |
| Calibration Error | Black | 0.03 | ≤ 0.05 | Pass | Pleiss et al. 2017 |
| Disparate Impact Ratio | Black vs White | 0.55 | ≥ 0.80 | Fail | EEOC 4/5ths rule |

3.2 Impossibility Theorem Analysis
Base rates differ: Black recidivism base rate 47%, White 39%.
Chouldechova (2017) impossibility: because base rates differ, calibration and
equalized odds cannot both be satisfied. ProPublica finding (higher FPR for
Black defendants) and Northpointe finding (equal PPV) are both mathematically
correct. Kleinberg et al. (2016) confirms the FPR-FNR trade-off for
calibrated risk scores. Metric choice is a policy/values decision requiring
affected community consultation.

3.3 Overall Fairness Grade
Grade: F — severe bias; multiple impossibility conflicts; high-stakes
irreversibility; deployment not recommended without substantial process
safeguards.

## SECTION 4: MITIGATION RECOMMENDATIONS
4.1 Priority Interventions
Priority 1: Human oversight and uncertainty display
- Tier: Process redesign (non-algorithmic)
- Addresses: Automation bias
- Expected Fairness Gain: High (reduces harm amplification)
- Implementation Effort: Medium
- Regulatory Urgency: Critical
- Citation: Chouldechova 2017, Kleinberg et al. 2016

Priority 2: Threshold Optimizer with EqualizedOdds
- Tier: Post-processing
- Tool: fairlearn.postprocessing.ThresholdOptimizer(constraints="equalized_odds")
- Addresses: Equalized Odds / Equal Opportunity failures
- Expected Accuracy Cost: 1-3%
- Implementation Effort: Low
- Regulatory Urgency: High
- Citation: Hardt et al., NeurIPS 2016, https://arxiv.org/abs/1610.02413

Priority 3: Adversarial Debiasing retrain
- Tier: In-processing
- Tool: aif360.algorithms.inprocessing.AdversarialDebiasing
- Addresses: Historical and representation bias
- Expected Accuracy Cost: 1-8%
- Implementation Effort: High
- Regulatory Urgency: Medium
- Citation: Zhang et al., AIES 2018, https://doi.org/10.1145/3278721.3278779

4.3 Implementation Roadmap
Immediate (0-30 days): Halt fully automated deployment; implement uncertainty
intervals and override documentation.
Short-term (1-3 months): Stakeholder engagement on metric prioritization.
Long-term (3-12 months): Reconsider whether to deploy recidivism prediction at all.

## SECTION 5: REGULATORY COMPLIANCE STATUS
5.1 EU AI Act Compliance
Overall Status: NON-COMPLIANT
Deployment not recommended.
