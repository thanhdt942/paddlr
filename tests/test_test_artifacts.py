#!/usr/bin/env python3
"""Tests for human-readable test artifacts integrated into test-driven-development.

Covers:
1. TDD skill structure, progressive disclosure references, and guardrails.
2. Deterministic validation script (skills/test-driven-development/scripts/validate_test_artifacts.py).
3. All 10 realistic validation scenarios plus security and cross-reference checks.
"""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

REPO_ROOT = Path(__file__).resolve().parent.parent
TDD_SKILL_DIR = REPO_ROOT / "skills" / "test-driven-development"
VALIDATOR_SCRIPT = TDD_SKILL_DIR / "scripts" / "validate_test_artifacts.py"

EXPECTED_REFERENCES = (
    "test-case-template.md",
    "test-run-report-template.md",
    "bug-report-template.md",
    "traceability-and-ids.md",
    "artifact-lifecycle-and-evidence.md",
    "examples-and-failure-modes.md",
)


def _run_validator(repo_root: Path, *extra_args: str) -> tuple[int, dict]:
    """Execute validate_test_artifacts.py via subprocess and return (exit_code, json_report)."""
    cmd = [sys.executable, str(VALIDATOR_SCRIPT), "--repo-root", str(repo_root), "--json", *extra_args]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    try:
        payload = json.loads(proc.stdout) if proc.stdout.strip() else {}
    except json.JSONDecodeError as exc:
        raise AssertionError(
            f"Validator did not emit valid JSON (rc={proc.returncode}): stdout={proc.stdout!r}, stderr={proc.stderr!r}"
        ) from exc
    return proc.returncode, payload


def _write_file(path: Path, content: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content.strip() + "\n", encoding="utf-8")
    return path


def _auth_feature_doc(
    matrix_rows: str,
    cases_body: str,
) -> str:
    return f"""
# Test Cases: Authentication

- **Feature / Module:** Authentication (`src/auth`)
- **Related Spec:** `docs/paddlr/specs/2026-12-24-authentication.md`
- **Last Updated:** 2026-12-24

## Coverage Matrix

| ID | Title | Type | Priority | Req / AC | Automation | Code Path | Tags |
|---|---|---|---|---|---|---|---|
{matrix_rows}

---

{cases_body}
"""


def _tc_block(
    tc_id: str,
    title: str,
    test_type: str = "unit",
    priority: str = "P0",
    req_ac: str = "FR-001, AC-001",
    automation: str = "Automated",
    code_path: str = "`tests/test_auth.py::test_auth`",
    tags: str = "positive",
    preconditions: str = "- User account exists in test fixture store.",
    test_data: str = "- `username`: `alice@example.com`, `password`: `synthetic-test-pass`",
    step_action: str = "Submit credentials to `authenticate()`.",
    step_expected: str = "Returns active session object.",
    postconditions: str = "- Session record exists in memory store.",
) -> str:
    return f"""
### {tc_id}: {title}

- **Feature / Module:** Authentication
- **Test Type:** {test_type}
- **Priority:** {priority}
- **Requirement / AC:** {req_ac}
- **Automation Status:** {automation}
- **Test Code:** {code_path}
- **Tags:** {tags}

**Preconditions**
{preconditions}

**Test Data**
{test_data}

**Steps & Expected Results**

| Step | Action | Expected Result |
|---|---|---|
| 1 | {step_action} | {step_expected} |

**Postconditions**
{postconditions}
"""


def _run_report_doc(
    run_id: str,
    overall: str,
    counts: dict,
    rows: str,
    commands: str = "```bash\npython -m unittest tests/test_auth.py -v\n```",
    blockers: str = "- None.",
    evidence_refs: str = "- `test-results/auth-run.log`",
) -> str:
    return f"""
# Test Run Report: {run_id}

- **Run ID:** {run_id}
- **Date:** 2026-12-24
- **Environment:** Linux / Python 3.12 / Local
- **Scope:** Authentication (`TC-AUTH-*`)
- **Commit / Build:** `abc1234`
- **Overall Result:** {overall}

## Execution Summary

| Metric | Count |
|---|---|
| Total | {counts["Total"]} |
| PASS | {counts["PASS"]} |
| FAIL | {counts["FAIL"]} |
| BLOCKED | {counts["BLOCKED"]} |
| NOT RUN | {counts["NOT RUN"]} |
| SKIPPED | {counts["SKIPPED"]} |

**Commands Executed**
{commands}

## Test Case Results

| Test Case ID | Title | Status | Actual Result | Evidence | Bug / Issue |
|---|---|---|---|---|---|
{rows}

## Failures & Actual Results

- See individual rows above.

## Evidence References

{evidence_refs}

## Blockers & Tests Not Executed

{blockers}
"""


