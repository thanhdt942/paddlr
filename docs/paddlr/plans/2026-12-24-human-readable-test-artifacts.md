---
task_id: "pdl-2026-12-24-01"
title: "Implement human-readable test artifacts in TDD workflow"
classification: 2
status: "completed"
playbook: "feature"
active_phase: "completed"
done_predicate: "Extended test-driven-development skill, 6 references, validate_test_artifacts.py, paddlr_config.py tests override, synced docs/skills, and 10-scenario unittest suite all pass validate_skills.py, unittest discover -s tests, and check_markdown_links.py with exit code 0."
created_at: "2026-12-24T10:20:00+07:00"
updated_at: "2026-12-24T10:31:00+07:00"
---

# Human-Readable Test Artifacts Implementation Plan

> **Execution:** Level 2 reversible feature on `dev`; implement task-by-task in the current session without blocking (per `.paddlr.json` autonomy and user override). Do not commit unless requested.

**Goal:** Integrate human-readable test artifacts (`docs/paddlr/tests/`), reusable templates, traceability rules, guardrails, and deterministic validation directly into Paddlr's `test-driven-development` skill while maintaining 100% backward compatibility.

**Architecture:** Extend `skills/test-driven-development/` via progressive disclosure (`SKILL.md` + 6 focused `references/*.md` + self-contained stdlib `scripts/validate_test_artifacts.py`), add optional `"tests"` path resolution to `scripts/paddlr_config.py`, and lightly sync companion docs/skills (`sync-docs`, `feature-development`, `paddlr-help`, `rules/AGENTS.md`, `hooks/session-start.py`, `docs/guide/`, `README.md`).

**Tech Stack:** Markdown (Agent Skills open standard), Python 3.10+ standard library (`unittest`, `argparse`, `json`, `pathlib`, `re`).

**Key Decisions:**
- Integrate into `test-driven-development` rather than adding a redundant standalone skill.
- Keep `writing_good_tests.md` at `skills/test-driven-development/writing_good_tests.md` for backward compatibility.
- Place deterministic validator at `skills/test-driven-development/scripts/validate_test_artifacts.py` so it travels inside the skill bundle across all coding agents.
- Lazily create `docs/paddlr/tests/` only when needed; validator returns clean `NOT_INITIALIZED` exit 0 when absent.

**Spec:** [2026-12-24-human-readable-test-artifacts.md](../specs/2026-12-24-human-readable-test-artifacts.md)

## Throughput Checkpoint

- **Blocking first steps:** Extend `scripts/paddlr_config.py` contract (`tests` key) and pin test expectations for config + validator + all 10 scenarios before writing implementation code.
- **Independent workstreams:** (1) `paddlr_config.py` + `validate_test_artifacts.py` Python modules, (2) `skills/test-driven-development/` `SKILL.md` + 6 reference files, (3) lightweight cross-repo sync (`rules/AGENTS.md`, `sync-docs`, `feature-development`, `paddlr-help`, `hooks/session-start.py`, `docs/guide/`, `README.md`).
- **Shared mutable state:** None across workstreams; sequential execution in main thread prevents write contention.
- **Smallest safe decomposition:** 5 sequential verifiable tasks, each verified with `unittest` / repo scripts before advancing.

## Global Constraints

- Zero external runtime dependencies (Python 3.10+ stdlib only).
- Strictly agent-agnostic: zero Claude-only hooks, MCP requirements, or proprietary runtime dependencies.
- Backward-compatible: all 71 existing tests pass unchanged; `setup-paddlr` remains the sole skill omitting `disable-model-invocation: true`; 26 principles count unchanged.
- Do not commit unless explicitly requested (per root `AGENTS.md`).

## Review Focus

