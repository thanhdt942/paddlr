# Evidence Collection, TDD Artifact Reuse & Failure Diagnosis

Load this guide when capturing UI verification evidence, recording results in `docs/paddlr/tests/`, or diagnosing UI test failures.

---

## 1. Evidence Collection Standards

A UI test may be marked `PASS` **only** after actual execution with observed evidence tied to the current code (`git rev-parse HEAD` or build ID).

### Required Proof Elements

- **Execution metadata:** Date, OS/browser/app version, viewport or window size, environment (local/CI/staging), and commit SHA.
- **Exact command or action sequence:** Verbatim test command (Tiers 1–3) or concise reproducible user steps (Tiers 4–6).
- **Observed outcome:** Concrete assertion output, exit code, visible state transition, and verified side effects (plus console/network error count when browser-based).
- **External visual/trace artifacts:** Store screenshots (action + resulting state, or failure state), traces, videos, console logs, and HTML reports in the project's configured artifact directory (`test-results/`, `playwright-report/`, `artifacts/`, etc.) — **never** place binary blobs or large raw logs inside `docs/paddlr/tests/`.
- **Secret and PII hygiene:** Never include real passwords, tokens, cookies, API keys, or customer PII in screenshots, logs, test data, or run reports. Use synthetic fixtures and `<REDACTED>` placeholders.

---

## 2. Reusing Paddlr TDD Test Artifacts (No Competing Hierarchy)

`ui-testing` reuses `docs/paddlr/tests/` (or the `.paddlr.json` `"tests"` override) owned by `test-driven-development`:

| Artifact | Reuse Rule for UI Verification |
|---|---|
| **`test-cases/<feature>.md`** | Reference existing `TC-{FEATURE}-{SEQUENCE}` IDs (`Test Type: E2E` or `manual`). Add new UI/regression `TC-*` cases incrementally via `test-driven-development` conventions; never create a separate `ui-tests/` doc tree and never duplicate or renumber existing IDs. |
| **`runs/YYYY-MM-DD-NNN.md`** | Allocate the next collision-safe Run ID for each verification pass (never overwrite prior runs). Record `PASS`, `FAIL`, `BLOCKED`, `NOT RUN`, or `SKIPPED` accurately. Follow `test-run-report-template.md` precedence for `Overall Result`: `FAIL` when `FAIL > 0`, `BLOCKED` when `FAIL == 0` and `BLOCKED > 0`, and `PARTIAL` when `FAIL == 0`, `BLOCKED == 0`, and `NOT RUN > 0` (never `PASS` while any in-scope check is `NOT RUN`). For any run containing `PASS` — including approved Tier 4–6 interactive sessions without a CLI test runner — populate `**Commands Executed**` inside `## Execution Summary` with a non-placeholder launch/driver command or concise reproducible interactive action summary (never leave blank or `N/A`) so `validate_test_artifacts.py` accepts the evidence. Record `Pending interactive approval` in `Actual Result` and list deferred cases under `## Blockers & Tests Not Executed`. |
| **`bugs/BUG-NNN.md` or External Tracker** | Link confirmed UI application defects (`FAIL`) to the project's external issue tracker ID/URL, or create a lightweight `bugs/BUG-NNN.md` if no external tracker is used. |
| **Validator** | Whenever `docs/paddlr/tests/` files are created or updated, run `python skills/test-driven-development/scripts/validate_test_artifacts.py --repo-root .` and confirm exit `0`. |

If the repository does not use `docs/paddlr/tests/` (e.g., a Level 1 localized UI tweak), report the exact evidence, commands, and any `NOT RUN`/`BLOCKED` items directly in the canonical task plan (if one exists) and final summary / PR `## Verification` without forcing unnecessary scaffolding.

---

## 3. Failure Taxonomy & Required Handling

Never treat every UI failure identically. Classify the observed failure into one of the 10 categories below before acting:

