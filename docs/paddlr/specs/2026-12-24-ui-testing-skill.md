# Dedicated `ui-testing` Skill Specification

**Status:** Approved (Level 2 reversible on `dev` — proceeding autonomously per `.paddlr.json`)
**Owner:** thanhdt942
**Last updated:** 2026-12-24
**Related:**
- Orchestration Entry Point: [SKILL.md](../../../skills/paddlr-mode/SKILL.md)
- TDD Skill & Test Artifacts: [SKILL.md](../../../skills/test-driven-development/SKILL.md)
- Feature Development Orchestrator: [SKILL.md](../../../skills/feature-development/SKILL.md)
- Core Contracts: [core-contracts.md](../../../skills/paddlr-mode/references/core-contracts.md)
- Task State Schema: [task-state-schema.md](../../../skills/paddlr-mode/references/task-state-schema.md)

---

## 1. Overview

Add a dedicated `ui-testing` skill (`skills/ui-testing/SKILL.md` plus progressive-disclosure references) that guides Paddlr's Main AI through browser and desktop UI verification, evidence collection, explicit desktop control approval, non-blocking deferred verification, dependency-aware completion, and structured failure diagnosis — working strictly through Paddlr's existing instruction-based orchestration architecture.

---

## 2. Problem & Context

- Paddlr already has strong TDD discipline with traceable human-readable test artifacts (`skills/test-driven-development/`, `docs/paddlr/tests/`), scientific debugging (`skills/sre-debugging/`), project-local verification skill generation (`skills/create-verification-skill/`), and pixel-diff visual parity (`playbooks/visual-parity.md`).
- Paddlr lacks a dedicated, reusable UI verification skill defining:
  - A least-intrusive UI execution hierarchy (automated suite → project framework → headless browser → isolated browser → isolated desktop → shared user desktop).
  - Strict separation between reading a skill and receiving permission to control the user's active mouse, keyboard, browser, or desktop — including candid documentation of instruction-level safeguards vs. host-enforced permissions.
  - Non-blocking deferred verification (`NOT RUN` — `Pending interactive approval`) when desktop approval is unavailable, allowing independent work to proceed and pending checks to batch and resume through existing Paddlr task state and run reports.
  - Dependency-aware completion distinguishing task blockers, workflow blockers, completion/release blockers, and optional UI coverage gaps without weakening Definition of Done or release gates.

---

## 3. Scope

### In Scope
- Create `skills/ui-testing/SKILL.md` conforming to Paddlr's exact single-line YAML frontmatter convention (`name: ui-testing`, single-line `description`, `disable-model-invocation: true`).
- Create three progressive-disclosure reference guides under `skills/ui-testing/references/`:
  1. `execution-and-approval-policy.md` — 6-tier execution hierarchy, desktop control approval policy, instruction-level vs. host-enforced boundary, 9-step deferred verification protocol, deduplication, and dependency-aware completion matrix.
  2. `browser-and-desktop-checks.md` — Practical guidance for browser and desktop automation, functional UI checks, navigation/routing, forms/validation, interactive components, responsive behavior, visual verification, keyboard/focus, accessibility-oriented checks, UI regression testing, and missing-tool fallback.
  3. `evidence-and-failure-diagnosis.md` — Evidence capture standards, reuse of `docs/paddlr/tests/` artifacts (`TC-*`, `runs/YYYY-MM-DD-NNN.md`, `bugs/BUG-NNN.md`, external artifact dirs), 10-category failure taxonomy, bounded retries, and `sre-debugging` escalation.
- Minimally update playbooks and companion skills where UI verification applies (define *when* and *why* to read `skills/ui-testing/SKILL.md` without duplicating procedure):
  - `skills/paddlr-mode/SKILL.md`
  - `skills/paddlr-mode/playbooks/feature.md`
  - `skills/paddlr-mode/playbooks/bug-fix.md`
  - `skills/paddlr-mode/playbooks/visual-parity.md`
  - `skills/paddlr-mode/playbooks/refactoring.md`
  - `skills/paddlr-mode/playbooks/opening-a-pr.md`
  - `skills/paddlr-mode/playbooks/shipping.md`
  - `skills/paddlr-mode/playbooks/pause-safely.md`
  - `skills/paddlr-mode/playbooks/session-pickup.md`
  - `skills/feature-development/SKILL.md`, `references/workflow-decisions.md`, `references/completion-checklist.md`
  - `skills/test-driven-development/SKILL.md`
  - `skills/release-management/SKILL.md`
- Lightly sync discovery and handbook indexes: `skills/paddlr-help/SKILL.md`, `hooks/session-start.py`, `index.js`, `README.md`, `docs/guide/02-paddlr-mode.md`, `docs/guide/04-autonomy-and-verification.md`, and `docs/guide/05-principles-and-skills.md`.
- Add automated contract, playbook-integration, artifact-compatibility, and cross-agent packaging tests in `tests/test_ui_testing_skill.py`.

### Non-goals
- Introducing a programmatic orchestrator, workflow engine, skill dispatcher service, background scheduler, persistent queue database, custom agent runtime, mandatory multi-agent runtime, or new skill discovery mechanism.
- Requiring Playwright, Windows-MCP, or any specific browser/desktop MCP server or framework.
- Creating a separate UI test artifact directory hierarchy competing with `docs/paddlr/tests/` or `docs/paddlr/plans/`.
- Weakening existing Definition of Done, `validate_test_artifacts.py` rules, or release gates.
- Committing changes or bumping plugin release versions (per root `AGENTS.md`).

---

## 4. Requirements