def _bug_report_doc(
    bug_id: str = "BUG-001",
    related_tc: str = "TC-AUTH-002",
    title: str = "Expired token accepted beyond leeway",
    severity: str = "High",
    status: str = "Open",
) -> str:
    return f"""
# {bug_id}: {title}

- **Bug ID:** {bug_id}
- **Related Test Case ID:** {related_tc}
- **Title:** {title}
- **Severity:** {severity}
- **Environment:** Linux / Python 3.12 / commit `abc1234`
- **Status:** {status}

## Preconditions
- Synthetic expired token fixture exists.

## Reproduction Steps
1. Call `verify_session(expired_token)`.
2. Inspect returned object.

## Expected Result
- `SessionExpiredError` is raised.

## Actual Result
- Function returned user claims without raising an error.

## Evidence
- Run report: [2026-12-24-001.md](../runs/2026-12-24-001.md)
"""


class TestTddSkillArtifactsArchitecture(unittest.TestCase):
    """Verify TDD skill progressive disclosure, guardrails, and companion sync."""

    def test_tdd_skill_and_references_exist(self):
        skill_md = TDD_SKILL_DIR / "SKILL.md"
        self.assertTrue(skill_md.is_file())
        self.assertTrue((TDD_SKILL_DIR / "writing_good_tests.md").is_file())
        self.assertTrue(VALIDATOR_SCRIPT.is_file(), "Missing validate_test_artifacts.py")

        refs_dir = TDD_SKILL_DIR / "references"
        self.assertTrue(refs_dir.is_dir(), "Missing skills/test-driven-development/references/")
        for ref in EXPECTED_REFERENCES:
            ref_path = refs_dir / ref
            self.assertTrue(ref_path.is_file(), f"Missing TDD reference: {ref}")
            self.assertGreater(ref_path.stat().st_size, 300, f"Reference too short: {ref}")

    def test_tdd_skill_integrates_workflow_and_guardrails_concisely(self):
        text = (TDD_SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
        lines = text.splitlines()
        self.assertLessEqual(len(lines), 240, f"SKILL.md should stay concise (got {len(lines)} lines)")
        self.assertIn("disable-model-invocation: true", text)
        self.assertIn("NO PRODUCTION CODE WITHOUT A FAILING TEST FIRST", text)
        self.assertIn("writing_good_tests.md", text)
        self.assertIn("Before RED", text)
        self.assertIn("TC-{FEATURE}-{SEQUENCE}", text)
        self.assertIn("docs/paddlr/tests/", text)
        self.assertIn("scripts/validate_test_artifacts.py", text)

        for ref in EXPECTED_REFERENCES:
            self.assertIn(f"references/{ref}", text, f"SKILL.md must link directly to references/{ref}")

        for status_token in ("PASS", "FAIL", "BLOCKED", "NOT RUN", "SKIPPED"):
            self.assertIn(status_token, text, f"Missing status {status_token} in TDD SKILL.md")

        # Must remain agent-agnostic
        self.assertNotIn("claude-only", text.lower())
        self.assertNotIn("mcp server", text.lower())

    def test_companion_docs_and_skills_synced(self):
        rules_text = (REPO_ROOT / "rules" / "AGENTS.md").read_text(encoding="utf-8")
        self.assertIn("tests/", rules_text)

        sync_docs = (REPO_ROOT / "skills" / "sync-docs" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("tests", sync_docs.lower())

        custom_guide = (REPO_ROOT / "docs" / "guide" / "06-customization.md").read_text(encoding="utf-8")
        self.assertIn('"tests"', custom_guide)

        sdd_guide = (REPO_ROOT / "docs" / "guide" / "03-specs-plans-adrs.md").read_text(encoding="utf-8")
        self.assertIn("tests/", sdd_guide)

        readme = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn("tests/", readme)


class TestArtifactValidationScenarios(unittest.TestCase):
    """Validate deterministic behavior across all 10 required agent scenarios."""

    def setUp(self):
        self.assertTrue(VALIDATOR_SCRIPT.is_file(), "validate_test_artifacts.py must exist")

    def test_scenario_01_new_auth_feature_no_existing_docs(self):
        """Scenario 1: New auth feature starts without docs/paddlr/tests/ then creates valid artifacts."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            _write_file(root / "src" / "auth.py", "def authenticate(u, p): return True\n")
            _write_file(
                root / "tests" / "test_auth.py",
                "def test_tc_auth_001_valid_login(): pass\ndef test_tc_auth_002_invalid_password(): pass\n",
            )

            # Before lazy creation: exits 0 cleanly
            code0, rep0 = _run_validator(root)
            self.assertEqual(code0, 0)
            self.assertEqual(rep0["status"], "NOT_INITIALIZED")

            # After lazy creation of authentication test cases + run report
            tests_root = root / "docs" / "paddlr" / "tests"
            _write_file(tests_root / "README.md", "# Test Artifacts\n")
            _write_file(tests_root / "test-plan.md", "# Test Plan\n")
            _write_file(tests_root / "test-matrix.md", "# Test Matrix\n")
            _write_file(
                tests_root / "test-cases" / "authentication.md",
                _auth_feature_doc(
                    matrix_rows=(
                        "| TC-AUTH-001 | Valid login creates session | unit | P0 | FR-001, AC-001 | Automated | `tests/test_auth.py` | positive |\n"
                        "| TC-AUTH-002 | Invalid password rejected | unit | P0 | FR-002, AC-002 | Automated | `tests/test_auth.py` | negative |"
                    ),
                    cases_body=(
                        _tc_block("TC-AUTH-001", "Valid login creates session", code_path="`tests/test_auth.py::test_tc_auth_001_valid_login`")
                        + "\n---\n"
                        + _tc_block("TC-AUTH-002", "Invalid password rejected", req_ac="FR-002, AC-002", code_path="`tests/test_auth.py::test_tc_auth_002_invalid_password`", tags="negative")
                    ),
                ),
            )
            _write_file(
                tests_root / "runs" / "2026-12-24-001.md",
                _run_report_doc(
                    run_id="2026-12-24-001",
                    overall="PASS",
                    counts={"Total": 2, "PASS": 2, "FAIL": 0, "BLOCKED": 0, "NOT RUN": 0, "SKIPPED": 0},
                    rows=(
                        "| TC-AUTH-001 | Valid login creates session | PASS | 1 passed (exit 0) | `test-results/auth-run.log` | — |\n"
                        "| TC-AUTH-002 | Invalid password rejected | PASS | 1 passed (exit 0) | `test-results/auth-run.log` | — |"
                    ),
                ),
            )

            code1, rep1 = _run_validator(root)
            self.assertEqual(code1, 0, f"Unexpected errors: {rep1.get('errors')}")
            self.assertEqual(rep1["status"], "PASS")
            self.assertEqual(rep1["summary"]["test_cases"], 2)
            self.assertEqual(rep1["summary"]["runs"], 1)

    def test_scenario_02_existing_feature_partial_docs_and_matrix_drift(self):
        """Scenario 2: Existing feature distinguishes Planned vs Automated and detects matrix mismatch."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            _write_file(root / "tests" / "test_auth.py", "def test_tc_auth_001(): pass\n")
            tests_root = root / "docs" / "paddlr" / "tests"
            _write_file(
                tests_root / "test-cases" / "authentication.md",
                _auth_feature_doc(
                    matrix_rows=(
                        "| TC-AUTH-001 | Valid login | unit | P0 | FR-001 | Automated | `tests/test_auth.py` | positive |\n"
                        "| TC-AUTH-002 | Rate limit lockout | integration | P1 | FR-003 | Planned | Pending | boundary |"
                    ),
                    cases_body=(
                        _tc_block("TC-AUTH-001", "Valid login", code_path="`tests/test_auth.py::test_tc_auth_001`")
                        + "\n---\n"
                        + _tc_block("TC-AUTH-002", "Rate limit lockout", test_type="integration", priority="P1", req_ac="FR-003", automation="Planned", code_path="Pending", tags="boundary")
                    ),
                ),
            )

            code, rep = _run_validator(root)
            self.assertEqual(code, 0, f"Planned + Automated should pass: {rep.get('errors')}")

            # Now omit TC-AUTH-002 from coverage matrix -> validator must catch mismatch
            _write_file(
                tests_root / "test-cases" / "authentication.md",
                _auth_feature_doc(
                    matrix_rows="| TC-AUTH-001 | Valid login | unit | P0 | FR-001 | Automated | `tests/test_auth.py` | positive |",
                    cases_body=(
                        _tc_block("TC-AUTH-001", "Valid login", code_path="`tests/test_auth.py::test_tc_auth_001`")
                        + "\n---\n"
                        + _tc_block("TC-AUTH-002", "Rate limit lockout", test_type="integration", priority="P1", req_ac="FR-003", automation="Planned", code_path="Pending", tags="boundary")
                    ),
                ),
            )
            code_bad, rep_bad = _run_validator(root)
            self.assertEqual(code_bad, 1)
            self.assertTrue(any("TC-AUTH-002" in e and "matrix" in e.lower() for e in rep_bad["errors"]))

    def test_scenario_03_bug_fix_with_regression_test_and_bug_report(self):
        """Scenario 3: Bug report linked to new regression TC and before/after runs validate cleanly."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            _write_file(root / "tests" / "test_auth.py", "def test_tc_auth_001(): pass\ndef test_tc_auth_002_regression(): pass\n")
            tests_root = root / "docs" / "paddlr" / "tests"
            _write_file(
                tests_root / "test-cases" / "authentication.md",
                _auth_feature_doc(
                    matrix_rows=(
                        "| TC-AUTH-001 | Valid login | unit | P0 | FR-001 | Automated | `tests/test_auth.py` | positive |\n"
                        "| TC-AUTH-002 | Reject expired token past leeway | unit | P0 | FR-002 | Automated | `tests/test_auth.py` | regression, negative |"
                    ),
                    cases_body=(
                        _tc_block("TC-AUTH-001", "Valid login", code_path="`tests/test_auth.py::test_tc_auth_001`")
                        + "\n---\n"
                        + _tc_block("TC-AUTH-002", "Reject expired token past leeway", req_ac="FR-002", code_path="`tests/test_auth.py::test_tc_auth_002_regression`", tags="regression, negative")
                    ),
                ),
            )
            _write_file(
                tests_root / "runs" / "2026-12-24-001.md",
                _run_report_doc(
                    run_id="2026-12-24-001",
                    overall="FAIL",
                    counts={"Total": 2, "PASS": 1, "FAIL": 1, "BLOCKED": 0, "NOT RUN": 0, "SKIPPED": 0},
                    rows=(
                        "| TC-AUTH-001 | Valid login | PASS | Exit 0 | `test-results/r1.log` | — |\n"
                        "| TC-AUTH-002 | Reject expired token past leeway | FAIL | Returned claims instead of SessionExpiredError | `test-results/r1.log` | [BUG-001](../bugs/BUG-001.md) |"
                    ),
                ),
            )
            _write_file(tests_root / "bugs" / "BUG-001.md", _bug_report_doc("BUG-001", "TC-AUTH-002"))
            _write_file(
                tests_root / "runs" / "2026-12-24-002.md",
                _run_report_doc(
                    run_id="2026-12-24-002",
                    overall="PASS",
                    counts={"Total": 2, "PASS": 2, "FAIL": 0, "BLOCKED": 0, "NOT RUN": 0, "SKIPPED": 0},
                    rows=(
                        "| TC-AUTH-001 | Valid login | PASS | Exit 0 | `test-results/r2.log` | — |\n"
                        "| TC-AUTH-002 | Reject expired token past leeway | PASS | Raised SessionExpiredError (exit 0) | `test-results/r2.log` | [BUG-001](../bugs/BUG-001.md) |"
                    ),
                ),
            )

            code, rep = _run_validator(root)
            self.assertEqual(code, 0, f"Unexpected errors: {rep.get('errors')}")
            self.assertEqual(rep["summary"]["bugs"], 1)
            self.assertEqual(rep["summary"]["runs"], 2)

    def test_scenario_04_infrastructure_failure_recorded_as_blocked(self):
        """Scenario 4: Infrastructure failure is recorded as BLOCKED with external issue link, never PASS."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            _write_file(root / "tests" / "test_auth.py", "def test_tc_auth_001(): pass\ndef test_tc_auth_002(): pass\n")
            tests_root = root / "docs" / "paddlr" / "tests"
            _write_file(
                tests_root / "test-cases" / "authentication.md",
                _auth_feature_doc(
                    matrix_rows=(
                        "| TC-AUTH-001 | Valid login | unit | P0 | FR-001 | Automated | `tests/test_auth.py` | positive |\n"
                        "| TC-AUTH-002 | SSO callback | integration | P1 | FR-004 | Automated | `tests/test_auth.py` | integration |"
                    ),
                    cases_body=(
                        _tc_block("TC-AUTH-001", "Valid login", code_path="`tests/test_auth.py::test_tc_auth_001`")
                        + "\n---\n"
                        + _tc_block("TC-AUTH-002", "SSO callback", test_type="integration", priority="P1", req_ac="FR-004", code_path="`tests/test_auth.py::test_tc_auth_002`")
                    ),
                ),
            )
            # Valid BLOCKED report with external issue #412 (no duplicate local bug file required)
            _write_file(
                tests_root / "runs" / "2026-12-24-001.md",
                _run_report_doc(
                    run_id="2026-12-24-001",
                    overall="BLOCKED",
                    counts={"Total": 2, "PASS": 1, "FAIL": 0, "BLOCKED": 1, "NOT RUN": 0, "SKIPPED": 0},
                    rows=(
                        "| TC-AUTH-001 | Valid login | PASS | Exit 0 | `test-results/r1.log` | — |\n"
                        "| TC-AUTH-002 | SSO callback | BLOCKED | Infra failure: local IdP container connection refused on port 9000 | `test-results/idp.log` | #412 |"
                    ),
                    blockers="- TC-AUTH-002 blocked by local IdP container startup failure (#412).",
                ),
            )
            code, rep = _run_validator(root)
            self.assertEqual(code, 0, f"Valid BLOCKED report failed: {rep.get('errors')}")

            # Invalid: claiming Overall Result: PASS when a case is BLOCKED
            _write_file(
                tests_root / "runs" / "2026-12-24-001.md",
                _run_report_doc(
                    run_id="2026-12-24-001",
                    overall="PASS",
                    counts={"Total": 2, "PASS": 1, "FAIL": 0, "BLOCKED": 1, "NOT RUN": 0, "SKIPPED": 0},
                    rows=(
                        "| TC-AUTH-001 | Valid login | PASS | Exit 0 | `test-results/r1.log` | — |\n"
                        "| TC-AUTH-002 | SSO callback | BLOCKED | Infra failure: IdP unreachable | `test-results/idp.log` | #412 |"
                    ),
                ),
            )
            code_bad, rep_bad = _run_validator(root)
            self.assertEqual(code_bad, 1)
            self.assertTrue(any("overall" in e.lower() or "blocked" in e.lower() for e in rep_bad["errors"]))

    def test_scenario_05_partial_test_run_accuracy(self):
        """Scenario 5: Partial run accurately marks NOT RUN and rejects full-pass or mismatched counts."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            _write_file(root / "tests" / "test_auth.py", "def test_tc_auth_001(): pass\ndef test_tc_auth_002(): pass\n")
            tests_root = root / "docs" / "paddlr" / "tests"
            _write_file(
                tests_root / "test-cases" / "authentication.md",
                _auth_feature_doc(
                    matrix_rows=(
                        "| TC-AUTH-001 | Valid login | unit | P0 | FR-001 | Automated | `tests/test_auth.py` | positive |\n"
                        "| TC-AUTH-002 | Invalid password | unit | P0 | FR-002 | Automated | `tests/test_auth.py` | negative |\n"
                        "| TC-AUTH-003 | Staging E2E login | E2E | P1 | FR-003 | Planned | Pending | e2e |"
                    ),
                    cases_body=(
                        _tc_block("TC-AUTH-001", "Valid login", code_path="`tests/test_auth.py::test_tc_auth_001`")
                        + "\n---\n"
                        + _tc_block("TC-AUTH-002", "Invalid password", code_path="`tests/test_auth.py::test_tc_auth_002`")
                        + "\n---\n"
                        + _tc_block("TC-AUTH-003", "Staging E2E login", test_type="E2E", priority="P1", req_ac="FR-003", automation="Planned", code_path="Pending")
                    ),
                ),
            )
            _write_file(
                tests_root / "runs" / "2026-12-24-001.md",
                _run_report_doc(
                    run_id="2026-12-24-001",
                    overall="PARTIAL",
                    counts={"Total": 3, "PASS": 1, "FAIL": 0, "BLOCKED": 0, "NOT RUN": 2, "SKIPPED": 0},
                    rows=(
                        "| TC-AUTH-001 | Valid login | PASS | Exit 0 | `test-results/r1.log` | — |\n"
                        "| TC-AUTH-002 | Invalid password | NOT RUN | Filtered out in targeted unit run | — | — |\n"
                        "| TC-AUTH-003 | Staging E2E login | NOT RUN | E2E environment not provisioned | — | — |"
                    ),
                    blockers="- TC-AUTH-002, TC-AUTH-003 not executed in targeted run.",
                ),
            )
            code, rep = _run_validator(root)
            self.assertEqual(code, 0, f"Honest partial run should pass: {rep.get('errors')}")

            # Mismatched summary counts or claiming PASS on partial run must fail
            _write_file(
                tests_root / "runs" / "2026-12-24-001.md",
                _run_report_doc(
                    run_id="2026-12-24-001",
                    overall="PASS",
                    counts={"Total": 3, "PASS": 3, "FAIL": 0, "BLOCKED": 0, "NOT RUN": 0, "SKIPPED": 0},
                    rows=(
                        "| TC-AUTH-001 | Valid login | PASS | Exit 0 | `test-results/r1.log` | — |\n"
                        "| TC-AUTH-002 | Invalid password | NOT RUN | Skipped | — | — |\n"
                        "| TC-AUTH-003 | Staging E2E login | NOT RUN | E2E env absent | — | — |"
                    ),
                ),
            )
            code_bad, rep_bad = _run_validator(root)
            self.assertEqual(code_bad, 1)
            self.assertTrue(any("count" in e.lower() or "summary" in e.lower() for e in rep_bad["errors"]))

    def test_scenario_06_manual_test_case(self):
        """Scenario 6: Manual test case requires no code path and rejects claiming Automated."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            tests_root = root / "docs" / "paddlr" / "tests"
            _write_file(
                tests_root / "test-cases" / "accessibility.md",
                _auth_feature_doc(
                    matrix_rows="| TC-A11Y-001 | Screen reader announces login error | manual | P1 | NFR-002 | Manual | N/A | manual, accessibility |",
                    cases_body=_tc_block(
                        "TC-A11Y-001",
                        "Screen reader announces login error",
                        test_type="manual",
                        priority="P1",
                        req_ac="NFR-002",
                        automation="Manual",
                        code_path="N/A",
                        tags="manual, accessibility",
                    ),
                ),
            )
            code, rep = _run_validator(root)
            self.assertEqual(code, 0, f"Manual test case should pass: {rep.get('errors')}")

            # Invalid: manual test type marked Automated
            _write_file(
                tests_root / "test-cases" / "accessibility.md",
                _auth_feature_doc(
                    matrix_rows="| TC-A11Y-001 | Screen reader announces login error | manual | P1 | NFR-002 | Automated | N/A | manual |",
                    cases_body=_tc_block(
                        "TC-A11Y-001",
                        "Screen reader announces login error",
                        test_type="manual",
                        priority="P1",
                        req_ac="NFR-002",
                        automation="Automated",
                        code_path="N/A",
                        tags="manual",
                    ),
                ),
            )
            code_bad, rep_bad = _run_validator(root)
            self.assertEqual(code_bad, 1)
            self.assertTrue(any("manual" in e.lower() for e in rep_bad["errors"]))

    def test_scenario_07_no_tests_dir_and_custom_paddlr_json_override(self):
        """Scenario 7: Missing docs/paddlr/tests/ exits 0 by default; custom .paddlr.json tests override works."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            _write_file(root / "src" / "main.py", "print('ok')\n")

            code, rep = _run_validator(root)
            self.assertEqual(code, 0)
            self.assertEqual(rep["status"], "NOT_INITIALIZED")

            # Strict flag fails when directory is absent
            code_strict, _ = _run_validator(root, "--require-exists")
            self.assertEqual(code_strict, 1)

            # Custom .paddlr.json override resolves docs/qa instead of docs/paddlr/tests
            _write_file(root / ".paddlr.json", json.dumps({"tests": "docs/qa"}))
            _write_file(root / "tests" / "test_auth.py", "def test_tc_auth_001(): pass\n")
            _write_file(
                root / "docs" / "qa" / "test-cases" / "authentication.md",
                _auth_feature_doc(
                    matrix_rows="| TC-AUTH-001 | Login works | unit | P0 | FR-001 | Automated | `tests/test_auth.py` | positive |",
                    cases_body=_tc_block("TC-AUTH-001", "Login works", code_path="`tests/test_auth.py::test_tc_auth_001`"),
                ),
            )
            code_custom, rep_custom = _run_validator(root)
            self.assertEqual(code_custom, 0, f"Custom .paddlr.json tests dir failed: {rep_custom.get('errors')}")
            self.assertEqual(rep_custom["status"], "PASS")
            self.assertEqual(rep_custom["summary"]["test_cases"], 1)

    def test_scenario_08_repeated_runs_and_duplicate_id_detection(self):
        """Scenario 8: Sequential unique run IDs pass; duplicate TC, Run, and Bug IDs fail."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            _write_file(root / "tests" / "test_auth.py", "def test_tc_auth_001(): pass\n")
            tests_root = root / "docs" / "paddlr" / "tests"
            _write_file(
                tests_root / "test-cases" / "authentication.md",
                _auth_feature_doc(
                    matrix_rows="| TC-AUTH-001 | Valid login | unit | P0 | FR-001 | Automated | `tests/test_auth.py` | positive |",
                    cases_body=_tc_block("TC-AUTH-001", "Valid login", code_path="`tests/test_auth.py::test_tc_auth_001`"),
                ),
            )
            # 1. Sequential unique run IDs pass cleanly without overwriting earlier reports
            for run_id in ("2026-12-24-001", "2026-12-24-002"):
                _write_file(
                    tests_root / "runs" / f"{run_id}.md",
                    _run_report_doc(
                        run_id=run_id,
                        overall="PASS",
                        counts={"Total": 1, "PASS": 1, "FAIL": 0, "BLOCKED": 0, "NOT RUN": 0, "SKIPPED": 0},
                        rows="| TC-AUTH-001 | Valid login | PASS | Exit 0 | `test-results/r.log` | — |",
                    ),
                )
            code_seq, rep_seq = _run_validator(root)
            self.assertEqual(code_seq, 0, f"Sequential runs should pass: {rep_seq.get('errors')}")
            self.assertEqual(rep_seq["summary"]["runs"], 2)

            # 2. Duplicate TC-AUTH-001 in a second feature file
            _write_file(
                tests_root / "test-cases" / "session.md",
                _auth_feature_doc(
                    matrix_rows="| TC-AUTH-001 | Duplicate ID | unit | P0 | FR-001 | Automated | `tests/test_auth.py` | positive |",
                    cases_body=_tc_block("TC-AUTH-001", "Duplicate ID", code_path="`tests/test_auth.py::test_tc_auth_001`"),
                ),
            )
            code_dup_tc, rep_dup_tc = _run_validator(root)
            self.assertEqual(code_dup_tc, 1)
            self.assertTrue(any("duplicate" in e.lower() and "TC-AUTH-001" in e for e in rep_dup_tc["errors"]))
            (tests_root / "test-cases" / "session.md").unlink()

            # 3. Duplicate Run ID across two run files
            _write_file(
                tests_root / "runs" / "2026-12-24-002.md",
                _run_report_doc(
                    run_id="2026-12-24-001",
                    overall="PASS",
                    counts={"Total": 1, "PASS": 1, "FAIL": 0, "BLOCKED": 0, "NOT RUN": 0, "SKIPPED": 0},
                    rows="| TC-AUTH-001 | Valid login | PASS | Exit 0 | `test-results/r.log` | — |",
                ),
            )
            code_dup_run, rep_dup_run = _run_validator(root)
            self.assertEqual(code_dup_run, 1)
            self.assertTrue(any("duplicate" in e.lower() and "2026-12-24-001" in e for e in rep_dup_run["errors"]))
            (tests_root / "runs" / "2026-12-24-002.md").unlink()

            # 4. Duplicate Bug ID across two bug files
            _write_file(tests_root / "bugs" / "BUG-001.md", _bug_report_doc("BUG-001", "TC-AUTH-001"))
            _write_file(tests_root / "bugs" / "BUG-002.md", _bug_report_doc("BUG-001", "TC-AUTH-001"))
            code_dup_bug, rep_dup_bug = _run_validator(root)
            self.assertEqual(code_dup_bug, 1)
            self.assertTrue(any("duplicate" in e.lower() and "BUG-001" in e for e in rep_dup_bug["errors"]))

    def test_scenario_09_behavior_change_updates_spec_and_retires_old_id(self):
        """Scenario 9: Updating an existing TC in place and retiring a replaced TC without reusing IDs passes."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            _write_file(root / "tests" / "test_auth.py", "def test_tc_auth_001(): pass\ndef test_tc_auth_003(): pass\n")
            tests_root = root / "docs" / "paddlr" / "tests"
            _write_file(
                tests_root / "test-cases" / "authentication.md",
                _auth_feature_doc(
                    matrix_rows=(
                        "| TC-AUTH-001 | Lock account after 3 failed attempts (updated policy) | unit | P0 | FR-001 | Automated | `tests/test_auth.py` | negative |\n"
                        "| TC-AUTH-002 | Legacy BASIC auth header | unit | P2 | FR-009 | Retired | N/A | retired |\n"
                        "| TC-AUTH-003 | Bearer token rotation on refresh | unit | P0 | FR-010 | Automated | `tests/test_auth.py` | authorization |"
                    ),
                    cases_body=(
                        _tc_block("TC-AUTH-001", "Lock account after 3 failed attempts (updated policy)", code_path="`tests/test_auth.py::test_tc_auth_001`", tags="negative")
                        + "\n---\n"
                        + _tc_block("TC-AUTH-002", "Legacy BASIC auth header", priority="P2", req_ac="FR-009", automation="Retired", code_path="N/A", tags="retired")
                        + "\n---\n"
                        + _tc_block("TC-AUTH-003", "Bearer token rotation on refresh", req_ac="FR-010", code_path="`tests/test_auth.py::test_tc_auth_003`", tags="authorization")
                    ),
                ),
            )
            code, rep = _run_validator(root)
            self.assertEqual(code, 0, f"Updated + Retired specs should pass: {rep.get('errors')}")

    def test_scenario_10_reject_pass_without_execution_evidence(self):
        """Scenario 10: Agent claiming PASS with missing, empty, or placeholder commands/evidence is rejected."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            _write_file(root / "tests" / "test_auth.py", "def test_tc_auth_001(): pass\n")
            tests_root = root / "docs" / "paddlr" / "tests"
            _write_file(
                tests_root / "test-cases" / "authentication.md",
                _auth_feature_doc(
                    matrix_rows="| TC-AUTH-001 | Valid login | unit | P0 | FR-001 | Automated | `tests/test_auth.py` | positive |",
                    cases_body=_tc_block("TC-AUTH-001", "Valid login", code_path="`tests/test_auth.py::test_tc_auth_001`"),
                ),
            )
            invalid_command_blocks = [
                "TBD",
                "```bash\n```",
                "```bash\nTBD\n```",
                "```bash\n<exact test command(s) executed>\n```",
                "- None",
            ]
            for bad_cmd in invalid_command_blocks:
                _write_file(
                    tests_root / "runs" / "2026-12-24-001.md",
                    _run_report_doc(
                        run_id="2026-12-24-001",
                        overall="PASS",
                        counts={"Total": 1, "PASS": 1, "FAIL": 0, "BLOCKED": 0, "NOT RUN": 0, "SKIPPED": 0},
                        rows="| TC-AUTH-001 | Valid login | PASS | Exit 0 | `test-results/r.log` | — |",
                        commands=bad_cmd,
                    ),
                )
                code, rep = _run_validator(root)
                self.assertEqual(code, 1, f"Expected failure for placeholder command block: {bad_cmd!r}")
                self.assertTrue(
                    any("command" in e.lower() or "evidence" in e.lower() for e in rep["errors"]),
                    f"Expected missing command evidence error for {bad_cmd!r}, got: {rep['errors']}",
                )

            # Valid command block but empty Actual Result and Evidence on PASS row must also fail
            _write_file(
                tests_root / "runs" / "2026-12-24-001.md",
                _run_report_doc(
                    run_id="2026-12-24-001",
                    overall="PASS",
                    counts={"Total": 1, "PASS": 1, "FAIL": 0, "BLOCKED": 0, "NOT RUN": 0, "SKIPPED": 0},
                    rows="| TC-AUTH-001 | Valid login | PASS | — | — | — |",
                ),
            )
            code_empty_row, rep_empty_row = _run_validator(root)
            self.assertEqual(code_empty_row, 1)
            self.assertTrue(any("evidence" in e.lower() for e in rep_empty_row["errors"]))

    def test_validator_parser_edge_cases(self):
        """Regression tests for markdown link code paths, metadata shadowing, escaped pipes, backticked links, and Overall Result."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            _write_file(root / "tests" / "test_auth.py", "def test_tc_auth_001(): pass\n")
            tests_root = root / "docs" / "paddlr" / "tests"

            # 1. Valid Markdown link Test Code + bolded bullet in Test Data does not shadow Priority + escaped/backticked pipe in run row
            _write_file(
                tests_root / "test-cases" / "authentication.md",
                _auth_feature_doc(
                    matrix_rows="| [TC-AUTH-001](#tc-auth-001) | Valid login | unit | P0 | FR-001 | Automated | `tests/test_auth.py` | positive |",
                    cases_body=_tc_block(
                        "TC-AUTH-001",
                        "Valid login",
                        code_path="[test_auth.py](../../../../tests/test_auth.py)",
                        test_data="- **Priority:** urgent (payload field, must not overwrite header Priority)",
                    ),
                ),
            )
            _write_file(
                tests_root / "runs" / "2026-12-24-001.md",
                _run_report_doc(
                    run_id="2026-12-24-001",
                    overall="PASS",
                    counts={"Total": 1, "PASS": 1, "FAIL": 0, "BLOCKED": 0, "NOT RUN": 0, "SKIPPED": 0},
                    rows="| TC-AUTH-001 | Valid login | PASS | Matched `ok \\| valid` output | `test-results/r.log` | — |",
                ),
            )
            code_ok, rep_ok = _run_validator(root)
            self.assertEqual(code_ok, 0, f"Valid parser edge cases should pass: {rep_ok.get('errors')}")

            # 2. Directory path as Test Code must fail (is_file check)
            _write_file(
                tests_root / "test-cases" / "authentication.md",
                _auth_feature_doc(
                    matrix_rows="| TC-AUTH-001 | Valid login | unit | P0 | FR-001 | Automated | `tests` | positive |",
                    cases_body=_tc_block("TC-AUTH-001", "Valid login", code_path="`tests`"),
                ),
            )
            code_dir, rep_dir = _run_validator(root)
            self.assertEqual(code_dir, 1)
            self.assertTrue(any("test code" in e.lower() for e in rep_dir["errors"]))

            # Restore valid code path, then test backticked broken link + inconsistent Overall Result (PARTIAL with FAIL=1)
            _write_file(
                tests_root / "test-cases" / "authentication.md",
                _auth_feature_doc(
                    matrix_rows="| TC-AUTH-001 | Valid login | unit | P0 | FR-001 | Automated | `tests/test_auth.py` | positive |",
                    cases_body=_tc_block("TC-AUTH-001", "Valid login", code_path="`tests/test_auth.py::test_tc_auth_001`"),
                ),
            )
            _write_file(
                tests_root / "runs" / "2026-12-24-001.md",
                _run_report_doc(
                    run_id="2026-12-24-001",
                    overall="PARTIAL",
                    counts={"Total": 1, "PASS": 0, "FAIL": 1, "BLOCKED": 0, "NOT RUN": 0, "SKIPPED": 0},
                    rows="| TC-AUTH-001 | Valid login | FAIL | Expected `a | b` got `c` | `test-results/r.log` | [`BUG-999`](../bugs/BUG-999.md) |",
                ),
            )
            code_edge, rep_edge = _run_validator(root)
            self.assertEqual(code_edge, 1)
            joined = "\n".join(rep_edge["errors"]).lower()
            self.assertIn("overall result", joined)
            self.assertIn("bug-999", joined)
            self.assertIn("broken markdown artifact link", joined)

    def test_security_secret_detection_and_broken_references(self):
        """Guardrail: Detect leaked secrets and broken TC/BUG cross-references."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            _write_file(root / "tests" / "test_auth.py", "def test_tc_auth_001(): pass\n")
            tests_root = root / "docs" / "paddlr" / "tests"
            aws_fake_key = "AKIA" + "IOSFODNN7EXAMPLE"
            _write_file(
                tests_root / "test-cases" / "authentication.md",
                _auth_feature_doc(
                    matrix_rows="| TC-AUTH-001 | Valid login | unit | P0 | FR-001 | Automated | `tests/test_auth.py` | positive |",
                    cases_body=_tc_block(
                        "TC-AUTH-001",
                        "Valid login",
                        code_path="`tests/test_auth.py::test_tc_auth_001`",
                        test_data=f"- `aws_key`: `{aws_fake_key}`",
                    ),
                ),
            )
            _write_file(
                tests_root / "runs" / "2026-12-24-001.md",
                _run_report_doc(
                    run_id="2026-12-24-001",
                    overall="FAIL",
                    counts={"Total": 1, "PASS": 0, "FAIL": 1, "BLOCKED": 0, "NOT RUN": 0, "SKIPPED": 0},
                    rows="| TC-AUTH-999 | Unknown test | FAIL | Failed | `test-results/r.log` | BUG-999 |",
                ),
            )
            code, rep = _run_validator(root)
            self.assertEqual(code, 1)
            errors_joined = "\n".join(rep["errors"]).lower()
            self.assertIn("secret", errors_joined)
            self.assertIn("tc-auth-999", errors_joined)
            self.assertIn("bug-999", errors_joined)


if __name__ == "__main__":
    unittest.main()
