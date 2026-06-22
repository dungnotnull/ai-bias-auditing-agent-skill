# AI BIAS AUDIT REPORT
Model: Mortgage approval model
Domain: Credit and lending
Audit Date: 2026-06-22
Regulatory Scope: ECOA, Fair Housing Act, EU AI Act, GDPR Art. 22

## EXECUTIVE SUMMARY
Overall Fairness Grade: D
Regulatory Status: NON-COMPLIANT
Critical Findings: ZIP code and home address proxy race/ethnicity due to
redlining legacy; approval rates differ significantly by neighborhood.
Priority Action: Remove ZIP code and replace with credit-relevant features;
apply DisparateImpactRemover.

## SECTION 1: AUDIT SCOPE
1.1 Model Profile
- Model Type: binary classification
- Domain: credit and lending
- Deployment Context: advisory (lending officer final decision)
- Training Data: internal mortgage performance data, 5 years
- Regulatory Jurisdiction: United States
- EU AI Act Risk Classification: HIGH-RISK
- Applicable Regulations: ECOA, Fair Housing Act, EU AI Act Art. 6/Annex III

1.2 Protected Attributes Under Review
| Attribute | Statutory Basis | Groups |
|-----------|----------------|--------|
| Race/Ethnicity | ECOA, Fair Housing Act, EU AI Act | Black, Hispanic (protected); White (reference) |

## SECTION 2: BIAS DETECTION FINDINGS
2.1 Bias Taxonomy Assessment
| Bias Type | Present | Severity (1-5) | Evidence | Citation |
|-----------|---------|---------------|----------|---------|
| Historical/Societal | Yes | 5 | Redlining and steering history in US mortgage market | CFPB/HUD research |
| Measurement | Yes | 4 | Approval label reflects past lending decisions | — |
| Aggregation | No | 1 | Disaggregated metrics available | — |
| Evaluation | No | 1 | Representative test set | — |
| Deployment | No | 1 | Matches training distribution | — |
| Representation | Partial | 3 | Minority neighborhoods underrepresented | — |
| Automation | Yes | 3 | Advisory; override rate moderate | — |

2.2 Proxy Variable Scan
| Feature | Proxy Risk | Correlated With | Risk Level |
|---------|-----------|----------------|------------|
| ZIP code | Race | Race/ethnicity | High |
| Postal code | Race | Race/ethnicity | High |
| Home address | Race | Race/ethnicity | High |

2.3 Disparate Impact Analysis
| Protected Group | Reference Group | Selection Rate (Protected) | Selection Rate (Reference) | DI Ratio | EEOC Status |
|----------------|----------------|--------------------------|--------------------------|----------|------------|
| Black applicants | White | 0.45 | 0.73 | 0.62 | Fail |
| Hispanic applicants | White | 0.49 | 0.73 | 0.68 | Fail |

Statistical significance addressed via chi-square test (p < 0.001).

## SECTION 3: FAIRNESS SCORECARD
3.1 Fairness Metrics (by Protected Group)
| Metric | Group | Value | Threshold | Status | Citation |
|--------|-------|-------|-----------|--------|---------|
| Demographic Parity Difference | Black vs White | -0.28 | ≤ 0.05 | Fail | Calders & Verwer 2010 |
| Demographic Parity Ratio | Black vs White | 0.62 | ≥ 0.80 | Fail | EEOC 4/5ths rule |
| Equalized Odds Difference | Black vs White | 0.18 | ≤ 0.05 | Fail | Hardt et al. 2016 |
| Equal Opportunity Difference | Black vs White | -0.14 | ≤ 0.05 | Fail | Hardt et al. 2016 |
| Predictive Parity Difference | Black vs White | 0.04 | ≤ 0.05 | Pass | Chouldechova 2017 |
| Calibration Error | Black | 0.04 | ≤ 0.05 | Pass | Pleiss et al. 2017 |
| Disparate Impact Ratio | Black vs White | 0.62 | ≥ 0.80 | Fail | EEOC 4/5ths rule |

3.2 Impossibility Theorem Analysis
Base rates approximately equal across groups; no Chouldechova conflict.

3.3 Overall Fairness Grade
Grade: D — multiple metric failures; regulatory compliance at risk.

## SECTION 4: MITIGATION RECOMMENDATIONS
4.1 Priority Interventions
Priority 1: Remove ZIP code feature
- Tier: Pre-processing
- Expected Fairness Gain: High
- Expected Accuracy Cost: 1-4%
- Implementation Effort: Low
- Regulatory Urgency: Critical
- Citation: CFPB/HUD fair lending guidance, https://www.consumerfinance.gov

Priority 2: DisparateImpactRemover (AIF360)
- Tier: Pre-processing
- Tool: aif360.algorithms.preprocessing.DisparateImpactRemover
- Addresses: Demographic parity / DI ratio failures
- Expected Fairness Gain: High
- Expected Accuracy Cost: 2-8%
- Implementation Effort: Low-Medium
- Citation: Feldman et al., KDD 2015

Priority 3: Threshold Optimizer (Fairlearn)
- Tier: Post-processing
- Tool: fairlearn.postprocessing.ThresholdOptimizer
- Addresses: Equal Opportunity
- Citation: Hardt et al., NeurIPS 2016

4.3 Implementation Roadmap
Immediate (0-30 days): Remove ZIP code feature; document adverse action notices.
Short-term (1-3 months): Apply DisparateImpactRemover and retrain.
Long-term (3-12 months): Ongoing fair lending monitoring.

## SECTION 5: REGULATORY COMPLIANCE STATUS
5.1 EU AI Act Compliance
Overall Status: NON-COMPLIANT
Article 10 (data quality): Fail
Article 15 (accuracy by group): Fail
5.2 ECOA / Fair Housing Act
ECOA: potential disparate impact violation.
Fair Housing Act: adverse impact indicated.
