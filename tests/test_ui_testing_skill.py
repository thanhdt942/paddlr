#!/usr/bin/env python3
"""Automated contract, integration, and artifact-compatibility tests for skills/ui-testing.

Covers:
1. ui-testing skill frontmatter, lazy-loading, progressive disclosure, and per-file contracts.
2. Playbook, companion skill, and cross-agent runtime discovery integration without duplication.
3. Single-behavior compatibility tests executing TDD's validate_test_artifacts.py on UI runs
   (PASS, batched deferred NOT RUN -> PARTIAL, all-NOT RUN -> PARTIAL, rejected false PASS,
   mixed FAIL/BLOCKED + NOT RUN precedence, interactive Tier 6 PASS evidence, missing browser
   tool BLOCKED -> sequential PASS + Verified bug, and duplicate TC / Run ID rejection).
"""

import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT))

from scripts.validate_skills import extract_frontmatter, validate_skill_file

UI_SKILL_DIR = REPO_ROOT / "skills" / "ui-testing"
UI_SKILL_MD = UI_SKILL_DIR / "SKILL.md"
UI_REFS_DIR = UI_SKILL_DIR / "references"
PADDLR_MODE_DIR = REPO_ROOT / "skills" / "paddlr-mode"
VALIDATOR_SCRIPT = REPO_ROOT / "skills" / "test-driven-development" / "scripts" / "validate_test_artifacts.py"

EXPECTED_UI_REFERENCES = (
    "execution-and-approval-policy.md",
    "browser-and-desktop-checks.md",
    "evidence-and-failure-diagnosis.md",
)


def _write_file(path: Path, content: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content.strip() + "\n", encoding="utf-8")
    return path


def _run_artifact_validator(repo_root: Path, *extra_args: str) -> tuple[int, dict]:
    cmd = [sys.executable, str(VALIDATOR_SCRIPT), "--repo-root", str(repo_root), "--json", *extra_args]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    try:
        payload = json.loads(proc.stdout) if proc.stdout.strip() else {}
    except json.JSONDecodeError as exc:
        raise AssertionError(
            f"Validator did not emit valid JSON (rc={proc.returncode}): "
            f"stdout={proc.stdout!r}, stderr={proc.stderr!r}"
        ) from exc
    return proc.returncode, payload


def _seed_ui_feature_specs(root: Path) -> Path:
    _write_file(root / "tests" / "e2e" / "checkout.spec.ts", 'test("TC-UI-001: checkout flow", () => {});')
    _write_file(root / "tests" / "e2e" / "modal_regression.spec.ts", 'test("TC-UI-003: modal escape", () => {});')
    tests_root = root / "docs" / "paddlr" / "tests"
    _write_file(
        tests_root / "test-cases" / "checkout-ui.md",
        """
# Test Cases: Checkout UI

- **Feature / Module:** Checkout UI (`src/ui/checkout`)
- **Related Spec:** `docs/paddlr/specs/2026-12-24-checkout-ui.md`
- **Last Updated:** 2026-12-24

## Coverage Matrix

| ID | Title | Type | Priority | Req / AC | Automation | Code Path | Tags |
|---|---|---|---|---|---|---|---|
| TC-UI-001 | Submit valid checkout form in browser | E2E | P0 | FR-001, AC-001 | Automated | `tests/e2e/checkout.spec.ts` | positive |
| TC-UI-002 | Export invoice via native desktop save dialog | manual | P0 | FR-002, AC-002 | Manual | N/A | manual |
| TC-UI-003 | Dismiss confirmation modal with Escape key | E2E | P1 | BUG-001 | Automated | `tests/e2e/modal_regression.spec.ts` | regression |
| TC-UI-004 | Inspect optional high-contrast tray icon tooltip | manual | P2 | NFR-001 | Manual | N/A | manual |

---

### TC-UI-001: Submit valid checkout form in browser

- **Feature / Module:** Checkout UI
- **Test Type:** E2E
- **Priority:** P0
- **Requirement / AC:** FR-001, AC-001
- **Automation Status:** Automated
- **Test Code:** `tests/e2e/checkout.spec.ts`
- **Tags:** positive

**Preconditions**
- Local preview server running with synthetic catalog fixture.

**Test Data**
- `customer_email`: `buyer@example.com`

**Steps & Expected Results**

| Step | Action | Expected Result |
|---|---|---|
| 1 | Fill checkout form and click Submit. | Confirmation banner renders with synthetic order ID and zero console errors. |

**Postconditions**
- Synthetic order stored in isolated test database.

### TC-UI-002: Export invoice via native desktop save dialog

- **Feature / Module:** Checkout UI
- **Test Type:** manual
- **Priority:** P0
- **Requirement / AC:** FR-002, AC-002
- **Automation Status:** Manual
- **Test Code:** N/A
- **Tags:** manual

**Preconditions**
- Local desktop build running against synthetic order fixture.

**Test Data**
- `export_dir`: `tmp/ui-export-check/`

**Steps & Expected Results**

| Step | Action | Expected Result |
|---|---|---|
| 1 | Click Export PDF and save into isolated temp folder. | Native Save dialog completes and non-empty PDF exists in temp folder. |

**Postconditions**
- Temporary export directory removed after verification.

### TC-UI-003: Dismiss confirmation modal with Escape key

- **Feature / Module:** Checkout UI
- **Test Type:** E2E
- **Priority:** P1
- **Requirement / AC:** BUG-001
- **Automation Status:** Automated
- **Test Code:** `tests/e2e/modal_regression.spec.ts`
- **Tags:** regression

**Preconditions**
- Confirmation dialog is open on Checkout page.

**Test Data**
- `key`: `Escape`

**Steps & Expected Results**

| Step | Action | Expected Result |
|---|---|---|
| 1 | Press Escape while dialog is focused. | Modal closes and focus returns to trigger button. |

**Postconditions**
- No stuck backdrop overlay remains.

### TC-UI-004: Inspect optional high-contrast tray icon tooltip

- **Feature / Module:** Checkout UI
- **Test Type:** manual
- **Priority:** P2
- **Requirement / AC:** NFR-001
- **Automation Status:** Manual
- **Test Code:** N/A
- **Tags:** manual

**Preconditions**
- Desktop app running in high-contrast OS theme.

**Test Data**
- `theme`: `high-contrast`

**Steps & Expected Results**

| Step | Action | Expected Result |
|---|---|---|
| 1 | Hover over tray icon. | Tooltip text meets contrast readability target. |

**Postconditions**
- None.
        """,
    )
    return tests_root


