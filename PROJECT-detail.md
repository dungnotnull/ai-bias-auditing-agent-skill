# PROJECT-detail.md — Skill #244: AI Bias Auditing for ML Models

## Executive Summary

The **AI Bias Auditing** skill is an enterprise-grade harness that guides Claude through a structured, evidence-based workflow for detecting and mitigating ethical bias in machine learning models. It operationalizes seven international frameworks (EU AI Act, NIST AI RMF, IEEE 7000-2021, ISO/IEC 23894, ACM FAccT, OECD AI Principles, UK Equality Act) into a four-stage pipeline: model profiling, bias detection, multi-metric fairness scoring, and tiered mitigation advising. The output is a professional AI Bias Audit Report — the same artifact a specialized AI ethics consulting firm would deliver — complete with regulatory compliance status, numerical fairness scorecard, and prioritized remediation roadmap.

---

## Problem Statement

### Domain Context
Machine learning models in high-stakes domains (hiring, credit, healthcare, criminal justice, education) regularly perpetuate or amplify systemic discrimination. The landmark ProPublica COMPAS analysis (2016) showed that a widely deployed recidivism prediction tool had significantly higher false positive rates for Black defendants than white defendants. Similar patterns have been documented in facial recognition systems (NIST FRVT 2019), healthcare resource allocation algorithms (Obermeyer et al., Science 2019), and automated resume screening tools (Amazon's internal experiment, Reuters 2018).

### Regulatory Pressure
The EU AI Act (2024) classifies employment, credit, and law enforcement AI systems as "high-risk," mandating bias testing, conformity assessments, and transparency requirements with fines up to €30M or 6% of global revenue. NIST AI RMF 1.0 (2023) provides a voluntary but industry-standard framework with explicit bias and fairness requirements. Organizations that fail to conduct systematic bias audits face compounding legal, financial, and reputational risks.

### Technical Challenge
Bias auditing is non-trivial: (a) fairness metrics are mathematically incompatible — demographic parity, equalized odds, and predictive parity cannot all be simultaneously satisfied (Chouldechova 2017, Kleinberg et al. 2016); (b) proxy variables can encode protected attributes indirectly (zip code → race, surname → ethnicity); (c) intersectionality creates exponentially more group combinations than single-attribute analysis; (d) bias can enter at multiple pipeline stages (data collection, labeling, feature engineering, model training, deployment context).

### Motivation
A systematic, automated, framework-grounded audit workflow that any ML team can invoke — regardless of their fairness expertise — closes the gap between regulatory requirements and actual practice.

---

## Target Users and Use Cases

### Primary Users
- ML engineers at companies deploying models in regulated domains
- AI governance officers conducting internal compliance reviews
- External AI ethics auditors performing third-party assessments
- Data science teams preparing for EU AI Act conformity assessments

### Trigger Examples

| User Says | Skill Does |
|-----------|-----------|
| "Audit our hiring model for bias against female applicants" | Full 4-stage workflow: intake → detect → score → mitigate, final report |
| "We need an EU AI Act compliance check for our credit scoring model" | Regulatory-focused audit with EU AI Act scoring rubric highlighted |
| "What fairness metrics should we use for our healthcare triage model?" | Framework selection + metric calculation + impossibility theorem warnings |
| "Our model shows demographic parity but legal team flagged disparate impact" | Deep-dive into disparate impact doctrine vs. statistical parity gap |
| "Summarize latest fairness research for our quarterly AI ethics review" | SECOND-KNOWLEDGE-BRAIN query + ArXiv/ACM FAccT search |

---

## Harness Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                    /ai-bias-auditing (main.md)                  │
│                        HARNESS ENTRY POINT                      │
└────────────────────────┬────────────────────────────────────────┘
                         │
          ┌──────────────▼──────────────┐
          │   sub-profile-intake        │
          │   [Stage 1: Model Context]  │
          │   Inputs: user description  │
          │   Outputs: Audit Scope Doc  │
          └──────────────┬──────────────┘
                         │
          ┌──────────────▼──────────────┐
          │   sub-bias-detector         │
          │   [Stage 2: Bias Detection] │
          │   Inputs: Audit Scope Doc   │
          │   Outputs: Bias Taxonomy    │
          │            Report           │
          └──────────────┬──────────────┘
                         │
          ┌──────────────▼──────────────┐
          │   sub-fairness-scorer       │
          │   [Stage 3: Metric Scoring] │
          │   Inputs: Bias Taxonomy     │
          │           + Model Data      │
          │   Outputs: Fairness         │
          │            Scorecard        │
          └──────────────┬──────────────┘
                         │
          ┌──────────────▼──────────────┐
          │   sub-mitigation-advisor    │
          │   [Stage 4: Remediation]    │
          │   Inputs: Fairness          │
          │           Scorecard         │
          │   Outputs: Mitigation Plan  │
          └──────────────┬──────────────┘
                         │
          ┌──────────────▼──────────────┐
          │   FINAL SYNTHESIS           │
          │   [Main Harness: Report]    │
          │   - AI Bias Audit Report    │
          │   - Fairness Scorecard      │
          │   - Mitigation Roadmap      │
          │   - Regulatory Status       │
          └─────────────────────────────┘
```

---

## Full Sub-Skill Catalog

### Sub-Skill 1: `sub-profile-intake`
| Field | Details |
|-------|---------|
| **Name** | `sub-profile-intake` |
| **Purpose** | Gather complete model profile and deployment context to scope the audit correctly |
| **Inputs** | User-provided: model type, domain, protected attributes, training data description, deployment environment, regulatory jurisdiction, known issues |
| **Outputs** | Structured Audit Scope Document: model card summary, protected attribute matrix, regulatory applicability assessment, known risk flags |
| **Tools** | WebSearch (look up domain-specific regulatory requirements), Read (read any attached model cards or data sheets), Write (save Audit Scope Document) |
| **Quality Gate** | All 7 required fields collected; regulatory jurisdiction confirmed; at least one protected attribute identified; domain risk level assigned (high/medium/low) |

### Sub-Skill 2: `sub-bias-detector`
| Field | Details |
|-------|---------|
| **Name** | `sub-bias-detector` |
| **Purpose** | Detect and taxonomize bias across 7 bias categories; identify proxy variables; run statistical disparate impact analysis |
| **Inputs** | Audit Scope Document; dataset statistics (class distributions, feature correlations); model outputs (predictions, confidence scores); confusion matrix by group |
| **Outputs** | Bias Taxonomy Report: identified bias types, severity ratings, proxy variable candidates, disparate impact ratios, statistical test results |
| **Tools** | WebSearch (proxy variable research, published bias studies for the domain), WebFetch (AIF360/Fairlearn documentation), Read (training data summary), Bash (run statistical tests if environment available) |
| **Quality Gate** | All 7 bias categories evaluated; proxy variable scan complete for all features; disparate impact ratio calculated for all protected groups; bias severity rated on 1-5 scale with citations |

### Sub-Skill 3: `sub-fairness-scorer`
| Field | Details |
|-------|---------|
| **Name** | `sub-fairness-scorer` |
| **Purpose** | Calculate multi-dimensional fairness metrics across all protected groups; benchmark against regulatory thresholds; note impossibility conflicts |
| **Inputs** | Audit Scope Document; Bias Taxonomy Report; model predictions and ground truth labels by protected group |
| **Outputs** | Fairness Scorecard: numerical values for 6+ fairness metrics, compliance status vs. EU AI Act and NIST AI RMF thresholds, impossibility theorem analysis, overall fairness grade (A–F) |
| **Tools** | WebSearch (latest fairness threshold standards), WebFetch (metric definitions from AIF360/Fairlearn docs), Bash (metric computation), Read (SECOND-KNOWLEDGE-BRAIN.md) |
| **Quality Gate** | All applicable metrics computed; thresholds referenced from regulatory source; impossibility conflicts explicitly noted; confidence intervals provided |

### Sub-Skill 4: `sub-mitigation-advisor`
| Field | Details |
|-------|---------|
| **Name** | `sub-mitigation-advisor` |
| **Purpose** | Recommend pre-processing, in-processing, and post-processing interventions; estimate fairness/accuracy trade-offs; prioritize by regulatory urgency |
| **Inputs** | Fairness Scorecard; Bias Taxonomy Report; Audit Scope Document (for regulatory constraints and implementation context) |
| **Outputs** | Mitigation Plan: tiered intervention recommendations (pre/in/post), specific tools and algorithms for each, expected fairness gain vs. accuracy cost, implementation effort estimate, regulatory urgency ranking |
| **Tools** | WebSearch (latest mitigation algorithms and papers), WebFetch (Fairlearn/AIF360 mitigation docs), Read (SECOND-KNOWLEDGE-BRAIN.md), Write (mitigation plan document) |
| **Quality Gate** | At least one intervention per identified bias type; each recommendation cites an authoritative source; trade-off estimates provided; regulatory compliance pathway specified |

---

## Skill File Format Specification

### Frontmatter Schema
```yaml
---
name: ai-bias-auditing
description: Enterprise-grade AI bias detection and fairness auditing for ML models — EU AI Act & NIST AI RMF compliant
---
```

### Required Sections (main.md)
1. `## Role & Persona` — AI Ethics Auditor persona
2. `## Workflow` — Numbered steps 1–8 (intake → detect → score → mitigate → challenge → synthesize → QA → deliver)
3. `## Sub-skills Available` — List with file paths
4. `## Tools` — WebSearch, WebFetch, Read, Write, Bash
5. `## Output Format` — Exact report structure
6. `## Quality Gates` — Pre-delivery checklist

---

## E2E Execution Flow

```
1. User invokes /ai-bias-auditing [optional: model description]
2. Main harness welcomes user as AI Ethics Auditor
3. If model description provided → skip to Step 4; else prompt intake
4. Invoke sub-profile-intake:
   a. Collect 7 required fields
   b. Research regulatory requirements for jurisdiction/domain
   c. Assign domain risk level (EU AI Act classification)
   d. Output Audit Scope Document
5. Quality Gate 1: all required fields present; risk level assigned
6. Invoke sub-bias-detector:
   a. Map training data to 7-category bias taxonomy
   b. Scan all features for proxy variable risk
   c. Calculate disparate impact ratio: P(Ŷ=1|A=a)/P(Ŷ=1|A=ref) for all groups
   d. Run statistical significance tests (chi-square, Fisher's exact)
   e. Output Bias Taxonomy Report
7. Quality Gate 2: all 7 categories evaluated; all protected groups analyzed
8. Invoke sub-fairness-scorer:
   a. Compute demographic parity difference and ratio
   b. Compute equalized odds difference (TPR gap + FPR gap)
   c. Compute equal opportunity difference (TPR gap only)
   d. Compute predictive parity (PPV gap)
   e. Assess calibration by group
   f. Note impossibility constraints (cite Chouldechova 2017, Kleinberg 2016)
   g. Benchmark each metric against regulatory threshold
   h. Assign overall fairness grade (A–F)
9. Quality Gate 3: all metrics computed; thresholds cited; impossibility noted
10. Invoke sub-mitigation-advisor:
    a. For each failing metric, select optimal intervention tier
    b. Pre-processing: resampling (oversampling, undersampling), re-weighting, relabeling
    c. In-processing: adversarial debiasing, prejudice remover, meta-fair classifier
    d. Post-processing: calibrated equalized odds, reject option classification, threshold shifting
    e. Estimate fairness gain vs. accuracy cost for each
    f. Rank by: regulatory urgency × impact ÷ implementation effort
11. Quality Gate 4: each bias type has a mitigation; all recommendations cited
12. Devil's advocate review:
    a. Challenge: is the identified bias type correctly classified?
    b. Challenge: are recommended mitigations appropriate for deployment constraints?
    c. Challenge: have impossibility trade-offs been communicated fairly?
13. Synthesize Final AI Bias Audit Report
14. Final QA: run quality gate checklist
15. Deliver report to user
```

### Error Handling
- If dataset statistics unavailable: flag as "Data Unavailable" and provide guidance on what metrics can be computed
- If regulatory jurisdiction unclear: default to EU AI Act (most stringent) with note
- If WebSearch unavailable: fall back to SECOND-KNOWLEDGE-BRAIN.md; note offline mode in report
- If model type is unsupported (generative/LLM): note scope limitation; redirect to LLM-specific bias tools

---

## SECOND-KNOWLEDGE-BRAIN Integration

### Sources
| Source | Type | Query Terms | Frequency |
|--------|------|-------------|-----------|
| ArXiv cs.LG | Research papers | "algorithmic fairness", "bias detection", "fairness metrics" | Weekly |
| ArXiv cs.AI | AI ethics papers | "AI ethics", "responsible AI", "discrimination ML" | Weekly |
| ACM FAccT | Conference proceedings | Latest proceedings + author search | Post-conference |
| NIST AIRC | Regulatory updates | AI RMF updates, profiles, playbook | Monthly |
| EU AI Act portal | Legislative updates | Implementation guidance, delegated acts | Monthly |
| Fairlearn GitHub | Tool updates | Release notes, new algorithms | Weekly |
| AIF360 | Tool updates | Release notes, new metrics | Weekly |

### Append Format
```markdown
## [YYYY-MM-DD] Knowledge Update

### New Research Papers
| Title | Authors | Year | Venue | DOI/URL | Relevance |
|-------|---------|------|-------|---------|-----------|
| ... | ... | ... | ... | ... | ... |

### New Regulatory Developments
- [date] [source]: [summary]

### New Fairness Tools/Algorithms
- [tool/algorithm]: [description] [URL]
```

---

## Quality Gates Definition

### Gate 1 (Post-Intake)
- [ ] Model type confirmed (classification / regression / ranking / generative)
- [ ] Domain confirmed and mapped to regulatory risk level
- [ ] At least one protected attribute identified and named
- [ ] Regulatory jurisdiction confirmed
- [ ] Deployment context documented

### Gate 2 (Post-Bias-Detection)
- [ ] All 7 bias categories evaluated (not just "N/A'd" without reasoning)
- [ ] All protected attributes scanned for proxy variable risk
- [ ] Disparate impact ratio computed for all groups vs. reference group
- [ ] Bias severity rated (1–5) with justification for each identified bias
- [ ] Statistical significance noted

### Gate 3 (Post-Fairness-Scoring)
- [ ] All applicable fairness metrics computed (minimum: demographic parity, equalized odds, equal opportunity)
- [ ] Each metric threshold sourced from a regulatory or peer-reviewed citation
- [ ] Impossibility constraints explicitly noted where applicable
- [ ] Overall fairness grade assigned with reasoning
- [ ] Confidence intervals or uncertainty notes included

### Gate 4 (Post-Mitigation)
- [ ] At least one mitigation recommended per identified bias type
- [ ] Each mitigation cites authoritative source (paper or toolkit documentation)
- [ ] Performance/fairness trade-off estimated for each mitigation
- [ ] Regulatory compliance pathway specified (how mitigation addresses which regulation)
- [ ] Implementation effort tier assigned (low/medium/high)

### Final QA Gate
- [ ] All 4 sub-skills completed
- [ ] Devil's advocate review conducted
- [ ] Report structure matches output format specification
- [ ] All citations are specific (author, year, DOI or URL)
- [ ] Impossibility theorems correctly communicated (not overstated)
- [ ] Regulatory compliance statuses are defensible

---

## Test Scenarios

See `tests/test-scenarios.md` for 5+ complete scenario tests.

---

## Key Design Decisions

1. **Four-sub-skill architecture**: intake → detect → score → mitigate mirrors real-world AI ethics audit workflows (intake questionnaire → technical analysis → metric reporting → remediation planning).

2. **Impossibility theorem transparency**: The skill explicitly flags when multiple fairness metrics are in conflict (Chouldechova 2017, Kleinberg 2016) rather than silently optimizing a single metric — this is the most common failure mode of naive bias auditing.

3. **EU AI Act as primary regulatory anchor**: The EU AI Act (2024) is the most comprehensive binding AI regulation globally; using it as the default ensures the audit is defensible in the strictest regulatory environment. Organizations in less regulated jurisdictions benefit from the rigor.

4. **Tiered mitigation (pre/in/post)**: Different intervention points offer different trade-offs. Pre-processing interventions affect the training data; in-processing integrates fairness constraints into model training; post-processing adjusts model outputs. Recommending all three tiers gives organizations flexibility.

5. **Evidence hierarchy**: Regulatory standards (EU AI Act, NIST) > peer-reviewed conference papers (ACM FAccT, NeurIPS) > toolkit documentation (Fairlearn, AIF360) > blog posts. The skill always prefers the highest tier available.

6. **Protected attribute scope**: The skill covers all EU AI Act and UK Equality Act protected characteristics by default: gender, race/ethnicity, age, disability, religion, sexual orientation, national origin, pregnancy status.

7. **Intersectionality flag**: The audit includes intersectional analysis (e.g., Black women vs. white women vs. Black men) when dataset size permits, as single-attribute analysis misses compounding discrimination.

8. **Proxy variable detection**: Even when protected attributes are excluded from model training, proxy variables (ZIP code, school attended, time gaps in employment history) can re-introduce discrimination. The sub-bias-detector explicitly scans for these.

9. **Self-improving knowledge base**: Weekly ArXiv + ACM FAccT crawls ensure the skill keeps pace with the fastest-moving research field in ML — fairness and bias mitigation algorithms evolve rapidly.

10. **Graceful degradation**: When model outputs are not available (planning-stage audit), the skill shifts to documentation review mode and provides pre-deployment checklist guidance.
