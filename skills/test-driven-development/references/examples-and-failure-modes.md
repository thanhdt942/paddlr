# Examples & Common Failure Modes

## Example 1: Feature Spec with Automated, Planned & Manual Cases

```markdown
# Test Cases: Authentication

- **Feature / Module:** Authentication (`src/auth`)
- **Related Spec:** `docs/paddlr/specs/2026-12-24-authentication.md`
- **Last Updated:** 2026-12-24

## Coverage Matrix

| ID | Title | Type | Priority | Req / AC | Automation | Code Path | Tags |
|---|---|---|---|---|---|---|---|
| TC-AUTH-001 | Valid login returns session token | unit | P0 | FR-001, AC-001 | Automated | `tests/test_auth.py` | positive |
| TC-AUTH-002 | Expired token rejected past leeway | unit | P0 | FR-002, AC-002 | Automated | `tests/test_auth.py` | negative, regression |
| TC-AUTH-003 | Lockout after 5 failed attempts | integration | P1 | FR-003, AC-003 | Planned | Pending | boundary |
| TC-AUTH-004 | Screen reader announces login error | manual | P1 | NFR-002 | Manual | N/A | manual |
```

- `TC-AUTH-001` and `TC-AUTH-002` are implemented with their IDs embedded in `tests/test_auth.py`.
- `TC-AUTH-003` clearly stays `Planned` (`Pending`) until an executable test is written and verified.
- `TC-AUTH-004` stays `Manual` (`N/A`) and is never marked `PASS` during an automated-only run.

## Example 2: Partial Run with Infrastructure Blocker

When an automated test fails because a local database or identity provider container refused connections, **do not** treat it as a TDD RED state or a product `FAIL`, and **do not** summarize the run as `Overall Result: PASS`:

- Mark `TC-AUTH-001` as `PASS` (with observed output and command).
- Mark `TC-AUTH-003` as `BLOCKED` (with the connection-refused log and external issue `#412`).
- Mark `TC-AUTH-004` as `NOT RUN` (manual verification deferred).
- Set `Overall Result: BLOCKED` (or `PARTIAL` when only `NOT RUN` remains) and match every count in `## Execution Summary` (`Total: 3, PASS: 1, FAIL: 0, BLOCKED: 1, NOT RUN: 1, SKIPPED: 0`).

## Example 3: Bugfix Regression Flow

1. Reproduce the bug (`sre-debugging` or failing command).
2. Add a new regression test case `TC-AUTH-005` (`Tags: regression, negative`) to `docs/paddlr/tests/test-cases/authentication.md` without renumbering `TC-AUTH-001`..`004`.
3. Write the failing automated test containing `TC-AUTH-005` and verify it fails with the exact bug symptom (**VERIFY RED**).
4. Record `BUG-001.md` (or link external issue `#519`) referencing `TC-AUTH-005`.
5. Implement the minimal root-cause fix (**GREEN**) and rerun the suite (**VERIFY GREEN**).
6. Append a new collision-safe run report (`runs/2026-12-24-002.md`) showing `TC-AUTH-005: PASS` and update `BUG-001.md` status to `Verified`.

## Common Failure Modes & Remedies

| Failure Mode | Symptom | Correct Behavior |
|---|---|---|
| **Fabricated PASS** | Marking `PASS` without running commands or leaving `Commands Executed` / `Actual Result` / `Evidence` blank. | Execute the real command, capture output, or mark the case `NOT RUN`. |
| **Partial-run extrapolation** | Running 2 of 6 cases and reporting "All tests pass" or `Overall Result: PASS`. | Record exact `PASS` and `NOT RUN` counts and set `Overall Result: PARTIAL`. |
| **Infra failure as RED or FAIL** | Treating missing dependencies, syntax errors, or refused sockets as valid TDD RED or product bugs. | Record `BLOCKED`, log the environment cause, and fix/escalate the blocker before continuing TDD. |
| **Mixing specs and runs** | Adding `Status: PASS (2026-12-24)` directly inside `test-cases/authentication.md`. | Keep `test-cases/*.md` strictly for expected behavior; put observed outcomes in `runs/YYYY-MM-DD-NNN.md`. |
| **Overwriting run history** | Editing yesterday's `runs/2026-12-24-001.md` with today's results. | Create a new file (`runs/2026-12-24-002.md` or next date's `-001.md`). |
| **Duplicate or recycled IDs** | Reusing a deleted `TC-AUTH-002` for a new feature or renumbering `003` -> `002`. | Mark obsolete cases `Automation Status: Retired` and allocate the next unused sequence ID. |
| **Manual case auto-passed** | Marking `Test Type: manual` as `Automated` or `PASS` after running `pytest`. | Keep `Automation Status: Manual`, mark `NOT RUN` until a human actually executes it, and call it out in the final summary. |
| **Heavyweight docs for trivial edits** | Scaffolding full `docs/paddlr/tests/` for a README typo or import sort. | Follow the sizing policy in [artifact-lifecycle-and-evidence.md](artifact-lifecycle-and-evidence.md) and skip artifacts when no testable behavior changed. |
| **Leaked secrets or binary bloat** | Pasting real JWTs/API keys into `Test Data` or committing PNG screenshots under `docs/paddlr/tests/`. | Use synthetic placeholders; keep screenshots/traces/logs in the project's configured artifact directory and link to them. |
| **Spec weakened to match bug** | Changing `Expected Result` in `test-cases/*.md` to match buggy code instead of fixing the code. | Only update specs when externally observable requirements intentionally change. |
