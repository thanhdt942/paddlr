# Human-Readable Test Artifacts in TDD Specification

**Status:** Approved (Level 2 reversible — proceeding autonomously per `.paddlr.json` and session override)
**Owner:** thanhdt942
**Last updated:** 2026-12-24
**Related:**
- TDD Skill: [SKILL.md](../../../skills/test-driven-development/SKILL.md)
- Testing Guide: [writing_good_tests.md](../../../skills/test-driven-development/writing_good_tests.md)
- Config Resolver: [paddlr_config.py](../../../scripts/paddlr_config.py)
- Core Contracts: [core-contracts.md](../../../skills/paddlr-mode/references/core-contracts.md)

---

## 1. Overview

Make human-readable test artifacts a first-class capability inside Paddlr's existing `test-driven-development` skill. Maintain end-to-end traceability from requirements and acceptance criteria to feature test case specifications, automated executable tests, test execution run reports, evidence, and bug reports — stored lazily under `docs/paddlr/tests/` (overridable via `.paddlr.json`).

---

## 2. Problem & Context

- `test-driven-development` currently enforces strict RED → GREEN → REFACTOR code testing (`writing_good_tests.md`), but has no structured format for human-readable test cases, test execution run reports, or bug reports.
- Without stable test case IDs (`TC-{FEATURE}-{SEQUENCE}`), teams and agents cannot trace acceptance criteria to automated tests, distinguish planned coverage from automated coverage, track manual test cases, or prevent inflated pass claims on partial runs.
- Creating a separate parallel testing skill would split test design from test execution and duplicate integration points already wired to `test-driven-development` across `feature-development`, `sre-debugging`, and `paddlr-mode` playbooks.

---

## 3. Scope

### In Scope
- Extend `skills/test-driven-development/SKILL.md` with integrated human-readable test artifact lifecycle (Before RED, RED, GREEN, REFACTOR, Regression & Completion) while preserving its existing Iron Law and RED → GREEN → REFACTOR discipline.
- Add six progressive-disclosure reference files under `skills/test-driven-development/references/`:
  1. `test-case-template.md`
  2. `test-run-report-template.md`
  3. `bug-report-template.md`
  4. `traceability-and-ids.md`
  5. `artifact-lifecycle-and-evidence.md`
  6. `examples-and-failure-modes.md`
- Add a standalone, zero-dependency Python 3.10+ validator script at `skills/test-driven-development/scripts/validate_test_artifacts.py` checking required fields, ID formats, duplicate test/run/bug IDs, status validity, summary-count accuracy, evidence presence for `PASS` claims, cross-artifact references, and secret-leak patterns.
- Extend `scripts/paddlr_config.py` with optional `"tests"` path key (default `<root>/tests`, i.e., `docs/paddlr/tests`).
- Concisely sync companion touchpoints: `skills/sync-docs/SKILL.md`, `skills/feature-development/references/completion-checklist.md`, `skills/paddlr-help/SKILL.md`, `rules/AGENTS.md`, `hooks/session-start.py`, `docs/guide/03-specs-plans-adrs.md`, `docs/guide/04-autonomy-and-verification.md`, `docs/guide/06-customization.md`, and `README.md`.
- Add unit tests in `tests/test_paddlr_config.py` and `tests/test_test_artifacts.py` covering deterministic validation and all 10 required realistic scenarios.

### Non-goals
- Creating a separate standalone test-management skill.
- Auto-creating `docs/paddlr/tests/` during onboarding or migrating existing project documentation automatically.
- Moving executable test files or binary evidence (screenshots, videos, traces, HTML reports) into `docs/paddlr/tests/`.
- Adding third-party dependencies, external services, MCP servers, or agent-specific hooks.
- Running `git commit` or bumping plugin versions (per root `AGENTS.md`).

---

## 4. Requirements

