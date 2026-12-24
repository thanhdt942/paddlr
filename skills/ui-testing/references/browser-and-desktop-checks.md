# Browser & Desktop UI Verification Guide

Load this guide when planning or executing live browser or native desktop verification checks, or when a target project lacks UI automation tools.

---

## 1. Browser Automation Guidance

Apply these practices regardless of the underlying runner or driver (existing E2E suite, project framework, headless browser CLI, or isolated browser session):

1. **Verify app readiness first:** Launch via the repository's documented dev/preview command (or reuse a project-local `skills/verify-<app>/` doctor check). Confirm the app is actually usable (routes render, migrations/seed finished), not merely listening on a port.
2. **Isolate state and profile:** Use a dedicated temporary user-data directory, isolated port, and synthetic test accounts. Never reuse personal browser profiles, production sessions, or real credentials.
3. **Prefer semantic locators:** Target accessible roles, labels, visible text, or explicit test attributes (`data-testid`, `aria-label`) rather than brittle CSS chains, XPath indexes, or pixel coordinates.
4. **Wait on observable state:** Wait for DOM readiness, network settlement, visible indicators, or state transitions rather than arbitrary fixed sleeps.
5. **Inspect console and network health:** Capture browser console errors, uncaught page exceptions, and failed HTTP requests (`4xx`/`5xx` where unexpected) alongside visible UI assertions.
6. **Clean teardown without losing proof:** Close only browser instances and dev servers started by this verification run; keep captured screenshots, logs, and traces intact in the configured evidence directory.

---

## 2. Desktop Application Automation Guidance

When verifying native desktop apps (Electron, Qt, WPF, WinUI, Cocoa, GTK, Tauri, etc.):

1. **Prefer Tier 5 before Tier 6:** Use an existing desktop test runner, test mode, virtual display, container, or isolated VM session whenever available before requesting shared-desktop approval.
2. **Scope strictly to the target window:** Verify window title/process identity before issuing input events. Abort immediately if focus shifts unexpectedly to an unrelated window.
3. **Prefer accessibility/UI-automation trees over coordinates:** Drive controls via accessibility names, automation IDs, keyboard shortcuts, and menus before resorting to raw screen coordinates.
4. **Isolate app data:** Launch with a temporary config/profile/working directory so test runs never mutate user settings or personal files.
5. **Restore clean state:** Close dialogs and test processes started by the run; verify exported/saved side effects in the temporary test path.

---

## 3. UI Verification Coverage Matrix

Select only the checks relevant to the changed acceptance criteria and blast radius — do not run unrelated sweeps on localized edits:

| Category | What to Verify on the Real Surface |
|---|---|
| **Functional UI flows** | End-to-end user journeys match acceptance criteria: actions trigger expected UI updates, persisted state survives reload/reopen, and side effects (API calls, files, saved records) match visible feedback. |
| **Navigation & routing** | Links, sidebar/menu navigation, deep links, query params, back/forward history, auth guards/redirects, active state indicators, and empty/404 routes behave cleanly. |
| **Forms & validation** | Valid submission succeeds; required fields, malformed inputs, boundary lengths, and server errors render clear inline feedback without wiping user input; double-submit is prevented; recovery after fixing invalid fields works. |
| **Dialogs, menus & interactive components** | Modals, drawers, popovers, dropdowns, tabs, accordions, tooltips, and context menus open, operate, and dismiss cleanly (click outside, close button, `Escape`), restoring prior focus without stuck overlays. |
| **Responsive behavior** | Verify changed views across applicable viewports (e.g., desktop `1280×800`, tablet `768×1024`, mobile `375×812` — or desktop window min/resized bounds). Check horizontal overflow, clipped controls, overlapping labels, and usable primary actions. |
| **Visual verification** | Confirm layout alignment, visible states (loading, empty, error, disabled, active), readable contrast, intact icons/media, and absence of unintended visual regressions. When pixel-exact baseline equivalence is required, follow `playbooks/visual-parity.md`. |
| **Keyboard & focus behavior** | Full keyboard operability (`Tab` / `Shift+Tab`, `Enter`, `Space`, arrow keys, `Escape`), logical focus order, visible focus indicator, focus trapping inside modal dialogs, focus restoration on close, and zero keyboard traps. |
| **Accessibility-oriented checks** | Meaningful semantic roles, accessible names for inputs and icon-only buttons, coherent heading hierarchy, form error-to-field association, status/error announcement (`role="status"` / `role="alert"` where appropriate), readable text contrast, and usability under zoom/text scaling. |
| **UI regression testing** | Re-run affected existing UI journeys and any bug-fix regression scenario (`TC-*` tagged `regression`) to confirm the defect stays fixed and adjacent UI flows still work. |

---

## 4. Projects Without Browser or Desktop Automation Tools

When a repository has no UI automation framework and the environment provides no browser or desktop driver:

1. **Check first:** Inspect `package.json`, `pyproject.toml`, `Makefile`, CI workflows, and installed binaries (`shell.exec`) to verify no existing runner or headless browser was overlooked.
2. **Run available non-UI verification:** Execute unit tests, component/DOM tests, type checks, linters, and production build checks so non-UI confidence is measured honestly.
3. **Do not install unrequested heavy dependencies** or mandate Playwright/Windows-MCP without user direction.
4. **Report the gap candidly:**
   - Record required live UI checks as `BLOCKED` (missing tool/environment) or `NOT RUN` (awaiting environment/manual check) with the exact missing capability (e.g., `"No browser automation runner or headless browser installed in environment"`).
   - Never claim UI `PASS` based on unit tests, DOM mocks, or a clean build.
   - Surface the exact command or environment prerequisite needed to close the UI verification gap.
