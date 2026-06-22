# SECOND-KNOWLEDGE-BRAIN.md — Skill #244: AI Bias Auditing for ML Models

> **Self-Improving Domain Knowledge Base**
> This document is the authoritative knowledge store for the AI Bias Auditing skill. It is updated weekly by `tools/knowledge_updater.py` and serves as the fallback knowledge source when WebSearch/WebFetch are unavailable.
> Last manual seed: 2026-06-19

---

## 1. Core Concepts and Frameworks

### 1.1 What Is Algorithmic Bias?

Algorithmic bias refers to systematic and unfair discrimination in machine learning model outputs against individuals or groups based on protected characteristics (race, gender, age, disability, religion, sexual orientation, national origin, etc.). Bias can arise at any stage of the ML pipeline: data collection, data labeling, feature engineering, model training, threshold setting, and deployment.

### 1.2 Protected Attributes

Standard protected attributes under major legal frameworks:

| Attribute | EU AI Act | UK Equality Act 2010 | US Civil Rights Laws |
|-----------|-----------|---------------------|---------------------|
| Race/Ethnicity | Yes | Yes | Yes (Title VII) |
| Gender/Sex | Yes | Yes | Yes (Title VII) |
| Age | Yes | Yes | Yes (ADEA) |
| Disability | Yes | Yes | Yes (ADA) |
| Religion | Yes | Yes | Yes (Title VII) |
| Sexual Orientation | Yes | Yes | Limited federal |
| National Origin | Yes | Yes | Yes (Title VII) |
| Pregnancy | Yes | Yes | Yes (PDA) |
| Gender Reassignment | Yes | Yes | Emerging |
| Marriage/Civil Partnership | — | Yes | — |
| Genetic Information | — | — | Yes (GINA) |

### 1.3 The 7-Category Bias Taxonomy

