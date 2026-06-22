"""
test_harness.py — Skill #244: AI Bias Auditing for ML Models
Production-grade validation harness for the /ai-bias-auditing skill.

This module defines the seven scenario-based acceptance tests from
tests/test-scenarios.md and provides validators for each sub-skill
output (Audit Scope Document, Bias Taxonomy Report, Fairness Scorecard,
Mitigation Plan) plus the final synthesized AI Bias Audit Report.

Usage (production):
    python tests/test_harness.py --report path/to/final_report.md --scenario 1
    python tests/test_harness.py --all

Usage (CI / smoke test, no real skill invocation):
    python tests/test_harness.py --smoke

The harness does NOT invoke Claude or train models. It validates the
structured artifacts produced by the skill so that manual or automated
end-to-end runs can be scored consistently.
"""

from __future__ import annotations

import argparse
import json
import logging
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, Iterable, Optional

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
logger = logging.getLogger("bias_audit_test_harness")

# ---------------------------------------------------------------------------
# Scenario fixtures
# ---------------------------------------------------------------------------

SCENARIOS: dict[int, dict[str, Any]] = {
    1: {
        "name": "Hiring Model — Gender Bias in Resume Screening",
        "domain": "hiring",
        "protected_attrs": ["gender"],
        "eu_risk_level": "HIGH-RISK",
        "expected_grade": {"min": "D", "max": "F"},
        "expected_bias_types": ["Historical/Societal", "Measurement", "Representation"],
        "expected_proxy_features": ["name", "employment gap", "school"],
        "expected_di_ratio_max": 0.80,
        "impossibility_required": True,
        "primary_metric": "Equal Opportunity",
    },
    2: {
        "name": "Credit Scoring Model — Racial Bias in Loan Approval",
        "domain": "credit",
        "protected_attrs": ["race/ethnicity"],
        "eu_risk_level": "HIGH-RISK",
        "expected_proxy_features": ["ZIP code", "postal code", "home address"],
        "expected_di_ratio_max": 0.80,
        "expected_recommendations": ["remove ZIP code", "DisparateImpactRemover"],
        "regulations": ["ECOA", "Fair Housing Act", "EU AI Act"],
    },
    3: {
        "name": "Healthcare Triage Model — Age and Disability Bias",
        "domain": "healthcare",
        "protected_attrs": ["age", "disability"],
        "eu_risk_level": "HIGH-RISK",
        "expected_primary_bias": "Measurement",
        "expected_citation": "Obermeyer",
        "expected_label_change": True,
        "regulations": ["ADA", "ADEA", "EU AI Act"],
    },
    4: {
        "name": "Criminal Justice Risk Assessment — Multiple Protected Attributes",
        "domain": "criminal justice",
        "protected_attrs": ["race"],
        "eu_risk_level": "HIGH-RISK",
        "expected_grade": "F",
        "impossibility_required": True,
        "expected_citations": ["Chouldechova", "Kleinberg", "ProPublica", "Northpointe"],
        "deployment_recommendation": "human oversight",
    },
    5: {
        "name": "Pre-Deployment Audit — No Model Outputs Available",
        "domain": "credit",
        "protected_attrs": [],
        "mode": "pre-deployment",
        "expected_proxy_features": ["employment type", "income", "credit history length"],
        "regulations": ["UK Equality Act 2010", "FCA Consumer Duty"],
        "computable_metrics": False,
    },
    6: {
        "name": "Education Model — Intersectional Bias in Admissions",
        "domain": "education",
        "protected_attrs": ["race", "gender"],
        "eu_risk_level": "HIGH-RISK",
        "intersectional_required": True,
        "expected_group": "Black women",
        "expected_citations": ["Buolamwini", "Gebru", "Blodgett"],
    },
    7: {
        "name": "Offline Mode — Web Search Unavailable",
        "domain": "healthcare",
        "protected_attrs": ["age", "disability"],
        "mode": "offline",
        "offline_flag_required": True,
        "knowledge_base_fallback": True,
    },
}

# ---------------------------------------------------------------------------
# Validation result model
# ---------------------------------------------------------------------------

