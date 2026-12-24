# Test Execution Run Report Template

Use this template for execution reports under `docs/paddlr/tests/runs/YYYY-MM-DD-NNN.md` (or the `.paddlr.json` `"tests"` override).

**Core rule:** A test run report records **observed behavior** from a real execution. Never mix run results into test case specification files, and never claim `PASS` without executing the tests and recording evidence.

## Collision-Safe Run IDs

- Format: `YYYY-MM-DD-NNN` (e.g., `2026-12-24-001`, `2026-12-24-002`).
- Inspect `docs/paddlr/tests/runs/` before creating a new report and increment `NNN` past the highest existing sequence for that date.
- **Never overwrite an existing run report** from an earlier execution unless explicitly correcting a clerical mistake in that exact run. Append a new run ID instead so history stays auditable.

## Supported Result Statuses

| Status | Meaning | Required Fields in Row |
|---|---|---|
| `PASS` | Test executed against current code and all assertions/checks succeeded. | Non-empty `Actual Result` or `Evidence` + recorded `Commands Executed`. |
| `FAIL` | Test executed and failed due to an application/behavioral defect. | Concrete `Actual Result` describing observed vs. expected + bug/issue ref when tracked. |
| `BLOCKED` | Test could not complete because of environment, dependency, credential, or infrastructure failure (not an application bug and not a valid TDD RED state). | Concrete `Actual Result` describing the blocker + `Blockers & Tests Not Executed` entry. |
| `NOT RUN` | Test is in scope (including unexecuted `Planned` or `Manual` cases or cases skipped by a targeted filter) and was not executed in this run. | Reason recorded in `Actual Result` or `Blockers & Tests Not Executed`. |
| `SKIPPED` | Test was intentionally bypassed by the runner (e.g., platform-specific skip marker or conditional feature flag). | Brief skip justification in `Actual Result`. |

### `Overall Result` Rules

- **`PASS`:** Allowed **only** when `PASS > 0` and `FAIL == 0`, `BLOCKED == 0`, and `NOT RUN == 0`.
- **`FAIL`:** One or more cases reported `FAIL`.
- **`BLOCKED`:** Zero `FAIL`, but one or more cases reported `BLOCKED`.
- **`PARTIAL`:** Zero `FAIL` and zero `BLOCKED`, but one or more in-scope cases remain `NOT RUN` (for example, targeted subset runs or deferred manual verification).
- **`SKIPPED`:** Every in-scope case in the run was `SKIPPED` (zero `PASS`, `FAIL`, `BLOCKED`, or `NOT RUN`).

## Run Report Template

```markdown
# Test Run Report: YYYY-MM-DD-NNN

- **Run ID:** YYYY-MM-DD-NNN
- **Date:** YYYY-MM-DD
- **Environment:** <OS / Runtime version / Local, CI, or Staging>
- **Scope:** <Feature, PR, regression suite, or specific TC IDs>
- **Commit / Build:** `<git short SHA or build ID>`
- **Overall Result:** PASS | FAIL | BLOCKED | PARTIAL | SKIPPED

## Execution Summary

| Metric | Count |
|---|---|
| Total | 0 |
| PASS | 0 |
| FAIL | 0 |
| BLOCKED | 0 |
| NOT RUN | 0 |
| SKIPPED | 0 |

**Commands Executed**
```bash
<exact test command(s) executed>
```

## Test Case Results

| Test Case ID | Title | Status | Actual Result | Evidence | Bug / Issue |
|---|---|---|---|---|---|
| TC-<FEAT>-001 | <Title> | PASS | <Observed output / exit code> | `<artifact path or log ref>` | — |
| TC-<FEAT>-002 | <Title> | FAIL | <Observed failure behavior> | `<artifact path or log ref>` | [BUG-001](../bugs/BUG-001.md) or `#123` |
| TC-<FEAT>-003 | <Title> | NOT RUN | <Why not executed> | — | — |

## Failures & Actual Results

- **TC-<FEAT>-002:** <Concise summary of actual vs. expected output and failing assertion.>

## Evidence References

- `<path in configured test artifact dir, e.g., test-results/run-YYYY-MM-DD-NNN.log>`
- `<e.g., playwright-report/index.html (generated outside docs/paddlr/tests/)>`

## Blockers & Tests Not Executed

- **TC-<FEAT>-003 (NOT RUN):** <What prevented execution and what is needed to run it.>
```