1. **Historical/Societal Bias**: Training data reflects past societal discrimination. Example: historical loan approvals that denied credit to minority groups based on redlining.
2. **Measurement Bias**: The chosen proxy or measurement method is systematically flawed for one group. Example: using arrest records (affected by racially unequal policing) as a proxy for criminality.
3. **Aggregation Bias (Simpson's Paradox)**: A pattern exists in aggregate data that reverses or disappears when subgroups are analyzed separately. Example: model performs well on average but poorly for a minority subgroup.
4. **Evaluation Bias**: Benchmark datasets used to measure model performance are not representative of deployment population. Example: facial recognition benchmarks dominated by light-skinned faces.
5. **Deployment Bias**: Model is deployed in a context that differs from its training distribution. Example: model trained on hospital data from urban centers deployed in rural clinics with different patient demographics.
6. **Representation Bias**: Training data does not represent the diversity of the real-world population. Example: resume screening trained on historical hires from a non-diverse workforce.
7. **Automation Bias**: Human decision-makers over-rely on model outputs, amplifying model errors for disadvantaged groups. Example: judges giving excessive weight to COMPAS recidivism scores.

---

## 2. Mathematical Fairness Metrics

### 2.1 Notation
- Y = true label (binary: 1 = positive outcome)
- Ŷ = predicted label
- A = protected attribute (binary: 0 = reference group, 1 = protected group)
- s = predicted probability score
- TPR = True Positive Rate = P(Ŷ=1 | Y=1)
- FPR = False Positive Rate = P(Ŷ=1 | Y=0)
- PPV = Positive Predictive Value (Precision) = P(Y=1 | Ŷ=1)

### 2.2 Demographic Parity (Statistical Parity)

**Definition:** P(Ŷ=1 | A=0) = P(Ŷ=1 | A=1)

**Metric:** Demographic Parity Difference = P(Ŷ=1 | A=1) − P(Ŷ=1 | A=0)
**Metric:** Demographic Parity Ratio = P(Ŷ=1 | A=1) / P(Ŷ=1 | A=0)

**Threshold:** |Difference| ≤ 0.05 (NIST AI RMF guidance); Ratio ≥ 0.8 (EEOC 4/5ths rule / disparate impact threshold)

**Citation:** Calders, T., & Verwer, S. (2010). Three naive Bayes approaches for discrimination-free classification. *Data Mining and Knowledge Discovery*, 21(2), 277–292.

**Limitation:** Does not require equal accuracy across groups — a model can achieve demographic parity by being equally wrong for both groups.

### 2.3 Equalized Odds

**Definition:** P(Ŷ=1 | Y=y, A=0) = P(Ŷ=1 | Y=y, A=1) for y ∈ {0, 1}
i.e., equal TPR AND equal FPR across groups.

**Metric:** Equalized Odds Difference = max(|TPR_A0 − TPR_A1|, |FPR_A0 − FPR_A1|)

**Threshold:** |Difference| ≤ 0.05 for each component

**Citation:** Hardt, M., Price, E., & Srebro, N. (2016). Equality of opportunity in supervised learning. *NeurIPS 2016*. https://arxiv.org/abs/1610.02413

**Limitation:** Mathematically incompatible with predictive parity when base rates differ (Chouldechova 2017).

### 2.4 Equal Opportunity

**Definition:** P(Ŷ=1 | Y=1, A=0) = P(Ŷ=1 | Y=1, A=1)
i.e., equal TPR (True Positive Rate) across groups only.

**Metric:** Equal Opportunity Difference = TPR_A1 − TPR_A0

**Threshold:** |Difference| ≤ 0.05

**Citation:** Hardt, M., Price, E., & Srebro, N. (2016). *NeurIPS 2016*. https://arxiv.org/abs/1610.02413

**Note:** Focuses only on correctly identifying qualified individuals from each group (reduces false negatives for protected group).

### 2.5 Predictive Parity (Calibration Within Groups)

**Definition:** P(Y=1 | Ŷ=1, A=0) = P(Y=1 | Ŷ=1, A=1)
i.e., equal PPV (precision) across groups.

**Metric:** Predictive Parity Difference = PPV_A1 − PPV_A0

**Threshold:** |Difference| ≤ 0.05

**Citation:** Chouldechova, A. (2017). Fair prediction with disparate impact: A study of bias in recidivism prediction instruments. *Big Data*, 5(2), 153–163. https://doi.org/10.1089/big.2016.0047

**Note:** The ProPublica COMPAS analysis (Angwin et al. 2016) found COMPAS violated equalized odds; Northpointe argued it satisfied predictive parity. Both claims were mathematically correct — this is the impossibility theorem in action.

### 2.6 Individual Fairness

**Definition:** d(f(x), f(x')) ≤ L·d(x, x') for similar individuals x, x' where d is a similarity metric and L is a Lipschitz constant.

**Operationalization:** Similar individuals (as measured by domain-appropriate similarity metric) should receive similar predicted outcomes.

**Citation:** Dwork, C., Hardt, M., Pitassi, T., Reingold, O., & Zemel, R. (2012). Fairness through awareness. *ITCS 2012*. https://doi.org/10.1145/2090236.2090255

**Challenge:** Requires specifying what "similar" means — this is domain-dependent and often contested.

### 2.7 Counterfactual Fairness

**Definition:** P(Ŷ_A←a(U) = ŷ | X=x, A=a) = P(Ŷ_A←a'(U) = ŷ | X=x, A=a) for all a, a' and attainable ŷ.

i.e., the predicted outcome for an individual would be the same if their protected attribute were counterfactually different, all else being equal.

**Citation:** Kusner, M., Loftus, J., Russell, C., & Silva, R. (2017). Counterfactual fairness. *NeurIPS 2017*. https://arxiv.org/abs/1703.06856

**Challenge:** Requires a causal model of the data-generating process; difficult to implement without strong domain knowledge.

### 2.8 Calibration

**Definition:** P(Y=1 | Ŷ=s, A=a) = s for all s ∈ [0,1] and all groups a.

i.e., when the model predicts 70% probability of positive outcome, 70% of individuals in each group should actually have positive outcomes.

**Threshold:** Calibration error ≤ 0.05 per group (Expected Calibration Error metric)

---

## 3. The Impossibility Theorems

### 3.1 Chouldechova Impossibility (2017)

**Statement:** When base rates differ between groups, a classifier cannot simultaneously satisfy:
1. Calibration (predictive parity)
2. Balance for positive class (equal TPR)
3. Balance for negative class (equal FPR / TNR)

**Implication:** COMPAS cannot simultaneously satisfy ProPublica's claim of equalized odds AND Northpointe's claim of predictive parity — one must be sacrificed when base rates differ.

**Citation:** Chouldechova, A. (2017). Fair prediction with disparate impact. *Big Data*, 5(2), 153–163.

### 3.2 Kleinberg-Mullainathan-Raghavan Impossibility (2016)

**Statement:** When base rates differ between groups, well-calibrated scores cannot simultaneously satisfy both equalized false positive and false negative rates across groups, except in degenerate cases.

**Citation:** Kleinberg, J., Mullainathan, S., & Raghavan, M. (2016). Inherent trade-offs in the fair determination of risk scores. *ITCS 2017*. https://arxiv.org/abs/1609.05807

### 3.3 Practical Implication for Audits

Any AI bias audit MUST:
1. Present the impossibility constraint to stakeholders
2. Make a principled, transparent choice about which metric to prioritize (typically driven by regulatory requirements and domain ethics)
3. Document the trade-offs explicitly in the audit report
4. Recommend human oversight for all decisions in the tension zone

---

## 4. Regulatory Frameworks

### 4.1 EU AI Act (Regulation EU 2024/1689)

**Enforcement:** June 2024 published; phased enforcement through 2026–2027
**High-Risk AI Systems (Annex III):** Employment, credit, healthcare, law enforcement, education
**Bias Requirements:**
- Article 9: Risk management system including bias testing
- Article 10: Training data quality — representative, free from errors and biases
- Article 15: Accuracy, robustness, and cybersecurity requirements
- Article 52: Transparency obligations for certain AI systems
- Article 71: Fines up to €30M or 6% of global annual turnover

**Bias Testing Standard for High-Risk AI:**
- Documentation of testing dataset representativeness
- Testing for known biases relevant to the use case
- Bias testing results in technical documentation

### 4.2 NIST AI Risk Management Framework (AI RMF 1.0, January 2023)

**Structure:** GOVERN, MAP, MEASURE, MANAGE functions
**Bias-Relevant Functions:**
- MAP 1.1: Identify context, intended uses, and deployment environment
- MAP 3.5: Organizational risk tolerance documented
- MEASURE 1.1: AI risk categories identified
- MEASURE 2.5: Bias, fairness, and discrimination risks evaluated
- MEASURE 2.7: Fairness metrics selected and evaluated
- MANAGE 2.2: Mechanisms for addressing bias and fairness

**URL:** https://airc.nist.gov/RMF

### 4.3 IEEE 7000-2021 — Model Process for Addressing Ethical Concerns During System Design

**Scope:** Provides a process model for integrating ethical values into system design, including AI systems.
**Key Contributions:**
- Value Elicitation (stakeholders identify values at risk)
- Value Impact Assessment
- Ethical Risk/Opportunity Assessment
- Ethical Risk Prioritization

### 4.4 ISO/IEC 23894 — AI Risk Management

**Published:** 2023
**Relationship to AI RMF:** Aligns with NIST AI RMF; adds international standardization context
**Key Requirement:** Organizations shall establish criteria for evaluating AI risk, including criteria for bias and fairness

### 4.5 OECD AI Principles (2019, updated 2023)

**Principle 1.3 (Fairness):** AI actors should promote inclusive growth, sustainable development and well-being, including ensuring that the benefits of AI are accessible to all people.
**Principle 1.4:** AI systems should be robust and safe; this includes resilience to attempts to game or bias the system.

### 4.6 ACM FAccT Conference Standards

**Venue:** ACM Conference on Fairness, Accountability, and Transparency (annual)
**Relevance:** The primary peer-reviewed venue for algorithmic fairness research
**Key Papers:** See Section 5 below

---

## 5. Key Research Papers

| Title | Authors | Year | Venue | DOI/URL | Relevance |
|-------|---------|------|-------|---------|-----------|
| Machine bias | Angwin, J., Larson, J., Mattu, S., Kirchner, L. | 2016 | ProPublica | https://www.propublica.org/article/machine-bias-risk-assessments-in-criminal-sentencing | Landmark COMPAS analysis; foundational case study |
| Equality of opportunity in supervised learning | Hardt, M., Price, E., Srebro, N. | 2016 | NeurIPS | https://arxiv.org/abs/1610.02413 | Defines equalized odds and equal opportunity |
| Fair prediction with disparate impact | Chouldechova, A. | 2017 | Big Data | https://doi.org/10.1089/big.2016.0047 | Impossibility theorem: calibration vs. equalized odds |
| Inherent trade-offs in the fair determination of risk scores | Kleinberg, J., Mullainathan, S., Raghavan, M. | 2016 | ITCS 2017 | https://arxiv.org/abs/1609.05807 | Second major impossibility theorem |
| Counterfactual fairness | Kusner, M., Loftus, J., Russell, C., Silva, R. | 2017 | NeurIPS | https://arxiv.org/abs/1703.06856 | Defines counterfactual fairness |
| Fairness through awareness | Dwork, C., Hardt, M., Pitassi, T., Reingold, O., Zemel, R. | 2012 | ITCS | https://doi.org/10.1145/2090236.2090255 | Defines individual fairness |
| Dissecting racial bias in an algorithm used to manage the health of populations | Obermeyer, Z., Powers, B., Vogeli, C., Mullainathan, S. | 2019 | Science | https://doi.org/10.1126/science.aax2342 | Healthcare bias — cost as proxy for health need |
| A survey on bias and fairness in machine learning | Mehrabi, N., Morstatter, F., Saxena, N., Lerman, K., Galstyan, A. | 2021 | ACM CSUR | https://doi.org/10.1145/3457607 | Comprehensive survey: 23 definitions, taxonomy |
| Mitigating unwanted biases with adversarial learning | Zhang, B.H., Lemoine, B., Mitchell, M. | 2018 | AIES | https://doi.org/10.1145/3278721.3278779 | Adversarial debiasing (IBM AIF360 implementation) |
| On the (im)possibility of fairness | Friedler, S.A., Scheidegger, C., Venkatasubramanian, S. | 2016 | Preprint | https://arxiv.org/abs/1609.07236 | Structural perspective on fairness impossibilities |
| Fairness constraints: Mechanisms for fair classification | Zafar, M.B., Valera, I., Rodriguez, M.G., Gummadi, K.P. | 2017 | AISTATS | https://proceedings.mlr.press/v54/zafar17a.html | In-processing fairness constraints |
| Data preprocessing techniques for classification without discrimination | Kamiran, F., Calders, T. | 2012 | KAIS | https://doi.org/10.1007/s10115-011-0463-8 | Pre-processing: reweighing algorithm |
| Optimized pre-processing for discrimination prevention | Calmon, F., Wei, D., Vinzamuri, B., Natesan Ramamurthy, K., Varshney, K. | 2017 | NeurIPS | https://arxiv.org/abs/1704.03354 | Pre-processing: optimized data transformation |
| Calibrated equalized odds postprocessing on regression and calibration for improved fairness | Pleiss, G., Raghavan, M., Wu, F., Kleinberg, J., Weinberger, K.Q. | 2017 | NeurIPS | https://arxiv.org/abs/1709.02012 | Post-processing: calibrated equalized odds |
| Gender shades: Intersectional accuracy disparities in commercial gender classification | Buolamwini, J., Gebru, T. | 2018 | FAccT | https://proceedings.mlr.press/v81/buolamwini18a.html | Intersectionality + evaluation bias in facial recognition |
| NIST Face Recognition Vendor Test (FRVT) Part 3: Demographic Effects | Grother, P., Ngan, M., Hanaoka, K. | 2019 | NIST | https://doi.org/10.6028/NIST.IR.8280 | Landmark measurement of facial recognition bias |

---

## 6. State-of-the-Art Tools and Libraries

### 6.1 Microsoft Fairlearn

**Version:** 0.10+ (as of 2026)
**Key Features:**
- Fairness assessment: MetricFrame (disaggregated metrics across groups)
- Mitigation: ExponentiatedGradient (in-processing constraint optimization), GridSearch, ThresholdOptimizer (post-processing)
- Visualization: fairness dashboard
**Installation:** `pip install fairlearn`
**URL:** https://fairlearn.org/

**Key Classes:**
```python
from fairlearn.metrics import MetricFrame, demographic_parity_difference, equalized_odds_difference
from fairlearn.reductions import ExponentiatedGradient, DemographicParity, EqualizedOdds
from fairlearn.postprocessing import ThresholdOptimizer
```

### 6.2 IBM AI Fairness 360 (AIF360)

**Version:** 0.5+
**Key Features:**
- 70+ fairness metrics
- 11 bias mitigation algorithms across pre/in/post-processing
- Support for structured datasets (StandardDataset class)
**Installation:** `pip install aif360`
**URL:** https://aif360.res.ibm.com/

**Key Algorithms:**
- Pre-processing: Reweighing, OptimPreproc, DisparateImpactRemover, LFOM
- In-processing: AdversarialDebiasing, PrejudiceRemover, MetaFairClassifier
- Post-processing: EqOddsPostprocessing, CalibratedEqOddsPostprocessing, RejectOptionClassification

### 6.3 Aequitas (University of Chicago)

**Key Feature:** Bias audit toolkit with a focus on public policy and criminal justice applications
**Metrics:** False Positive Rate parity, False Negative Rate parity, False Discovery Rate parity, False Omission Rate parity
**URL:** http://aequitas.dssg.io/

### 6.4 Google What-If Tool

**Key Feature:** Visual model inspection; slice-and-dice model performance by protected attributes; compare models; edit individual data points to assess sensitivity
**Integration:** TensorBoard, Jupyter notebooks
**URL:** https://pair-code.github.io/what-if-tool/

### 6.5 SHAP (SHapley Additive exPlanations)

**Relevance to Bias:** Feature attribution — identify which features are most influential in model predictions; detect if proxy variables for protected attributes have high importance
**Installation:** `pip install shap`
**URL:** https://shap.readthedocs.io/

### 6.6 LIME (Local Interpretable Model-agnostic Explanations)

**Relevance to Bias:** Local feature attribution for individual predictions — useful for investigating why specific protected-group members receive adverse outcomes
**Installation:** `pip install lime`
**URL:** https://github.com/marcotcr/lime

### 6.7 Themis-ML

**Key Feature:** Fairness-aware ML library; discrimination-aware decision tree, additive counterfactual fairness
**URL:** https://github.com/cosmicBboy/themis-ml

---

## 7. Authoritative Data Sources

### 7.1 Benchmark Datasets for Bias Research

| Dataset | Domain | Protected Attributes | Source |
|---------|--------|---------------------|--------|
| Adult Income (UCI) | Employment | Sex, race, age | https://archive.ics.uci.edu/ml/datasets/adult |
| COMPAS Recidivism | Criminal Justice | Race, sex | https://github.com/propublica/compas-analysis |
| German Credit | Credit | Age, sex | https://archive.ics.uci.edu/ml/datasets/statlog+(german+credit+data) |
| Law School Admissions (LSAC) | Education | Race, sex | https://www.kaggle.com/danofer/law-school-admissions-bar-passage |
| Bank Marketing | Finance | Age | https://archive.ics.uci.edu/ml/datasets/bank+marketing |
| Heritage Health Prize | Healthcare | Age | https://www.kaggle.com/c/hhp |

### 7.2 Regulatory Documents

| Document | URL |
|----------|-----|
| EU AI Act full text | https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:32024R1689 |
| NIST AI RMF 1.0 | https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.100-1.pdf |
| NIST AI RMF Playbook | https://airc.nist.gov/Docs/2 |
| IEEE 7000-2021 | https://standards.ieee.org/ieee/7000/6781/ |
| ISO/IEC 23894 | https://www.iso.org/standard/77304.html |
| OECD AI Principles | https://oecd.ai/en/ai-principles |
| UK Equality Act 2010 | https://www.legislation.gov.uk/ukpga/2010/15/contents |
| US EEOC Guidelines | https://www.eeoc.gov/laws/guidance/questions-and-answers-clarify-and-provide-common-interpretation-uniform-guidelines |

---

## 8. Analytical Frameworks Used in This Skill

### 8.1 EU AI Act High-Risk Classification

**Decision Tree:**
1. Is the AI system used in a sector listed in Annex II? (e.g., employment, education, credit, healthcare, law enforcement)
2. Does it fall under a use case in Annex III?
3. If yes to both → High-Risk; mandatory bias testing required
4. If yes to one → Check Article 6 exceptions

### 8.2 NIST AI RMF Bias Assessment Rubric

**MEASURE 2.5 and 2.7 Checklist:**
- [ ] Bias types identified (data, model, human)
- [ ] Protected attributes documented
- [ ] Fairness metrics selected (with justification)
- [ ] Fairness metrics calculated
- [ ] Thresholds defined (with justification)
- [ ] Results documented
- [ ] Residual risks identified

### 8.3 EEOC 4/5ths (80%) Rule for Disparate Impact

**Test:** Selection rate for protected group / Selection rate for most-selected group ≥ 0.80

**Example:** If men are selected at 50% and women at 35%, the ratio is 35/50 = 0.70 < 0.80 → Adverse impact indicated.

**Note:** This is a screening test, not a definitive legal conclusion. It flags cases for further investigation.

---

## 9. Self-Update Protocol

### 9.1 crawl4ai Configuration

```yaml
sources:
  - name: arxiv_cs_lg
    url: "https://arxiv.org/search/?searchtype=all&query=algorithmic+fairness+bias&start=0"
    type: arxiv
    frequency: weekly
    filter_keywords: ["fairness", "bias", "discrimination", "equity", "protected attribute", "demographic parity", "equalized odds"]

  - name: arxiv_cs_ai
    url: "https://arxiv.org/search/?searchtype=all&query=AI+ethics+bias&start=0"
    type: arxiv
    frequency: weekly
    filter_keywords: ["AI ethics", "responsible AI", "fairness", "bias"]

  - name: acm_facct
    url: "https://dl.acm.org/conference/facct"
    type: acm_dl
    frequency: post-conference
    filter_keywords: ["fairness", "accountability", "transparency"]

  - name: nist_airc
    url: "https://airc.nist.gov/"
    type: news
    frequency: monthly

  - name: eu_ai_act
    url: "https://digital-strategy.ec.europa.eu/en/policies/european-approach-artificial-intelligence"
    type: news
    frequency: monthly

  - name: fairlearn_releases
    url: "https://github.com/fairlearn/fairlearn/releases"
    type: github_releases
    frequency: weekly
```

### 9.2 Deduplication Strategy

Entries are identified by DOI (for academic papers) or URL hash (for web content). Before appending:
1. Extract DOI or canonical URL
2. SHA-256 hash the identifier
3. Compare against existing entries in SECOND-KNOWLEDGE-BRAIN.md
4. Skip if already present; append if new

### 9.3 Relevance Scoring

```python
relevance_score = (
    recency_score(pub_date, today, decay_days=180) * 0.4 +
    keyword_match_score(abstract, DOMAIN_KEYWORDS) * 0.4 +
    venue_prestige_score(venue, PRESTIGE_MAP) * 0.2
)
# Threshold: include if relevance_score >= 0.5
```

---

## 10. Knowledge Update Log

### 2026-06-19 — Initial Seed (Manual)

**Papers Added:** 16 foundational papers (see Section 5)
**Regulatory Documents:** 8 documents linked (see Section 7.2)
**Tools Catalogued:** 7 bias auditing tools (see Section 6)
**Datasets Catalogued:** 6 benchmark datasets (see Section 7.1)
**Frameworks Documented:** 6 regulatory/evaluation frameworks (see Section 4)
**Notes:** Initial knowledge base seeded with all foundational fairness research. First automated crawl pending deployment of knowledge_updater.py.
