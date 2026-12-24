#!/usr/bin/env python3
"""
Paddlr — Deterministic Human-Readable Test Artifact Validator.

Validates human-readable test artifacts stored under `docs/paddlr/tests/`
(or a custom `.paddlr.json` `"tests"` / `"root"` override):
1. Graceful backward compatibility when no test artifacts directory exists yet.
2. Feature test case specs (`test-cases/*.md`): stable `TC-{FEATURE}-{SEQUENCE}` IDs,
   unique IDs across files, coverage matrix alignment, required fields, manual vs.
   automated consistency, and executable test code file existence.
3. Test run reports (`runs/YYYY-MM-DD-NNN.md`): collision-safe unique Run IDs,
   strict status vocabulary (`PASS`, `FAIL`, `BLOCKED`, `NOT RUN`, `SKIPPED`),
   execution summary count accuracy, concrete command evidence for `PASS` results,
   actual results for `FAIL`/`BLOCKED`, and consistent `Overall Result`.
4. Bug reports (`bugs/BUG-NNN.md`): unique Bug IDs, required fields/sections, and TC links.
5. Cross-artifact references and leaked secret-pattern detection.

Zero external dependencies (Python 3.10+ standard library only).
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import sys
from typing import Any, Dict, List, Optional, Tuple

CONFIG_FILENAME = ".paddlr.json"
DEFAULT_ROOT = "docs/paddlr"
DEFAULT_TESTS_SUBPATH = "tests"

TC_ID_RE = re.compile(r"^TC-[A-Z][A-Z0-9]*-\d{3,}$")
TC_HEADING_RE = re.compile(r"^#{2,3}\s+(TC-[^\s:]+)\s*:\s*(.*)$", re.MULTILINE)
RUN_ID_RE = re.compile(r"^\d{4}-\d{2}-\d{2}-\d{3,}$")
BUG_ID_RE = re.compile(r"^BUG-\d{3,}$")
BULLET_FIELD_RE = re.compile(r"^\s*[-*]\s+\*\*([^*:]+?):?\*\*:?\s*(.*)$")
METADATA_BOUNDARY_RE = re.compile(r"^\s*(?:#{2,6}\s+|---+\s*$|\*\*[A-Za-z][^*\n]*\*\*)")

ALLOWED_TEST_TYPES = {"unit", "integration", "e2e", "manual"}
ALLOWED_PRIORITIES = {"p0", "p1", "p2"}
ALLOWED_AUTOMATION_STATUSES = {"planned", "automated", "manual", "retired"}
ALLOWED_RUN_STATUSES = {"PASS", "FAIL", "BLOCKED", "NOT RUN", "SKIPPED"}
ALLOWED_OVERALL_RESULTS = {"PASS", "FAIL", "BLOCKED", "PARTIAL", "SKIPPED"}
ALLOWED_BUG_SEVERITIES = {"critical", "high", "medium", "low"}
ALLOWED_BUG_STATUSES = {"open", "in progress", "fixed", "verified", "closed", "won't fix"}

PLACEHOLDER_VALUES = {
    "",
    "-",
    "--",
    "—",
    "n/a",
    "na",
    "none",
    "tbd",
    "todo",
    "pending",
    "...",
}

SECRET_PATTERNS: Tuple[Tuple[str, re.Pattern[str]], ...] = (
    ("private key block", re.compile(r"-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----")),
    ("AWS access key ID", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("GitHub personal access token", re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,})\b")),
    ("API secret key", re.compile(r"\bsk[-_](?:live|proj)[-_][A-Za-z0-9_-]{16,}\b")),
    (
        "JWT bearer token",
        re.compile(r"\beyJ[A-Za-z0-9_-]{10,}\.eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\b"),
    ),
)


def _is_placeholder(value: str) -> bool:
    cleaned = re.sub(r"^\s*[-*]\s+", "", value.strip())
    cleaned = cleaned.strip("`*_").strip()
    if cleaned.lower() in PLACEHOLDER_VALUES:
        return True
    if re.fullmatch(r"<[^>\n]+>", cleaned):
        return True
    return False


def _resolve_contained_path(repo_root: Path, raw_value: str, key: str) -> Path:
    if not isinstance(raw_value, str) or not raw_value.strip():
        raise ValueError(f".paddlr.json field '{key}' must be a non-empty string.")
    candidate = Path(raw_value)
    if candidate.is_absolute():
        raise ValueError(f".paddlr.json field '{key}' must be a relative path inside the repository.")
    resolved = (repo_root / candidate).resolve()
    try:
        resolved.relative_to(repo_root)
    except ValueError as exc:
        raise ValueError(f".paddlr.json field '{key}' escapes the repository root: {raw_value!r}") from exc
    return resolved


def resolve_tests_dir(repo_root: Path, explicit_tests_dir: Optional[Path] = None) -> Path:
    """Resolve human-readable test artifacts root honoring `.paddlr.json`."""
    base_root = Path(repo_root).resolve()
    if explicit_tests_dir is not None:
        return Path(explicit_tests_dir).resolve()

    config_path = base_root / CONFIG_FILENAME
    if not config_path.is_file():
        return (base_root / DEFAULT_ROOT / DEFAULT_TESTS_SUBPATH).resolve()

    try:
        data = json.loads(config_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid JSON in {config_path}: {exc}") from exc

    if not isinstance(data, dict):
        raise ValueError(f"{config_path} must contain a JSON object.")

    if "tests" in data:
        return _resolve_contained_path(base_root, data["tests"], "tests")

    root_rel = data.get("root", DEFAULT_ROOT)
    resolved_root = _resolve_contained_path(base_root, root_rel, "root")
    return (resolved_root / DEFAULT_TESTS_SUBPATH).resolve()


def _parse_bullet_fields(text: str) -> Dict[str, str]:
    """Parse leading metadata bullet fields before the first subsection or divider."""
    fields: Dict[str, str] = {}
    for line in text.splitlines():
        if METADATA_BOUNDARY_RE.match(line):
            break
        match = BULLET_FIELD_RE.match(line)
        if match:
            key = re.sub(r"\s+", " ", match.group(1).strip().lower())
            val = match.group(2).strip()
            fields.setdefault(key, val)
    return fields


def _extract_markdown_section(text: str, heading_title: str, level: int = 2) -> Optional[str]:
    hashes = "#" * level
    pattern = re.compile(
        rf"^{re.escape(hashes)}\s+{re.escape(heading_title)}\s*$",
        re.IGNORECASE | re.MULTILINE,
    )
    match = pattern.search(text)
    if not match:
        return None
    start = match.end()
    next_heading = re.search(rf"^#{{1,{level}}}\s+", text[start:], re.MULTILINE)
    end = start + next_heading.start() if next_heading else len(text)
    return text[start:end].strip()


def _split_markdown_table_row(row_line: str) -> List[str]:
    """Split a Markdown table row on unescaped pipes outside inline-code spans."""
    trimmed = row_line.strip()
    if trimmed.startswith("|"):
        trimmed = trimmed[1:]
    if trimmed.endswith("|") and not trimmed.endswith(r"\|"):
        trimmed = trimmed[:-1]

    cells: List[str] = []
    buf: List[str] = []
    in_code = False
    i = 0
    n = len(trimmed)
    while i < n:
        ch = trimmed[i]
        if ch == "\\" and i + 1 < n and trimmed[i + 1] == "|":
            buf.append("|")
            i += 2
            continue
        if ch == "`":
            in_code = not in_code
            buf.append(ch)
            i += 1
            continue
        if ch == "|" and not in_code:
            cells.append("".join(buf).strip())
            buf = []
            i += 1
            continue
        buf.append(ch)
        i += 1
    cells.append("".join(buf).strip())
    return cells


def _parse_markdown_table(section_text: str) -> Tuple[List[str], List[List[str]]]:
    lines: List[str] = []
    in_table = False
    for raw_line in section_text.splitlines():
        stripped = raw_line.strip()
        if stripped.startswith("|"):
            lines.append(stripped)
            in_table = True
        elif in_table:
            break
    if len(lines) < 2:
        return [], []

    headers = [h.strip("*` ").lower() for h in _split_markdown_table_row(lines[0])]
    sep_cells = _split_markdown_table_row(lines[1])
    if not sep_cells or not all(re.fullmatch(r":?-{2,}:?", c.replace(" ", "")) for c in sep_cells if c):
        return [], []

    rows: List[List[str]] = []
    for row_line in lines[2:]:
        cells = _split_markdown_table_row(row_line)
        if len(cells) < len(headers):
            cells.extend([""] * (len(headers) - len(cells)))
        rows.append(cells[: len(headers)])
    return headers, rows


def _resolve_test_code_file(
    raw_code_path: str,
    repo_root: Path,
    md_path: Path,
) -> Tuple[Optional[Path], str]:
    """Resolve a Test Code path or Markdown link to a contained file path."""
    cleaned = raw_code_path.strip()
    link_match = re.search(r"\[([^\]]+)\]\(([^)]+)\)", cleaned)
    if link_match:
        target = link_match.group(2).strip()
        if target.startswith(("http://", "https://", "mailto:", "#")):
            return None, target
        target = target.split("::", 1)[0].split("#", 1)[0].strip().replace("\\", "/")
        if not target or Path(target).is_absolute():
            return None, target
        resolved = (md_path.parent / target).resolve()
        return resolved, target

    code_span = re.match(r"^`([^`]+)`", cleaned)
    token = code_span.group(1).strip() if code_span else cleaned.strip("`").strip()
    token = token.split("::", 1)[0].split("#", 1)[0].strip().replace("\\", "/")
    if not token or Path(token).is_absolute():
        return None, token
    resolved = (repo_root / token).resolve()
    return resolved, token


def _scan_secrets(text: str, rel_label: str) -> List[str]:
    errors: List[str] = []
    for label, pattern in SECRET_PATTERNS:
        if pattern.search(text):
            errors.append(
                f"{rel_label}: Possible leaked secret detected ({label}). Redact and use synthetic fixtures."
            )
    return errors


def _strip_fenced_blocks(text: str) -> str:
    return re.sub(r"```.*?```", "", text, flags=re.DOTALL)


def _check_internal_md_links(md_path: Path, text: str, rel_label: str) -> List[str]:
    """Check relative Markdown (.md) links while allowing backticked link labels."""
    errors: List[str] = []
    no_fences = _strip_fenced_blocks(text)
    for line in no_fences.splitlines():
        for match in re.finditer(r"\[([^\]]+)\]\(([^)]+)\)", line):
            # Ignore links that are themselves quoted inside an inline code span: `[a](b.md)`
            prefix = line[: match.start()]
            if prefix.count("`") % 2 == 1:
                continue
            target = match.group(2).strip()
            if target.startswith(("http://", "https://", "mailto:", "#")):
                continue
            clean_target = target.split("#", 1)[0].strip()
            if not clean_target or not clean_target.lower().endswith(".md"):
                continue
            resolved = (md_path.parent / clean_target).resolve()
            if not resolved.exists():
                errors.append(f"{rel_label}: Broken Markdown artifact link '{target}'.")
    return errors


def _extract_matrix_tc_id(cell: str) -> str:
    cleaned = cell.strip()
    link_match = re.match(r"^\[([^\]]+)\]\([^)]+\)$", cleaned)
    if link_match:
        cleaned = link_match.group(1).strip()
    return cleaned.strip("`*_ ").strip()


def _validate_test_cases(
    repo_root: Path,
    tests_dir: Path,
) -> Tuple[Dict[str, str], List[str], List[str]]:
    errors: List[str] = []
    checked_files: List[str] = []
    seen_tc_ids: Dict[str, str] = {}

    tc_dir = tests_dir / "test-cases"
    if not tc_dir.is_dir():
        return seen_tc_ids, errors, checked_files

    for md_path in sorted(tc_dir.glob("*.md")):
        if md_path.name.lower() == "readme.md":
            continue
        rel_label = md_path.relative_to(tests_dir).as_posix()
        checked_files.append(rel_label)
        text = md_path.read_text(encoding="utf-8")

        # 1. Coverage Matrix check
        matrix_section = _extract_markdown_section(text, "Coverage Matrix", level=2)
        matrix_ids: List[str] = []
        if matrix_section is None:
            errors.append(f"{rel_label}: Missing required '## Coverage Matrix' section.")
        else:
            headers, rows = _parse_markdown_table(matrix_section)
            if not headers:
                errors.append(f"{rel_label}: '## Coverage Matrix' must contain a Markdown table.")
            else:
                for row in rows:
                    tc_cell = _extract_matrix_tc_id(row[0])
                    if tc_cell:
                        matrix_ids.append(tc_cell)

        # 2. Individual test case sections
        matches = list(TC_HEADING_RE.finditer(text))
        if not matches:
            errors.append(
                f"{rel_label}: No test case headings found (expected '### TC-{{FEATURE}}-{{SEQUENCE}}: <Title>')."
            )
            continue

        file_tc_ids: List[str] = []
        for idx, match in enumerate(matches):
            tc_id = match.group(1).strip()
            tc_title = match.group(2).strip()
            body_start = match.end()
            body_end = matches[idx + 1].start() if idx + 1 < len(matches) else len(text)
            body = text[body_start:body_end]

            if not TC_ID_RE.match(tc_id):
                errors.append(
                    f"{rel_label}: Invalid test case ID '{tc_id}' (expected TC-{{FEATURE}}-{{SEQUENCE}}, e.g. TC-AUTH-001)."
                )
            if not tc_title:
                errors.append(f"{rel_label}: Test case '{tc_id}' is missing a title.")

            if tc_id in seen_tc_ids:
                errors.append(
                    f"{rel_label}: Duplicate test case ID '{tc_id}' (already defined in {seen_tc_ids[tc_id]})."
                )
            else:
                seen_tc_ids[tc_id] = rel_label
            file_tc_ids.append(tc_id)

            fields = _parse_bullet_fields(body)

            feature_val = fields.get("feature / module") or fields.get("feature") or fields.get("module")
            if not feature_val or _is_placeholder(feature_val):
                errors.append(f"{rel_label} ({tc_id}): Missing required field 'Feature / Module'.")

            test_type = (fields.get("test type") or fields.get("type") or "").strip().lower()
            if test_type not in ALLOWED_TEST_TYPES:
                errors.append(
                    f"{rel_label} ({tc_id}): Invalid or missing 'Test Type' ({test_type!r}); expected one of unit, integration, E2E, manual."
                )

            priority = (fields.get("priority") or "").strip().lower()
            if priority not in ALLOWED_PRIORITIES:
                errors.append(
                    f"{rel_label} ({tc_id}): Invalid or missing 'Priority' ({priority!r}); expected one of P0, P1, P2."
                )

            req_val = (
                fields.get("requirement / ac")
                or fields.get("related requirement")
                or fields.get("requirement")
                or ""
            )
            if not req_val or _is_placeholder(req_val):
                errors.append(f"{rel_label} ({tc_id}): Missing required field 'Requirement / AC'.")

            auto_status = (fields.get("automation status") or "").strip().lower()
            if auto_status not in ALLOWED_AUTOMATION_STATUSES:
                errors.append(
                    f"{rel_label} ({tc_id}): Invalid or missing 'Automation Status' ({auto_status!r}); expected Planned, Automated, Manual, or Retired."
                )

            if test_type == "manual" and auto_status == "automated":
                errors.append(
                    f"{rel_label} ({tc_id}): Manual test case cannot have 'Automation Status: Automated'."
                )

            code_path_raw = fields.get("test code") or fields.get("test code path") or ""
            if auto_status == "automated":
                if _is_placeholder(code_path_raw):
                    errors.append(
                        f"{rel_label} ({tc_id}): Automated test case must provide a non-empty 'Test Code' path."
                    )
                else:
                    resolved_code, display_path = _resolve_test_code_file(code_path_raw, repo_root, md_path)
                    inside_repo = False
                    if resolved_code is not None:
                        try:
                            resolved_code.relative_to(repo_root)
                            inside_repo = True
                        except ValueError:
                            inside_repo = False
                    if resolved_code is None or not inside_repo or not resolved_code.is_file():
                        errors.append(
                            f"{rel_label} ({tc_id}): Referenced 'Test Code' path is not an existing repo-relative file: {display_path!r}."
                        )

            tags_val = fields.get("tags") or ""
            if _is_placeholder(tags_val):
                errors.append(f"{rel_label} ({tc_id}): Missing required field 'Tags'.")

            # Required narrative/table sections (accept optional trailing colon inside bold)
            has_pre = bool(re.search(r"(?:\*\*preconditions:?\*\*|####\s+preconditions\b)", body, re.IGNORECASE))
            has_data = bool(re.search(r"(?:\*\*test data:?\*\*|####\s+test data\b)", body, re.IGNORECASE))
            has_post = bool(re.search(r"(?:\*\*postconditions:?\*\*|####\s+postconditions\b)", body, re.IGNORECASE))
            if not has_pre:
                errors.append(f"{rel_label} ({tc_id}): Missing 'Preconditions' section.")
            if not has_data:
                errors.append(f"{rel_label} ({tc_id}): Missing 'Test Data' section.")
            if not has_post:
                errors.append(f"{rel_label} ({tc_id}): Missing 'Postconditions' section.")

            steps_marker = re.search(
                r"(?:\*\*steps & expected results:?\*\*|####\s+steps & expected results\b)",
                body,
                re.IGNORECASE,
            )
            has_split_steps = bool(
                re.search(r"(?:\*\*steps:?\*\*|####\s+steps\b)", body, re.IGNORECASE)
                and re.search(r"(?:\*\*expected results?:?\*\*|####\s+expected results?\b)", body, re.IGNORECASE)
            )
            if not (steps_marker or has_split_steps):
                errors.append(
                    f"{rel_label} ({tc_id}): Missing 'Steps & Expected Results' section (or separate Steps and Expected Results)."
                )
            elif steps_marker:
                steps_slice = body[steps_marker.end() :]
                _, step_rows = _parse_markdown_table(steps_slice)
                if not step_rows:
                    errors.append(f"{rel_label} ({tc_id}): 'Steps & Expected Results' table has no step rows.")

        # 3. Matrix vs defined IDs alignment
        if matrix_section is not None:
            matrix_set = set(matrix_ids)
            file_set = set(file_tc_ids)
            missing_from_matrix = sorted(file_set - matrix_set)
            extra_in_matrix = sorted(matrix_set - file_set)
            if missing_from_matrix:
                errors.append(
                    f"{rel_label}: Coverage Matrix is missing test case ID(s): {', '.join(missing_from_matrix)}."
                )
            if extra_in_matrix:
                errors.append(
                    f"{rel_label}: Coverage Matrix lists undefined test case ID(s): {', '.join(extra_in_matrix)}."
                )

    return seen_tc_ids, errors, checked_files


def _validate_bugs(
    tests_dir: Path,
    known_tc_ids: Dict[str, str],
) -> Tuple[Dict[str, str], List[str], List[str]]:
    errors: List[str] = []
    checked_files: List[str] = []
    seen_bug_ids: Dict[str, str] = {}

    bugs_dir = tests_dir / "bugs"
    if not bugs_dir.is_dir():
        return seen_bug_ids, errors, checked_files

    for md_path in sorted(bugs_dir.glob("*.md")):
        if md_path.name.lower() == "readme.md":
            continue
        rel_label = md_path.relative_to(tests_dir).as_posix()
        checked_files.append(rel_label)
        text = md_path.read_text(encoding="utf-8")
        stem = md_path.stem

        if not BUG_ID_RE.match(stem):
            errors.append(f"{rel_label}: Invalid bug filename '{md_path.name}' (expected BUG-NNN.md).")

        fields = _parse_bullet_fields(text)
        bug_id = (fields.get("bug id") or "").strip().strip("`")
        if not bug_id or not BUG_ID_RE.match(bug_id):
            errors.append(f"{rel_label}: Missing or invalid 'Bug ID' field ({bug_id!r}).")
        else:
            if bug_id != stem:
                errors.append(f"{rel_label}: 'Bug ID' ({bug_id}) does not match filename '{stem}'.")
            if bug_id in seen_bug_ids:
                errors.append(
                    f"{rel_label}: Duplicate Bug ID '{bug_id}' (already used in {seen_bug_ids[bug_id]})."
                )
            else:
                seen_bug_ids[bug_id] = rel_label

        related_tc = (fields.get("related test case id") or "").strip().strip("`")
        if not related_tc:
            errors.append(f"{rel_label}: Missing required field 'Related Test Case ID' (use N/A if exploratory).")
        elif not _is_placeholder(related_tc) and known_tc_ids:
            for tc_ref in re.findall(r"TC-[A-Z0-9]+-\d+", related_tc):
                if tc_ref not in known_tc_ids:
                    errors.append(f"{rel_label}: Related Test Case ID '{tc_ref}' not found in test-cases/.")

        if _is_placeholder(fields.get("title") or ""):
            errors.append(f"{rel_label}: Missing required field 'Title'.")

        severity = (fields.get("severity") or "").strip().lower()
        if severity not in ALLOWED_BUG_SEVERITIES:
            errors.append(
                f"{rel_label}: Invalid or missing 'Severity' ({severity!r}); expected Critical, High, Medium, or Low."
            )

        if _is_placeholder(fields.get("environment") or ""):
            errors.append(f"{rel_label}: Missing required field 'Environment'.")

        status = (fields.get("status") or "").strip().lower()
        if status not in ALLOWED_BUG_STATUSES:
            errors.append(
                f"{rel_label}: Invalid or missing 'Status' ({status!r}); expected Open, In Progress, Fixed, Verified, Closed, or Won't Fix."
            )

        for section_name in ("Preconditions", "Reproduction Steps", "Expected Result", "Actual Result", "Evidence"):
            sec_body = _extract_markdown_section(text, section_name, level=2)
            if sec_body is None:
                errors.append(f"{rel_label}: Missing required '## {section_name}' section.")
            elif _is_placeholder(sec_body):
                errors.append(f"{rel_label}: Section '## {section_name}' must contain concrete details.")

    return seen_bug_ids, errors, checked_files


def _has_recorded_commands(summary_section: str) -> bool:
    """Return True only when concrete, non-placeholder command evidence is recorded."""
    cmd_marker = re.search(r"\*\*commands executed:?\*\*", summary_section, re.IGNORECASE)
    if cmd_marker is None:
        return False

    tail = summary_section[cmd_marker.end() :]
    # Stop at the next bold heading or Markdown heading if present
    next_block = re.search(r"^(?:#{2,6}\s+|\*\*[A-Za-z][^*\n]*\*\*)", tail, re.MULTILINE)
    if next_block:
        tail = tail[: next_block.start()]

    # 1. Check fenced code blocks inside the Commands Executed block
    fenced_blocks = re.findall(r"```[^\n]*\n(.*?)```", tail, re.DOTALL)
    if fenced_blocks:
        for block in fenced_blocks:
            for raw_line in block.splitlines():
                line = raw_line.strip()
                if not line or line.startswith("#"):
                    continue
                if not _is_placeholder(line):
                    return True
        return False

    # 2. Check non-fence inline/bullet command lines (rejecting fence markers and placeholders)
    for raw_line in tail.splitlines():
        line = raw_line.strip()
        if not line or line.startswith("```"):
            continue
        if line.startswith(":"):
            line = line[1:].strip()
        if line and not _is_placeholder(line):
            return True
    return False


def _find_column_index(headers: List[str], candidates: Tuple[str, ...]) -> Optional[int]:
    """Match column headers by candidate priority (exact match before substring)."""
    for cand in candidates:
        for idx, header in enumerate(headers):
            if header == cand:
                return idx
    for cand in candidates:
        for idx, header in enumerate(headers):
            if cand in header:
                return idx
    return None


def _validate_runs(
    tests_dir: Path,
    known_tc_ids: Dict[str, str],
    known_bug_ids: Dict[str, str],
) -> Tuple[int, List[str], List[str]]:
    errors: List[str] = []
    checked_files: List[str] = []
    seen_run_ids: Dict[str, str] = {}
    run_count = 0

    runs_dir = tests_dir / "runs"
    if not runs_dir.is_dir():
        return 0, errors, checked_files

    for md_path in sorted(runs_dir.glob("*.md")):
        if md_path.name.lower() == "readme.md":
            continue
        run_count += 1
        rel_label = md_path.relative_to(tests_dir).as_posix()
        checked_files.append(rel_label)
        text = md_path.read_text(encoding="utf-8")
        stem = md_path.stem

        if not RUN_ID_RE.match(stem):
            errors.append(
                f"{rel_label}: Invalid run report filename '{md_path.name}' (expected YYYY-MM-DD-NNN.md)."
            )

        fields = _parse_bullet_fields(text)
        run_id = (fields.get("run id") or "").strip().strip("`")
        if not run_id or not RUN_ID_RE.match(run_id):
            errors.append(f"{rel_label}: Missing or invalid 'Run ID' field ({run_id!r}; expected YYYY-MM-DD-NNN).")
        else:
            if run_id != stem:
                errors.append(f"{rel_label}: 'Run ID' ({run_id}) does not match filename '{stem}'.")
            if run_id in seen_run_ids:
                errors.append(
                    f"{rel_label}: Duplicate Run ID '{run_id}' (already used in {seen_run_ids[run_id]})."
                )
            else:
                seen_run_ids[run_id] = rel_label

        for req_field in ("date", "environment", "scope"):
            val = fields.get(req_field) or ""
            if _is_placeholder(val):
                errors.append(f"{rel_label}: Missing required metadata field '{req_field.title()}'.")

        summary_section = _extract_markdown_section(text, "Execution Summary", level=2)
        results_section = _extract_markdown_section(text, "Test Case Results", level=2)

        if summary_section is None:
            errors.append(f"{rel_label}: Missing required '## Execution Summary' section.")
        if results_section is None:
            errors.append(f"{rel_label}: Missing required '## Test Case Results' section.")
            continue

        headers, rows = _parse_markdown_table(results_section)
        if not headers or not rows:
            errors.append(f"{rel_label}: '## Test Case Results' must contain a populated Markdown table.")
            continue

        tc_col = _find_column_index(headers, ("test case id", "tc id", "id"))
        status_col = _find_column_index(headers, ("status", "result"))
        actual_col = _find_column_index(headers, ("actual result", "actual"))
        evidence_col = _find_column_index(headers, ("evidence",))
        bug_col = _find_column_index(headers, ("bug / issue", "bug", "issue"))

        if tc_col is None or status_col is None:
            errors.append(f"{rel_label}: '## Test Case Results' table must include Test Case ID and Status columns.")
            continue

        counts = {"Total": 0, "PASS": 0, "FAIL": 0, "BLOCKED": 0, "NOT RUN": 0, "SKIPPED": 0}
        for row in rows:
            tc_cell = row[tc_col].strip().strip("`")
            raw_status = row[status_col].strip().strip("`*_ ").upper()
            actual_cell = row[actual_col].strip() if actual_col is not None else ""
            evidence_cell = row[evidence_col].strip() if evidence_col is not None else ""
            bug_cell = row[bug_col].strip() if bug_col is not None else ""

            counts["Total"] += 1
            if raw_status not in ALLOWED_RUN_STATUSES:
                errors.append(
                    f"{rel_label} ({tc_cell}): Invalid status '{raw_status}'; expected one of PASS, FAIL, BLOCKED, NOT RUN, SKIPPED."
                )
            else:
                counts[raw_status] += 1

            # Cross-check TC ID exists
            tc_match = re.search(r"TC-[A-Z0-9]+-\d+", tc_cell)
            if tc_match and known_tc_ids and tc_match.group(0) not in known_tc_ids:
                errors.append(
                    f"{rel_label}: Referenced test case ID '{tc_match.group(0)}' does not exist in test-cases/."
                )

            # Check local BUG-NNN references exist (external issue IDs like #412 or URLs are allowed)
            for bug_ref in re.findall(r"\bBUG-\d{3,}\b", bug_cell):
                if bug_ref not in known_bug_ids:
                    errors.append(
                        f"{rel_label} ({tc_cell}): Referenced local bug ID '{bug_ref}' does not exist in bugs/."
                    )

            # Evidence & actual result guardrails
            if raw_status == "PASS":
                if _is_placeholder(actual_cell) and _is_placeholder(evidence_cell):
                    errors.append(
                        f"{rel_label} ({tc_cell}): Status PASS requires observed Actual Result or Evidence reference."
                    )
            elif raw_status in ("FAIL", "BLOCKED"):
                if _is_placeholder(actual_cell):
                    errors.append(
                        f"{rel_label} ({tc_cell}): Status {raw_status} requires a concrete Actual Result explaining the failure or blocker."
                    )

        # Commands / execution evidence check whenever any PASS exists
        if counts["PASS"] > 0 and summary_section is not None:
            if not _has_recorded_commands(summary_section):
                errors.append(
                    f"{rel_label}: Run reports PASS results without recorded execution command evidence in '## Execution Summary'."
                )

        # Verify summary table exists and counts match actual row counts
        if summary_section is not None:
            sum_headers, sum_rows = _parse_markdown_table(summary_section)
            if not sum_headers or not sum_rows:
                errors.append(f"{rel_label}: '## Execution Summary' must include a populated counts table.")
            else:
                reported_counts: Dict[str, int] = {}
                key_map = {
                    "TOTAL": "Total",
                    "PASS": "PASS",
                    "FAIL": "FAIL",
                    "BLOCKED": "BLOCKED",
                    "NOT RUN": "NOT RUN",
                    "SKIPPED": "SKIPPED",
                }
                for srow in sum_rows:
                    if len(srow) >= 2:
                        metric = srow[0].strip().strip("`*_ ").upper()
                        val_str = srow[1].strip().strip("`*_ ")
                        if metric in key_map:
                            if not val_str.isdigit():
                                errors.append(
                                    f"{rel_label}: Execution Summary count for {key_map[metric]} must be a non-negative integer (got {srow[1]!r})."
                                )
                            else:
                                reported_counts[metric] = int(val_str)

                for rep_key, canonical in key_map.items():
                    if rep_key in reported_counts and reported_counts[rep_key] != counts[canonical]:
                        errors.append(
                            f"{rel_label}: Execution Summary count mismatch for {canonical} "
                            f"(reported {reported_counts[rep_key]}, actual {counts[canonical]})."
                        )

        # Validate Overall Result consistency against actual row counts
        if "overall result" in fields:
            overall_raw = fields["overall result"].strip().strip("`*_ ")
            overall = overall_raw.upper()
            if overall not in ALLOWED_OVERALL_RESULTS:
                errors.append(
                    f"{rel_label}: Invalid 'Overall Result' ({overall_raw!r}); expected one of PASS, FAIL, BLOCKED, PARTIAL, SKIPPED."
                )
            elif overall == "PASS":
                if counts["FAIL"] > 0 or counts["BLOCKED"] > 0 or counts["NOT RUN"] > 0 or counts["PASS"] == 0:
                    errors.append(
                        f"{rel_label}: Overall Result cannot be 'PASS' when PASS={counts['PASS']}, "
                        f"FAIL={counts['FAIL']}, BLOCKED={counts['BLOCKED']}, NOT RUN={counts['NOT RUN']}."
                    )
            elif overall == "FAIL":
                if counts["FAIL"] == 0:
                    errors.append(f"{rel_label}: Overall Result 'FAIL' requires at least one FAIL row.")
            elif overall == "BLOCKED":
                if counts["FAIL"] > 0 or counts["BLOCKED"] == 0:
                    errors.append(
                        f"{rel_label}: Overall Result 'BLOCKED' requires FAIL=0 and BLOCKED>0 "
                        f"(got FAIL={counts['FAIL']}, BLOCKED={counts['BLOCKED']})."
                    )
            elif overall == "PARTIAL":
                if counts["FAIL"] > 0 or counts["BLOCKED"] > 0 or counts["NOT RUN"] == 0:
                    errors.append(
                        f"{rel_label}: Overall Result 'PARTIAL' requires FAIL=0, BLOCKED=0, and NOT RUN>0 "
                        f"(got FAIL={counts['FAIL']}, BLOCKED={counts['BLOCKED']}, NOT RUN={counts['NOT RUN']})."
                    )
            elif overall == "SKIPPED":
                if counts["Total"] == 0 or counts["SKIPPED"] != counts["Total"]:
                    errors.append(
                        f"{rel_label}: Overall Result 'SKIPPED' requires all {counts['Total']} row(s) to be SKIPPED (got {counts['SKIPPED']})."
                    )

    return run_count, errors, checked_files


def validate_test_artifacts(
    repo_root: Path,
    tests_dir: Optional[Path] = None,
    require_exists: bool = False,
) -> Tuple[int, Dict[str, Any]]:
    """Validate all human-readable test artifacts under the resolved tests directory."""
    resolved_repo = Path(repo_root).resolve()
    try:
        resolved_tests = resolve_tests_dir(resolved_repo, tests_dir)
    except ValueError as exc:
        return 1, {
            "status": "FAIL",
            "repo_root": str(resolved_repo),
            "tests_dir": None,
            "summary": {"test_cases": 0, "runs": 0, "bugs": 0},
            "checked_files": [],
            "errors": [str(exc)],
            "warnings": [],
        }

    if not resolved_tests.exists():
        if require_exists:
            return 1, {
                "status": "FAIL",
                "repo_root": str(resolved_repo),
                "tests_dir": str(resolved_tests),
                "summary": {"test_cases": 0, "runs": 0, "bugs": 0},
                "checked_files": [],
                "errors": [f"Test artifacts directory does not exist: {resolved_tests}"],
                "warnings": [],
            }
        return 0, {
            "status": "NOT_INITIALIZED",
            "repo_root": str(resolved_repo),
            "tests_dir": str(resolved_tests),
            "summary": {"test_cases": 0, "runs": 0, "bugs": 0},
            "checked_files": [],
            "errors": [],
            "warnings": [],
        }

    if not resolved_tests.is_dir():
        return 1, {
            "status": "FAIL",
            "repo_root": str(resolved_repo),
            "tests_dir": str(resolved_tests),
            "summary": {"test_cases": 0, "runs": 0, "bugs": 0},
            "checked_files": [],
            "errors": [f"Test artifacts path is not a directory: {resolved_tests}"],
            "warnings": [],
        }

    errors: List[str] = []
    warnings: List[str] = []

    # Secret and internal markdown link checks across all *.md under tests_dir
    for md_path in sorted(resolved_tests.rglob("*.md")):
        rel_label = md_path.relative_to(resolved_tests).as_posix()
        text = md_path.read_text(encoding="utf-8")
        errors.extend(_scan_secrets(text, rel_label))
        errors.extend(_check_internal_md_links(md_path, text, rel_label))

    tc_ids, tc_errors, tc_files = _validate_test_cases(resolved_repo, resolved_tests)
    errors.extend(tc_errors)

    bug_ids, bug_errors, bug_files = _validate_bugs(resolved_tests, tc_ids)
    errors.extend(bug_errors)

    run_count, run_errors, run_files = _validate_runs(resolved_tests, tc_ids, bug_ids)
    errors.extend(run_errors)

    status = "PASS" if not errors else "FAIL"
    report: Dict[str, Any] = {
        "status": status,
        "repo_root": str(resolved_repo),
        "tests_dir": str(resolved_tests),
        "summary": {
            "test_cases": len(tc_ids),
            "runs": run_count,
            "bugs": len(bug_ids),
        },
        "checked_files": tc_files + run_files + bug_files,
        "errors": errors,
        "warnings": warnings,
    }
    return (0 if not errors else 1), report


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Paddlr — Validate human-readable test artifacts under docs/paddlr/tests/."
    )
    parser.add_argument(
        "--repo-root",
        type=str,
        default=str(Path.cwd()),
        help="Path to the target repository root (default: current working directory).",
    )
    parser.add_argument(
        "--tests-dir",
        type=str,
        default=None,
        help="Optional explicit path to the test artifacts directory (overrides .paddlr.json).",
    )
    parser.add_argument(
        "--require-exists",
        action="store_true",
        help="Fail with exit code 1 if the test artifacts directory does not exist.",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Emit validation report as JSON.",
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Print each validated artifact file and summary details.",
    )

    args = parser.parse_args()
    tests_dir = Path(args.tests_dir) if args.tests_dir else None
    code, report = validate_test_artifacts(
        Path(args.repo_root),
        tests_dir=tests_dir,
        require_exists=args.require_exists,
    )

    if args.json:
        print(json.dumps(report, indent=2))
        return code

    if report["status"] == "NOT_INITIALIZED":
        print(f"[NOT_INITIALIZED] No test artifacts directory at {report['tests_dir']} (lazy creation enabled).")
        return code

    summary = report["summary"]
    print(f"Validating Paddlr test artifacts in: {report['tests_dir']}")
    print(
        f"Test cases: {summary['test_cases']} | Run reports: {summary['runs']} | Bug reports: {summary['bugs']}"
    )
    if args.verbose and report.get("checked_files"):
        for artifact_file in report["checked_files"]:
            print(f"  checked: {artifact_file}")
    if report["errors"]:
        print(f"[FAIL] Found {len(report['errors'])} error(s):")
        for err in report["errors"]:
            print(f"  - {err}")
    else:
        print("[PASS] All human-readable test artifacts are valid.")
    return code


if __name__ == "__main__":
    sys.exit(main())
