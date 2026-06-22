# CLAUDE.md — Skill #244: AI Bias Auditing for ML Models

## Skill Identity

| Field | Value |
|-------|-------|
| **ID** | 244 |
| **Slug** | `ai-bias-auditing` |
| **Title** | AI Bias Auditing for ML Models |
| **Cluster** | `ai-ml` (AI / ML Systems) |
| **Phase** | Phase 1 — Core Sub-Skills Implementation |
| **Source Idea** | `D:\Dungchan\skill_adv\ideas.md` line 244 |

---

## Problem This Skill Solves

Enterprise machine learning models deployed in high-stakes domains — hiring, credit scoring, healthcare triage, criminal justice risk assessment — routinely encode historical discrimination, proxy variables for protected attributes, and representation gaps. Left unchecked, these biases expose organizations to regulatory violations (EU AI Act high-risk classification, EEOC disparate impact doctrine, GDPR Article 22), reputational damage, and documented harm to protected groups. No single fairness metric captures the full picture; fairness is fundamentally multi-dimensional and subject to mathematical impossibility constraints (Chouldechova 2017, Kleinberg 2016). This skill provides an automated, evidence-based, framework-grounded audit workflow that: (1) characterizes the ML model and its deployment context, (2) detects and taxonomizes bias types in training data and model outputs, (3) scores the model against international fairness standards and mathematical metrics, and (4) recommends concrete, tiered mitigation strategies with performance/fairness trade-off analysis.

---

## Harness Flow Summary

```
/ai-bias-auditing invoked
  ↓
Step 1: sub-profile-intake
  → Collect model type, domain, protected attributes, data source, regulatory context
  ↓
Step 2: sub-bias-detector
  → Scan dataset for representation bias, proxy variables, disparate impact
  → Taxonomize bias type from 7-category taxonomy
  ↓
Step 3: sub-fairness-scorer
  → Compute demographic parity, equalized odds, equal opportunity, predictive parity
  → Benchmark against EU AI Act and NIST AI RMF thresholds
  → Produce compliance scorecard
  ↓
Step 4: sub-mitigation-advisor
  → Recommend pre/in/post-processing interventions
  → Estimate fairness/accuracy trade-offs
  → Prioritize by regulatory urgency and implementation effort
  ↓
Step 5: Main Harness — Synthesize Final Audit Report
  → Bias Detection Report + Fairness Scorecard + Mitigation Roadmap + Regulatory Compliance Status
```

---

## Sub-Skills List

| File | Purpose |
|------|---------|
| `skills/sub-profile-intake.md` | Collect model metadata, deployment context, protected attributes, and regulatory scope |
| `skills/sub-bias-detector.md` | Detect and taxonomize bias types in training data and model outputs |
| `skills/sub-fairness-scorer.md` | Compute multi-dimensional fairness metrics and produce compliance scorecard |
| `skills/sub-mitigation-advisor.md` | Recommend tiered bias mitigation interventions with trade-off analysis |

---

## Tools Required

- **WebSearch** — search ArXiv, ACM DL, NIST, EU AI Act portals for latest standards and papers
- **WebFetch** — fetch full paper abstracts, regulatory texts, Fairlearn/AIF360 documentation
- **Read** — read SECOND-KNOWLEDGE-BRAIN.md when offline; read uploaded model cards/audit reports
- **Write** — write final audit report, scorecard, and mitigation roadmap as deliverables
- **Bash** — run knowledge_updater.py; execute Fairlearn/AIF360 metric scripts if environment available

---

## Knowledge Sources

| Source | Category | URL |
|--------|----------|-----|
| ArXiv cs.LG | Fairness/bias research papers | https://arxiv.org/list/cs.LG/recent |
| ArXiv cs.AI | AI ethics papers | https://arxiv.org/list/cs.AI/recent |
| ACM FAccT | Conference proceedings | https://facctconference.org/ |
| NIST AI RMF | Regulatory framework | https://airc.nist.gov/RMF |
| EU AI Act | Regulatory text | https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:32024R1689 |
| Fairlearn Blog | Toolkit updates | https://fairlearn.org/main/about/blog.html |
| AIF360 Docs | Toolkit documentation | https://aif360.res.ibm.com/ |
| Aequitas Docs | Bias audit tool | http://aequitas.dssg.io/ |

---

## Supporting Python Tools

| File | Description |
|------|-------------|
| `tools/knowledge_updater.py` | crawl4ai pipeline — fetches ArXiv, ACM FAccT, NIST, EU AI Act sources weekly and appends to SECOND-KNOWLEDGE-BRAIN.md |

---

## Cross-Skill Wiring (ai-ml cluster)

This skill contributes two reusable sub-skills to the `ai-ml` cluster and
references related skills.

### Shared sub-skills contributed

| Sub-skill | File | Reused by |
|-----------|------|-----------|
| `sub-evaluation-framework-selector` | `skills/sub-evaluation-framework-selector.md` | `ai-bias-auditing`, `prompt-audit` (#213), `dataset-quality`, `model-quantization` |
| `sub-scoring-engine` | `skills/sub-scoring-engine.md` | `ai-bias-auditing`, `dataset-quality`, `model-quantization` |

### Related skills

| Skill | Relationship |
|-------|-------------|
| **Prompt audit (#213)** | LLM-based hiring/credit decisions may first need prompt-level bias audit; findings feed into this skill's four-stage audit |
| **Dataset quality** | Training data quality directly impacts bias detection; shared `sub-scoring-engine` can score label bias |
| **Model quantization** | Quantized deployments must be re-audited; `sub-scoring-engine` computes pre/post-compression fairness deltas |

### Cross-skill index

See `docs/ai-ml-cross-skill-index.md` for the cluster-wide registry.

## Active Development Tasks

- [x] Create folder structure: `244/skills/`, `244/tools/`, `244/tests/`
- [x] Write `CLAUDE.md`
- [x] Write `PROJECT-detail.md`
- [x] Write `PROJECT-DEVELOPMENT-PHASE-TRACKING.md`
- [x] Write `SECOND-KNOWLEDGE-BRAIN.md`
- [x] Write `skills/main.md`
- [x] Write `skills/sub-profile-intake.md`
- [x] Write `skills/sub-bias-detector.md`
- [x] Write `skills/sub-fairness-scorer.md`
- [x] Write `skills/sub-mitigation-advisor.md`
- [x] Write `tools/knowledge_updater.py`
- [x] Write `tests/test-scenarios.md`
- [x] Write `tests/test_harness.py` and `tests/edge_cases.md`
- [x] Write `skills/sub-evaluation-framework-selector.md`
- [x] Write `skills/sub-scoring-engine.md` and `tools/scoring_engine.py`
- [x] Create `docs/ai-ml-cross-skill-index.md`
- [ ] Deploy `knowledge_updater.py` to weekly cron
- [ ] Pilot audit with a synthetic hiring dataset

---

## References to Other Root Documents

- **Full spec**: `PROJECT-detail.md`
- **Build roadmap**: `PROJECT-DEVELOPMENT-PHASE-TRACKING.md`
- **Domain knowledge base**: `SECOND-KNOWLEDGE-BRAIN.md`
- **Cross-skill index**: `docs/ai-ml-cross-skill-index.md`
- **Idea source**: `D:\Dungchan\skill_adv\ideas.md` (line 244)
- **Progress tracker**: `D:\Dungchan\skill_adv\progression.json`
