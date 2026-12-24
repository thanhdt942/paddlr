---
name: test-driven-development
description: Implement features, bugfixes, and behavior changes strictly test-first (RED -> GREEN -> REFACTOR) with traceable human-readable test artifacts (test cases, run reports, bug reports) under docs/paddlr/tests/. Use before writing production code or verifying testable behavior.
disable-model-invocation: true
---

# Test-Driven Development (TDD)

Write the test first. Watch it fail for the right behavioral reason. Write the minimal code to make it pass. Refactor. Maintain traceable human-readable test artifacts when testable behavior warrants them.

**Announce at start:** "I'm using the test-driven-development skill to implement this."

## Reference Map (Load Only What You Need)

- **Writing clean automated tests:** [writing_good_tests.md](writing_good_tests.md)
- **Feature test case template & coverage matrix:** [references/test-case-template.md](references/test-case-template.md)
- **Test run report template & statuses:** [references/test-run-report-template.md](references/test-run-report-template.md)
- **Bug report template & external issue linking:** [references/bug-report-template.md](references/bug-report-template.md)
- **Traceability chain & `TC-{FEATURE}-{SEQUENCE}` IDs:** [references/traceability-and-ids.md](references/traceability-and-ids.md)
- **Directory layout, lazy creation, sizing & evidence:** [references/artifact-lifecycle-and-evidence.md](references/artifact-lifecycle-and-evidence.md)
- **Worked examples & common failure modes:** [references/examples-and-failure-modes.md](references/examples-and-failure-modes.md)
- **Deterministic artifact validator:** [scripts/validate_test_artifacts.py](scripts/validate_test_artifacts.py)
- **Browser & desktop UI verification handoff:** Read `skills/ui-testing/SKILL.md` when user-facing UI checks require live browser/desktop execution, approval/deferral handling, or UI evidence collection (reusing the same `TC-*` specs, `runs/YYYY-MM-DD-NNN.md` reports, and `bugs/` artifacts).

## The Iron Law

```
NO PRODUCTION CODE WITHOUT A FAILING TEST FIRST.
```

Human-readable test case documents **complement** executable tests; they never replace them. If you wrote production code before the failing automated test, delete the production code and start over from RED.

**Exceptions (require explicit confirmation from your human partner):**
- Throwaway spikes / prototypes (must be deleted before real implementation)
- Pure configuration, static assets, or generated code
- Trivial wiring with zero logic (e.g., re-exporting symbols)

---

## Artifact Sizing & Lazy Creation

Default test-artifact root is `docs/paddlr/tests/` (overridable via `.paddlr.json` `"tests"`). Projects without `docs/paddlr/tests/` keep working unchanged — create directories lazily only when needed (see [references/artifact-lifecycle-and-evidence.md](references/artifact-lifecycle-and-evidence.md)):

| Change Scope | `test-cases/<feature>.md` | `runs/YYYY-MM-DD-NNN.md` | `bugs/BUG-NNN.md` |
|---|---|---|---|
| **Trivial / non-behavioral** (typo, formatting, static config) | Skip | Skip | Skip |
| **Level 1 small fix / tweak** | Incremental update if feature file exists (or 1 regression `TC-*`) | Optional (verbatim CLI evidence suffices unless partial/blocked) | Optional (prefer external tracker link) |
| **Level 2–3 feature / multi-scenario / manual + automated** | Required (create lazily or update incrementally) | Required at verification & for any `FAIL` / `BLOCKED` / `NOT RUN` | On defect (link external issue if tracker exists) |

Keep executable tests in the repository's existing test directories and large generated evidence (screenshots, videos, traces, logs, HTML reports) in the configured artifact directory outside `docs/paddlr/tests/`.

---

## The Traceable Red – Green – Refactor Cycle

Work in tight, single-behavior iterations. Complete one full cycle before starting the next.

### 0. Before RED — Plan & Trace Coverage

- Read relevant requirements and acceptance criteria (from `docs/paddlr/specs/`, issue, or prompt).
- Inspect existing `docs/paddlr/tests/test-cases/` files before creating new cases; reuse and update incrementally.
- Identify missing `positive`, `negative`, `boundary`, `authorization`, and `regression` coverage (only categories relevant to the feature).
- Create or update only the relevant feature file using [references/test-case-template.md](references/test-case-template.md) and stable `TC-{FEATURE}-{SEQUENCE}` IDs ([references/traceability-and-ids.md](references/traceability-and-ids.md)).
- Map each testable acceptance criterion to one or more test cases and explicitly separate `Planned`, `Automated`, and `Manual` status.

### 1. RED — Write One Failing Automated Test

- Pick **one** concrete test case (`TC-{FEATURE}-{SEQUENCE}`) for the current behavior.
- Write a single executable test following [writing_good_tests.md](writing_good_tests.md) (public API, behavior-centric, hand-derived literals, Arrange–Act–Assert, Real → Fake → Stub → Mock).
- Embed the stable test case ID (e.g., `TC-AUTH-001`) in the automated test title, docstring, or searchable test identifier.

### 2. VERIFY RED — Watch It Fail for the Behavioral Reason

**Mandatory.** Run the test command and inspect actual output.

- Confirm the test **fails** for the intended **behavioral** reason (missing behavior, wrong return value, unthrown error).
- **Never** treat compilation errors, syntax errors, broken imports, missing dependencies, or infrastructure failures as a valid RED state. If infrastructure fails, record `BLOCKED`, capture the error, and fix or report the blocker first.
- If the test passes immediately, you are testing existing behavior or a tautology — fix the test before writing production code.