| # | Failure Class | Diagnostic Signals | Run Status | Required Action |
|---|---|---|---|---|
| 1 | **Application defect** | Wrong rendered state, broken routing, failed validation, uncaught app console error, wrong persisted side effect under valid test steps and data. | `FAIL` | Capture failing screenshot/trace/log, link `BUG-NNN.md` or external issue, diagnose root cause (`sre-debugging` if non-obvious), and fix test-first (`test-driven-development`). **Never weaken assertions.** |
| 2 | **Incorrect or outdated test** | Spec/AC intentionally changed, or test asserts stale copy/behavior contradicted by the approved spec. | `FAIL` (until verified against spec) | Confirm against the spec/AC first. Update the test and `TC-*` spec in place **only** for confirmed intentional behavior changes — never edit tests to match broken implementation code. |
| 3 | **Selector failure** | Element exists visually and behaves properly, but brittle locator (CSS structure, index, stale class) stopped matching. | `FAIL` or `BLOCKED` (tooling) | First verify the control is not actually missing/broken (app defect). If only the locator drifted, replace with a semantic role/label/test-id locator and re-run cleanly. |
| 4 | **Browser failure** | Browser binary crashes, driver/browser version mismatch, GPU/sandbox launch crash, CDP disconnect. | `BLOCKED` | Capture browser version and stderr. Do not count as a valid TDD RED state or app pass. Fix launch flags/environment or report blocker. |
| 5 | **Desktop automation failure** | Target window lost focus, accessibility API unresponsive, locked screen/headless desktop, OS automation bridge crash. | `BLOCKED` | Abort unsafe input immediately, capture exact OS/driver error, and report `BLOCKED`. Never retry blindly on an unfocused desktop. |
| 6 | **Environment failure** | Dev server failed to start, port conflict, backend API/DB unavailable, broken seed/migration, network outage. | `BLOCKED` | Capture server/startup logs. Never treat environment failures as valid TDD RED states. Fix local env or report blocker. |
| 7 | **Missing tools or dependencies** | UI runner, browser binary, driver, or desktop automation dependency is not installed. | `BLOCKED` or `NOT RUN` | Record exact missing tool/dependency and next prerequisite. Do not fabricate `PASS` or force unrequested heavy installs. |
| 8 | **Permission failure** | User has not approved shared-desktop control, host policy denied tool call, or OS denied Accessibility/Screen-Recording permission. | `NOT RUN` (`Pending interactive approval`) or `BLOCKED` (OS/host denied) | Follow the Deferred Verification Protocol in `references/execution-and-approval-policy.md`; never attempt to bypass permissions. |
| 9 | **Invalid test data** | Missing seed fixture, stale mock payload, expired synthetic token, or incompatible schema in test data. | `BLOCKED` | Repair synthetic fixture/seed data (never substitute real user credentials or production PII) and re-run. |
| 10 | **Nondeterministic behavior (flakiness)** | Intermittent pass/fail from race conditions, animation timing, async fetch ordering, or shared mutable test state. | `FAIL` or `BLOCKED` (until isolated) | Capture trace, timestamps, and network/console logs. Isolate whether the race is an app concurrency bug or test synchronization bug; fix the root cause (do not add blind sleeps or weaken assertions). |

---

## 4. Bounded Retries & Debugging Escalation

- **Bounded retries:** At most **1–2 targeted retries** when isolating a suspected transient flake or capturing additional diagnostics (trace, verbose logs, screenshot). Never retry indefinitely.
- **No silent assertion weakening:** Never delete failing assertions, relax expected values, or switch a broken test to `SKIPPED` to obtain green output.
- **Deep investigation handoff:** When the root cause of an application defect, timing race, or cross-layer failure is not immediately clear from the diff and UI trace, invoke **`sre-debugging`** (`skills/sre-debugging/SKILL.md`) for hypothesis-driven root-cause analysis (honoring its 3-Strike Rule: stop and escalate to the user after 3 failed fix attempts).