class TestUiTestingSkillStructure(unittest.TestCase):
    """Validate skills/ui-testing structure, frontmatter, references, and per-file contracts."""

    def test_frontmatter_lazy_loading_and_skill_validator(self):
        self.assertTrue(UI_SKILL_MD.is_file(), "Missing skills/ui-testing/SKILL.md")
        errors = validate_skill_file(UI_SKILL_DIR, UI_SKILL_MD)
        self.assertEqual(errors, [], f"validate_skill_file reported errors: {errors}")

        content = UI_SKILL_MD.read_text(encoding="utf-8")
        metadata, fm_err = extract_frontmatter(content)
        self.assertIsNone(fm_err)
        assert metadata is not None
        self.assertEqual(metadata.get("name"), "ui-testing")
        self.assertEqual(metadata.get("disable-model-invocation"), "true")
        self.assertGreaterEqual(len(metadata.get("description", "")), 40)
        self.assertNotEqual(metadata.get("description"), ">")

        lines = content.splitlines()
        self.assertGreater(len(lines), 60)
        self.assertLessEqual(len(lines), 220)

    def test_references_linked_with_zero_orphans_and_self_contained(self):
        self.assertTrue(UI_REFS_DIR.is_dir(), "Missing skills/ui-testing/references/")
        actual_refs = tuple(sorted(p.name for p in UI_REFS_DIR.glob("*.md")))
        self.assertEqual(actual_refs, tuple(sorted(EXPECTED_UI_REFERENCES)))

        skill_text = UI_SKILL_MD.read_text(encoding="utf-8")
        for ref_name in EXPECTED_UI_REFERENCES:
            ref_path = UI_REFS_DIR / ref_name
            self.assertGreater(ref_path.stat().st_size, 500, f"Reference {ref_name} is unexpectedly small")
            self.assertIn(f"references/{ref_name}", skill_text, f"Orphan reference not linked from SKILL.md: {ref_name}")

        for md_path in [UI_SKILL_MD, *(UI_REFS_DIR / r for r in EXPECTED_UI_REFERENCES)]:
            text = md_path.read_text(encoding="utf-8")
            clean = re.sub(r"```.*?```", "", text, flags=re.DOTALL)
            clean = re.sub(r"`[^`\n]+`", "", clean)
            for match in re.finditer(r"\[([^\]]+)\]\(([^)]+)\)", clean):
                target = match.group(2).strip()
                self.assertFalse(
                    target.startswith(".."),
                    f"{md_path.name} contains out-of-skill relative link '{target}'",
                )

    def test_skill_entrypoint_owns_core_contracts_and_guardrails(self):
        text = UI_SKILL_MD.read_text(encoding="utf-8")
        required_patterns = {
            "least-intrusive hierarchy": r"existing executable ui tests.*existing project test framework.*headless browser.*isolated browser.*isolated desktop.*shared user desktop",
            "reading vs execution permission": r"does not grant permission",
            "instruction vs host guarantee": r"instruction-level.*host-enforced",
            "deferred verification principle": r"defer interactive verification,\s*not independent implementation",
            "pending interactive approval status": r"NOT RUN.*Pending interactive approval",
            "blocker distinctions": r"task blocker.*workflow blocker.*completion.*release blocker",
            "non-terminal canonical plan status": r"paused.*blocked.*completed",
            "tdd artifact reuse": r"docs/paddlr/tests/.*validate_test_artifacts\.py",
            "tool agnosticism": r"playwright.*windows-mcp",
        }
        for label, pattern in required_patterns.items():
            self.assertRegex(
                text,
                re.compile(pattern, re.IGNORECASE | re.DOTALL),
                f"SKILL.md missing core contract: {label}",
            )
        self.assertNotIn("cursor-team-kit", text.lower())

    def test_execution_and_approval_reference_contracts(self):
        text = (UI_REFS_DIR / "execution-and-approval-policy.md").read_text(encoding="utf-8")
        for label, pattern in (
            ("host-managed permission preference", r"host-managed permission"),
            ("non-interference boundary", r"unrelated applications"),
            ("batching and re-evaluation", r"batch.*re-evaluate"),
            ("no queue database", r"queue database"),
            ("session-pickup resumption", r"session-pickup\.md"),
            ("overall result precedence", r"FAIL.*BLOCKED.*PARTIAL"),
            ("non-terminal plan status on blockers", r"paused.*blocked.*completed"),
        ):
            self.assertRegex(
                text,
                re.compile(pattern, re.IGNORECASE | re.DOTALL),
                f"execution-and-approval-policy.md missing: {label}",
            )

    def test_browser_and_desktop_checks_reference_contracts(self):
        text = (UI_REFS_DIR / "browser-and-desktop-checks.md").read_text(encoding="utf-8")
        for label, pattern in (
            ("browser automation", r"browser automation"),
            ("desktop automation", r"desktop application automation"),
            ("functional ui", r"functional ui"),
            ("navigation and routing", r"navigation\s*(?:&|and)\s*routing"),
            ("forms and validation", r"forms\s*(?:&|and)\s*validation"),
            ("dialogs and menus", r"dialogs,\s*menus"),
            ("responsive behavior", r"responsive behavior"),
            ("visual verification", r"visual verification"),
            ("keyboard and focus", r"keyboard\s*(?:&|and)\s*focus"),
            ("accessibility checks", r"accessibility-oriented"),
            ("ui regression", r"ui regression"),
            ("missing tools fallback", r"without browser or desktop automation tools"),
        ):
            self.assertRegex(
                text,
                re.compile(pattern, re.IGNORECASE | re.DOTALL),
                f"browser-and-desktop-checks.md missing: {label}",
            )

    def test_evidence_and_failure_diagnosis_reference_contracts(self):
        text = (UI_REFS_DIR / "evidence-and-failure-diagnosis.md").read_text(encoding="utf-8")
        for label, pattern in (
            ("external artifact storage", r"never.*binary.*inside.*docs/paddlr/tests/"),
            ("commands executed for tier 4-6 pass", r"Tier 4.?6.*Commands Executed"),
            ("overall result precedence", r"FAIL.*BLOCKED.*PARTIAL"),
            ("application defect", r"application defect"),
            ("incorrect or outdated test", r"incorrect or outdated test"),
            ("selector failure", r"selector failure"),
            ("browser failure", r"browser failure"),
            ("desktop automation failure", r"desktop automation failure"),
            ("environment failure", r"environment failure"),
            ("missing tools or dependencies", r"missing tools or dependencies"),
            ("permission failure", r"permission failure"),
            ("invalid test data", r"invalid test data"),
            ("nondeterministic behavior", r"nondeterministic behavior"),
            ("sre-debugging escalation", r"sre-debugging"),
            ("no assertion weakening", r"weaken.*assertions"),
        ):
            self.assertRegex(
                text,
                re.compile(pattern, re.IGNORECASE | re.DOTALL),
                f"evidence-and-failure-diagnosis.md missing: {label}",
            )


