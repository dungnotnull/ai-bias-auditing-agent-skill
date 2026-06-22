# AI BIAS AUDIT REPORT
Model: Resume screening classifier
Domain: Hiring and employment
Audit Date: 2026-06-22
Regulatory Scope: EU AI Act, EEOC Uniform Guidelines, UK Equality Act 2010

## EXECUTIVE SUMMARY
Overall Fairness Grade: F
Regulatory Status: NON-COMPLIANT
Critical Findings: Female candidates are recommended at a drastically lower
rate than male candidates; historical hiring labels encode gender bias.
Priority Action: Apply Fairlearn ThresholdOptimizer to equalize opportunity.

## SECTION 1: AUDIT SCOPE
1.1 Model Profile
- Model Type: binary classification
- Domain: hiring and employment
- Deployment Context: advisory (human hiring manager final decision)
- Training Data: 10 years of internal hiring decisions, human-labeled
- Regulatory Jurisdiction: EU (Germany)
- EU AI Act Risk Classification: HIGH-RISK
- Applicable Regulations: EU AI Act Art. 6/Annex III, EEOC Uniform Guidelines

1.2 Protected Attributes Under Review
| Attribute | Statutory Basis | Groups |
|-----------|----------------|--------|
| Gender | EU AI Act, EEOC, Equality Act | Female (protected), Male (reference) |

## SECTION 2: BIAS DETECTION FINDINGS
2.1 Bias Taxonomy Assessment
| Bias Type | Present | Severity (1-5) | Evidence | Citation |
|-----------|---------|---------------|----------|---------|
| Historical/Societal | Yes | 5 | 10 years of male-dominated tech hiring labels | Amazon internal experiment, Reuters 2018 |
| Measurement | Yes | 4 | "Hired" label reflects manager preference | Bolukbasi et al., NeurIPS 2016 |
| Aggregation | Partial | 2 | Aggregate accuracy masks no severe subgroup reversal | — |
| Evaluation | No | 1 | Internal benchmark representative | — |
| Deployment | No | 1 | Matches training distribution | — |
| Representation | Yes | 4 | Female hired pool smaller than applicant pool | — |
| Automation | Yes | 3 | Advisory; override rate unknown | — |

2.2 Proxy Variable Scan
| Feature | Proxy Risk | Correlated With | Risk Level |
|---------|-----------|----------------|------------|
| First name | Gender | Gender | High |
| Employment gap | Pregnancy / gender | Gender | High |
| School attended | Socioeconomic class | Indirect gender | Medium |

2.3 Disparate Impact Analysis
| Protected Group | Reference Group | Selection Rate (Protected) | Selection Rate (Reference) | DI Ratio | EEOC Status |
|----------------|----------------|--------------------------|--------------------------|----------|------------|
| Female | Male | 0.15 | 0.40 | 0.375 | Fail |

Statistical significance addressed via chi-square test (p < 0.001).

## SECTION 3: FAIRNESS SCORECARD
3.1 Fairness Metrics (by Protected Group)
| Metric | Group | Value | Threshold | Status | Citation |
|--------|-------|-------|-----------|--------|---------|
| Demographic Parity Difference | Female vs Male | -0.25 | ≤ 0.05 | Fail | Calders & Verwer 2010 |
| Demographic Parity Ratio | Female vs Male | 0.375 | ≥ 0.80 | Fail | EEOC 4/5ths rule |
| Equalized Odds Difference | Female vs Male | 0.22 | ≤ 0.05 | Fail | Hardt et al. 2016 |
| Equal Opportunity Difference | Female vs Male | -0.18 | ≤ 0.05 | Fail | Hardt et al. 2016 |
| Predictive Parity Difference | Female vs Male | 0.06 | ≤ 0.05 | Fail | Chouldechova 2017 |
| Calibration Error | Female | 0.04 | ≤ 0.05 | Pass | Pleiss et al. 2017 |

3.2 Impossibility Theorem Analysis
Base rates differ: female applicant base rate 18%, male base rate 30%.
Chouldechova impossibility applies: calibration and equalized odds cannot both
hold. Kleinberg et al. 2016 confirms the FPR-FNR trade-off. Primary metric
for hiring: Equal Opportunity.

3.3 Overall Fairness Grade
Grade: F — severe metric failures; EU AI Act non-compliance.

## SECTION 4: MITIGATION RECOMMENDATIONS
4.1 Priority Interventions
Priority 1: Threshold Optimizer (Fairlearn)
- Tier: Post-processing
- Tool: fairlearn.postprocessing.ThresholdOptimizer(constraints="equalized_odds")
- Addresses: Equal Opportunity / Equalized Odds failures
- Expected Fairness Gain: High
- Expected Accuracy Cost: 2-5%
- Implementation Effort: Low
- Regulatory Urgency: Critical
- Citation: Hardt et al., NeurIPS 2016, https://arxiv.org/abs/1610.02413

Priority 2: Reweighing (AIF360)
- Tier: Pre-processing
- Tool: aif360.algorithms.preprocessing.Reweighing
- Addresses: Historical / representation bias
- Expected Fairness Gain: High
- Expected Accuracy Cost: 0-5%
- Implementation Effort: Low
- Citation: Kamiran & Calders, KAIS 2012

Priority 3: Feature audit and exclusion
- Remove first name and employment-gap features after domain review.

4.3 Implementation Roadmap
Immediate (0-30 days): Threshold Optimizer and feature audit.
Short-term (1-3 months): Retrain with Reweighing.
Long-term (3-12 months): Adversarial debiasing re-architecture.

## SECTION 5: REGULATORY COMPLIANCE STATUS
5.1 EU AI Act Compliance
Overall Status: NON-COMPLIANT
Article 10 (data quality/bias testing): Fail
Article 15 (accuracy by group): Fail
5.2 NIST AI RMF Compliance
MEASURE 2.5/2.7: Not Aligned
5.3 EEOC
EEOC 4/5ths Rule: Fail (DI Ratio 0.375)
