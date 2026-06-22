---
name: ai-bias-auditing-profile-intake
description: Collects model metadata, deployment context, protected attributes, and regulatory scope to produce a structured Audit Scope Document — the foundation for all subsequent bias analysis
---

## Purpose

This sub-skill conducts a structured intake interview to gather the complete profile of the ML model being audited. It transforms user-provided information into a formal **Audit Scope Document** that precisely scopes the bias audit: which model, which domain, which protected attributes, which regulatory frameworks apply, and what deployment context constraints exist.

A thorough intake prevents scope drift, ensures the right fairness metrics are selected downstream, and ensures regulatory requirements are correctly identified before any technical analysis begins.

---

## Inputs

| Input | Source | Required |
|-------|--------|---------|
| Model description from user | User message | Yes (prompt if absent) |
| Model card or technical documentation | User upload (optional) | No |
| Deployment context description | User message | Yes (prompt if absent) |
| Regulatory jurisdiction | User message | Yes (default: EU if unclear) |

---

## Workflow

### Step 1: Initial Information Gathering

Ask the user to provide the following 7 required fields. If a model description was already provided, extract what you can and ask only for missing fields.

**Required Fields:**

1. **Model Type**
   - Classification (binary or multi-class)
   - Regression (continuous output)
   - Ranking (ordered list of candidates)
   - Generative (LLM, image generation — note: out of scope for this skill; recommend LLM-specific bias tools)

2. **Domain / Use Case**
   - Hiring and employment (resume screening, promotion decisions, performance evaluation)
   - Credit and lending (loan approval, interest rate setting, credit limit)
   - Healthcare (triage, diagnosis assistance, treatment recommendation, resource allocation)
   - Criminal justice (recidivism prediction, bail/sentencing, crime risk mapping)
   - Education (admissions, grading, learning path recommendation)
   - Insurance (underwriting, premium pricing, claims processing)
   - Other (specify)

3. **Protected Attributes of Concern**
   - Ask user to list which protected characteristics the model may affect
   - Prompt with the full standard list: race/ethnicity, gender/sex, age, disability, religion/belief, sexual orientation, national origin, pregnancy status, marital status, genetic information
   - Note: even if the model explicitly excludes protected attributes as features, proxy variables may re-introduce them

4. **Training Data Source and Size**
   - Where did training data come from? (internal records, external purchase, web scraping, synthetic, etc.)
   - Approximate size (rows, time period covered)
   - Was training data collected during a period of known historical discrimination? (relevant for historical bias assessment)

5. **Deployment Context**
   - Fully automated (model output = final decision, no human review)
   - Advisory (model provides recommendation; human makes final decision)
   - Human-in-the-loop with override capability (model flagged cases are reviewed)
   - Batch processing vs. real-time individual decisions

6. **Regulatory Jurisdiction**
   - Primary jurisdiction: EU, United States, United Kingdom, Canada, Australia, or Global
   - If EU → EU AI Act applies; if US → EEOC, ECOA, FCRA may apply; if UK → Equality Act 2010
   - If organization is multinational → apply the most stringent applicable framework (typically EU AI Act)

7. **Known Issues or Prior Complaints**
   - Has there been any legal challenge, audit finding, or user complaint about unfair treatment?
   - Any internal flag from previous model evaluations?

### Step 2: Regulatory Applicability Assessment

Based on domain and jurisdiction, determine applicable regulations:

```
IF domain IN [hiring, employment]:
    regulations = ["EU AI Act Art. 6/Annex III", "US EEOC Uniform Guidelines", "UK Equality Act 2010"]
    eu_risk_level = "HIGH-RISK" (Annex III, point 4)

IF domain IN [credit, lending, insurance]:
    regulations = ["EU AI Act Art. 6/Annex III", "US ECOA", "US FCRA", "EU GDPR Art. 22"]
    eu_risk_level = "HIGH-RISK" (Annex III, point 5)

IF domain IN [healthcare]:
    regulations = ["EU AI Act Art. 6/Annex III", "US OCR AI guidance", "EU GDPR Art. 9"]
    eu_risk_level = "HIGH-RISK" (Annex III, point 5)

IF domain IN [criminal_justice, law_enforcement]:
    regulations = ["EU AI Act Art. 6/Annex III", "EU AI Act prohibited uses", "US state AI laws"]
    eu_risk_level = "HIGH-RISK" (Annex III, point 6 or prohibited)

IF domain IN [education, training]:
    regulations = ["EU AI Act Art. 6/Annex III"]
    eu_risk_level = "HIGH-RISK" (Annex III, point 3)

ELSE:
    eu_risk_level = "LIMITED or MINIMAL RISK — confirm with user"
```