- **FR-001 (Skill Metadata & Explicit Loading):** `skills/ui-testing/SKILL.md` must use single-line YAML frontmatter matching `scripts/validate_skills.py` (`name: ui-testing`, single-line `description`, `disable-model-invocation: true`) and rely strictly on explicit reading via existing playbooks/workflows.
- **FR-002 (Execution Hierarchy & Tool Agnosticism):** Define the 6-level least-intrusive UI execution order (1. existing executable UI tests / project verification harness, 2. existing project test framework, 3. headless browser automation, 4. isolated browser session, 5. isolated desktop environment, 6. shared user desktop with explicit approval) without requiring Playwright, Windows-MCP, or a specific MCP provider.
- **FR-003 (Desktop Control Policy & Guarantee Boundary):** Explicitly separate reading `ui-testing/SKILL.md` from tool execution permission; require explicit user approval (stating why, test cases, scope, non-interference) before controlling the active desktop/mouse/keyboard/personal browser unless a valid host-managed permission already covers the exact scope; document instruction-level safeguards vs. host-enforced permissions candidly.
- **FR-004 (Deferred Verification Without Blocking):** When desktop approval is unavailable, do not execute and do not wait synchronously; record pending cases as `NOT RUN` with reason `Pending interactive approval` in existing task state (`docs/paddlr/plans/`) and/or run reports (`docs/paddlr/tests/runs/YYYY-MM-DD-NNN.md`), continue independent work, batch pending requests, re-evaluate before executing later, prevent duplicate test cases/pending entries across repeated runs, and report unresolved requirements at completion.
- **FR-005 (Dependency-Aware Completion):** Distinguish Task Blocker (continue unrelated tasks), Workflow Blocker (stop and summarize concisely), Completion/Release Blocker (do not claim full verification; optionally report implementation completion separately from verification completion without weakening DoD/release gates), and optional UI verification gaps.
- **FR-006 (TDD & Test Artifact Reuse):** Complement `test-driven-development` (TDD owns specs + RED→GREEN→REFACTOR; `ui-testing` owns UI execution, interactive verification, and UI evidence; verification/completion workflows own release/DoD sufficiency). Reuse `docs/paddlr/tests/` (`TC-*`, `test-cases/`, `runs/YYYY-MM-DD-NNN.md`, `bugs/BUG-NNN.md`, external artifact dirs) and never mark `PASS` without actual execution and observed evidence.
- **FR-007 (Practical UI Scope & 10-Class Failure Diagnosis):** Cover browser and desktop automation, functional UI, visual, responsive, routing/navigation, forms/validation, dialogs/menus/components, keyboard/focus, accessibility-oriented checks, UI regressions, evidence collection, and 10 distinct failure categories with bounded retries, no silent assertion weakening, and `sre-debugging` escalation.
- **FR-008 (Minimal Playbook Integration):** Update only relevant playbooks and companion skills to state *when* and *why* to read `skills/ui-testing/SKILL.md`, keeping execution details strictly inside `skills/ui-testing/`.
- **CON-001 (Cross-Agent Compatibility & CI):** Remain 100% agent-agnostic across Antigravity, Claude Code, OpenCode, Codex, and Cursor; keep `setup-paddlr` as the only auto-invocable skill; keep 26 principles unchanged; pass `validate_skills.py`, `unittest`, and `check_markdown_links.py`.

---

## 5. Acceptance Criteria

- **AC-001:** `skills/ui-testing/SKILL.md` and all three `references/*.md` files exist, contain zero orphan references or broken links, preserve `disable-model-invocation: true`, and pass `python scripts/validate_skills.py --verbose`.
- **AC-002:** Relevant playbooks (`feature.md`, `bug-fix.md`, `visual-parity.md`, `refactoring.md`, `opening-a-pr.md`, `shipping.md`, `pause-safely.md`, `session-pickup.md`) and companion skills (`paddlr-mode`, `feature-development`, `test-driven-development`, `release-management`) point to `skills/ui-testing/SKILL.md` concisely without duplicating UI testing procedures.
- **AC-003:** `tests/test_ui_testing_skill.py` validates skill contracts, playbook integrations, artifact compatibility with `skills/test-driven-development/scripts/validate_test_artifacts.py` (including `PASS`, deferred `NOT RUN` / `Pending interactive approval` with `Overall Result: PARTIAL`, batched pending runs, rejected `PASS` when required UI checks are `NOT RUN`, and duplicate ID prevention), and cross-agent packaging.
- **AC-004:** `python scripts/validate_skills.py --verbose`, `python -m unittest discover -s tests -v`, and `python scripts/check_markdown_links.py` all exit `0`.

---

## 6. Confirmed Technical Decisions & Design Choices

- **Decision 1 (Single-line YAML `description`):** Use single-line `description:` in `skills/ui-testing/SKILL.md` rather than YAML folded block scalar `>`. *Rationale:* `scripts/validate_skills.py` parses frontmatter line-by-line and rejects `description: >` as a 1-character string; all 58 existing Paddlr skills use single-line descriptions.
- **Decision 2 (3 focused references under `skills/ui-testing/references/`):** Group supporting guidance into `execution-and-approval-policy.md`, `browser-and-desktop-checks.md`, and `evidence-and-failure-diagnosis.md`. *Rationale:* Mirrors the 3-reference progressive disclosure pattern of `feature-development` and `sre-debugging`, keeping `SKILL.md` concise without fragmenting into excessive micro-files.
- **Decision 3 (Strict reuse of `docs/paddlr/tests/` and `docs/paddlr/plans/`):** Record deferred `NOT RUN` UI checks and observed UI results in the existing TDD test run reports (`docs/paddlr/tests/runs/YYYY-MM-DD-NNN.md`) and canonical task plans (`docs/paddlr/plans/`), validated by existing `validate_test_artifacts.py`. *Rationale:* Avoids competing artifact hierarchies and guarantees zero new state stores or background services.
