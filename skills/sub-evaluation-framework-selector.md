---
name: ai-ml-evaluation-framework-selector
description: Shared ai-ml cluster sub-skill that selects the appropriate regulatory and technical evaluation framework for an ML audit based on domain, risk level, and jurisdiction
---

## Purpose

This shared sub-skill lives in the `ai-ml` skill cluster and is reused by any
skill that needs to map a model audit context to authoritative evaluation
frameworks and metric hierarchies. It is designed to be **stateless**: it
receives an Audit Scope Document and returns a Framework Selection Record that
can be consumed by downstream scorers, compliance checkers, and report
synthesizers.

For the AI Bias Auditing skill, this sub-skill is invoked by
`sub-fairness-scorer` to determine the primary fairness metric and regulatory
benchmarks before computing metrics.

## Inputs

| Input | Source | Required |
|-------|--------|---------|
| Domain / use case | Audit Scope Document | Yes |
| EU AI Act risk level | Audit Scope Document | Yes |
| Regulatory jurisdiction | Audit Scope Document | Yes |
| Model type | Audit Scope Document | Yes |
| Protected attributes | Audit Scope Document | Yes |
| Deployment context | Audit Scope Document | Preferred |

## Outputs

- **Framework Selection Record** containing:
  - Primary fairness metric with rationale
  - Secondary fairness metrics to report
  - Regulatory thresholds to apply
  - Framework citations (EU AI Act, NIST AI RMF, EEOC, UK Equality Act, etc.)
  - Known impossibility constraints for the domain
  - Special evaluation modes (pre-deployment, offline, intersectional)

## Workflow

### Step 1: Determine Regulatory Anchor

```
IF jurisdiction includes EU OR domain is high-risk under EU AI Act:
    anchor_framework = "EU AI Act (Regulation EU 2024/1689)"
    primary_articles = ["Article 9 risk management", "Article 10 data quality", "Article 15 accuracy"]
ELSE IF jurisdiction == "US":
    IF domain == employment: anchor = "EEOC Uniform Guidelines"
    IF domain == credit/housing: anchor = "ECOA / Fair Housing Act"
    IF domain == healthcare: anchor = "ADA / ADEA / HHS OCR guidance"
    IF domain == criminal_justice: anchor = "Due process / state AI laws"
ELSE IF jurisdiction == "UK":
    anchor = "UK Equality Act 2010 + FCA Consumer Duty"
ELSE:
    anchor = "NIST AI RMF 1.0 (default international baseline)"
```

### Step 2: Map Domain to Primary Fairness Metric

| Domain | Primary Metric | Rationale |
|--------|----------------|-----------|
| Hiring / employment | Equal Opportunity | Prevent false negatives for qualified protected-group candidates |
| Credit / lending | Demographic Parity + DI Ratio | Legal disparate impact doctrine focuses on selection rates |
| Healthcare | Equalized Odds | Both false positives and false negatives have clinical consequences |
| Criminal justice | Calibration + Equal Opportunity | Risk scores must be calibrated; false negatives are also harmful |
| Education | Equal Opportunity | Admissions context mirrors hiring logic |
| Insurance | Demographic Parity / Calibration | Pricing fairness requires equal treatment and calibrated risk |
| General | Equalized Odds | Default when no domain-specific preference is clear |

### Step 3: Select Secondary Metrics

All Framework Selection Records must include the full multi-metric suite so
that downstream skills can surface impossibility conflicts:

1. Demographic Parity (Difference + Ratio)
2. Equalized Odds Difference
3. Equal Opportunity Difference
4. Predictive Parity Difference
5. Calibration Error by group
6. Disparate Impact Ratio (EEOC 4/5ths rule)

### Step 4: Apply Thresholds

| Metric | Default Threshold | Source |
|--------|-------------------|--------|
| Demographic Parity Difference | \|DPD\| ≤ 0.05 | NIST AI RMF MEASURE 2.5 |
| Demographic Parity Ratio | DPR ≥ 0.80 | EEOC 4/5ths rule |
| Equalized Odds Difference | EOD ≤ 0.05 | NIST AI RMF MEASURE 2.7 |
| Equal Opportunity Difference | \|EOppD\| ≤ 0.05 | Hardt et al. 2016 |
| Predictive Parity Difference | \|PPD\| ≤ 0.05 | Chouldechova 2017 |
| Calibration Error | ECE ≤ 0.05 per group | Pleiss et al. 2017 |

### Step 5: Flag Impossibility Constraints

If base rates differ between protected groups for the target variable, emit:

```
impossibility_warning = True
impossibility_theorems = ["Chouldechova 2017", "Kleinberg et al. 2016"]
practical_implication = "Cannot simultaneously satisfy calibration and equalized odds; choose primary metric transparently."
```

### Step 6: Emit Special-Mode Flags

- `pre_deployment`: true if no model outputs are available
- `offline_mode`: true if WebSearch/WebFetch are unavailable
- `intersectional_required`: true if domain is known to have compounding
disadvantage for intersections (e.g., Black women in facial recognition,
healthcare)

## Output Format

```
FRAMEWORK SELECTION RECORD
==========================
Anchor Framework: [name]
Primary Metric: [metric] — [rationale]
Secondary Metrics: [list]
Thresholds: [table]
Impossibility Warning: [Yes/No]
Special Modes: [pre-deployment / offline / intersectional]
Citations:
  - [framework + URL/DOI]
  - [primary metric paper]
```

## Quality Gate

- [ ] Anchor framework matches jurisdiction and risk level
- [ ] Primary metric is domain-appropriate and justified
- [ ] All six secondary metrics listed
- [ ] Each threshold cites a source
- [ ] Impossibility flag set correctly based on base rate parity
- [ ] Special-mode flags propagated to downstream scorers

## Reuse in Other ai-ml Skills

Any ai-ml cluster skill that performs model evaluation can invoke this
sub-skill before scoring. Examples:
- Model quantization audits (ensure fairness metrics are preserved after
  compression)
- Dataset quality audits (ensure evaluation framework matches downstream use)
- Prompt audit (#213) for LLM-based decisions (extend this framework to add
  stereotype / toxicity metrics)
