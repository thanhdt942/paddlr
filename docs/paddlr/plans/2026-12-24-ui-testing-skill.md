---
task_id: "pdl-2026-12-24-02"
title: "Implement dedicated ui-testing skill and workflow integration"
classification: 2
status: "completed"
playbook: "feature"
active_phase: "completed"
done_predicate: "skills/ui-testing/SKILL.md, 3 reference guides, minimal playbook/companion integrations, discovery sync, and tests/test_ui_testing_skill.py all pass validate_skills.py, unittest discover -s tests, and check_markdown_links.py with exit code 0, plus independent code-review approval."
created_at: "2026-12-24T10:40:00+07:00"
updated_at: "2026-12-24T10:55:00+07:00"
---

# Implementation Plan: Dedicated `ui-testing` Skill

- **Date:** 2026-12-24
- **Specification:** [2026-12-24-ui-testing-skill.md](../specs/2026-12-24-ui-testing-skill.md)
- **Status:** completed

---

## 1. Objective & Scope

Implement a dedicated, lazy-loaded `ui-testing` skill (`disable-model-invocation: true`) integrated into Paddlr's existing instruction-based orchestration model (`paddlr-mode` playbooks, `feature-development`, `test-driven-development`, `release-management`, and discovery docs) without adding any programmatic orchestrator, queue service, or competing test artifact hierarchy. Do not commit unless requested.

## Throughput Checkpoint

- **Blocking first steps:** Spec + Plan in project memory (`docs/paddlr/`), confirming single-line frontmatter compatibility with `scripts/validate_skills.py` and run-report compatibility with `validate_test_artifacts.py`.
- **Independent workstreams:** (1) `skills/ui-testing/` (`SKILL.md` + 3 reference guides), (2) playbook and companion skill handoffs (`paddlr-mode`, `feature-development`, `test-driven-development`, `release-management`), (3) lightweight discovery/doc sync (`paddlr-help`, `hooks/session-start.py`, `index.js`, `README.md`, `docs/guide/`), (4) automated test suite (`tests/test_ui_testing_skill.py`).
- **Shared mutable state:** None across workstreams; sequential execution in main thread prevents edit conflicts.
- **Smallest safe decomposition:** 5 sequential verifiable tasks, validating after each unit before advancing.

---

## 2. Tasks

### Task 1: Author `skills/ui-testing/SKILL.md` and 3 Supporting References
- **Consumes:** [2026-12-24-ui-testing-skill.md](../specs/2026-12-24-ui-testing-skill.md), `skills/skill-creator/references/skill-anatomy.md`, `skills/test-driven-development/references/test-run-report-template.md`.
- **Produces:**
  - `skills/ui-testing/SKILL.md`
  - `skills/ui-testing/references/execution-and-approval-policy.md`
  - `skills/ui-testing/references/browser-and-desktop-checks.md`
  - `skills/ui-testing/references/evidence-and-failure-diagnosis.md`
- [x] Step 1.1: Create `skills/ui-testing/references/execution-and-approval-policy.md`, `browser-and-desktop-checks.md`, and `evidence-and-failure-diagnosis.md`.
- [x] Step 1.2: Create concise, actionable `skills/ui-testing/SKILL.md` linking all three references with explicit trigger conditions and single-line YAML frontmatter (`disable-model-invocation: true`).
- [x] Step 1.3: Run `python scripts/validate_skills.py --verbose` and `python scripts/check_markdown_links.py` to confirm `ui-testing` validates cleanly.

### Task 2: Integrate `ui-testing` Triggers into Relevant Playbooks & Companion Skills
- **Consumes:** `skills/ui-testing/SKILL.md`, existing playbooks under `skills/paddlr-mode/playbooks/`, `skills/feature-development/`, `skills/test-driven-development/SKILL.md`, `skills/release-management/SKILL.md`.
- **Produces:** Minimal, non-duplicative handoff updates across playbooks, verification/completion gates, and discovery surfaces (`skills/paddlr-help/SKILL.md`, `hooks/session-start.py`, `index.js`, `README.md`, `docs/guide/02-paddlr-mode.md`, `docs/guide/04-autonomy-and-verification.md`, `docs/guide/05-principles-and-skills.md`).
- [x] Step 2.1: Update `skills/paddlr-mode/SKILL.md` and relevant playbooks (`feature.md`, `bug-fix.md`, `visual-parity.md`, `refactoring.md`, `opening-a-pr.md`, `shipping.md`, `pause-safely.md`, `session-pickup.md`).
- [x] Step 2.2: Update `skills/feature-development/SKILL.md`, `references/workflow-decisions.md`, `references/completion-checklist.md`, `skills/test-driven-development/SKILL.md`, and `skills/release-management/SKILL.md`.
- [x] Step 2.3: Sync discovery and handbook indexes (`skills/paddlr-help/SKILL.md`, `hooks/session-start.py`, `index.js`, `README.md`, `docs/guide/02-paddlr-mode.md`, `docs/guide/04-autonomy-and-verification.md`, `docs/guide/05-principles-and-skills.md`).
- [x] Step 2.4: Run `python scripts/validate_skills.py --verbose` and `python scripts/check_markdown_links.py`.

