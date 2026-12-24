---
name: ui-testing
description: Verify user-facing behavior through browser and desktop automation, collect evidence, and report actual UI verification results. Use when user-facing browser or desktop UI acceptance criteria, visual behavior, or UI regressions require live verification. Do not use for backend-only, CLI-only, or non-behavioral changes.
disable-model-invocation: true
---

# UI Testing

Verify user-facing browser and desktop behavior using the least intrusive method available, enforce explicit approval before active desktop control, defer blocked interactive checks without stalling independent work, and report actual evidence-backed results.

**Explicit loading only:** This skill sets `disable-model-invocation: true`. Read and follow it only when an active playbook or workflow identifies user-facing UI acceptance criteria requiring verification.

## Reference Map (Load Only What You Need)

- **Execution tiers, desktop approval, deferred verification & completion gates:** Read [references/execution-and-approval-policy.md](references/execution-and-approval-policy.md) before requesting active desktop control, deferring unapproved UI checks, resuming pending cases, or classifying blockers.
- **Browser & desktop verification techniques, accessibility, responsive & visual checks:** Read [references/browser-and-desktop-checks.md](references/browser-and-desktop-checks.md) when planning or executing live browser or native desktop checks, or when automation tools are unavailable.
- **Evidence standards, TDD artifact reuse & 10-class failure diagnosis:** Read [references/evidence-and-failure-diagnosis.md](references/evidence-and-failure-diagnosis.md) when recording UI verification evidence, linking `docs/paddlr/tests/` artifacts, or diagnosing failures and flakiness.

## Responsibility Boundaries

| Concern | Owner |
|---|---|
| Test case specs (`TC-*`), executable test lifecycle, RED → GREEN → REFACTOR | `test-driven-development` (`skills/test-driven-development/SKILL.md`) |
| UI execution method selection, interactive browser/desktop verification, approval/deferral handling, UI evidence, UI failure classification | **`ui-testing`** (this skill) |
| Deep root-cause investigation for non-obvious failures | `sre-debugging` (`skills/sre-debugging/SKILL.md`) |
| Pixel-exact baseline diffing | `playbooks/visual-parity.md` |
| Deciding whether evidence satisfies Definition of Done or release gates | Active playbook, `feature-development`, `opening-a-pr.md`, `shipping.md`, `release-management` |

Reuse existing Paddlr artifacts (`docs/paddlr/plans/` for canonical Task State; `docs/paddlr/tests/` or `.paddlr.json` `"tests"` for `test-cases/`, `runs/YYYY-MM-DD-NNN.md`, `bugs/BUG-NNN.md`; project artifact directories outside `docs/paddlr/tests/` for screenshots/traces/logs). Never create a separate UI test artifact hierarchy, queue database, or background service.

---

## Least-Intrusive Execution Order

Always pick the lowest-numbered method capable of verifying the target behavior. Reuse existing project conventions and whatever tools are installed; never require Playwright, Windows-MCP, or a specific MCP provider.

1. **Existing executable UI tests** — repo UI/E2E/component test commands or a project-local `skills/verify-<app>/` harness.
2. **Existing project test framework** — add or run targeted UI tests in the repository's configured UI framework.
3. **Headless browser automation** — run headless browser tooling available in the environment.
4. **Isolated browser session** — dedicated profile, port, and temporary user-data directory separate from the user's personal browser.
5. **Isolated desktop environment** — sandboxed session, container, VM, or virtual display isolated from the user's desktop.
6. **Shared user desktop with explicit approval** — last resort only when no isolated surface can verify the behavior.

---

## Desktop Control Policy

**Reading `skills/ui-testing/SKILL.md` does NOT grant permission to control the user's active desktop.**

Before invoking any tool that controls the user's active mouse, keyboard, personal browser profile, or desktop session:

1. Check whether a valid host-managed permission already authorizes the exact target scope (prefer host-native permission mechanisms whenever available).
2. Otherwise, request explicit user approval stating:
   - Why interactive desktop control is required (and why tiers 1–5 cannot verify the behavior).
   - The specific test case IDs (`TC-*`) or scenarios to run.
   - The exact expected scope (target app, window, URL/route, actions, and duration).
   - Non-interference commitment: avoid touching unrelated applications, user data, or personal browser profiles.
3. **Instruction-level vs. host-enforced boundary:** Markdown instructions are instruction-level behavioral safeguards, not hard security enforcement across all coding agents. Rely on host-enforced permission gates where supported, and never claim this file guarantees hard OS/runtime enforcement.

See [references/execution-and-approval-policy.md](references/execution-and-approval-policy.md) for the approval prompt format and guarantee matrix.

---

## Execution Workflow

1. **Check Scope & Eligibility**
   - If the change is backend-only, CLI-only, or introduces no user-facing browser/desktop UI behavior, mark UI verification `NOT APPLICABLE` and exit without running UI tools.
   - Classify each UI check as **required** (acceptance criterion, bug repro, or regression gate) or **optional** (nice-to-have exploratory/visual polish).
   - Inspect existing UI test suites, `docs/paddlr/tests/test-cases/`, and the canonical plan (`docs/paddlr/plans/`) before creating anything new so repeated runs reuse existing `TC-*` IDs and never create duplicate test cases or duplicate pending entries.

2. **Select Execution Method (Tiers 1 → 6)**
   - Walk the Least-Intrusive Execution Order from 1 to 6.
   - If the project lacks browser or desktop automation tools and cannot run live UI checks, do not invent tool requirements or claim UI `PASS` from unit tests or compilation; record the exact missing capability (`BLOCKED` or `NOT RUN`).

