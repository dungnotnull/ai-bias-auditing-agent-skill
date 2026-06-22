# ai-ml Cluster Cross-Skill Index

This document registers reusable sub-skills and wiring patterns across the
`ai-ml` skill cluster. It enables any skill in the cluster to reuse shared
components rather than duplicating logic.

## Skill Registry

| ID | Slug | Title | Reusable Sub-Skills | Location |
|----|------|-------|---------------------|----------|
| 244 | `ai-bias-auditing` | AI Bias Auditing for ML Models | `sub-evaluation-framework-selector`, `sub-scoring-engine` | `skills/ai-bias-auditing/` |
| 213 | `prompt-audit` | LLM Prompt Bias Audit (placeholder) | `sub-evaluation-framework-selector` | `skills/prompt-audit/` |
| — | `dataset-quality` | ML Dataset Quality Audit (placeholder) | `sub-scoring-engine` (label bias), `sub-evaluation-framework-selector` | `skills/dataset-quality/` |
| — | `model-quantization` | Model Quantization Audit (placeholder) | `sub-scoring-engine` (pre/post compression fairness) | `skills/model-quantization/` |

## Shared Sub-Skills

### `sub-evaluation-framework-selector`

**File:** `skills/sub-evaluation-framework-selector.md`

**Purpose:** Selects the appropriate regulatory/technical evaluation framework
for a model audit based on domain, risk level, jurisdiction, and model type.

**Consumes:**
- Audit Scope Document (domain, risk level, jurisdiction, model type, protected attributes)

**Produces:**
- Framework Selection Record (primary metric, secondary metrics, thresholds,
  impossibility flag, special modes)

**Used by:**
- `ai-bias-auditing/sub-fairness-scorer` (Step 0)
- `prompt-audit` (can extend to select toxicity/stereotype frameworks)
- `dataset-quality` (can select label-bias frameworks)
- `model-quantization` (can select compression-fairness frameworks)

**Reusability contract:**
- Stateless input/output
- No dependency on model-specific data beyond the Audit Scope Document
- Emits machine-readable Framework Selection Record

### `sub-scoring-engine`

**File:** `skills/sub-scoring-engine.md`

**Purpose:** Executes deterministic fairness metric computations via
`tools/scoring_engine.py`.

**Consumes:**
- y_true, y_pred, protected_attr, optional scores

**Produces:**
- Fairness Report (per-group and gap metrics)

**Used by:**
- `ai-bias-auditing/sub-fairness-scorer`
- `dataset-quality` (label bias scoring)
- `model-quantization` (pre/post compression fairness delta)

**Reusability contract:**
- Pure numerical function; no network or tool calls
- Returns deterministic JSON-serializable report
- Handles missing inputs and small groups gracefully

## Cross-Skill Reference Map

| This Skill | References | Reason |
|------------|-----------|--------|
| `ai-bias-auditing` | `prompt-audit` (#213) | LLM-based hiring/credit decisions may need prompt-level bias audit before or alongside model-level audit |
| `ai-bias-auditing` | `dataset-quality` | Bias auditing depends on dataset quality; shared `sub-scoring-engine` can score label bias in training data |
| `ai-bias-auditing` | `model-quantization` | Quantized models must be re-audited for fairness drift; `sub-scoring-engine` computes pre/post deltas |
| `prompt-audit` (#213) | `ai-bias-auditing` | LLM outputs used in high-risk domains should feed into the four-stage bias audit |

## Integration Pattern

```
Any ai-ml skill starts an audit
  ↓
sub-evaluation-framework-selector  ← shared, jurisdiction-aware
  ↓
sub-scoring-engine                 ← shared, deterministic
  ↓
Skill-specific sub-skills          ← domain logic
  ↓
Final synthesis
```

## Maintenance

- Update this index when adding new shared sub-skills or new ai-ml skills.
- Ensure every shared sub-skill documents its **reusability contract**.
- Keep skill IDs synchronized with `progression.json` and `CLAUDE.md`.