### Task 3: Add Automated Contract, Integration, and Artifact-Compatibility Tests
- **Consumes:** All new and modified skill/playbook/plugin files, `skills/test-driven-development/scripts/validate_test_artifacts.py`.
- **Produces:** `tests/test_ui_testing_skill.py`.
- [x] Step 3.1: Author `tests/test_ui_testing_skill.py` covering frontmatter/lazy-load invariants, reference link coverage, playbook handoff checks, non-duplication/tool-agnosticism guards, TDD artifact compatibility for UI verification scenarios (`PASS`, deferred `NOT RUN` / `Pending interactive approval` -> `PARTIAL`, all-`NOT RUN` -> `PARTIAL`, mixed `FAIL`/`BLOCKED` + `NOT RUN` precedence, interactive Tier 6 `PASS` evidence, required gate preventing `PASS`, duplicate `TC-*` / `Run ID` rejection), and cross-agent integration surfaces.
- [x] Step 3.2: Run `python -m unittest tests/test_ui_testing_skill.py -v` and confirm all new tests pass.

### Task 4: Full CI Validation, Diff Audit, Doc-Sync, and Independent Code Review
- **Consumes:** Complete branch diff and spec/plan.
- **Produces:** Verified CI outputs, `sync-docs` confirmation, independent `code-review` approval, and closed plan.
- [x] Step 4.1: Run full CI suite (`python scripts/validate_skills.py --verbose`, `python -m unittest discover -s tests -v`, `python scripts/check_markdown_links.py`).
- [x] Step 4.2: Audit `git diff` for duplication, unnecessary complexity, broken links, or agent lock-in; verify doc alignment (`sync-docs`).
- [x] Step 4.3: Dispatch fresh read-only reviewer subagent (`skills/code-review/code-reviewer.md`) and resolve any Critical or Important findings.
- [x] Step 4.4: Update this plan's checkboxes, status (`completed`), and `## Verification & Evidence` with verbatim outputs.

---

## 3. Verification & Evidence

- **`python scripts/validate_skills.py --verbose`:** `PASS` — `Total: 59 | Valid: 59 | Invalid: 0` (exit `0`)
- **`python -m unittest discover -s tests -v`:** `PASS` — `Ran 105 tests — OK (skipped=1: codex CLI tool not found in PATH)` (exit `0`; includes `claude plugin validate`, `agy plugin validate`, OpenCode Node runtime check, and 19 tests in `tests/test_ui_testing_skill.py`)
- **`python scripts/check_markdown_links.py`:** `PASS` — `All Markdown internal links resolve successfully.` (exit `0`)
- **`python skills/test-driven-development/scripts/validate_test_artifacts.py --repo-root . --verbose`:** `PASS` — `[NOT_INITIALIZED] No test artifacts directory at C:\Users\User01\thanh-duongt\paddlr\docs\paddlr\tests (lazy creation enabled).` (exit `0`)
- **Independent Code Review (`research` subagent):** Round 1 (`Request Changes`: 0 Critical, 6 Important, 3 Nits) identified `Overall Result` precedence on mixed `FAIL`/`BLOCKED` + `NOT RUN` runs, `**Commands Executed**` requirement for approved Tier 4–6 interactive `PASS` runs, non-terminal canonical plan `status` (`paused`/`blocked`) on pending required checks, `pause-safely.md` / `docs/guide/02-paddlr-mode.md` alignment, and single-Act test refactoring; all fixed and verified in Round 2 (`Approve with Nits`, 0 Critical, 0 Important; final positional-line nit also fixed).

---

## 4. Decisions & Trade-offs

- **Single-line YAML `description`:** Matches `scripts/validate_skills.py` line parser and all 58 existing skills; avoids mutating the repository validator just to add a skill.
- **3 focused references:** `execution-and-approval-policy.md`, `browser-and-desktop-checks.md`, and `evidence-and-failure-diagnosis.md` balance progressive disclosure against fragmentation.
- **Reuse existing `docs/paddlr/tests/` and `docs/paddlr/plans/`:** Prevents parallel UI artifact hierarchies and eliminates any need for queue files or background services.
