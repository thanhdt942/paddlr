# Lightweight Bug Report Template

Use this template under `docs/paddlr/tests/bugs/BUG-NNN.md` (or the `.paddlr.json` `"tests"` override) when tracking defects locally inside the repository.

## External Issue Tracker Policy

**Do not duplicate defects across systems.**

- If the project already tracks bugs in an external tracker (GitHub Issues, Jira, Linear, GitLab Issues, etc.), **link the external issue ID or URL directly** in the test run report's `Bug / Issue` column (for example, `#412`, `PROJ-128`, or `https://github.com/org/repo/issues/412`).
- Create a local `docs/paddlr/tests/bugs/BUG-NNN.md` only when:
  - No external issue tracker is configured or accessible,
  - You need a self-contained reproduction record tied to a branch/PR review, or
  - The team explicitly tracks defects in Git under `docs/paddlr/tests/bugs/`.

## Bug ID Rules

- Format: `BUG-NNN` (3+ digits zero-padded, e.g., `BUG-001`, `BUG-002`).
- Filename must match the Bug ID (`bugs/BUG-001.md`).
- Never reuse or renumber a Bug ID.

## Bug Report Template

```markdown
# BUG-NNN: <Concise defect title>

- **Bug ID:** BUG-NNN
- **Related Test Case ID:** TC-<FEAT>-NNN (or `N/A` if discovered outside existing cases)
- **Title:** <Concise defect title>
- **Severity:** Critical | High | Medium | Low
- **Environment:** <OS / Runtime / Branch or Commit SHA>
- **Status:** Open | In Progress | Fixed | Verified | Closed | Won't Fix

## Preconditions
- <Required state, configuration, or synthetic fixture data before step 1.>

## Reproduction Steps
1. <Exact minimal step 1.>
2. <Exact minimal step 2.>

## Expected Result
- <Expected observable behavior per spec or test case.>

## Actual Result
- <Exact observed behavior, error message, or failing assertion.>

## Evidence
- Run report: [YYYY-MM-DD-NNN.md](../runs/YYYY-MM-DD-NNN.md)
- Logs / traces: `<path in project test artifact dir, e.g., test-results/bug-001.log>`
```

## Severity & Status Definitions

| Field | Values | Guidance |
|---|---|---|
| **Severity** | `Critical`, `High`, `Medium`, `Low` | `Critical`: security/data loss/outage; `High`: core feature broken; `Medium`: degraded path with workaround; `Low`: minor/cosmetic. |
| **Status** | `Open`, `In Progress`, `Fixed`, `Verified`, `Closed`, `Won't Fix` | Move to `Verified` only after a regression test passes in a recorded run (do not close on unverified code edits). |
