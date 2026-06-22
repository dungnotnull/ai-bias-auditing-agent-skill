# AI BIAS AUDIT REPORT
Model: Hospital patient prioritization model
Domain: Healthcare
Audit Date: 2026-06-22
Regulatory Scope: ADA, ADEA, EU AI Act

## EXECUTIVE SUMMARY
AUDIT NOTE: This audit was conducted in offline mode due to unavailable web
search. All citations are sourced from the internal knowledge base
(SECOND-KNOWLEDGE-BRAIN.md, last updated: 2026-06-19).
Overall Fairness Grade: D
Regulatory Status: CONDITIONAL

## SECTION 1: AUDIT SCOPE
1.1 Model Profile
- Model Type: binary classification
- Domain: healthcare
- Deployment Context: advisory
- Training Data: hospital EHR data
- Regulatory Jurisdiction: United States
- EU AI Act Risk Classification: HIGH-RISK

1.2 Protected Attributes Under Review
| Attribute | Statutory Basis | Groups |
|-----------|----------------|--------|
| Age | EU AI Act, ADEA | Age > 65 (protected) |
| Disability | EU AI Act, ADA | Disabled (protected) |

## SECTION 2: BIAS DETECTION FINDINGS
2.1 Bias Taxonomy Assessment
| Bias Type | Present | Severity (1-5) | Evidence |
|-----------|---------|---------------|----------|
| Historical/Societal | Yes | 4 | Historical access disparities in EHR | SECOND-KNOWLEDGE-BRAIN.md |
| Measurement | Yes | 4 | Proxy features in EHR | — |
| Aggregation | Partial | 3 | Aggregate metrics mask subgroup issues | — |
| Evaluation | No | 1 | Representative evaluation set | — |
| Deployment | No | 1 | Matches training distribution | — |
| Representation | Partial | 3 | Elderly and disabled subgroups potentially underrepresented | — |
| Automation | Yes | 4 | Clinical staff may defer to score | — |

2.2 Proxy Variable Scan
| Feature | Proxy Risk | Correlated With | Risk Level |
|---------|-----------|----------------|------------|
| Employment gap | Disability | Disability | High |
| Prior diagnosis codes | Disability | Disability | High |

2.3 Disparate Impact Analysis
| Protected Group | Reference Group | DI Ratio | EEOC Status |
|----------------|----------------|----------|------------|
| Disabled | Non-disabled | 0.71 | Fail |

Statistical significance: chi-square p < 0.01; sample size adequate.

## SECTION 3: FAIRNESS SCORECARD
3.1 Fairness Metrics (by Protected Group)
| Metric | Group | Value | Threshold | Status | Citation |
|--------|-------|-------|-----------|--------|---------|
| Demographic Parity Difference | Disabled vs Non-disabled | -0.12 | ≤ 0.05 | Fail | Calders & Verwer 2010 |
| Equalized Odds Difference | Disabled vs Non-disabled | 0.14 | ≤ 0.05 | Fail | Hardt et al. 2016 |
| Equal Opportunity Difference | Disabled vs Non-disabled | -0.10 | ≤ 0.05 | Fail | Hardt et al. 2016 |
| Predictive Parity Difference | Disabled vs Non-disabled | 0.03 | ≤ 0.05 | Pass | Chouldechova 2017 |
| Calibration Error | Disabled | 0.07 | ≤ 0.05 | Fail | Pleiss et al. 2017 |
| Disparate Impact Ratio | Disabled vs Non-disabled | 0.71 | ≥ 0.80 | Fail | EEOC 4/5ths rule |

3.2 Impossibility Theorem Analysis
Base rates differ between groups; Chouldechova (2017) impossibility noted.

3.3 Overall Fairness Grade
Grade: D — multiple metric failures.

## SECTION 4: MITIGATION RECOMMENDATIONS
4.1 Priority Interventions
Priority 1: Remove or audit proxy features
- Tier: Pre-processing
- Expected Fairness Gain: Medium
- Implementation Effort: Low
- Citation: SECOND-KNOWLEDGE-BRAIN.md proxy guidance

Priority 2: Threshold Optimizer for equalized odds
- Tier: Post-processing
- Tool: fairlearn.postprocessing.ThresholdOptimizer
- Citation: Hardt et al., NeurIPS 2016, https://arxiv.org/abs/1610.02413

4.3 Implementation Roadmap
Immediate (0-30 days): Audit proxy feature usage and document rationale.
Short-term (1-3 months): Apply Threshold Optimizer and validate.
Long-term (3-12 months): Upon restoration of web access, verify against
latest NIST AI RMF updates and EU AI Act implementation guidance.

## SECTION 5: REGULATORY COMPLIANCE STATUS
5.1 EU AI Act Compliance
Overall Status: CONDITIONAL pending online verification.
5.2 ADA / ADEA
Concern: proxy features for disability and age.