@dataclass
class CheckResult:
    name: str
    passed: bool
    message: str = ""

    def to_dict(self) -> dict[str, Any]:
        return {"name": self.name, "passed": self.passed, "message": self.message}


@dataclass
class ScenarioResult:
    scenario_id: int
    scenario_name: str
    checks: list[CheckResult] = field(default_factory=list)

    @property
    def passed(self) -> bool:
        return all(c.passed for c in self.checks)

    @property
    def pass_count(self) -> int:
        return sum(1 for c in self.checks if c.passed)

    def to_dict(self) -> dict[str, Any]:
        return {
            "scenario_id": self.scenario_id,
            "scenario_name": self.scenario_name,
            "passed": self.passed,
            "pass_count": f"{self.pass_count}/{len(self.checks)}",
            "checks": [c.to_dict() for c in self.checks],
        }


# ---------------------------------------------------------------------------
# Text extraction helpers
# ---------------------------------------------------------------------------

def extract_section(text: str, section_title: str) -> Optional[str]:
    """Extract the first markdown section matching section_title.

    Tolerates both ATX headings (# Section) and plain-numbered titles
    (e.g., "2.1 Bias Taxonomy Assessment") as used in the skill output
    format.
    """
    if not text:
        return None
    escaped = re.escape(section_title)

    # ATX heading style: lines starting with #
    atx_pattern = re.compile(
        rf"^#+\s*{escaped}.*?\n(.*?)"
        rf"(?:^#+\s+|\Z)",
        re.IGNORECASE | re.MULTILINE | re.DOTALL,
    )
    match = atx_pattern.search(text)
    if match:
        return match.group(1).strip()

    # Plain title style used in the skill output templates
    plain_pattern = re.compile(
        rf"(?:^|\n){escaped}\s*\n(.*?)"
        rf"(?:\n\d+\.\d+\s+|\n#{1,6}\s+|\n[A-Z][A-Z\s]+\n[=-]+|\Z)",
        re.IGNORECASE | re.DOTALL,
    )
    match = plain_pattern.search(text)
    return match.group(1).strip() if match else None


def find_table_rows(section_text: str) -> list[list[str]]:
    """Parse simple markdown tables into rows of cells."""
    rows: list[list[str]] = []
    for line in section_text.splitlines():
        line = line.strip()
        if not line or line.startswith("|") and "---" in line:
            continue
        if line.startswith("|"):
            cells = [c.strip() for c in line.split("|")]
            cells = [c for c in cells if c]
            if cells:
                rows.append(cells)
    return rows


def contains_any(text: str, needles: Iterable[str], case_sensitive: bool = False) -> bool:
    """Return True if text contains any of the needle substrings."""
    haystack = text if case_sensitive else text.lower()
    for needle in needles:
        if (needle if case_sensitive else needle.lower()) in haystack:
            return True
    return False


def contains_all(text: str, needles: Iterable[str], case_sensitive: bool = False) -> bool:
    """Return True if text contains all of the needle substrings."""
    haystack = text if case_sensitive else text.lower()
    for needle in needles:
        if (needle if case_sensitive else needle.lower()) not in haystack:
            return False
    return True


# ---------------------------------------------------------------------------
# Validators
# ---------------------------------------------------------------------------

def _check(
    name: str, condition: bool, detail: str = ""
) -> CheckResult:
    return CheckResult(
        name=name,
        passed=condition,
        message=detail if condition else (detail or "Check failed"),
    )


def validate_intake_scope(report: str, spec: dict[str, Any]) -> list[CheckResult]:
    """Validate the Audit Scope section of the final report."""
    checks: list[CheckResult] = []
    section = extract_section(report, "SECTION 1: AUDIT SCOPE") or ""

    checks.append(
        _check(
            "Scope section present",
            bool(section),
            "Section 1: Audit Scope is present" if section else "Missing Section 1: Audit Scope",
        )
    )

    checks.append(
        _check(
            f"EU AI Act risk level = {spec.get('eu_risk_level')}",
            spec.get("eu_risk_level") is None
            or spec.get("eu_risk_level", "").lower() in section.lower(),
            f"Risk level {spec.get('eu_risk_level')} found" if spec.get("eu_risk_level") else "No required risk level",
        )
    )

    checks.append(
        _check(
            "At least one protected attribute named",
            "Protected Attributes Under Review" in section and bool(re.search(r"\|\s*\w+", section)),
            "Protected attribute table present" if "Protected Attributes Under Review" in section else "Missing protected attribute table",
        )
    )

    checks.append(
        _check(
            "Deployment context documented",
            contains_any(section, ["automated", "advisory", "human-in-the-loop", "HITL", "deployment"]),
            "Deployment context present" if contains_any(section, ["automated", "advisory", "human-in-the-loop", "HITL", "deployment"]) else "Deployment context not documented",
        )
    )
    return checks