- **FR-001 (Artifact Layout & Config Override):** Default human-readable test artifact root is `docs/paddlr/tests/` containing `README.md`, `test-plan.md`, `test-matrix.md`, `test-cases/*.md`, `runs/YYYY-MM-DD-NNN.md`, and `bugs/BUG-NNN.md`. `scripts/paddlr_config.py` must resolve optional `"tests"` override (cascading from `"root"`, strictly contained inside the repo).
- **FR-002 (Test Case Specification):** Provide a feature-level Markdown template with a compact coverage matrix at the top and per-case fields: stable ID (`TC-{FEATURE}-{SEQUENCE}`), title, feature/module, test type (`unit`, `integration`, `E2E`, `manual`), priority (`P0`, `P1`, `P2`), related requirement/AC, automation status + test code path, tags, preconditions, test data, numbered steps, step expected results, and postconditions. Support positive, negative, boundary, authorization, and regression categories without forcing all categories on every feature.
- **FR-003 (Test Execution Reports):** Provide a separate run report template recording observed behavior (never mixed into test case specs) with collision-safe `YYYY-MM-DD-NNN` Run ID, date, environment, scope, commit/build reference, execution summary, per-case results, failure actual results, evidence links, related bug/issue IDs, and blockers/unexecuted cases. Supported statuses: `PASS`, `FAIL`, `BLOCKED`, `NOT RUN`, `SKIPPED`.
- **FR-004 (Bug Reports & External Trackers):** Provide a lightweight `BUG-NNN.md` template (Bug ID, Related Test Case ID, Title, Severity, Environment, Preconditions, Reproduction Steps, Expected Result, Actual Result, Evidence, Status) while supporting external issue tracker links instead of forcing duplicate files.
- **FR-005 (TDD Workflow Integration):** Extend `skills/test-driven-development/SKILL.md` across Before RED, RED, VERIFY RED, GREEN, VERIFY GREEN, REFACTOR, and Regression & Completion without weakening the Iron Law. Require stable TC IDs in automated test identifiers, reject infra/compile errors as valid RED states, distinguish planned vs. automated vs. manual coverage, and synchronize specs only on intentional observable behavior changes.
- **FR-006 (Agent Guardrails & Sizing Policy):** Enforce all non-negotiable guardrails (no fabricated results, no `PASS` without execution evidence, no inferring full pass from partial runs, no silent test removal/weakening, no secrets/PII, no unjustified duplicates, docs never replace executable tests, no heavyweight docs for trivial non-behavioral changes, incremental reuse, verified vs. planned distinction) and explicitly define full vs. lightweight vs. optional run report triggers.
- **FR-007 (Deterministic Validation Script):** Provide `skills/test-driven-development/scripts/validate_test_artifacts.py` (Python 3.10+ stdlib only, self-contained inside the skill directory) that gracefully skips missing `docs/paddlr/tests/` by default, validates required fields, detects duplicate TC/Run/Bug IDs, checks broken internal references, verifies allowed statuses and summary counts, rejects `PASS` claims lacking execution evidence, validates manual vs. automated metadata consistency, and flags leaked secret patterns.
- **CON-001 (Backward Compatibility & Portability):** Preserve `skills/test-driven-development/SKILL.md` invocation name, `disable-model-invocation: true`, and `skills/test-driven-development/writing_good_tests.md` path; keep all instructions 100% agent-agnostic; pass all existing CI checks (`validate_skills.py`, `unittest`, `check_markdown_links.py`).

---

## 5. Acceptance Criteria

- **AC-001:** `skills/test-driven-development/SKILL.md` remains concise, passes `validate_skills.py`, retains all existing TDD Iron Law contracts, and links directly to `writing_good_tests.md`, all six `references/*.md` files, and `scripts/validate_test_artifacts.py`.
- **AC-002:** `scripts/paddlr_config.py` resolves `tests` under `docs/paddlr/tests` by default, cascades custom `root`, honors explicit `tests` override, and rejects escaping/invalid paths.
- **AC-003:** `skills/test-driven-development/scripts/validate_test_artifacts.py` executes cleanly on Windows/macOS/Linux with zero external dependencies and passes automated tests for all 10 required scenarios (new auth feature, partial existing feature, bug-fix regression, infra failure vs app failure, partial run with `NOT RUN`, manual test case, repo without `docs/paddlr/tests/`, repeated runs without duplicate IDs or overwrites, behavior change spec update, and rejected fabricated `PASS` without execution evidence).
- **AC-004:** `python scripts/validate_skills.py --verbose`, `python -m unittest discover -s tests -v`, and `python scripts/check_markdown_links.py` all exit 0.

---

## 6. Confirmed Technical Decisions & Design Choices

- **Decision 1 (Integrate into `test-driven-development`):** Extend the existing TDD skill rather than creating a standalone skill. *Rationale:* Existing playbooks and companion skills already route all testing to `test-driven-development`; co-locating keeps spec, automation, and reporting synchronized without parallel architecture. *Declined:* Standalone `test-management` skill (creates routing overlap and split ownership).
- **Decision 2 (Self-contained validator under `skills/test-driven-development/scripts/`):** Place `validate_test_artifacts.py` inside the skill folder per `skill-anatomy.md` with stdlib-only `.paddlr.json` reading. *Rationale:* Ensures portability even when an agent runtime loads only `./skills` (e.g., Codex `.codex-plugin/plugin.json`). *Declined:* Placing validator only under root `scripts/` (breaks standalone skill distribution).
- **Decision 3 (Preserve `writing_good_tests.md` at skill root):** Keep the existing filename and path untouched while fixing `SKILL.md`'s link to point to `[writing_good_tests.md](writing_good_tests.md)`. *Rationale:* Preserves backward compatibility with existing tests and references.
