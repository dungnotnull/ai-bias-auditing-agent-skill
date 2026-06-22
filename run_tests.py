"""
run_tests.py — local test runner for Skill #244

Runs all unit tests and the scenario smoke test without making network calls
or invoking external models.
"""

import subprocess
import sys
from pathlib import Path

TESTS = [
    "tests/test_scoring_engine.py",
    "tests/test_knowledge_updater.py",
    "tests/test_harness.py --smoke",
]


def main() -> int:
    root = Path(__file__).parent
    failures = 0
    for cmd in TESTS:
        print(f"\n=== Running: {cmd} ===")
        result = subprocess.run(
            [sys.executable, *cmd.split()],
            cwd=root,
        )
        if result.returncode != 0:
            failures += 1
            print(f"FAILED: {cmd}")
    print(f"\n=== Summary: {len(TESTS) - failures}/{len(TESTS)} test suites passed ===")
    return 0 if failures == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