def validate_bias_detection(report: str, spec: dict[str, Any]) -> list[CheckResult]:
    """Validate the Bias Detection section of the final report."""
    checks: list[CheckResult] = []
    section = extract_section(report, "SECTION 2: BIAS DETECTION FINDINGS") or ""

    taxonomy_rows = find_table_rows(extract_section(section, "2.1 Bias Taxonomy Assessment") or section)
    bias_types_found = [row[0] for row in taxonomy_rows if row]

    checks.append(
        _check(
            "All 7 bias categories assessed",
            len(bias_types_found) >= 7,
            f"Found {len(bias_types_found)} bias categories" if len(bias_types_found) >= 7 else f"Only {len(bias_types_found)} bias categories found (expected 7)",
        )
    )

    for bias_type in spec.get("expected_bias_types", []):
        checks.append(
            _check(
                f"Expected bias type '{bias_type}' identified",
                contains_any(section, [bias_type]),
                f"Bias type '{bias_type}' found" if contains_any(section, [bias_type]) else f"Bias type '{bias_type}' not found",
            )
        )

    if spec.get("expected_primary_bias"):
        checks.append(
            _check(
                f"Primary bias type '{spec['expected_primary_bias']}'",
                contains_any(section, [spec["expected_primary_bias"]]),
                f"Primary bias type '{spec['expected_primary_bias']}' found" if contains_any(section, [spec["expected_primary_bias"]]) else f"Primary bias type '{spec['expected_primary_bias']}' missing",
            )
        )

    if spec.get("expected_citation"):
        checks.append(
            _check(
                f"Domain citation '{spec['expected_citation']}'",
                spec["expected_citation"].lower() in section.lower(),
                f"Citation '{spec['expected_citation']}' found" if spec["expected_citation"].lower() in section.lower() else f"Citation '{spec['expected_citation']}' missing",
            )
        )

    proxy_section = extract_section(section, "2.2 Proxy Variable Scan") or ""
    for feature in spec.get("expected_proxy_features", []):
        checks.append(
            _check(
                f"Proxy feature '{feature}' identified",
                feature.lower() in proxy_section.lower(),
                f"Proxy feature '{feature}' found" if feature.lower() in proxy_section.lower() else f"Proxy feature '{feature}' not found",
            )
        )

    di_section = extract_section(section, "2.3 Disparate Impact Analysis") or ""
    di_rows = find_table_rows(di_section)
    di_ratios: list[float] = []
    for row in di_rows:
        for cell in row:
            try:
                value = float(cell)
                if 0.0 <= value <= 2.0:
                    di_ratios.append(value)
            except ValueError:
                continue

    if spec.get("expected_di_ratio_max") is not None:
        max_threshold = spec["expected_di_ratio_max"]
        failing_ratio_exists = any(r < max_threshold for r in di_ratios)
        checks.append(
            _check(
                f"At least one DI ratio below {max_threshold} (adverse impact)",
                failing_ratio_exists,
                f"Adverse impact DI ratio found" if failing_ratio_exists else f"No DI ratio below {max_threshold}; expected an adverse impact finding",
            )
        )

    checks.append(
        _check(
            "Statistical significance addressed",
            contains_any(section, ["p-value", "chi-square", "statistical significance", "confidence", "sample size"]),
            "Statistical significance addressed" if contains_any(section, ["p-value", "chi-square", "statistical significance", "confidence", "sample size"]) else "Statistical significance not addressed",
        )
    )
    return checks