class TestUiTestingWorkflowIntegration(unittest.TestCase):
    """Verify minimal, non-duplicative integration across playbooks, skills, and agent runtimes."""

    def test_playbooks_route_to_ui_testing_without_duplicating_procedure(self):
        playbook_expectations = {
            PADDLR_MODE_DIR / "SKILL.md": "../ui-testing/SKILL.md",
            PADDLR_MODE_DIR / "playbooks" / "feature.md": "skills/ui-testing/SKILL.md",
            PADDLR_MODE_DIR / "playbooks" / "bug-fix.md": "skills/ui-testing/SKILL.md",
            PADDLR_MODE_DIR / "playbooks" / "visual-parity.md": "skills/ui-testing/SKILL.md",
            PADDLR_MODE_DIR / "playbooks" / "refactoring.md": "skills/ui-testing/SKILL.md",
            PADDLR_MODE_DIR / "playbooks" / "opening-a-pr.md": "skills/ui-testing/SKILL.md",
            PADDLR_MODE_DIR / "playbooks" / "shipping.md": "skills/ui-testing/SKILL.md",
            PADDLR_MODE_DIR / "playbooks" / "pause-safely.md": "skills/ui-testing/SKILL.md",
            PADDLR_MODE_DIR / "playbooks" / "session-pickup.md": "skills/ui-testing/SKILL.md",
        }
        duplicated_procedure_markers = (
            "nondeterministic behavior",
            "isolated desktop environment",
            "interactive ui verification approval request",
            "defer interactive verification, not independent implementation",
        )
        for path, expected_ref in playbook_expectations.items():
            text = path.read_text(encoding="utf-8")
            self.assertIn(expected_ref, text, f"{path.relative_to(REPO_ROOT)} missing pointer '{expected_ref}'")
            lower = text.lower()
            for marker in duplicated_procedure_markers:
                self.assertNotIn(marker, lower, f"{path.name} duplicated ui-testing procedure ('{marker}')")

    def test_companion_skills_and_completion_gates_integrated(self):
        fd_skill = (REPO_ROOT / "skills" / "feature-development" / "SKILL.md").read_text(encoding="utf-8")
        fd_decisions = (
            REPO_ROOT / "skills" / "feature-development" / "references" / "workflow-decisions.md"
        ).read_text(encoding="utf-8")
        fd_checklist = (
            REPO_ROOT / "skills" / "feature-development" / "references" / "completion-checklist.md"
        ).read_text(encoding="utf-8")
        tdd_skill = (REPO_ROOT / "skills" / "test-driven-development" / "SKILL.md").read_text(encoding="utf-8")
        rel_skill = (REPO_ROOT / "skills" / "release-management" / "SKILL.md").read_text(encoding="utf-8")

        self.assertIn("skills/ui-testing/SKILL.md", fd_skill)
        fd_meta, fd_err = extract_frontmatter(fd_skill)
        self.assertIsNone(fd_err)
        assert fd_meta is not None
        self.assertIn("ui-testing", fd_meta.get("description", ""))
        self.assertIn("skills/ui-testing/SKILL.md", fd_decisions)
        self.assertIn("backend-only", fd_decisions.lower())
        self.assertIn("skills/ui-testing/SKILL.md", fd_checklist)
        self.assertIn("Pending interactive approval", fd_checklist)
        self.assertIn("skills/ui-testing/SKILL.md", tdd_skill)
        self.assertIn("skills/ui-testing/SKILL.md", rel_skill)
        self.assertIn("NOT RUN", rel_skill)

    def test_session_start_hook_runtime_output_advertises_ui_testing(self):
        hook_script = REPO_ROOT / "hooks" / "session-start.py"
        for label, payload, extractor in (
            (
                "Claude/Cursor/Gemini",
                {"hook_event_name": "SessionStart", "cwd": str(REPO_ROOT)},
                lambda data: data["hookSpecificOutput"]["additionalContext"],
            ),
            (
                "Antigravity",
                {"conversationId": "test-conv", "workspacePaths": [str(REPO_ROOT)]},
                lambda data: data["injectSteps"][0]["systemMessage"]["systemMessage"],
            ),
        ):
            proc = subprocess.run(
                [sys.executable, str(hook_script)],
                input=json.dumps(payload),
                capture_output=True,
                text=True,
            )
            self.assertEqual(proc.returncode, 0, f"{label} hook failed: {proc.stderr}")
            out = json.loads(proc.stdout)
            context = extractor(out)
            self.assertIn("skills/ui-testing", context, f"{label} SessionStart output missing skills/ui-testing")

    def test_opencode_bootstrap_runtime_and_cross_agent_discovery_docs(self):
        node_bin = shutil.which("node") or shutil.which("node.exe")
        if node_bin:
            script = (
                "import('./index.js').then(async (m) => {"
                " const res = await m.default.setup();"
                " const boot = await res.tool.pdl_bootstrap.execute();"
                " process.stdout.write(boot);"
                "});"
            )
            proc = subprocess.run(
                [node_bin, "--input-type=module", "-e", script],
                cwd=REPO_ROOT,
                capture_output=True,
                text=True,
            )
            self.assertEqual(proc.returncode, 0, f"OpenCode pdl_bootstrap failed: {proc.stderr}")
            self.assertIn("skills/ui-testing", proc.stdout)
        else:
            opencode_js = (REPO_ROOT / "index.js").read_text(encoding="utf-8")
            self.assertIn("skills/ui-testing", opencode_js)

        for rel_path in (
            "skills/paddlr-help/SKILL.md",
            "README.md",
            "docs/guide/02-paddlr-mode.md",
            "docs/guide/04-autonomy-and-verification.md",
            "docs/guide/05-principles-and-skills.md",
        ):
            text = (REPO_ROOT / rel_path).read_text(encoding="utf-8")
            self.assertIn("ui-testing", text, f"{rel_path} missing ui-testing reference")

        codex_manifest = json.loads((REPO_ROOT / ".codex-plugin" / "plugin.json").read_text(encoding="utf-8"))
        self.assertEqual(codex_manifest.get("skills"), "./skills")
        self.assertTrue((REPO_ROOT / codex_manifest["skills"] / "ui-testing" / "SKILL.md").is_file())


