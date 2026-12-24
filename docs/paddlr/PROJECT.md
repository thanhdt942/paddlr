# Project Overview: Paddlr

Paddlr is an engineering discipline framework and skill kit for AI coding agents.

## Stack & Environment
- **Runtime:** Python 3.10+ (Standard Library only, zero external production dependencies)
- **Framework Type:** Markdown-based agent rules, companion skills, and playbooks

## Repository Layout
- `rules/`: Portable agent operating rules distributed to users (`AGENTS.md`, `CLAUDE.md`)
- `skills/`: Reusable agent capabilities (`paddlr-mode`, `feature-development`, `test-driven-development`, etc.)
- `scripts/`: Validation and configuration utilities (`validate_skills.py`, `paddlr_config.py`, `check_markdown_links.py`)
- `docs/guide/`: User-facing handbook and documentation
- `docs/paddlr/`: Developer project memory (`specs/`, `plans/`, `decisions/`, `DECISIONS.md`, `PROJECT.md`)
- `tests/`: Automated unit tests for scripts and skill contracts

## Test & Verification Commands
```bash
python scripts/validate_skills.py --verbose
python -m unittest discover -s tests -v
python scripts/check_markdown_links.py
```
