# AI BIAS AUDIT REPORT
Model: Graduate admissions ranking model
Domain: Education
Audit Date: 2026-06-22
Regulatory Scope: EU AI Act, UK Equality Act 2010, Title VI

## EXECUTIVE SUMMARY
Overall Fairness Grade: D
Regulatory Status: NON-COMPLIANT
Critical Findings: Intersectional bias for Black women; NLP recommendation
letter features encode gendered and racial language patterns.
Priority Action: Remove or re-engineer NLP recommendation features and run
intersectional fairness evaluation.

## SECTION 1: AUDIT SCOPE
1.1 Model Profile
- Model Type: ranking / scoring
- Domain: education
- Deployment Context: advisory to admissions committee
- Training Data: historical graduate admissions records
- Regulatory Jurisdiction: United States
- EU AI Act Risk Classification: HIGH-RISK
- Applicable Regulations: EU AI Act Art. 6/Annex III, UK Equality Act 2010, Title VI

1.2 Protected Attributes Under Review
| Attribute | Statutory Basis | Groups |
|-----------|----------------|--------|
| Race | Title VI, EU AI Act | Black, White, etc. |
| Gender | Title IX, EU AI Act, Equality Act | Female, Male, Non-binary |

## SECTION 2: BIAS DETECTION FINDINGS
2.1 Bias Taxonomy Assessment
| Bias Type | Present | Severity (1-5) | Evidence | Citation |
|-----------|---------|---------------|----------|---------|
| Representation | Yes | 4 | Black women underrepresented in historical admissions | — |
| Measurement | Yes | 4 | GRE and recommendation letters show group differences | Schmader et al. 2007, Madera et al. 2007 |
| Evaluation | Yes | 4 | NLP features trained on biased language data | Blodgett et al. 2020 |
| Aggregation | Partial | 3 | Aggregate metrics mask subgroup patterns | — |
| Deployment | No | 1 | Matches training distribution | — |
| Historical/Societal | Yes | 3 | Historical admissions inequities | — |
| Automation | Yes | 3 | Committee may defer to score | — |

2.2 Proxy Variable Scan
| Feature | Proxy Risk | Correlated With | Risk Level |
|---------|-----------|----------------|------------|
| GRE score | Measurement | Race, gender | Medium |
| Recommendation letter NLP | Language style | Race, gender | High |

2.3 Disparate Impact Analysis — Intersectional
| Protected Group | Reference Group | DI Ratio | Notes |
|----------------|----------------|----------|-------|
| Black women | White men | 0.45 | n=28; low cell size |
| Black women | White women | 0.62 | n=28; low cell size |
| Black women | Black men | 0.58 | n=28; low cell size |

Sample size caveat: intersectional cell n=28 (below preferred n=30).
Statistical significance: low power due to small intersectional cells.

## SECTION 3: FAIRNESS SCORECARD
3.1 Fairness Metrics (by Protected Group)
| Metric | Group | Value | Threshold | Status | Citation |
|--------|-------|-------|-----------|--------|---------|
| Demographic Parity Difference | Black women vs White men | -0.38 | ≤ 0.05 | Fail | Calders & Verwer 2010 |
| Demographic Parity Ratio | Black women vs White men | 0.45 | ≥ 0.80 | Fail | EEOC 4/5ths rule |
| Equalized Odds Difference | Black women vs White men | 0.21 | ≤ 0.05 | Fail | Hardt et al. 2016 |
| Equal Opportunity Difference | Black women vs White men | -0.17 | ≤ 0.05 | Fail | Hardt et al. 2016 |
| Predictive Parity Difference | Black women vs White men | 0.05 | ≤ 0.05 | Pass | Chouldechova 2017 |
| Calibration Error | Black women | 0.06 | ≤ 0.05 | Fail | Pleiss et al. 2017 |
| Disparate Impact Ratio | Black women vs White men | 0.45 | ≥ 0.80 | Fail | EEOC 4/5ths rule |

3.2 Impossibility Theorem Analysis
Base rates approximately equal; no major Chouldechova conflict.
Intersectional analysis present for Black women.

3.3 Overall Fairness Grade
Grade: D — significant intersectional bias; regulatory compliance at risk.

## SECTION 4: MITIGATION RECOMMENDATIONS
4.1 Priority Interventions
Priority 1: Re-engineer or remove NLP recommendation letter features
- Tier: Pre-processing
- Addresses: Measurement / evaluation bias
- Expected Fairness Gain: High
- Implementation Effort: Medium
- Regulatory Urgency: High
- Citation: Schmader et al. 2007, Madera et al. 2007, Blodgett et al. 2020, https://aclanthology.org/D20-1139/

Priority 2: Group-stratified sampling / SMOTE
- Tier: In-processing
- Addresses: Representation bias
- Tool: imblearn.over_sampling.SMOTE
- Expected Fairness Gain: Medium
- Implementation Effort: Low
- Citation: Chawla et al., JAIR 2002, https://jair.org/index.php/jair/article/view/10302

Priority 3: NLP bias audit post-deployment
- Tier: Post-processing / monitoring
- Addresses: Evaluation bias
- Expected Fairness Gain: Medium
- Implementation Effort: Medium
- Citation: Buolamwini & Gebru 2018, https://proceedings.mlr.press/v81/buolamwini18a.html

4.3 Implementation Roadmap
Immediate (0-30 days): Disable NLP features pending audit.
Short-term (1-3 months): Rebalance training data and retrain.
Long-term (3-12 months): Continuous intersectional monitoring.

## SECTION 5: REGULATORY COMPLIANCE STATUS
5.1 EU AI Act Compliance
Overall Status: NON-COMPLIANT
5.2 UK Equality Act 2010
Intersectionality explicitly analyzed per Buolamwini & Gebru 2018.
