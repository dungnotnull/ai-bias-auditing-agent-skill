# AI BIAS AUDIT REPORT
Model: Loan underwriting model (pre-deployment)
Domain: Credit and lending
Audit Date: 2026-06-22
Regulatory Scope: UK Equality Act 2010, FCA Consumer Duty, EU AI Act

## EXECUTIVE SUMMARY
AUDIT NOTE: Pre-deployment audit — no model outputs available.
Overall Fairness Grade: N/A (Pre-deployment)
Regulatory Status: CONDITIONAL
Critical Findings: Several feature-level proxy risks identified before training.
Priority Action: Implement demographic data collection plan and pre-specify
fairness metrics before model training.

## SECTION 1: AUDIT SCOPE
1.1 Model Profile
- Model Type: binary classification (planned)
- Domain: credit and lending
- Deployment Context: planned fully automated (require HITL initially)
- Training Data: not yet collected/labelled
- Regulatory Jurisdiction: United Kingdom
- EU AI Act Risk Classification: HIGH-RISK
- Applicable Regulations: UK Equality Act 2010, FCA Consumer Duty, EU AI Act

1.2 Protected Attributes Under Review
| Attribute | Statutory Basis | Groups |
|-----------|----------------|--------|
| Sex | UK Equality Act 2010 | Female, Male |
| Race | UK Equality Act 2010 | All ethnic groups |
| Age | UK Equality Act 2010 | Younger/older applicants |
| Disability | UK Equality Act 2010 | Disabled applicants |

## SECTION 2: BIAS DETECTION FINDINGS
2.1 Bias Taxonomy Assessment
| Bias Type | Present | Severity (1-5) | Evidence |
|-----------|---------|---------------|----------|
| Historical/Societal | Potential | 3 | Lending history residual bias |
| Measurement | Potential | 3 | Income / employment proxies |
| Aggregation | Potential | 2 | Unknown until subgroup data available |
| Evaluation | Potential | 3 | Benchmark selection pending |
| Deployment | Potential | 3 | Distribution shift risk |
| Representation | Potential | 3 | Unknown until data collected |
| Automation | Potential | 4 | Fully automated deployment planned |

2.2 Proxy Variable Scan
| Feature | Proxy Risk | Correlated With | Risk Level |
|---------|-----------|----------------|------------|
| Employment type | Gender/ethnicity | Sex, race | Medium |
| Income | Gender/race | Sex, race | Medium |
| Credit history length | Age | Age | Medium |
| Number of previous loans | Age/race | Age, race | Low |

2.3 Disparate Impact Analysis
Not Computable — Pre-deployment; training data not yet labeled.
Statistical significance: not applicable until model outputs and labels available.

## SECTION 3: FAIRNESS SCORECARD
3.1 Fairness Metrics (by Protected Group)
All metrics listed as Not Computable — Pre-deployment; training data not yet
labeled.

3.2 Impossibility Theorem Analysis
Not applicable — no model outputs.

3.3 Overall Fairness Grade
Grade: N/A — pre-deployment audit.

## SECTION 4: MITIGATION RECOMMENDATIONS
4.1 Design-Time Checklist
Priority 1: Collect demographic data for evaluation only
- Tier: Pre-processing / governance
- Expected Fairness Gain: Enables future measurement
- Implementation Effort: Low
- Regulatory Urgency: High
- Citation: UK Equality Act 2010, https://www.legislation.gov.uk/ukpga/2010/15/contents

Priority 2: Pre-specify primary fairness metric with stakeholder input
- Tier: In-processing / governance
- Expected Fairness Gain: Prevents post-hoc metric shopping
- Implementation Effort: Low
- Regulatory Urgency: Medium
- Citation: NIST AI RMF MEASURE 2.7, https://airc.nist.gov/RMF

Priority 3: Plan post-deployment ongoing monitoring
- Tier: Post-processing / governance
- Expected Fairness Gain: Early detection of drift/bias
- Implementation Effort: Medium
- Regulatory Urgency: Medium
- Citation: FCA Consumer Duty, https://www.fca.org.uk

Priority 4: Avoid fully automated deployment initially; require HITL review
- Tier: Process redesign
- Addresses: Automation bias
- Implementation Effort: Low
- Regulatory Urgency: High

4.3 Implementation Roadmap
Immediate (0-30 days): Define data collection plan and fairness metric criteria.
Short-term (1-3 months): Build and evaluate first model with disaggregated metrics.
Long-term (3-12 months): Gradual automation after fairness validation.

## SECTION 5: REGULATORY COMPLIANCE STATUS
5.1 UK Equality Act 2010
Overall Status: CONDITIONAL pending implementation of checklist.
5.2 FCA Consumer Duty
Overall Status: Monitoring plan required before deployment.
5.3 EU AI Act
Overall Status: CONDITIONAL — high-risk system; bias testing plan required.
