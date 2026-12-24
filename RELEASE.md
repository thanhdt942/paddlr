# Release Configuration

## Release Destinations
- Git Hosting: Confirmed (GitHub: `https://github.com/thanhdt942/paddlr`)
- Release Platform: Confirmed (GitHub Releases via `.github/workflows/release-please.yml`; manual fallback via `.github/workflows/release.yml`)
- Package Registry: Not Applicable
- Deployment Targets: Confirmed (GitHub Pages for `website/` via `.github/workflows/deploy-pages.yml` on pushes touching `website/**` to `dev` or `release`)

## Versioning
- Strategy: Confirmed (Semantic Versioning 2.0.0 — `MAJOR.MINOR.PATCH`)
- Current Version: Confirmed (`1.6.0`, canonical source: `.release-please-manifest.json`)
- Version Sources: Confirmed (`plugin.json`, `package.json`, `.claude-plugin/plugin.json`, `.claude-plugin/marketplace.json`, `.codex-plugin/plugin.json`, `.agents/plugins/marketplace.json`, `.release-please-manifest.json`)
- Format: Confirmed (Manifests: `X.Y.Z`; Git tags: `vX.Y.Z`)
- Pre-release: Not Applicable

## Git Conventions
- Source Branch: Confirmed (`dev`)
- Release Branch: Confirmed (`release` — synced from `dev` via pull request using `--merge`, never edit or push directly)
- Tag Format: Confirmed (`vX.Y.Z`, e.g. `v1.6.0`)
- Release Commit Convention: Confirmed (Conventional Commits 1.0.0; automated Release Please PRs use `chore(dev): release X.Y.Z`)
- Tag Push Rules: Confirmed (Requires explicit authorization before merging Release PRs, pushing tags, syncing `dev` -> `release`, or publishing releases)

## Changelog
- File: Confirmed (`CHANGELOG.md`)
- Format: Confirmed (Keep a Changelog 1.0.0 standard, maintained automatically by Release Please via `.release-please-config.json`)
- Categories: Confirmed (`Added`, `Changed`, `Deprecated`, `Removed`, `Fixed`, `Security`)

## Validation
- Skills Open Standard: `python scripts/validate_skills.py --verbose`
- Unit & Integration Test Suite: `python -m unittest discover -s tests -v`
- Markdown Internal Links: `python scripts/check_markdown_links.py`
- Required Gates: All CI checks (`.github/workflows/ci.yml` across Ubuntu/macOS/Windows × Python 3.10–3.13) and any required UI verification (`skills/ui-testing/SKILL.md`) must pass before release sign-off.

## Release Execution
- Primary Automation Workflow: `.github/workflows/release-please.yml` (runs on push to `dev`, opens/updates Release PR `chore(dev): release X.Y.Z` bumping all 7 manifest files and `CHANGELOG.md`; merging the Release PR into `dev` automatically creates Git tag `vX.Y.Z` and GitHub Release `vX.Y.Z`)
- Release Branch Sync: Open and merge a pull request from `dev` -> `release` (`--merge`) after the GitHub Release is published
- Manual Fallback Workflow: `.github/workflows/release.yml` (triggered via `workflow_dispatch` on `dev` with `version` matching `plugin.json`)
- Required Approvals: Explicit user authorization required before pushing release commits, merging Release PRs, syncing `dev` -> `release`, creating tags, or publishing releases.

## Post-release
- Verification: Confirm Git tag `vX.Y.Z` points to the release commit, verify GitHub Release page (`gh release view vX.Y.Z`), confirm manifest versions match `X.Y.Z`, verify `origin/release` sync, and run smoke validation (`validate_skills.py`, `check_markdown_links.py`).
- Rollback: Manual Git tag/release removal upon explicit user authorization; no auto-rollback.