### Step 3: Protected Attribute Matrix Construction

For each protected attribute identified, build a matrix:

| Protected Attribute | Statutory Basis | Reference Group | Protected Groups | Proxy Variable Risk Features |
|--------------------|----------------|-----------------|-----------------|------------------------------|
| Gender | EU AI Act, Equality Act, EEOC | Male | Female, Non-binary | Name, pronouns, parental leave history |
| Race/Ethnicity | EU AI Act, EEOC Title VII | White/Majority | All minority groups | ZIP code, school attended, surname |
| Age | EU AI Act, ADEA | Age 35-55 | Under 35, Over 55 | Graduation year, years of experience extremes |
| Disability | EU AI Act, ADA | Non-disabled | Disabled | Gaps in employment, certain medical codes |
| Religion | EU AI Act, EEOC | Majority religion | Minority religions | Name, dress codes, holiday patterns |

Search for domain-specific proxy variable studies using WebSearch: e.g., "proxy variables gender hiring ML" or "race proxy ZIP code credit scoring."

### Step 4: Deployment Risk Assessment

Assess additional risk factors based on deployment context:

- **Automation bias risk (High):** If deployment is fully automated → flag automation bias risk at highest level; require human oversight recommendation in mitigation section
- **Scale risk:** If model makes decisions affecting >10,000 individuals/year → flag as high-scale; small disparities compound at scale
- **Irreversibility:** If decisions are hard to reverse (criminal sentencing, medical diagnosis) → flag as high-stakes irreversibility

### Step 5: Produce Audit Scope Document

Output a structured document:

```
AUDIT SCOPE DOCUMENT
────────────────────
Audit ID: [auto-generated]
Date: [today]
Model: [name/type]
Domain: [domain]
Organization: [if provided]

MODEL PROFILE
  Type: [classification / regression / ranking]
  Deployment: [automated / advisory / HITL]
  Training Data: [source, size, time period]

PROTECTED ATTRIBUTES MATRIX
  [Table from Step 3]

REGULATORY APPLICABILITY
  EU AI Act Risk Level: [HIGH-RISK / LIMITED / MINIMAL]
  Applicable Articles: [list]
  Other Applicable Regulations: [list]
  Primary Compliance Framework: [most stringent applicable]

RISK FLAGS
  Automation Bias Risk: [High / Medium / Low]
  Scale Risk: [High / Medium / Low]
  Irreversibility Risk: [High / Medium / Low]
  Historical Discrimination in Domain: [Yes / No / Uncertain]

KNOWN ISSUES
  [List any prior complaints, audits, or internal flags]

SCOPE NOTES
  [Any limitations, e.g., "Training data statistics not available — 
   audit will focus on documentation review and pre-deployment checklist"]
```

---

## Outputs

- **Audit Scope Document** (structured text, passed to sub-bias-detector and all subsequent sub-skills)
- **Protected Attribute Matrix** (embedded in Audit Scope Document)
- **Regulatory Applicability Assessment** (embedded in Audit Scope Document)

---

## Quality Gate

Before passing the Audit Scope Document to sub-bias-detector, verify:

- [ ] All 7 required fields are captured (none left blank without explanation)
- [ ] At least one protected attribute is identified and included in the matrix
- [ ] EU AI Act risk level is assigned (not left as "unknown")
- [ ] Regulatory jurisdiction confirmed (not left as "unclear")
- [ ] Deployment context assessed (automation bias risk flag set)
- [ ] Scope notes clearly document any data gaps that will limit subsequent analysis
- [ ] Audit Scope Document is saved/written for use by subsequent sub-skills

**If quality gate fails:** Prompt the user for any missing information before proceeding. Do not move to sub-bias-detector with an incomplete scope document.
