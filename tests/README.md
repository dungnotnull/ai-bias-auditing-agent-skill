# tests/README.md — AI Bias Auditing Test Harness

This directory contains the production validation harness for Skill #244.

## Files

| File | Purpose |
|------|---------|
| `test-scenarios.md` | Human-readable scenario definitions and expected findings |
| `test_harness.py` | Automated validator for final audit reports |\n| `test_scoring_engine.py` | Unit tests for `tools/scoring_engine.py` |\n| `test_knowledge_updater.py` | Unit tests for `tools/knowledge_updater.py` pure functions |
| `fixtures/scenario_*.md` | Synthetic example reports for CI smoke tests |
| `edge_cases.md` | Documented edge cases and harness gap mitigations |
| `README.md` | This file |

## Running the harness

### Validate a single report
```bash
python tests/test_harness.py --report path/to/report.md --scenario 1
```

### Smoke test (validates all fixture reports without invoking the skill)
```bash
python tests/test_harness.py --smoke
```

### Validate a directory of production reports
Place one report per scenario named `scenario_01.md` ... `scenario_07.md` in a
directory and run:
```bash
python tests/test_harness.py --all --fixtures-dir path/to/reports
```

## Design principles

- **No model training or skill invocation** in the harness itself. It validates
the markdown artifacts produced by `/ai-bias-auditing`.
- **Scenario coverage** spans: hiring, credit, healthcare, criminal justice,
education, pre-deployment mode, and offline mode.
- **Checks are deterministic** and expressed as pass/fail assertions with
human-readable messages.
- **Fixtures** demonstrate the expected report structure and serve as regression
protection for the harness.

## Extending the harness

To add a new scenario:
1. Add an entry to `SCENARIOS` in `test_harness.py`.
2. Add expected findings, protected attributes, and regulatory frameworks.
3. Create a matching fixture report in `fixtures/`.
4. Update `test-scenarios.md` with the scenario narrative.

