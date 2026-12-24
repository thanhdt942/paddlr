# Test Case Specification & Template

Use this template for feature-level test specifications under `docs/paddlr/tests/test-cases/<feature>.md` (or the `.paddlr.json` `"tests"` override).

**Core rule:** A test case specification describes **expected behavior**, never observed run results. Record observed outcomes separately in [test-run-report-template.md](test-run-report-template.md).

## Feature File Template

```markdown
# Test Cases: <Feature Name>

- **Feature / Module:** <Feature or module name (`path/to/module`)>
- **Related Spec:** `docs/paddlr/specs/YYYY-MM-DD-<slug>.md` (or issue/PRD link)
- **Last Updated:** YYYY-MM-DD

## Coverage Matrix

| ID | Title | Type | Priority | Req / AC | Automation | Code Path | Tags |
|---|---|---|---|---|---|---|---|
| TC-<FEAT>-001 | <Short behavioral title> | unit | P0 | FR-001, AC-001 | Automated | `tests/test_<feat>.py` | positive |
| TC-<FEAT>-002 | <Reject invalid input> | unit | P0 | FR-001, AC-002 | Planned | Pending | negative, boundary |
| TC-<FEAT>-003 | <Manual UX or env check> | manual | P1 | NFR-001 | Manual | N/A | manual |

---

### TC-<FEAT>-001: <Short behavioral title>

- **Feature / Module:** <Feature or module name>
- **Test Type:** unit
- **Priority:** P0
- **Requirement / AC:** FR-001, AC-001
- **Automation Status:** Automated
- **Test Code:** `tests/test_<feat>.py::test_tc_<feat>_001_<behavior>`
- **Tags:** positive

**Preconditions**
- <Required system state, fixture, or role before step 1.>

**Test Data**
- `<field>`: `<synthetic, non-sensitive value>`

**Steps & Expected Results**

| Step | Action | Expected Result |
|---|---|---|
| 1 | <Observable user or API action.> | <Concrete, verifiable system response.> |
| 2 | <Follow-up check or state inspection.> | <Expected resulting state.> |

**Postconditions**
- <Resulting durable state, cleanup, or side effects.>
```

## Field Reference

| Field | Allowed Values / Format | Notes |
|---|---|---|
| **ID** | `TC-{FEATURE}-{SEQUENCE}` (e.g., `TC-AUTH-001`) | Unique across the entire repo; never reuse or renumber. See [traceability-and-ids.md](traceability-and-ids.md). |
| **Title** | Behavior-focused phrase | State the scenario and expected outcome, not an internal function name. |
| **Feature / Module** | Module name and/or path | Groups related cases in one feature file. |
| **Test Type** | `unit`, `integration`, `E2E`, `manual` | Choose the lowest layer that proves the behavior cleanly. |
| **Priority** | `P0`, `P1`, `P2` | `P0`: release blocker / core safety; `P1`: primary feature path; `P2`: edge/nice-to-have. |
| **Requirement / AC** | Spec IDs (`FR-001`, `AC-002`) or issue ref | Maps each testable acceptance criterion to one or more cases. |
| **Automation Status** | `Planned`, `Automated`, `Manual`, `Retired` | Distinguishes proposed coverage (`Planned`) from implemented tests (`Automated`) and non-automatable checks (`Manual`). |
| **Test Code** | Repo-relative path (plus optional symbol) | Required when `Automation Status: Automated`. Use `Pending` for `Planned`, `N/A` for `Manual` or `Retired`. |
| **Tags** | Comma-separated lowercase labels | Common categories: `positive`, `negative`, `boundary`, `authorization`, `regression`, `smoke`, `manual`. |

## Scenario Categories

Include only the categories that apply to the feature — do not invent filler cases to tick every box:

- **`positive`:** Core happy paths verifying stated functional requirements.
- **`negative`:** Invalid inputs, malformed payloads, missing resources, and error handling.
- **`boundary`:** Limits, empty sets, zero/max values, timeouts, and rate limits.
- **`authorization`:** Role/permission enforcement, unauthenticated access, tenant isolation.
- **`regression`:** Defects previously observed and pinned so they cannot recur.

## Updating & Retiring Cases

- **Before adding a new case:** Search existing files in `docs/paddlr/tests/test-cases/` and update or extend an existing case unless a distinct behavior requires a new ID.
- **When observable behavior intentionally changes:** Update the existing test case steps/expected results in place while preserving its ID, and keep the Coverage Matrix synchronized.
- **When a requirement is removed:** Set `Automation Status: Retired` and `Test Code: N/A` with a brief retirement note. Never delete and recycle the ID for a different scenario.
- **Never** weaken or rewrite expected results solely to match broken production code.
