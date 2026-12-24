# Traceability & Test Case ID Conventions

Maintain a clear, bidirectional audit trail connecting what was promised to what was tested and observed:

```text
Requirement / AC (FR-001, AC-001)
        │
        ▼
Human-Readable Test Case (TC-AUTH-001 in docs/paddlr/tests/test-cases/authentication.md)
        │
        ▼
Executable Automated Test (tests/test_auth.py::test_tc_auth_001_rejects_expired_token)
        │
        ▼
Test Run Report (docs/paddlr/tests/runs/2026-12-24-001.md)
        │
        ├──► Evidence (test-results/..., outside docs/paddlr/tests/)
        └──► Defect (docs/paddlr/tests/bugs/BUG-001.md or external issue #412)
```

## Test Case ID Format

```text
TC-{FEATURE}-{SEQUENCE}
```

- **`FEATURE`:** Short, uppercase alphanumeric module/feature prefix (`AUTH`, `BILL`, `CHK`, `SYNC`, `A11Y`, `API`). Pick descriptive prefixes consistent across the repo.
- **`SEQUENCE`:** Zero-padded numeric sequence starting at `001` (`001`, `002`, ..., `999`, `1000`).

### ID Stability Rules

1. **Unique across the repository:** Never assign the same `TC-*` ID in two files or two sections.
2. **Never renumber existing cases:** Inserting a new case appends the next unused number for that feature prefix (`TC-AUTH-004`), even if conceptually grouped earlier.
3. **Never reuse a retired ID:** If `TC-AUTH-002` becomes obsolete due to a removed requirement, mark it `Automation Status: Retired` and leave `TC-AUTH-002` permanently retired.
4. **Update in place for behavior changes:** When an existing behavior's rule changes (for example, lockout threshold changes from 5 to 3 attempts), update the existing `TC-*` specification in place while keeping its ID stable.

## Linking Automated Tests to Test Case IDs

Include the stable `TC-{FEATURE}-{SEQUENCE}` ID in the executable test title or another searchable identifier so `grep`/`search.find` maps spec ↔ code instantly:

- **Python (`pytest` / `unittest`):**
  ```python
  def test_tc_auth_001_rejects_expired_session_token():
      """TC-AUTH-001: Reject expired session token."""
  ```
- **JavaScript / TypeScript (Jest / Vitest / Playwright):**
  ```typescript
  test("TC-AUTH-001: rejects expired session token", async () => { ... });
  ```
- **Go (`testing`):**
  ```go
  func TestTC_AUTH_001_RejectsExpiredSessionToken(t *testing.T) { ... }
  ```
- **Other languages:** Include the exact token `TC-AUTH-001` in the test name, display name annotation, or doc comment immediately above the test.

## Optional Rollup Artifacts (`test-plan.md` & `test-matrix.md`)

Create these lazily when a project spans multiple features or release sign-offs (skip for single-feature incremental updates):

### `docs/paddlr/tests/test-plan.md` (Compact Structure)
- Scope & test objectives (what is tested, what is explicitly out of scope)
- Test layers & environments (unit, integration, E2E, manual surfaces)
- Entry / exit criteria and risk areas
- Evidence storage path (outside `docs/paddlr/tests/`)

### `docs/paddlr/tests/test-matrix.md` (Compact Structure)
```markdown
# Test Traceability Matrix

| Requirement / AC | Feature File | Test Case IDs | Automation Status | Latest Run | Notes |
|---|---|---|---|---|---|
| FR-001 / AC-001 | [authentication.md](test-cases/authentication.md) | TC-AUTH-001, TC-AUTH-002 | Automated | [2026-12-24-001.md](runs/2026-12-24-001.md) | — |
| NFR-002 | [accessibility.md](test-cases/accessibility.md) | TC-A11Y-001 | Manual | — | Manual screen-reader check required |
```