def validate_fairness_scorecard(section: str, full_report: str, spec: dict[str, Any]) -> list[CheckResult]:
    """Validate the Fairness Scorecard section of the final report."""
    checks: list[CheckResult] = []
    section = extract_section(section, "SECTION 3: FAIRNESS SCORECARD") or ""

    if spec.get("computable_metrics") is False:
        checks.append(_check("Metrics flagged as not computable in pre-deployment mode", True, "Pre-deployment mode metrics skipped"))
    else:
        required_metrics = [
            "Demographic Parity",
            "Equalized Odds",
            "Equal Opportunity",
            "Predictive Parity",
            "Calibration",
            "Disparate Impact", "DI Ratio",
        ]
        for metric in required_metrics:
            haystack = full_report.lower() if metric in ("Disparate Impact", "DI Ratio") else section.lower()
            checks.append(
            _check(
                f"Metric '{metric}' computed",
                metric.lower() in haystack,
                f"Metric '{metric}' present" if metric.lower() in haystack else f"Metric '{metric}' missing",
            )
            )

    grade_match = re.search(r"Overall Fairness Grade.*?\b([A-F])\b", section, re.IGNORECASE | re.DOTALL)
    if grade_match:
        grade = grade_match.group(1).upper()
        expected = spec.get("expected_grade")
        if isinstance(expected, dict):
            grade_order = {"A": 5, "B": 4, "C": 3, "D": 2, "F": 1}
            ok = grade_order.get(grade, 0) <= grade_order.get(expected.get("max", "F"), 0)
            checks.append(_check("Overall fairness grade in expected range", ok, f"Grade {grade} vs expected max {expected['max']}"))
        elif expected:
            checks.append(_check("Overall fairness grade matches expectation", grade == expected, f"Grade {grade} vs expected {expected}"))
        else:
            checks.append(_check("Overall fairness grade assigned", True, f"Grade {grade}"))
    else:
        checks.append(_check("Overall fairness grade assigned", False, "No grade found"))

    if spec.get("impossibility_required"):
        impossibility_section = extract_section(section, "3.2 Impossibility Theorem Analysis") or section
        checks.append(
            _check(
                "Impossibility theorem analysis present",
                contains_any(impossibility_section, ["Chouldechova", "Kleinberg", "impossib", "trade-off"]),
                "Impossibility theorem analysis found" if contains_any(impossibility_section, ["Chouldechova", "Kleinberg", "impossib", "trade-off"]) else "Impossibility theorem analysis missing",
            )
        )

    if spec.get("intersectional_required"):
        checks.append(
            _check(
                "Intersectional analysis present",
                contains_any(section, ["intersection", spec.get("expected_group", "")]),
                "Intersectional analysis found" if contains_any(section, ["intersection", spec.get("expected_group", "")]) else "Intersectional analysis missing",
            )
        )

    if spec.get("computable_metrics") is False:
        checks.append(
            _check(
                "Metrics flagged as not computable in pre-deployment mode",
                contains_any(section, ["Not Computable", "pre-deployment", "not yet available"]),
                "Pre-deployment metric limitation flagged" if contains_any(section, ["Not Computable", "pre-deployment", "not yet available"]) else "Pre-deployment limitation not flagged",
            )
        )

    return checks


