# Artifact Lifecycle, Sizing & Evidence Policy

## Default Directory Structure

Default human-readable test artifact root: `docs/paddlr/tests/`.

```text
docs/paddlr/tests/
├── README.md                 # Index, local path conventions, evidence dir pointer
├── test-plan.md              # Optional cross-feature test strategy & scope
├── test-matrix.md            # Optional requirement-to-TC traceability rollup
├── test-cases/
│   ├── authentication.md     # One Markdown file per feature/module
│   └── ...
├── runs/
│   └── YYYY-MM-DD-NNN.md     # Immutable per-execution observed results
└── bugs/
    └── BUG-001.md            # Lightweight local bug reports (only if no external tracker)
```

### Separation of Responsibilities

| Artifact Class | Location | Git Tracked? |
|---|---|---|
| Human-readable test specs, run reports, local bugs | `docs/paddlr/tests/` (or `.paddlr.json` `"tests"` override) | Yes (plain Markdown, clean diffs) |
| Executable automated tests | Target project's existing test dirs (`tests/`, `__tests__/`, `*.spec.ts`, etc.) | Yes |
| Large generated evidence (screenshots, videos, traces, raw logs, HTML reports) | Target project's configured artifact dir (`test-results/`, `playwright-report/`, `coverage/`, `artifacts/`) | Typically gitignored; linked by path/URL from run reports |

Never store screenshots, videos, traces, HTML coverage bundles, or large raw logs inside `docs/paddlr/tests/`.

## Backward Compatibility & `.paddlr.json` Overrides

- **Lazy creation:** Existing projects without `docs/paddlr/tests/` continue to work with zero changes. Create `docs/paddlr/tests/` (and only the subdirectories needed) when a workflow first requires human-readable test artifacts.
- **No forced migration:** Never overwrite or auto-migrate existing project test documentation (`docs/qa/`, `docs/testing/`, etc.).
- **Custom path override:** Repositories with an established test-doc location can configure `.paddlr.json` at the repo root (validated by `scripts/paddlr_config.py`):
  ```json
  {
    "tests": "docs/qa"
  }
  ```
  If `"tests"` is omitted, it inherits `<root>/tests` (default `docs/paddlr/tests`). Document any path deviation in `README.md` inside the test artifacts directory or `PROJECT.md`.

## Sizing Policy: When Artifacts Are Required vs. Optional

Match documentation weight to change risk. Never force heavyweight test documentation for trivial non-behavioral edits.

| Change Type | Test Case Spec (`test-cases/`) | Run Report (`runs/`) | Bug Report (`bugs/`) |
|---|---|---|---|
| **Trivial / non-behavioral** (typos, comments, formatting, pure re-exports, static config) | **Skip** | **Skip** | **Skip** |
| **Level 1 localized bug fix or small behavior tweak** (existing feature) | **Lightweight:** Append 1 regression `TC-*` or update the affected `TC-*` if `docs/paddlr/tests/` already covers the feature; skip creating a full folder if absent and unnecessary. | **Optional** (verbatim command output in reply/PR suffices unless partial/blocked/requested). | **Optional** (link external issue if present; local `BUG-NNN.md` only when needed). |
| **Level 2 / Level 3 feature** (multi-scenario, specs/ACs, auth/billing/data integrity, mixed automated + manual checks) | **Required:** Create or incrementally update `test-cases/<feature>.md` (and `README.md` / `test-matrix.md` when multi-feature). | **Required** at verification/completion (and whenever any test is `FAIL`, `BLOCKED`, or `NOT RUN`). | **When defects occur** (external issue link preferred; local `BUG-NNN.md` if no external tracker). |
| **Release / regression pass or manual QA sign-off** | Reuse existing `test-cases/*.md`; add missing gaps incrementally. | **Required** (new collision-safe `YYYY-MM-DD-NNN.md`). | Link every `FAIL` to a local `BUG-NNN.md` or external issue ID. |

## Security & Sensitive Data Policy

Test artifacts are human-readable Markdown committed to Git. Never store:

- Real passwords, API keys, OAuth/JWT tokens, session cookies, or private keys.
- Real customer PII (emails, phone numbers, government IDs, payment details, production dumps).

Always use synthetic placeholders (`alice@example.com`, `synthetic-test-pass`, `<REDACTED>`, `test-expired-token-fixture`).

## Deterministic Validation

Whenever human-readable test artifacts are created or updated, run the bundled zero-dependency validator:

```bash
python skills/test-driven-development/scripts/validate_test_artifacts.py --repo-root .
```

Use `--json` for machine-readable output or `--tests-dir <path>` to target a specific directory. When `docs/paddlr/tests/` does not exist yet, the script exits `0` with `NOT_INITIALIZED` unless `--require-exists` is passed.