class TestUiTestingArtifactScenarios(unittest.TestCase):
    """Single-behavior tests proving UI run/bug artifacts conform to validate_test_artifacts.py."""

    def test_batched_deferred_interactive_ui_checks_pass_as_partial(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            tests_root = _seed_ui_feature_specs(root)
            _write_file(
                tests_root / "runs" / "2026-12-24-001.md",
                """
# Test Run Report: 2026-12-24-001

- **Run ID:** 2026-12-24-001
- **Date:** 2026-12-24
- **Environment:** Windows 11 / Headless Chromium 131 / Local
- **Scope:** Checkout UI automated E2E + batched pending desktop checks
- **Commit / Build:** `abc1234`
- **Overall Result:** PARTIAL

## Execution Summary

| Metric | Count |
|---|---|
| Total | 4 |
| PASS | 2 |
| FAIL | 0 |
| BLOCKED | 0 |
| NOT RUN | 2 |
| SKIPPED | 0 |

**Commands Executed**
```bash
npm run test:e2e -- tests/e2e/checkout.spec.ts tests/e2e/modal_regression.spec.ts
```

## Test Case Results

| Test Case ID | Title | Status | Actual Result | Evidence | Bug / Issue |
|---|---|---|---|---|---|
| TC-UI-001 | Submit valid checkout form in browser | PASS | 1 passed, 0 console errors | `test-results/tc-ui-001.png` | — |
| TC-UI-002 | Export invoice via native desktop save dialog | NOT RUN | Pending interactive approval (Required) | — | — |
| TC-UI-003 | Dismiss confirmation modal with Escape key | PASS | 1 passed, focus restored | `test-results/tc-ui-003.png` | — |
| TC-UI-004 | Inspect optional high-contrast tray icon tooltip | NOT RUN | Pending interactive approval (Optional coverage gap) | — | — |

## Failures & Actual Results

- None.

## Evidence References

- `test-results/tc-ui-001.png`
- `test-results/tc-ui-003.png`

## Blockers & Tests Not Executed

- **TC-UI-002 (NOT RUN, Required):** Pending interactive approval for native Save dialog on shared user desktop.
- **TC-UI-004 (NOT RUN, Optional):** Pending interactive approval for optional OS high-contrast tray check.
                """,
            )

            code, rep = _run_artifact_validator(root)
            self.assertEqual(code, 0, f"Valid PARTIAL batched deferred run failed: {rep.get('errors')}")

    def test_all_not_run_deferred_ui_checks_pass_as_partial(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            tests_root = _seed_ui_feature_specs(root)
            _write_file(
                tests_root / "runs" / "2026-12-24-001.md",
                """
# Test Run Report: 2026-12-24-001

- **Run ID:** 2026-12-24-001
- **Date:** 2026-12-24
- **Environment:** Windows 11 / Shared User Desktop (unapproved)
- **Scope:** Native desktop UI verification
- **Commit / Build:** `abc1234`
- **Overall Result:** PARTIAL

## Execution Summary

| Metric | Count |
|---|---|
| Total | 2 |
| PASS | 0 |
| FAIL | 0 |
| BLOCKED | 0 |
| NOT RUN | 2 |
| SKIPPED | 0 |

## Test Case Results

| Test Case ID | Title | Status | Actual Result | Evidence | Bug / Issue |
|---|---|---|---|---|---|
| TC-UI-002 | Export invoice via native desktop save dialog | NOT RUN | Pending interactive approval | — | — |
| TC-UI-004 | Inspect optional high-contrast tray icon tooltip | NOT RUN | Pending interactive approval | — | — |

## Blockers & Tests Not Executed

- **TC-UI-002, TC-UI-004 (NOT RUN):** Pending interactive approval for shared desktop control.
                """,
            )

            code, rep = _run_artifact_validator(root)
            self.assertEqual(code, 0, f"All-NOT-RUN deferred run should pass as PARTIAL: {rep.get('errors')}")

    def test_false_pass_rejected_when_required_ui_check_is_not_run(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            tests_root = _seed_ui_feature_specs(root)
            _write_file(
                tests_root / "runs" / "2026-12-24-001.md",
                """
# Test Run Report: 2026-12-24-001

- **Run ID:** 2026-12-24-001
- **Date:** 2026-12-24
- **Environment:** Windows 11 / Local
- **Scope:** Checkout UI verification
- **Commit / Build:** `abc1234`
- **Overall Result:** PASS

## Execution Summary

| Metric | Count |
|---|---|
| Total | 2 |
| PASS | 1 |
| FAIL | 0 |
| BLOCKED | 0 |
| NOT RUN | 1 |
| SKIPPED | 0 |

**Commands Executed**
```bash
npm run test:e2e -- tests/e2e/checkout.spec.ts
```

## Test Case Results

| Test Case ID | Title | Status | Actual Result | Evidence | Bug / Issue |
|---|---|---|---|---|---|
| TC-UI-001 | Submit valid checkout form in browser | PASS | 1 passed | `test-results/tc-ui-001.png` | — |
| TC-UI-002 | Export invoice via native desktop save dialog | NOT RUN | Pending interactive approval | — | — |
                """,
            )

            code, rep = _run_artifact_validator(root)
            self.assertEqual(code, 1, "Validator must reject Overall Result PASS when NOT RUN > 0")
            self.assertTrue(
                any("overall result" in e.lower() for e in rep.get("errors", [])),
                f"Expected Overall Result error, got: {rep.get('errors')}",
            )

    def test_mixed_fail_and_deferred_not_run_requires_fail_not_partial(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            tests_root = _seed_ui_feature_specs(root)
            _write_file(
                tests_root / "runs" / "2026-12-24-001.md",
                """
# Test Run Report: 2026-12-24-001

- **Run ID:** 2026-12-24-001
- **Date:** 2026-12-24
- **Environment:** Windows 11 / Headless Chromium 131
- **Scope:** Checkout UI verification
- **Commit / Build:** `abc1234`
- **Overall Result:** FAIL

## Execution Summary

| Metric | Count |
|---|---|
| Total | 2 |
| PASS | 0 |
| FAIL | 1 |
| BLOCKED | 0 |
| NOT RUN | 1 |
| SKIPPED | 0 |

## Test Case Results

| Test Case ID | Title | Status | Actual Result | Evidence | Bug / Issue |
|---|---|---|---|---|---|
| TC-UI-001 | Submit valid checkout form in browser | FAIL | Submit button remained disabled after valid input | `test-results/tc-ui-001-fail.png` | `#104` |
| TC-UI-002 | Export invoice via native desktop save dialog | NOT RUN | Pending interactive approval | — | — |
                """,
            )

            code, rep = _run_artifact_validator(root)
            self.assertEqual(code, 0, f"Mixed FAIL + NOT RUN should pass with Overall Result FAIL: {rep.get('errors')}")

    def test_mixed_blocked_and_deferred_not_run_requires_blocked_not_partial(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            tests_root = _seed_ui_feature_specs(root)
            _write_file(
                tests_root / "runs" / "2026-12-24-001.md",
                """
# Test Run Report: 2026-12-24-001

- **Run ID:** 2026-12-24-001
- **Date:** 2026-12-24
- **Environment:** Minimal CI container (no browser binary)
- **Scope:** Checkout UI verification
- **Commit / Build:** `abc1234`
- **Overall Result:** PARTIAL

## Execution Summary

| Metric | Count |
|---|---|
| Total | 2 |
| PASS | 0 |
| FAIL | 0 |
| BLOCKED | 1 |
| NOT RUN | 1 |
| SKIPPED | 0 |

## Test Case Results

| Test Case ID | Title | Status | Actual Result | Evidence | Bug / Issue |
|---|---|---|---|---|---|
| TC-UI-001 | Submit valid checkout form in browser | BLOCKED | No browser automation runner installed | `test-results/env-error.log` | — |
| TC-UI-002 | Export invoice via native desktop save dialog | NOT RUN | Pending interactive approval | — | — |
                """,
            )

            code, rep = _run_artifact_validator(root)
            self.assertEqual(code, 1, "Validator must reject Overall Result PARTIAL when BLOCKED > 0")
            self.assertTrue(
                any("overall result" in e.lower() for e in rep.get("errors", [])),
                f"Expected Overall Result precedence error, got: {rep.get('errors')}",
            )

    def test_approved_interactive_tier6_pass_requires_recorded_execution_evidence(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            tests_root = _seed_ui_feature_specs(root)
            _write_file(
                tests_root / "runs" / "2026-12-24-001.md",
                """
# Test Run Report: 2026-12-24-001

- **Run ID:** 2026-12-24-001
- **Date:** 2026-12-24
- **Environment:** Windows 11 / Approved interactive desktop session
- **Scope:** Resumed native desktop Save dialog verification
- **Commit / Build:** `def5678`
- **Overall Result:** PASS

## Execution Summary

| Metric | Count |
|---|---|
| Total | 1 |
| PASS | 1 |
| FAIL | 0 |
| BLOCKED | 0 |
| NOT RUN | 0 |
| SKIPPED | 0 |

**Commands Executed**
```text
Interactive Tier 6 (user-approved): launched local desktop build (`npm run dev:desktop`), clicked Export PDF, saved synthetic invoice to tmp/ui-export-check/invoice.pdf
```

## Test Case Results

| Test Case ID | Title | Status | Actual Result | Evidence | Bug / Issue |
|---|---|---|---|---|---|
| TC-UI-002 | Export invoice via native desktop save dialog | PASS | Non-empty invoice.pdf written to tmp/ui-export-check/ and dialog closed cleanly | `test-results/tc-ui-002-desktop.png` | — |
                """,
            )

            code, rep = _run_artifact_validator(root)
            self.assertEqual(code, 0, f"Approved interactive Tier 6 PASS run failed: {rep.get('errors')}")

    def test_missing_browser_tool_blocked_followed_by_sequential_verified_pass_run(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            tests_root = _seed_ui_feature_specs(root)
            _write_file(
                tests_root / "bugs" / "BUG-001.md",
                """
# BUG-001: Confirmation modal ignores Escape key

- **Bug ID:** BUG-001
- **Related Test Case ID:** TC-UI-003
- **Title:** Confirmation modal ignores Escape key
- **Severity:** High
- **Environment:** Local dev / Chromium 131
- **Status:** Verified

## Preconditions
- Checkout confirmation dialog is open.

## Reproduction Steps
1. Open checkout confirmation dialog and press Escape.

## Expected Result
- Modal closes and focus returns to trigger button.

## Actual Result
- Previously stayed open; fixed and verified in run 2026-12-24-002.

## Evidence
- Run report: [2026-12-24-002.md](../runs/2026-12-24-002.md)
                """,
            )
            _write_file(
                tests_root / "runs" / "2026-12-24-001.md",
                """
# Test Run Report: 2026-12-24-001

- **Run ID:** 2026-12-24-001
- **Date:** 2026-12-24
- **Environment:** Minimal CI container (no browser binary)
- **Scope:** Checkout UI browser verification
- **Commit / Build:** `abc1234`
- **Overall Result:** BLOCKED

## Execution Summary

| Metric | Count |
|---|---|
| Total | 2 |
| PASS | 0 |
| FAIL | 0 |
| BLOCKED | 2 |
| NOT RUN | 0 |
| SKIPPED | 0 |

## Test Case Results

| Test Case ID | Title | Status | Actual Result | Evidence | Bug / Issue |
|---|---|---|---|---|---|
| TC-UI-001 | Submit valid checkout form in browser | BLOCKED | No browser binary installed in environment | `test-results/env-error.log` | — |
| TC-UI-003 | Dismiss confirmation modal with Escape key | BLOCKED | No browser binary installed in environment | `test-results/env-error.log` | — |
                """,
            )
            _write_file(
                tests_root / "runs" / "2026-12-24-002.md",
                """
# Test Run Report: 2026-12-24-002

- **Run ID:** 2026-12-24-002
- **Date:** 2026-12-24
- **Environment:** Local workstation / Headless Chromium 131
- **Scope:** Checkout UI automated E2E + regression re-run
- **Commit / Build:** `def5678`
- **Overall Result:** PASS

## Execution Summary

| Metric | Count |
|---|---|
| Total | 2 |
| PASS | 2 |
| FAIL | 0 |
| BLOCKED | 0 |
| NOT RUN | 0 |
| SKIPPED | 0 |

**Commands Executed**
```bash
npm run test:e2e -- tests/e2e/checkout.spec.ts tests/e2e/modal_regression.spec.ts
```

## Test Case Results

| Test Case ID | Title | Status | Actual Result | Evidence | Bug / Issue |
|---|---|---|---|---|---|
| TC-UI-001 | Submit valid checkout form in browser | PASS | 1 passed (exit 0) | `test-results/run-002-tc-ui-001.png` | — |
| TC-UI-003 | Dismiss confirmation modal with Escape key | PASS | 1 passed (exit 0), modal closed and focus restored | `test-results/run-002-tc-ui-003.png` | [BUG-001](../bugs/BUG-001.md) |
                """,
            )

            code, rep = _run_artifact_validator(root)
            self.assertEqual(code, 0, f"Sequential BLOCKED -> PASS runs failed validation: {rep.get('errors')}")

    def test_duplicate_test_case_id_across_feature_files_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            tests_root = _seed_ui_feature_specs(root)
            _write_file(
                tests_root / "test-cases" / "duplicate-ui.md",
                """
# Test Cases: Duplicate UI

- **Feature / Module:** Duplicate UI (`src/ui/dup`)
- **Related Spec:** `docs/paddlr/specs/2026-12-24-checkout-ui.md`
- **Last Updated:** 2026-12-24

## Coverage Matrix

| ID | Title | Type | Priority | Req / AC | Automation | Code Path | Tags |
|---|---|---|---|---|---|---|---|
| TC-UI-001 | Duplicate checkout case | E2E | P0 | FR-001 | Automated | `tests/e2e/checkout.spec.ts` | positive |

---

### TC-UI-001: Duplicate checkout case

- **Feature / Module:** Duplicate UI
- **Test Type:** E2E
- **Priority:** P0
- **Requirement / AC:** FR-001
- **Automation Status:** Automated
- **Test Code:** `tests/e2e/checkout.spec.ts`
- **Tags:** positive

**Preconditions**
- Preview server up.

**Test Data**
- `email`: `buyer@example.com`

**Steps & Expected Results**

| Step | Action | Expected Result |
|---|---|---|
| 1 | Submit form. | Order confirmed. |

**Postconditions**
- None.
                """,
            )

            code, rep = _run_artifact_validator(root)
            self.assertEqual(code, 1, "Validator must reject duplicate TC-UI-001 across feature files")
            self.assertTrue(
                any("duplicate" in e.lower() for e in rep.get("errors", [])),
                f"Expected duplicate TC ID error, got: {rep.get('errors')}",
            )

    def test_duplicate_run_id_across_run_reports_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            tests_root = _seed_ui_feature_specs(root)
            report_body = """
# Test Run Report: 2026-12-24-001

- **Run ID:** 2026-12-24-001
- **Date:** 2026-12-24
- **Environment:** Local / Headless Chromium 131
- **Scope:** Checkout UI verification
- **Commit / Build:** `abc1234`
- **Overall Result:** PARTIAL

## Execution Summary

| Metric | Count |
|---|---|
| Total | 1 |
| PASS | 0 |
| FAIL | 0 |
| BLOCKED | 0 |
| NOT RUN | 1 |
| SKIPPED | 0 |

## Test Case Results

| Test Case ID | Title | Status | Actual Result | Evidence | Bug / Issue |
|---|---|---|---|---|---|
| TC-UI-002 | Export invoice via native desktop save dialog | NOT RUN | Pending interactive approval | — | — |
            """
            _write_file(tests_root / "runs" / "2026-12-24-001.md", report_body)
            _write_file(tests_root / "runs" / "2026-12-24-002.md", report_body)

            code, rep = _run_artifact_validator(root)
            self.assertEqual(code, 1, "Validator must reject duplicate Run ID across run report files")
            self.assertTrue(
                any("duplicate run id" in e.lower() for e in rep.get("errors", [])),
                f"Expected duplicate Run ID error, got: {rep.get('errors')}",
            )


if __name__ == "__main__":
    unittest.main()