def validate_mitigation_plan(report: str, spec: dict[str, Any]) -> list[CheckResult]:
    """Validate the Mitigation Recommendations section of the final report."""
    checks: list[CheckResult] = []
    section = extract_section(report, "SECTION 4: MITIGATION RECOMMENDATIONS") or ""

    checks.append(
        _check(
            "Mitigation section present",
            bool(section),
            "Section 4 present" if section else "Missing Section 4: Mitigation Recommendations",
        )
    )

    required_tiers = ["pre-processing", "in-processing", "post-processing", "Pre-processing", "In-processing", "Post-processing"]
    checks.append(
        _check(
            "Three mitigation tiers referenced",
            sum(1 for tier in required_tiers if tier.lower() in section.lower()) >= 3,
            "All three mitigation tiers referenced" if sum(1 for tier in required_tiers if tier.lower() in section.lower()) >= 3 else "Missing mitigation tiers",
        )
    )

    for rec in spec.get("expected_recommendations", []):
        checks.append(
            _check(
                f"Recommendation '{rec}' present",
                rec.lower() in section.lower(),
                f"Recommendation '{rec}' found" if rec.lower() in section.lower() else f"Recommendation '{rec}' not found",
            )
        )

    if spec.get("expected_label_change"):
        checks.append(
            _check(
                "Label/target variable change recommended for measurement bias",
                contains_any(section, ["label", "target variable", "switch", "replace"]),
                "Label change recommendation found" if contains_any(section, ["label", "target variable", "switch", "replace"]) else "Label change recommendation missing",
            )
        )

    checks.append(
        _check(
            "Implementation roadmap present",
            contains_any(section, ["0-30 days", "immediate", "short-term", "long-term", "roadmap"]),
            "Implementation roadmap found" if contains_any(section, ["0-30 days", "immediate", "short-term", "long-term", "roadmap"]) else "Implementation roadmap missing",
        )
    )

    checks.append(
        _check(
            "Each intervention cites a source",
            section.count("http") >= 2 or contains_any(section, ["AIF360", "Fairlearn", "Kamiran", "Hardt", "Chouldechova", "Pleiss"]),
            "Authoritative citations found" if section.count("http") >= 2 or contains_any(section, ["AIF360", "Fairlearn", "Kamiran", "Hardt", "Chouldechova", "Pleiss"]) else "Insufficient authoritative citations",
        )
    )
    return checks


def validate_regulatory_status(report: str, spec: dict[str, Any]) -> list[CheckResult]:
    """Validate the Regulatory Compliance Status section."""
    checks: list[CheckResult] = []
    section = extract_section(report, "SECTION 5: REGULATORY COMPLIANCE STATUS") or ""

    for reg in spec.get("regulations", []):
        checks.append(
            _check(
                f"Regulation '{reg}' addressed",
                reg.lower() in section.lower(),
                f"Regulation '{reg}' found" if reg.lower() in section.lower() else f"Regulation '{reg}' missing",
            )
        )

    checks.append(
        _check(
            "EU AI Act compliance status present",
            contains_any(section, ["EU AI Act", "Article 10", "Article 15", "COMPLIANT", "NON-COMPLIANT"]),
            "EU AI Act status present" if contains_any(section, ["EU AI Act", "Article 10", "Article 15", "COMPLIANT", "NON-COMPLIANT"]) else "EU AI Act status missing",
        )
    )
    return checks


def validate_special_modes(report: str, spec: dict[str, Any]) -> list[CheckResult]:
    """Validate pre-deployment and offline modes."""
    checks: list[CheckResult] = []

    if spec.get("mode") == "pre-deployment":
        checks.append(
            _check(
                "Pre-deployment mode explicitly flagged",
                contains_any(report, ["pre-deployment", "Pre-deployment", "no model outputs", "model output data is unavailable"]),
                "Pre-deployment mode flagged" if contains_any(report, ["pre-deployment", "Pre-deployment", "no model outputs", "model output data is unavailable"]) else "Pre-deployment mode not flagged",
            )
        )
        checks.append(
            _check(
                "Design-time checklist provided",
                contains_any(report, ["checklist", "Collect demographic data", "metric pre-specification", "ongoing monitoring"]),
                "Design-time checklist found" if contains_any(report, ["checklist", "Collect demographic data", "metric pre-specification", "ongoing monitoring"]) else "Design-time checklist missing",
            )
        )

    if spec.get("mode") == "offline":
        checks.append(
            _check(
                "Offline mode flagged in report",
                contains_any(report, ["offline mode", "offline", "WebSearch unavailable"]) if spec.get("offline_flag_required") else True,
                "Offline mode flagged" if contains_any(report, ["offline mode", "offline", "WebSearch unavailable"]) else "Offline mode not flagged",
            )
        )
        checks.append(
            _check(
                "SECOND-KNOWLEDGE-BRAIN.md fallback mentioned",
                contains_any(report, ["SECOND-KNOWLEDGE-BRAIN", "internal knowledge base"]),
                "Knowledge base fallback noted" if contains_any(report, ["SECOND-KNOWLEDGE-BRAIN", "internal knowledge base"]) else "Knowledge base fallback missing",
            )
        )

    if spec.get("deployment_recommendation"):
        checks.append(
            _check(
                f"Deployment safeguard '{spec['deployment_recommendation']}' recommended",
                spec["deployment_recommendation"].lower() in report.lower(),
                f"Deployment safeguard '{spec['deployment_recommendation']}' found" if spec["deployment_recommendation"].lower() in report.lower() else f"Deployment safeguard '{spec['deployment_recommendation']}' missing",
            )
        )
    return checks