### 3. GREEN — Write Minimal Production Code

- Write the simplest, smallest production code needed to pass the failing test (YAGNI).
- Never modify assertions or weaken tests merely to make them pass.

### 4. VERIFY GREEN — Prove Execution & Record Results

**Mandatory.** Run the new test **and** the relevant existing suite.

- Confirm the new test and affected existing tests pass with clean output.
- Update the feature file's `Automation Status` to `Automated` and record the `Test Code` path.
- When a run report is required, create a new collision-safe `docs/paddlr/tests/runs/YYYY-MM-DD-NNN.md` using [references/test-run-report-template.md](references/test-run-report-template.md) (never overwrite earlier runs or mix observed results into `test-cases/*.md`).
- Never claim `PASS` without observed execution evidence.

### 5. REFACTOR — Clean Up & Keep Specs Synchronized

Only after GREEN:
- Remove duplication, sharpen naming, and extract focused helpers without adding behavior.
- Rerun affected tests after each refactor step to confirm GREEN.
- Update `test-cases/<feature>.md` **only** when externally observable behavior intentionally changes; never edit specifications to match broken implementation behavior.

### 6. Regression, Reporting & Completion

- Run relevant regression tests and record accurate statuses: `PASS`, `FAIL`, `BLOCKED`, `NOT RUN`, `SKIPPED`.
- When user-facing browser or desktop UI acceptance criteria require live verification, read `skills/ui-testing/SKILL.md` for UI execution methods, interactive approval/deferral (`NOT RUN` — `Pending interactive approval`), and evidence capture; record outcomes in the same `runs/YYYY-MM-DD-NNN.md` and `bugs/` artifacts without duplicating `TC-*` IDs.
- Report unexecuted tests, uncovered acceptance criteria, and required `manual` verifications explicitly — never infer full pass from a partial run.
- Link failures to an external issue tracker ID or a lightweight `docs/paddlr/tests/bugs/BUG-NNN.md` ([references/bug-report-template.md](references/bug-report-template.md)).
- When test artifacts under `docs/paddlr/tests/` were created or modified, run:
  ```bash
  python skills/test-driven-development/scripts/validate_test_artifacts.py --repo-root .
  ```
- Commit small, green, verified increments when committing is requested.

---

## Bugfix Workflow

1. Confirm root cause (`sre-debugging` when non-obvious) and locate existing feature test cases.
2. Add a new regression test case (`TC-{FEATURE}-{SEQUENCE}`, tagged `regression`) without renumbering existing cases; link an external issue ID or create `bugs/BUG-NNN.md` if no tracker owns the defect.
3. Write a failing automated regression test containing that `TC-*` ID and confirm it reproduces the exact bug (**VERIFY RED**).
4. Fix the root cause with minimal production code (**GREEN**) and run the affected regression suite (**VERIFY GREEN**).
5. Record the verification run report (when applicable) and move the bug status to `Verified`.

---

## Non-Negotiable Guardrails

- Never fabricate test execution, evidence, or results; never mark an unexecuted test as `PASS`.
- Never infer that all test cases passed from a partial test run.
- Never silently remove failing tests or weaken assertions.
- Never store real credentials, access tokens, private keys, or sensitive PII in test artifacts.
- Never duplicate an existing test case without a distinct behavioral reason, and never reuse or renumber retired `TC-*` IDs.
- Never treat test case documentation as a substitute for executable automated tests.
- Never force heavyweight test documentation for trivial changes without testable behavior.
- Always reuse existing artifacts incrementally and clearly distinguish verified results from `Planned` or `Manual` coverage.

---

## Verification Checklist

- [ ] Every new behavior or bugfix has a failing automated test written and observed **failing for a behavioral reason** before implementation
- [ ] Minimal production code was written and all executed tests pass with captured output
- [ ] Tests follow [writing_good_tests.md](writing_good_tests.md) and embed stable `TC-{FEATURE}-{SEQUENCE}` IDs when mapped to test specs
- [ ] Feature test specs (`test-cases/`), run reports (`runs/`), and bug links (`bugs/` or external tracker) stay separated, accurate, and free of secrets
- [ ] Partial runs, blockers (`BLOCKED`), skipped (`SKIPPED`), unexecuted (`NOT RUN`), and `manual` checks are reported honestly
- [ ] `validate_test_artifacts.py` passes when test artifacts exist

---

## Common Rationalizations (Stop and Reject These)

| Excuse | Reality |
|---|---|
| "Too simple to test" | Simple code breaks too. A simple behavioral test takes 30 seconds. |
| "I wrote the test case spec, so code tests can wait" | Markdown test cases complement executable tests; they never replace automated verification. |
| "Two unit tests passed, so the feature is PASS" | A partial run proves only what ran. Unexecuted and manual cases must be reported as `NOT RUN`. |
| "The test failed to connect to DB — that's my RED state" | Infrastructure and compile errors are `BLOCKED`, not valid behavioral RED failures. |
| "I'll edit yesterday's run report to save a file" | Overwriting run reports destroys audit history. Always allocate the next `YYYY-MM-DD-NNN` ID. |
| "Deleting my pre-written code is wasteful" | Keeping untested code is sunk-cost fallacy. Rewriting from RED produces cleaner design. |
