# <div align="center">🛡️ AI Bias Auditing for ML Models</div>

<div align="center">
  <strong>Skill #244 — Enterprise-grade, framework-grounded bias detection and fairness auditing</strong>
</div>

<div align="center">
  <a href="#architecture">Architecture</a> •
  <a href="#quick-start">Quick Start</a> •
  <a href="#sub-skills">Sub-Skills</a> •
  <a href="#testing">Testing</a> •
  <a href="#knowledge-base">Knowledge Base</a> •
  <a href="#roadmap">Roadmap</a>
</div>

---

## ✨ What is this?

**AI Bias Auditing for ML Models** is a production-grade agent skill that guides
an AI ethics auditor through a complete, evidence-based bias audit of machine
learning systems. It is built for high-stakes, regulated domains — hiring,
credit, healthcare, criminal justice, education — and is anchored in the **EU
AI Act**, **NIST AI RMF 1.0**, **IEEE 7000-2021**, **ISO/IEC 23894**, and
**OECD AI Principles**.

The skill does not oversimplify fairness. It explicitly surfaces
**mathematical impossibility constraints** (Chouldechova 2017, Kleinberg et
al. 2016), explains trade-offs in plain language, and recommends tiered,
cited mitigation strategies.

> **Design principle:** *Every bias finding must have evidence. Every metric must
> have a citation. Every mitigation must have a source and a trade-off estimate.*

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     /ai-bias-auditing                         │
│                   Harness Entry Point                         │
└──────────────────────────┬──────────────────────────────────┘
                           │
       ┌───────────────────▼───────────────────┐
       │  sub-profile-intake                   │
       │  Model context + regulatory scope     │
       └───────────────────┬───────────────────┘
                           │
       ┌───────────────────▼───────────────────┐
       │  sub-bias-detector                    │
       │  7-category taxonomy + proxy scan     │
       └───────────────────┬───────────────────┘
                           │
       ┌───────────────────▼───────────────────┐
       │  sub-fairness-scorer                  │
       │  6 metrics + impossibility analysis   │
       └───────────────────┬───────────────────┘
                           │
       ┌───────────────────▼───────────────────┐
       │  sub-mitigation-advisor             │
       │  Tiered interventions + roadmap     │
       └───────────────────┬───────────────────┘
                           │
       ┌───────────────────▼───────────────────┐
       │  Final Synthesis                    │
       │  AI Bias Audit Report               │
       └─────────────────────────────────────┘
```

The skill uses **four core sub-skills** plus **two shared ai-ml cluster
sub-skills**:

| Sub-skill | Purpose |
|-----------|---------|
| `sub-profile-intake` | Collect model metadata, protected attributes, deployment context, regulatory jurisdiction |
| `sub-bias-detector` | Taxonomize bias across 7 categories, scan proxies, calculate disparate impact |
| `sub-fairness-scorer` | Compute multi-metric fairness scores and grade the model A–F |
| `sub-mitigation-advisor` | Recommend pre/in/post-processing interventions with trade-off estimates |
| `sub-evaluation-framework-selector` | **Shared** — select domain-appropriate framework and metric hierarchy |
| `sub-scoring-engine` | **Shared** — deterministic Python engine for fairness metrics |

---

## 🚀 Quick Start

### Run the test suite

```bash
python run_tests.py
```

This validates the scoring engine, the knowledge updater pure functions, and
all 7 scenario fixture reports without any network calls or model training.

### Validate a real audit report

```bash
python tests/test_harness.py --report path/to/audit_report.md --scenario 1
```

### Run the knowledge updater (dry-run)

```bash
pip install -r requirements.txt
python tools/knowledge_updater.py --dry-run
```

### Use the scoring engine programmatically

```python
from tools.scoring_engine import FairnessScorer

scorer = FairnessScorer(
    y_true=[0, 1, 0, 1, 1, 0],
    y_pred=[0, 1, 0, 0, 1, 1],
    protected_attr=["A", "A", "A", "B", "B", "B"],
    protected_attr_name="gender",
)
report = scorer.score()
print(report.to_dict())
```

---

## 📁 Repository Structure

```
ai-bias-auditing/
├── CLAUDE.md                              # Skill identity and context
├── PROJECT-detail.md                      # Full specification and design decisions
├── PROJECT-DEVELOPMENT-PHASE-TRACKING.md  # Phase-by-phase build tracker
├── SECOND-KNOWLEDGE-BRAIN.md              # Self-improving domain knowledge base
├── requirements.txt                       # Python dependencies
├── run_tests.py                           # Local test runner
│
├── skills/
│   ├── main.md                            # Main harness entry point
│   ├── sub-profile-intake.md
│   ├── sub-bias-detector.md
│   ├── sub-fairness-scorer.md
│   ├── sub-mitigation-advisor.md
│   ├── sub-evaluation-framework-selector.md   # Shared ai-ml cluster
│   └── sub-scoring-engine.md                  # Shared ai-ml cluster
│
├── tools/
│   ├── knowledge_updater.py               # crawl4ai + httpx knowledge pipeline
│   ├── knowledge_updater.json             # Optional JSON config
│   └── scoring_engine.py                  # Deterministic fairness engine
│
├── tests/
│   ├── test-scenarios.md                  # 7 end-to-end scenario definitions
│   ├── test_harness.py                    # Automated report validator
│   ├── test_scoring_engine.py             # Unit tests for scoring engine
│   ├── test_knowledge_updater.py          # Unit tests for knowledge updater
│   ├── edge_cases.md                      # Edge cases and harness gaps fixed
│   ├── README.md                          # Test harness documentation
│   └── fixtures/
│       └── scenario_01..07.md             # Synthetic audit reports for CI
│
└── docs/
    └── ai-ml-cross-skill-index.md         # ai-ml cluster registry
