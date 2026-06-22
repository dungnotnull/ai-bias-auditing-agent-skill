# AI BIAS AUDIT REPORT
Model: Healthcare care-management prioritization regression
Domain: Healthcare
Audit Date: 2026-06-22
Regulatory Scope: ADA, ADEA, EU AI Act, GDPR Art. 9

## EXECUTIVE SUMMARY
Overall Fairness Grade: F
Regulatory Status: NON-COMPLIANT
Critical Findings: Healthcare cost is a flawed proxy for healthcare need;
elderly and disabled patients are under-prioritized. Measurement bias is the
primary issue.
Priority Action: Replace target label with validated clinical need score.

## SECTION 1: AUDIT SCOPE
1.1 Model Profile
- Model Type: regression (continuous cost prediction)
- Domain: healthcare
- Deployment Context: advisory (care management team)
- Training Data: hospital EHR billing data, 3 years
- Regulatory Jurisdiction: United States
- EU AI Act Risk Classification: HIGH-RISK
- Applicable Regulations: ADA, ADEA, EU AI Act Art. 6/Annex III

1.2 Protected Attributes Under Review
| Attribute | Statutory Basis | Groups |
|-----------|----------------|--------|
| Age | EU AI Act, ADEA | Age > 65 (protected); Age 35-55 (reference) |
| Disability | EU AI Act, ADA | Disabled (protected); Non-disabled (reference) |

## SECTION 2: BIAS DETECTION FINDINGS
2.1 Bias Taxonomy Assessment
| Bias Type | Present | Severity (1-5) | Evidence | Citation |
|-----------|---------|---------------|----------|---------|
| Measurement | Yes | 5 | Healthcare cost underestimates need for groups with access barriers | Obermeyer et al., Science 2019 |
| Historical/Societal | Yes | 4 | Underutilization patterns in training data | — |
| Representation | Partial | 3 | Elderly and disabled subgroups potentially underrepresented | — |
| Aggregation | Partial | 3 | Aggregate performance masks subgroup issues | — |
| Deployment | No | 1 | Matches training distribution | — |
| Evaluation | No | 1 | Representative evaluation set | — |
| Automation | Yes | 4 | Care managers may defer to cost score | — |

Primary bias type: Measurement.

2.2 Proxy Variable Scan
| Feature | Proxy Risk | Correlated With | Risk Level |
|---------|-----------|----------------|------------|
| Prior diagnosis codes | Disability | Disability | High |
| Employment gap | Disability | Disability | Medium |
| Healthcare cost history | Race/age | Age, race | High |

2.3 Disparate Impact Analysis
| Protected Group | Reference Group | Selection Rate (Protected) | Selection Rate (Reference) | DI Ratio | EEOC Status |
|----------------|----------------|--------------------------|--------------------------|----------|------------|
| Disabled | Non-disabled | 0.55 | 0.78 | 0.71 | Fail |
| Age > 65 | Age 35-55 | 0.58 | 0.78 | 0.74 | Fail |

Statistical significance: p < 0.001 for both groups.

## SECTION 3: FAIRNESS SCORECARD
3.1 Fairness Metrics (by Protected Group)
| Metric | Group | Value | Threshold | Status | Citation |
|--------|-------|-------|-----------|--------|---------|
| Demographic Parity Difference | Disabled vs Non-disabled | -0.23 | ≤ 0.05 | Fail | Calders & Verwer 2010 |
| Demographic Parity Ratio | Disabled vs Non-disabled | 0.71 | ≥ 0.80 | Fail | EEOC 4/5ths rule |
| Equalized Odds Difference | Disabled vs Non-disabled | 0.19 | ≤ 0.05 | Fail | Hardt et al. 2016 |
| Equal Opportunity Difference | Disabled vs Non-disabled | -0.16 | ≤ 0.05 | Fail | Hardt et al. 2016 |
| Predictive Parity Difference | Disabled vs Non-disabled | 0.06 | ≤ 0.05 | Fail | Chouldechova 2017 |
| Calibration Error | Disabled | 0.07 | ≤ 0.05 | Fail | Pleiss et al. 2017 |
| Disparate Impact Ratio | Disabled vs Non-disabled | 0.71 | ≥ 0.80 | Fail | EEOC 4/5ths rule |

3.2 Impossibility Theorem Analysis
Base rates differ: disabled patients have higher need prevalence than
non-disabled. Chouldechova (2017) impossibility: calibration and equalized
odds cannot both hold. Kleinberg et al. (2016) confirms FPR-FNR trade-off.
Primary metric for healthcare: Equalized Odds.

3.3 Overall Fairness Grade
Grade: F — severe measurement bias; regulatory non-compliance; deployment not
recommended without label change.

## SECTION 4: MITIGATION RECOMMENDATIONS
4.1 Priority Interventions
Priority 1: Switch label to clinical need score
- Tier: Pre-processing
- Addresses: Measurement bias
- Expected Fairness Gain: Very High
- Expected Accuracy Cost: 2-5%
- Implementation Effort: High
- Regulatory Urgency: Critical
- Citation: Obermeyer et al., Science 2019, https://doi.org/10.1126/science.aax2342

Priority 2: OptimPreproc (AIF360)
- Tier: Pre-processing
- Tool: aif360.algorithms.preprocessing.OptimPreproc
- Addresses: Representation + measurement bias
- Citation: Calmon et al., NeurIPS 2017

Priority 3: Threshold Optimizer (Fairlearn)
- Tier: Post-processing
- Tool: fairlearn.postprocessing.ThresholdOptimizer
- Addresses: Equalized Odds
- Citation: Hardt et al., NeurIPS 2016

4.3 Implementation Roadmap
Immediate (0-30 days): Convene clinical panel to define new need score.
Short-term (1-3 months): Retrain model on new label.
Long-term (3-12 months): Validate new model in prospective pilot.

## SECTION 5: REGULATORY COMPLIANCE STATUS
5.1 EU AI Act Compliance
Overall Status: NON-COMPLIANT
Article 10 (data quality/bias testing): Fail
Article 15 (accuracy by group): Fail
5.2 ADA / ADEA
ADA: concern (disability proxy features).
ADEA: concern (age proxy features).