- Partial test runs claiming full `PASS` or mismatched Execution Summary counts vs. per-case result rows (pinned in Task 1 & Task 2).
- Fabricated `PASS` rows with missing execution evidence/command output (pinned in Task 1 & Task 2).
- Duplicate `TC-*`, `Run ID`, or `BUG-*` IDs across multiple files under `test-cases/`, `runs/`, and `bugs/` (pinned in Task 1 & Task 2).
- Repositories without `docs/paddlr/tests/` failing unexpectedly (pinned in Task 1 & Task 2: default exit 0 `NOT_INITIALIZED`).
- Secret/credential leakage inside test data or evidence blocks (pinned in Task 1 & Task 2).

---

## Tasks

### Task 1: Add Failing Tests for Config Override, Validator, and 10 Scenarios (TDD RED)

**Files:**
- Modify: `tests/test_paddlr_config.py`
- Create: `tests/test_test_artifacts.py`

**Interfaces:**
- Consumes: `scripts/paddlr_config.py`, `skills/test-driven-development/scripts/validate_test_artifacts.py`, `skills/test-driven-development/SKILL.md`, `skills/test-driven-development/references/*.md`.
- Produces: Failing RED tests covering `"tests"` config resolution, skill structure contracts, and all 10 required scenarios.

- [x] **Step 1.1:** Extend `tests/test_paddlr_config.py` to assert `paths["tests"]` defaults to `docs/paddlr/tests`, cascades under custom `root`, honors explicit `"tests"` override, and rejects escaping/invalid `"tests"` paths.
- [x] **Step 1.2:** Create `tests/test_test_artifacts.py` verifying:
  - Skill layout (`SKILL.md`, `writing_good_tests.md`, 6 `references/*.md`, `scripts/validate_test_artifacts.py`) and required guardrail/workflow contracts.
  - All 10 required validation scenarios against `validate_test_artifacts.py` (CLI and module API), plus secret-leak detection and cross-reference checking.
- [x] **Step 1.3:** Run `python -m unittest tests/test_paddlr_config.py tests/test_test_artifacts.py -v` and confirm behavioral RED failures.

### Task 2: Implement `.paddlr.json` `tests` Support and `validate_test_artifacts.py` (TDD GREEN)

**Files:**
- Modify: `scripts/paddlr_config.py`
- Create: `skills/test-driven-development/scripts/validate_test_artifacts.py`

**Interfaces:**
- Consumes: `.paddlr.json`, target project `docs/paddlr/tests/` tree.
- Produces: `resolve_memory_paths(repo_root)["tests"]` and CLI/module `validate_test_artifacts(repo_root, tests_dir=None, require_exists=False) -> (int, dict)`.

- [x] **Step 2.1:** Add `"tests"` to `ALLOWED_KEYS` and `DEFAULT_RELATIVE_SUBPATHS` in `scripts/paddlr_config.py`.
- [x] **Step 2.2:** Implement `skills/test-driven-development/scripts/validate_test_artifacts.py` with stdlib-only parsing, duplicate ID detection, required-field checks, coverage matrix sync, status/summary/evidence validation, manual vs. automated checks, broken reference checks, secret-pattern scanning, and graceful missing-directory handling.
- [x] **Step 2.3:** Run `python -m unittest tests/test_paddlr_config.py tests/test_test_artifacts.py -v` and confirm config + validator tests turn GREEN.

### Task 3: Extend `test-driven-development` Skill and Author 6 Reference Guides

**Files:**
- Modify: `skills/test-driven-development/SKILL.md`
- Create: `skills/test-driven-development/references/test-case-template.md`
- Create: `skills/test-driven-development/references/test-run-report-template.md`
- Create: `skills/test-driven-development/references/bug-report-template.md`
- Create: `skills/test-driven-development/references/traceability-and-ids.md`
- Create: `skills/test-driven-development/references/artifact-lifecycle-and-evidence.md`
- Create: `skills/test-driven-development/references/examples-and-failure-modes.md`