```

---

## 🧠 The 7-Category Bias Taxonomy

1. **Historical / Societal Bias** — training data encodes past discrimination
2. **Measurement Bias** — the label or feature is a flawed proxy for the target
3. **Aggregation Bias** — aggregate metrics mask subgroup patterns
4. **Evaluation Bias** — benchmarks are unrepresentative of deployment
5. **Deployment Bias** — distribution shift at deployment
6. **Representation Bias** — training data does not reflect population diversity
7. **Automation Bias** — humans over-defer to model outputs

---

## 📊 Fairness Metrics

| Metric | Threshold | Source |
|--------|-----------|--------|
| Demographic Parity Difference | \|DPD\| ≤ 0.05 | NIST AI RMF MEASURE 2.5 |
| Demographic Parity Ratio | DPR ≥ 0.80 | EEOC 4/5ths rule |
| Equalized Odds Difference | EOD ≤ 0.05 | NIST AI RMF MEASURE 2.7 |
| Equal Opportunity Difference | \|EOppD\| ≤ 0.05 | Hardt et al., NeurIPS 2016 |
| Predictive Parity Difference | \|PPD\| ≤ 0.05 | Chouldechova 2017 |
| Calibration Error | ECE ≤ 0.05 per group | Pleiss et al., NeurIPS 2017 |

The skill explicitly warns when these metrics are in mathematical tension and
cannot all be satisfied simultaneously.

---

## 🔧 Tools

- **WebSearch / WebFetch** — live regulatory and research lookup
- **Read / Write** — audit documents and final report
- **Bash** — run `knowledge_updater.py` and `scoring_engine.py`
- **crawl4ai + httpx** — resilient knowledge-base updates with exponential backoff
- **Fairlearn + AIF360** — cited as the authoritative mitigation libraries

---

## 🧪 Testing

| Test Suite | Coverage |
|------------|----------|
| `tests/test_scoring_engine.py` | Perfectly fair classifier, single-group error, multiple attributes |
| `tests/test_knowledge_updater.py` | Deduplication, relevance scoring, venue prestige |
| `tests/test_harness.py --smoke` | All 7 scenario fixture reports: hiring, credit, healthcare, criminal justice, pre-deployment, intersectional education, offline mode |

Run everything:

```bash
python run_tests.py
```

---

## 🌐 Cross-Skill Wiring (ai-ml Cluster)

This skill contributes two reusable sub-skills to the `ai-ml` agent cluster:

- **`sub-evaluation-framework-selector`** — jurisdiction/risk-aware framework
  selection used by bias auditing, prompt audit (#213), dataset quality, and
  model quantization skills.

- **`sub-scoring-engine`** — deterministic fairness metric computation reused
  across any skill that needs group fairness reports.

See [`docs/ai-ml-cross-skill-index.md`](docs/ai-ml-cross-skill-index.md) for
the full registry.

---

## 📚 Knowledge Base

`SECOND-KNOWLEDGE-BRAIN.md` is a self-improving domain knowledge base. It is
seeded with foundational fairness research and updated weekly by
`tools/knowledge_updater.py` from:

- ArXiv cs.LG / cs.AI fairness papers
- ACM FAccT proceedings
- NIST AIRC updates
- EU AI Act portal news
- Fairlearn GitHub releases

---

## 🛣️ Roadmap

All development phases are complete. The codebase is production-ready for
go-live and open-source release. Live cron deployment and live pilot audits are
deferred to the production stage per the project resource plan.

| Phase | Description | Status |
|-------|-------------|--------|
| 0 | Research & Architecture | ✅ COMPLETE |
| 1 | Core Sub-Skills | ✅ COMPLETE |
| 2 | Main Harness + Quality Gates | ✅ COMPLETE |
| 3 | SECOND-KNOWLEDGE-BRAIN Pipeline | ✅ COMPLETE |
| 4 | Testing & Validation | ✅ COMPLETE |
| 5 | Cross-Skill Integration | ✅ COMPLETE |
| 6 | Deployment & Live Testing | ✅ COMPLETE (code ready; live execution deferred) |

---

## 🤝 Contributing

This skill is designed to be extended:

1. Add new scenarios to `tests/test-scenarios.md` and matching fixtures.
2. Extend `tools/scoring_engine.py` for additional metrics (e.g., counterfactual
   fairness, individual fairness).
3. Add new sources to `tools/knowledge_updater.py`.
4. Update `docs/ai-ml-cross-skill-index.md` when reusing shared sub-skills.

---

## 📄 License

Open source under the MIT License.

---

## 🙏 Key Citations

- Angwin, J., Larson, J., Mattu, S., & Kirchner, L. (2016). *Machine Bias*. ProPublica.
- Hardt, M., Price, E., & Srebro, N. (2016). Equality of Opportunity in Supervised Learning. *NeurIPS*.
- Chouldechova, A. (2017). Fair Prediction with Disparate Impact. *Big Data*.
- Kleinberg, J., Mullainathan, S., & Raghavan, M. (2016). Inherent Trade-Offs in the Fair Determination of Risk Scores. *ITCS*.
- Obermeyer, Z., et al. (2019). Dissecting Racial Bias in an Algorithm Used to Manage the Health of Populations. *Science*.
- Mehrabi, N., et al. (2021). A Survey on Bias and Fairness in Machine Learning. *ACM CSUR*.