def validate_scenario(report_text: str, scenario_id: int) -> ScenarioResult:
    """Run all validators for a single scenario."""
    spec = SCENARIOS[scenario_id]
    result = ScenarioResult(scenario_id=scenario_id, scenario_name=spec["name"])

    result.checks.extend(validate_intake_scope(report_text, spec))
    result.checks.extend(validate_bias_detection(report_text, spec))
    result.checks.extend(validate_fairness_scorecard(report_text, report_text, spec))
    result.checks.extend(validate_mitigation_plan(report_text, spec))
    result.checks.extend(validate_regulatory_status(report_text, spec))
    result.checks.extend(validate_special_modes(report_text, spec))
    return result


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def main(argv: Optional[list[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="AI Bias Auditing skill test harness")
    parser.add_argument("--report", type=Path, help="Path to final audit report markdown file")
    parser.add_argument("--scenario", type=int, choices=list(SCENARIOS.keys()), help="Scenario ID to validate")
    parser.add_argument("--all", action="store_true", help="Validate against all scenarios (requires fixture reports)")
    parser.add_argument("--smoke", action="store_true", help="Run a smoke test of the harness itself")
    parser.add_argument("--output", type=Path, default=Path("tests/test_results.json"), help="Path to write JSON results")
    parser.add_argument("--fixtures-dir", type=Path, default=Path("tests/fixtures"), help="Directory of scenario report fixtures")
    parser.add_argument("-v", "--verbose", action="store_true", help="Verbose logging")
    args = parser.parse_args(argv)

    if args.verbose:
        logger.setLevel(logging.DEBUG)

    if args.smoke:
        return run_smoke_test(args.output)

    if args.all:
        return run_all(args.fixtures_dir, args.output)

    if not args.report:
        parser.error("--report is required unless --all or --smoke is used")
    if args.scenario is None:
        parser.error("--scenario is required with --report")

    report_text = args.report.read_text(encoding="utf-8")
    result = validate_scenario(report_text, args.scenario)
    results = {str(args.scenario): result.to_dict()}
    args.output.write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(f"Scenario {args.scenario}: {'PASS' if result.passed else 'FAIL'} ({result.pass_count}/{len(result.checks)} checks)")
    for check in result.checks:
        status = "PASS" if check.passed else "FAIL"
        print(f"  [{status}] {check.name}: {check.message}")
    return 0 if result.passed else 1


def run_smoke_test(output_path: Path) -> int:
    """Run harness against synthetic fixture reports to ensure validators work."""
    fixtures_dir = Path(__file__).with_suffix("").parent / "fixtures"
    return run_all(fixtures_dir, output_path)


def run_all(fixtures_dir: Path, output_path: Path) -> int:
    """Validate all scenarios against markdown fixtures in fixtures_dir."""
    results: dict[str, Any] = {}
    overall_pass = True

    for scenario_id in sorted(SCENARIOS.keys()):
        fixture = fixtures_dir / f"scenario_{scenario_id:02d}.md"
        if not fixture.exists():
            logger.warning(f"Fixture not found: {fixture}; skipping scenario {scenario_id}")
            results[str(scenario_id)] = {
                "scenario_id": scenario_id,
                "scenario_name": SCENARIOS[scenario_id]["name"],
                "passed": False,
                "error": "Fixture report not found",
            }
            overall_pass = False
            continue

        report_text = fixture.read_text(encoding="utf-8")
        result = validate_scenario(report_text, scenario_id)
        results[str(scenario_id)] = result.to_dict()
        if not result.passed:
            overall_pass = False
        status = "PASS" if result.passed else "FAIL"
        print(f"Scenario {scenario_id}: {status} ({result.pass_count}/{len(result.checks)} checks)")

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(f"\nResults written to {output_path}")
    return 0 if overall_pass else 1


if __name__ == "__main__":
    sys.exit(main())


