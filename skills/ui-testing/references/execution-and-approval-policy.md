# Execution Hierarchy, Desktop Approval, Deferred Verification & Completion Policy

Load this guide before selecting intrusive UI execution tiers, requesting active desktop control, deferring unapproved UI checks, resuming pending verification, or determining completion status.

---

## 1. Least-Intrusive Execution Hierarchy

Evaluate tiers strictly from **1 to 6** and stop at the first tier capable of verifying the user-facing acceptance criterion:

| Tier | Execution Method | Isolation & Side Effects | Approval Requirement | Fallback When Unavailable |
|---|---|---|---|---|
| **1** | **Existing executable UI tests** (repo E2E/component commands or project-local `skills/verify-<app>/` harness) | Uses project's established test runner and fixtures | Standard command execution policy | Move to Tier 2 |
| **2** | **Existing project test framework** (add/run targeted test in repo's existing UI framework) | Runs inside project's existing harness | Standard command execution policy | Move to Tier 3 |
| **3** | **Headless browser automation** (any headless browser CLI/driver available locally) | No visible window, no personal user profile | Standard command execution policy | Move to Tier 4 |
| **4** | **Isolated browser session** (dedicated temp user-data dir, separate port, synthetic fixtures) | Visible window may appear, isolated from personal cookies/history/tabs | Confirm no conflict with user's active session; request approval if it takes desktop focus | Move to Tier 5 |
| **5** | **Isolated desktop environment** (VM, container, virtual display/Xvfb, dedicated test user session) | Fully separated from user's active desktop | Standard sandboxed execution policy | Move to Tier 6 |
| **6** | **Shared user desktop** (controlling the user's active mouse, keyboard, personal browser, or desktop windows) | Direct control over user's live desktop and input devices | **Explicit user approval mandatory** unless a valid host-managed permission already authorizes the exact scope | Defer (`NOT RUN` — `Pending interactive approval`) |

**Tool-agnostic rule:** Never require Playwright, Windows-MCP, or a specific MCP server. Inspect `package.json`, `Makefile`, `pyproject.toml`, CI configs, and `skills/verify-*/` first to reuse what the repository and host environment already provide.

---

## 2. Desktop Control Policy

### Separation of Skill Reading from Tool Execution Permission

- Reading `skills/ui-testing/SKILL.md` provides **instructions only**. It grants zero permission to click, type, focus windows, navigate a personal browser profile, or control OS input devices.
- Prefer host-native permission dialogs, tool allowlists, or scoped session grants whenever the coding agent host provides them.
- Do not proceed with shared-desktop automation if host permission is absent and explicit user approval has not been obtained for the current scope.

### Required Approval Request Content

Before running Tier 6 (or any tool that controls the user's active mouse, keyboard, browser profile, or desktop), present a concise approval request covering all four items:

1. **Why interactive verification is required:** Explain what user-facing behavior cannot be verified via Tiers 1–5.
2. **Relevant test cases:** List exact `TC-{FEATURE}-{SEQUENCE}` IDs (or concrete scenarios if `docs/paddlr/tests/` is not initialized) and whether each is required or optional.
3. **Expected scope of the session:** Name the target application/window/URL, specific actions to perform, and cleanup/stop point.
4. **Non-interference boundary:** Confirm no interaction with unrelated applications, personal browser profiles, user files, or external accounts.

```markdown
### Interactive UI Verification Approval Request
- **Why required:** Native file-picker dialog and OS tray menu cannot run in headless browser mode (Tiers 1–5 unavailable).
- **Test cases (batched):**
  - `TC-EXPORT-003` (Required): Export report via native Save dialog to temp directory `tmp/export-check/`.
  - `TC-TRAY-001` (Optional): Open system tray menu and verify "Pause Sync" label.
- **Expected scope:** Launch local dev build of `<App>`, focus only `<App>` window, save one synthetic file under `tmp/export-check/`, close `<App>`.
- **Non-interference:** Will not interact with unrelated apps, personal browser profiles, or user data outside `tmp/export-check/`.
- **Action needed:** Reply to approve this interactive session (or authorize via host permission prompt).
```

### Instruction-Level Safeguards vs. Host-Enforced Permissions

Never claim that Markdown skill instructions provide hard security enforcement across coding agents. Maintain clear honesty about each layer:

| Guarantee Layer | What It Actually Provides | Limitation |
|---|---|---|
| **Instruction-level safeguards** (`ui-testing/SKILL.md`, `rules/AGENTS.md`) | Guides the AI to pick least-intrusive tiers, request structured approval, defer without blocking, and report honest statuses consistently across all agents. | Advisory to the LLM; relies on model compliance and cannot physically block a tool call on its own. |
| **Host-enforced permissions** (host tool-approval UI, MCP allowlists, OS Accessibility/Screen-Recording permissions, sandbox policies) | Hard runtime or OS enforcement that blocks or gates tool invocation regardless of prompt compliance. | Varies by coding agent host (Antigravity, Claude Code, Cursor, Codex, OpenCode) and user configuration. |

---

## 3. Deferred Verification Without Blocking Independent Work

**Core principle:** *Defer interactive verification, not independent implementation.*

When interactive desktop approval is unavailable (user away, approval declined for now, or non-interactive session):

1. **Do not execute** the interactive UI test.
2. **Do not wait synchronously** or poll/sleep for user input.
3. **Record the pending test case** in existing Paddlr state (no queue database, no background scheduler, no secondary state store).
4. **Mark execution status** as `NOT RUN`.
5. **Record the exact reason** as `Pending interactive approval`.
6. **Continue independent work** — implement unrelated slices, write/run unit, integration, and headless tests, and complete documentation/review steps that do not depend on the pending UI result.
7. **Batch pending interactive verification requests** into one consolidated request instead of interrupting for each test case separately.
8. **Re-evaluate pending cases before execution** when approval later becomes available: verify whether the code changed, whether automated headless coverage now proves the behavior, or whether the requirement changed.
9. **Report unresolved verification requirements** explicitly at completion.

### Where to Record Pending Verification (Zero Competing State Stores)

Reuse existing Paddlr artifacts according to task level:

| Project State | Recording Location | Exact Format |
|---|---|---|
| **`docs/paddlr/tests/` applies** (Level 2–3 features, multi-scenario, or existing `tests/` dir) | New collision-safe run report `docs/paddlr/tests/runs/YYYY-MM-DD-NNN.md` | Row status: `NOT RUN`; `Actual Result`: `Pending interactive approval`; `Overall Result`: `FAIL` if any row is `FAIL`, `BLOCKED` if `FAIL == 0` and any row is `BLOCKED`, or `PARTIAL` when `FAIL == 0`, `BLOCKED == 0`, and `NOT RUN > 0` (never `PASS`); entry in `## Blockers & Tests Not Executed` listing `TC-*` ID, required/optional priority, and approval scope. |
| **Canonical Task Plan exists** (`docs/paddlr/plans/YYYY-MM-DD-<slug>.md` or `.paddlr.json` override) | Frontmatter `status` (`paused` or `blocked`, never `completed`) + unchecked step `- [ ]` + `## Verification & Evidence` | Keep required verification steps unchecked and plan `status` non-terminal (`paused` or `blocked`) while required UI checks remain `NOT RUN`; record pending `TC-*` IDs, reason `Pending interactive approval`, and whether each check is required or optional. |
| **Level 1 task without plan or `docs/paddlr/tests/`** | Final summary / PR `## Verification` | Explicit bullet listing each scenario, `NOT RUN`, `Pending interactive approval`, and whether required or optional. |

### Resuming Deferred Verification & Preventing Duplicates

- **No assumed async host resume:** Do not assume the coding agent host will wake up or resume automatically once a user approves later. Deferred checks resume explicitly on the user's next turn or via `playbooks/session-pickup.md` reading the canonical task plan and latest run report.
- **Deduplication across repeated runs:**
  - Before creating a `TC-*` spec, search `docs/paddlr/tests/test-cases/` and reuse the existing ID.
  - Before recording a pending item in `docs/paddlr/plans/`, update the existing pending item in place (same `TC-*` ID) rather than appending duplicate pending bullets.
  - When executing deferred checks later, create the next collision-safe run report (`runs/YYYY-MM-DD-NNN.md`, incrementing `NNN`) rather than overwriting earlier runs, and check off the corresponding plan item only after observing `PASS`.

---

## 4. Dependency-Aware Completion Rules

Evaluate every remaining pending or failed UI check against task and workflow dependencies:

| Classification | Definition | Required Behavior |
|---|---|---|
| **Task blocker** | Only a specific downstream task depends on the pending UI check; other implementation, unit/integration tests, or docs are independent. | Record the UI check as `NOT RUN` (`Pending interactive approval`) and continue all independent tasks immediately. |
| **Workflow blocker** | All independent work is finished; remaining steps cannot proceed without interactive UI verification. | Keep canonical plan `status` as `paused` or `blocked` (never terminal `completed` per Core Contract 3), stop cleanly, and return a concise summary with the batched approval request and exact next resume step. Never spin or wait indefinitely. |
| **Completion / release blocker** | Required UI verification (`P0`/required acceptance criterion, regression check, or release gate) remains `NOT RUN`, `BLOCKED`, or `FAIL`. | **Do not claim full verification or release readiness**, and keep canonical plan `status` as `paused` or `blocked` (never terminal `completed`, which cannot be reopened for `session-pickup.md`). Report status explicitly as two separate dimensions when compatible with Paddlr completion rules:<br>- **Implementation Status:** Complete (or In Progress) with verbatim non-UI verification results.<br>- **Verification Status:** Incomplete (`PARTIAL` / `BLOCKED` / `FAIL`) listing every unresolved required UI check.<br>Never weaken Definition of Done (`completion-checklist.md`), PR verification (`opening-a-pr.md`), landing (`shipping.md`), or release gates (`release-management`). |
| **Optional UI verification gap** | All required functional and verification checks passed; only explicitly optional UI checks remain `NOT RUN`. | Mark optional checks `NOT RUN` with reason (`Pending interactive approval` or `Optional coverage deferred`). Report the coverage gap honestly without claiming `PASS` and without falsely blocking completion of required scope. |