**Interfaces:**
- Consumes: `skills/test-driven-development/writing_good_tests.md`, `skills/test-driven-development/scripts/validate_test_artifacts.py`.
- Produces: Concise, action-oriented `SKILL.md` with direct relative links to all 6 references, `writing_good_tests.md`, and the validator script.

- [x] **Step 3.1:** Author all six reference files under `skills/test-driven-development/references/`.
- [x] **Step 3.2:** Update `skills/test-driven-development/SKILL.md` integrating Before RED, RED, VERIFY RED, GREEN, VERIFY GREEN, REFACTOR, Regression & Completion, Guardrails, and Progressive Disclosure links while preserving Iron Law and backward-compatible headings.
- [x] **Step 3.3:** Run `python -m unittest tests/test_test_artifacts.py tests/test_core_skills_architecture.py -v` and confirm GREEN.

### Task 4: Sync Companion Skills, Rules, Hooks, and User Documentation

**Files:**
- Modify: `rules/AGENTS.md`
- Modify: `hooks/session-start.py`
- Modify: `skills/sync-docs/SKILL.md`
- Modify: `skills/feature-development/references/completion-checklist.md`
- Modify: `skills/paddlr-help/SKILL.md`
- Modify: `docs/guide/03-specs-plans-adrs.md`
- Modify: `docs/guide/04-autonomy-and-verification.md`
- Modify: `docs/guide/06-customization.md`
- Modify: `README.md`

**Interfaces:**
- Consumes: `skills/test-driven-development/SKILL.md`, `scripts/paddlr_config.py`.
- Produces: Consistent documentation of lazy `docs/paddlr/tests/`, `.paddlr.json` `"tests"` override, `SKIPPED` run status, and doc-sync coverage.

- [x] **Step 4.1:** Apply minimal, consistent updates to `rules/AGENTS.md`, `hooks/session-start.py`, `index.js`, `skills/sync-docs/SKILL.md`, `skills/feature-development/references/completion-checklist.md`, `skills/paddlr-help/SKILL.md`, `docs/guide/03-specs-plans-adrs.md`, `docs/guide/04-autonomy-and-verification.md`, `docs/guide/06-customization.md`, and `README.md`.

### Task 5: Full CI Validation, Diff Audit, and Plan Closure

- [x] **Step 5.1:** Run `python scripts/validate_skills.py --verbose`, `python -m unittest discover -s tests -v`, and `python scripts/check_markdown_links.py`.
- [x] **Step 5.2:** Inspect `git status` and `git diff` for duplication, unnecessary complexity, broken links, or agent-specific coupling; invoke independent review (`code-review` subagent).
- [x] **Step 5.3:** Update this plan's checkboxes, status (`completed`), and `## Verification & Evidence` section with verbatim command output.

---

## Verification & Evidence

- **`python scripts/validate_skills.py --verbose`:** `PASS` — `Total: 58 | Valid: 58 | Invalid: 0` (exit 0)
- **`python -m unittest discover -s tests -v`:** `PASS` — `Ran 86 tests in 12.180s — OK (skipped=1: codex CLI tool not found in PATH)` (exit 0; `claude plugin validate` and `agy plugin validate` both passed)
- **`python scripts/check_markdown_links.py`:** `PASS` — `All Markdown internal links resolve successfully.` (exit 0)
- **`python skills/test-driven-development/scripts/validate_test_artifacts.py --repo-root . --verbose`:** `PASS` — `[NOT_INITIALIZED] No test artifacts directory at C:\Users\User01\thanh-duongt\paddlr\docs\paddlr\tests (lazy creation enabled).` (exit 0)
- **Independent Code Review (`research` subagent):** Round 1 flagged 1 Critical (`_has_recorded_commands` empty/placeholder fence bypass) and 5 Important edge cases; all fixed and pinned with regression tests in `tests/test_test_artifacts.py`; Round 2 verdict: `Approve` (0 Critical, 0 Important, 0 Nit).