3. **Gate Interactive Approval or Defer Without Blocking**
   - **Core principle:** *Defer interactive verification, not independent implementation.*
   - When Tier 6 (shared user desktop) or unapproved interactive control is required and user approval is unavailable:
     1. Do **not** execute the interactive test.
     2. Do **not** wait synchronously.
     3. Record the pending test case in the existing canonical plan (`docs/paddlr/plans/`) and/or `docs/paddlr/tests/runs/YYYY-MM-DD-NNN.md` (reconciling existing entries in place rather than duplicating them).
     4. Mark execution status as `NOT RUN`.
     5. Record exact reason: `Pending interactive approval`.
     6. Continue independent implementation and testing tasks.
     7. Batch multiple pending interactive verification requests into one consolidated request when practical.
     8. Re-evaluate every pending case before executing once approval returns (confirm code, requirements, and whether automated coverage now satisfies it).
     9. Report unresolved verification requirements explicitly at completion.
   - Never assume the host can resume asynchronously; resume deferred checks on the user's next turn or via `playbooks/session-pickup.md`.

4. **Execute UI Checks & Collect Evidence**
   - Exercise the real user path covering applicable behaviors in [references/browser-and-desktop-checks.md](references/browser-and-desktop-checks.md): functional flows, navigation/routing, forms/validation, dialogs/menus/interactive components, responsive layouts, visual verification, keyboard/focus, accessibility-oriented checks, and UI regression checks.
   - Capture reproducible evidence (exact command/steps, commit SHA, viewport/environment, observed state, and external screenshots/traces/logs stored outside `docs/paddlr/tests/`) with all secrets and PII scrubbed.

5. **Classify Failures & Diagnose**
   - Distinguish the 10 failure classes in [references/evidence-and-failure-diagnosis.md](references/evidence-and-failure-diagnosis.md) (application defect, incorrect/outdated test, selector failure, browser failure, desktop automation failure, environment failure, missing tools/dependencies, permission failure, invalid test data, nondeterministic behavior).
   - Never silently weaken assertions or rewrite expected behavior to match broken implementation code.
   - Bound diagnostic retries (at most 1–2 targeted retries with trace/log capture); never retry indefinitely. Escalate non-obvious root causes to `sre-debugging`.

6. **Record Results & Apply Dependency-Aware Completion**
   - Record observed outcomes in a new collision-safe `docs/paddlr/tests/runs/YYYY-MM-DD-NNN.md` (when `docs/paddlr/tests/` applies) and update the canonical plan (`docs/paddlr/plans/`). Link defects to an external tracker or `docs/paddlr/tests/bugs/BUG-NNN.md`.
   - If `docs/paddlr/tests/` artifacts were created or modified, run:
     ```bash
     python skills/test-driven-development/scripts/validate_test_artifacts.py --repo-root .
     ```
   - Classify remaining pending/failed UI checks using the Dependency-Aware Completion table below.

---

## Dependency-Aware Completion

| Blocker Type | Condition | Required Action |
|---|---|---|
| **Task blocker** | Only a specific task depends on the pending UI result. | Defer that check (`NOT RUN` — `Pending interactive approval`) and continue unrelated implementation and testing tasks. |
| **Workflow blocker** | No independent implementation or non-interactive testing work remains. | Stop and return a concise summary with the batched pending approval request; never wait indefinitely. |
| **Completion / release blocker** | One or more **required** UI verification checks remain `NOT RUN`, `BLOCKED`, or `FAIL`. | Do **not** claim the feature or release is fully verified, and keep canonical plan frontmatter `status` as `paused` or `blocked` (never terminal `completed`). When compatible with Paddlr completion rules, report **Implementation Status** separately from **Verification Status** (e.g., implementation complete; verification incomplete). Never weaken Definition of Done or release gates. |
| **Optional UI coverage gap** | Only **optional** UI checks remain `NOT RUN`. | Report the exact `NOT RUN` coverage gap honestly; do not claim `PASS` for unexecuted checks and do not block unrelated required completion. |

---

## Non-Negotiable Guardrails

- Never claim `PASS` for a UI test without actual execution and observed evidence.
- Never infer UI `PASS` from compilation, type checks, unit tests alone, or a partial run (follow `test-run-report-template.md` precedence: `FAIL` if any `FAIL > 0`, `BLOCKED` if `FAIL == 0` and `BLOCKED > 0`, and `PARTIAL` when `FAIL == 0`, `BLOCKED == 0`, and any in-scope check is `NOT RUN` — never `PASS`).
- Never treat reading `skills/ui-testing/SKILL.md` as authorization to control the user's active desktop.
- Never create a competing UI test artifact directory, queue database, or background scheduler.
- Never silently weaken assertions, skip failing UI checks, or store real credentials/PII in screenshots, logs, or test artifacts.
- Never duplicate existing `TC-*` IDs or pending checklist entries on repeated runs.

## Verification Checklist

- [ ] Scope confirmed (skipped cleanly as `NOT APPLICABLE` for non-UI changes)
- [ ] Least-intrusive execution method selected (tiers 1 → 6, tool-agnostic)
- [ ] Active desktop control gated by host-managed permission or explicit user approval
- [ ] Unapproved interactive checks deferred as `NOT RUN` (`Pending interactive approval`) without blocking independent work
- [ ] Evidence captured outside `docs/paddlr/tests/` and linked from `docs/paddlr/tests/runs/YYYY-MM-DD-NNN.md` (when applicable) with `validate_test_artifacts.py` passing
- [ ] Failures classified accurately without weakening assertions; deep issues escalated to `sre-debugging`
- [ ] Final report distinguishes implementation status from verification status and surfaces every unresolved required or optional UI gap
