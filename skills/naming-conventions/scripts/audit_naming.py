#!/usr/bin/env python3
"""Structural naming auditor and semantic review pre-scanner.

Detects deterministic filesystem/naming defects (stem collisions, feature
barrels, catch-all buckets, language casing mismatches, redundant schema
suffixes) and surfaces high-signal semantic review candidates (_and_ compound
intents, negative booleans, multiline bare id parameters, vague component or
exported suffixes) for human or agent verification.

Supports:
- Local incremental audits via --changed-only (git modified + untracked)
- CI PR diff audits via --base <ref> (git diff against base branch)
- Framework route exemptions (Next.js / Nuxt / SvelteKit)
- Configurable TS casing (--ts-casing auto|kebab|pascal)
- Custom ignores (.namingignore + --ignore)

Zero external dependencies (Python 3.9+ stdlib only).
"""

from __future__ import annotations

import argparse
import fnmatch
import json
import os
import re
import subprocess
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Iterable

DEFAULT_IGNORED_DIRS = frozenset(
    {
        # VCS & IDE
        ".git",
        ".hg",
        ".svn",
        ".idea",
        ".vscode",
        # JS / TS / Frontend build & tooling
        "node_modules",
        ".pnpm-store",
        ".yarn",
        "dist",
        "build",
        "out",
        ".next",
        ".nuxt",
        ".output",
        ".svelte-kit",
        ".astro",
        ".turbo",
        ".vite",
        ".parcel-cache",
        ".cache",
        "coverage",
        "storybook-static",
        ".storybook",
        "playwright-report",
        "test-results",
        "public",
        "static",
        # Rust / Tauri / Wasm
        "target",
        "gen",
        "pkg",
        ".cargo",
        # Python
        "__pycache__",
        ".venv",
        "venv",
        "env",
        ".env",
        ".pytest_cache",
        ".mypy_cache",
        ".ruff_cache",
        ".tox",
        ".nox",
        ".eggs",
        "site-packages",
        "htmlcov",
        "wheels",
        # Vendor / Generated / Migrations / Temp
        "vendor",
        "third_party",
        "third-party",
        "generated",
        "__generated__",
        "migrations",
        "alembic",
        "tmp",
        "temp",
        "logs",
    }
)

IGNORED_DIR_SUFFIXES = (".egg-info",)

KEBAB_DOT_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*(?:\.[a-z0-9]+(?:-[a-z0-9]+)*)*$")
PASCAL_CASE_RE = re.compile(r"^[A-Z][A-Za-z0-9]*$")
SNAKE_CASE_RE = re.compile(r"^[a-z0-9]+(?:_[a-z0-9]+)*$")

CATCHALL_FILE_STEMS = frozenset(
    {"utils", "util", "helpers", "helper", "common", "misc", "shared"}
)
CATCHALL_DIR_NAMES = frozenset({"types", "utils", "common", "helpers", "misc"})
CATCHALL_PREFIXES = ("core-", "base-", "common-", "core_", "base_", "common_")

MULTI_PART_SUFFIXES = (
    ".test.ts",
    ".spec.ts",
    ".test.tsx",
    ".spec.tsx",
    ".stories.ts",
    ".stories.tsx",
    ".e2e.ts",
    ".mock.ts",
    ".config.ts",
    ".config.mts",
    ".config.cts",
    ".d.ts",
    ".d.mts",
    ".d.cts",
)

SOURCE_EXTENSIONS = frozenset({".ts", ".tsx", ".vue", ".rs", ".py"})

ROUTE_DIR_NAMES = frozenset({"pages", "app", "routes"})
FRAMEWORK_ROUTE_FILES = frozenset(
    {
        "page.tsx",
        "page.ts",
        "layout.tsx",
        "layout.ts",
        "route.ts",
        "error.tsx",
        "loading.tsx",
        "not-found.tsx",
        "template.tsx",
        "default.tsx",
        "middleware.ts",
        "_app.tsx",
        "_document.tsx",
        "_error.tsx",
        "_layout.tsx",
        "index.vue",
    }
)

VAGUE_COMPONENT_FILENAME_RE = re.compile(
    r"^[A-Z][A-Za-z0-9]+(?:Card|Box|Widget|Panel|Manager|Detail|Details)$"
)

EXEMPT_DOMAIN_SYMBOLS = frozenset(
    {
        "FormData",
        "ImageData",
        "DnsRecord",
        "MxRecord",
        "TxtRecord",
        "AudioRecord",
        "FileEntry",
        "DirectoryEntry",
    }
)

EXEMPT_NEG_BOOLS = frozenset({"noOp", "noop", "no_op", "noWrap", "noValidate"})

RUST_VIS_RE = r"pub(?:\s*\(\s*(?:crate|super|in\s+[^)]+)\s*\))?"

VAGUE_EXPORT_SUFFIX_RE = re.compile(
    rf"\b(?:export\s+(?:default\s+)?(?:interface|type|class|function|const)|"
    rf"{RUST_VIS_RE}\s+(?:async\s+)?(?:struct|enum|trait|type|fn)|"
    rf"class)\s+"
    r"([A-Za-z_][A-Za-z0-9_]*?(?:Card|Box|Widget|Panel|Manager|Detail|Details|Data|Entry|Record|Info|Summary|Service))\b"
)

COMPOUND_VERB_RE = re.compile(
    rf"\b(?:export\s+(?:async\s+)?function|{RUST_VIS_RE}\s+(?:async\s+)?fn|async\s+def|def)\s+"
    r"([a-z][a-z0-9]*_and_[a-z0-9_]+|[a-z][A-Za-z0-9]*And[A-Z][A-Za-z0-9]*)\b"
)

NEGATIVE_BOOL_RE = re.compile(
    r"\b(isNot[A-Z][A-Za-z0-9]*|is_not_[a-z0-9_]+|"
    r"disable[A-Z][A-Za-z0-9]*|disable_[a-z0-9_]+|"
    r"no[A-Z][A-Za-z0-9]*|hide[A-Z][A-Za-z0-9]*|hide_[a-z0-9_]+|"
    r"skip[A-Z][A-Za-z0-9]*|skip_[a-z0-9_]+|without[A-Z][A-Za-z0-9]*|without_[a-z0-9_]+)"
    r"(?:\s*\??\s*:\s*(?:boolean|bool)\b|\s*=\s*(?:true|false|True|False)\b)"
)

MULTILINE_FUNC_SIGNATURE_RE = re.compile(
    rf"^[ \t]*(?:export\s+(?:async\s+)?function|{RUST_VIS_RE}\s+(?:async\s+)?fn|(?:async\s+)?def)\s+"
    r"([A-Za-z_][A-Za-z0-9_]*)\s*(?:<[^>]*>)?\s*\(([^)]*)\)",
    re.MULTILINE | re.DOTALL,
)

UNTYPED_NUMERIC_FIELD_RE = re.compile(
    r"\b(timeout|delay|ttl|interval|maxSize|max_size|minSize|min_size|latency)"
    r"\s*\??\s*:\s*(?:number|u16|u32|u64|u128|i16|i32|i64|i128|usize|isize|f32|f64|int|float)\b"
)


@dataclass(frozen=True)
class AuditFinding:
    severity: str  # "STRUCTURAL" | "REVIEW"
    rule_id: str
    path: str
    line: int | None
    message: str


def load_ignore_patterns(target: Path, cli_ignores: list[str]) -> list[str]:
    patterns = list(cli_ignores)
    ignore_file = (target if target.is_dir() else target.parent) / ".namingignore"
    if ignore_file.is_file():
        for raw_line in ignore_file.read_text(encoding="utf-8", errors="ignore").splitlines():
            line = raw_line.strip()
            if line and not line.startswith("#"):
                patterns.append(line.rstrip("/"))
    return patterns


def is_ignored_path(name: str, rel_path: str, ignore_patterns: list[str]) -> bool:
    if name in DEFAULT_IGNORED_DIRS or name.endswith(IGNORED_DIR_SUFFIXES):
        return True
    normalized_rel = rel_path.replace(os.sep, "/")
    for pattern in ignore_patterns:
        if (
            fnmatch.fnmatch(name, pattern)
            or fnmatch.fnmatch(normalized_rel, pattern)
            or fnmatch.fnmatch(normalized_rel, f"*/{pattern}")
            or fnmatch.fnmatch(normalized_rel, f"{pattern}/*")
        ):
            return True
    return False


def strip_known_suffix(filename: str) -> tuple[str, str]:
    """Return (base_stem, matched_suffix)."""
    lower = filename.lower()
    for suffix in MULTI_PART_SUFFIXES:
        if lower.endswith(suffix):
            return filename[: -len(suffix)], suffix
    path = Path(filename)
    return path.stem, path.suffix


def is_test_path(rel_path: str, filename: str) -> bool:
    lower_name = filename.lower()
    parts = {part.lower() for part in Path(rel_path).parts}
    if "__tests__" in parts or "tests" in parts or "fixtures" in parts:
        return True
    return (
        lower_name.endswith(
            (
                ".test.ts",
                ".spec.ts",
                ".test.tsx",
                ".spec.tsx",
                ".stories.ts",
                ".stories.tsx",
                ".mock.ts",
            )
        )
        or lower_name.startswith("test_")
        or lower_name.endswith("_test.py")
    )


def is_framework_route_file(rel_path: str, filename: str) -> bool:
    """Return True for Next.js, Nuxt, SvelteKit, or Remix file-based route conventions."""
    if "[" in filename and "]" in filename:
        return True
    if filename.startswith("+"):
        return True
    parts = {part.lower() for part in Path(rel_path).parts[:-1]}
    if parts & ROUTE_DIR_NAMES and filename.lower() in FRAMEWORK_ROUTE_FILES:
        return True
    return False


def is_valid_ts_stem(stem: str, ts_casing: str) -> bool:
    if ts_casing == "kebab":
        return bool(KEBAB_DOT_RE.match(stem))
    if ts_casing == "pascal":
        return bool(PASCAL_CASE_RE.match(stem))
    return bool(KEBAB_DOT_RE.match(stem) or PASCAL_CASE_RE.match(stem))


def has_bare_id_param(param_list: str) -> bool:
    """Detect bare 'id' parameter across single-line or multi-line signatures."""
    cleaned = re.sub(r"//[^\n]*|#[^\n]*", "", param_list)
    cleaned = re.sub(r"\{[^{}]*\}", "", cleaned)
    for raw_param in cleaned.split(","):
        param = " ".join(raw_param.split())
        if not param:
            continue
        if re.match(r"^(?:mut\s+)?id(?:\s*\??\s*:|\s*=|$)", param):
            return True
    return False


def audit_directory_entries(
    root: Path, base: Path, ts_casing: str, ignore_patterns: list[str]
) -> list[AuditFinding]:
    findings: list[AuditFinding] = []
    entries = sorted(root.iterdir(), key=lambda p: p.name.lower())

    dir_stems: dict[str, Path] = {}
    file_stems: dict[str, Path] = {}

    for entry in entries:
        rel = str(entry.relative_to(base))
        if entry.name.startswith(".") or is_ignored_path(entry.name, rel, ignore_patterns):
            continue

        if entry.is_dir():
            lower_name = entry.name.lower()
            dir_stems[lower_name] = entry
            if lower_name in CATCHALL_DIR_NAMES:
                findings.append(
                    AuditFinding(
                        severity="STRUCTURAL",
                        rule_id="catchall-directory",
                        path=rel,
                        line=None,
                        message=(
                            f"Avoid catch-all directory '{entry.name}/'; "
                            "place declarations in their owning domain capability."
                        ),
                    )
                )
            if lower_name.startswith(CATCHALL_PREFIXES):
                findings.append(
                    AuditFinding(
                        severity="REVIEW",
                        rule_id="catchall-prefix",
                        path=rel,
                        line=None,
                        message=(
                            f"Directory '{entry.name}/' uses a generic prefix; "
                            "verify whether a concrete domain boundary name fits better."
                        ),
                    )
                )
        elif entry.is_file():
            stem, ext = strip_known_suffix(entry.name)
            if ext in SOURCE_EXTENSIONS:
                file_stems[stem.lower()] = entry
            findings.extend(audit_filename(entry, stem, ext, rel, ts_casing))

    for stem, file_path in file_stems.items():
        if stem in dir_stems:
            findings.append(
                AuditFinding(
                    severity="STRUCTURAL",
                    rule_id="sibling-stem-collision",
                    path=str(file_path.relative_to(base)),
                    line=None,
                    message=(
                        f"File '{file_path.name}' shares stem '{stem}' with sibling "
                        f"directory '{dir_stems[stem].name}/'. Consolidate into the directory."
                    ),
                )
            )

    return findings


def audit_filename(
    file_path: Path, stem: str, ext: str, rel_path: str, ts_casing: str
) -> list[AuditFinding]:
    findings: list[AuditFinding] = []
    parent_name = file_path.parent.name
    lower_stem = stem.lower()
    normalized_rel = rel_path.replace(os.sep, "/")

    if file_path.name == "index.ts":
        is_package_entry = normalized_rel in ("index.ts", "src/index.ts") or normalized_rel.endswith(
            "/src/index.ts"
        )
        findings.append(
            AuditFinding(
                severity="REVIEW" if is_package_entry else "STRUCTURAL",
                rule_id="no-index-barrel",
                path=rel_path,
                line=None,
                message=(
                    "Verify whether 'index.ts' is an intentional package entry point; otherwise import named owners directly."
                    if is_package_entry
                    else "Avoid feature 'index.ts' barrel files; import named owners directly."
                ),
            )
        )
        return findings

    if lower_stem in CATCHALL_FILE_STEMS and ext in SOURCE_EXTENSIONS:
        in_tests = is_test_path(rel_path, file_path.name)
        findings.append(
            AuditFinding(
                severity="REVIEW" if in_tests else "STRUCTURAL",
                rule_id="catchall-file",
                path=rel_path,
                line=None,
                message=(
                    f"Test helper '{file_path.name}' uses a generic name; consider naming the fixture or domain helper specifically."
                    if in_tests
                    else f"Avoid catch-all filename '{file_path.name}'; name the concrete domain responsibility."
                ),
            )
        )

    if ext in (".ts", ".tsx"):
        if lower_stem.endswith("-database"):
            findings.append(
                AuditFinding(
                    severity="STRUCTURAL",
                    rule_id="forbidden-ts-suffix",
                    path=rel_path,
                    line=None,
                    message=(
                        f"Frontend file '{file_path.name}' uses '-database'; "
                        "frontend layers should not imply direct database authority."
                    ),
                )
            )
        elif lower_stem.endswith("-types") or lower_stem.endswith("-service"):
            findings.append(
                AuditFinding(
                    severity="REVIEW",
                    rule_id="discouraged-ts-suffix",
                    path=rel_path,
                    line=None,
                    message=(
                        f"Filename '{file_path.name}' ends with '-types' or '-service'; "
                        "verify it is a real domain noun (like 'object-types') rather than a generic dump."
                    ),
                )
            )

    if parent_name == "schema" and (
        lower_stem.endswith("-schema") or lower_stem.endswith("_schema")
    ):
        findings.append(
            AuditFinding(
                severity="STRUCTURAL",
                rule_id="redundant-schema-suffix",
                path=rel_path,
                line=None,
                message=(
                    f"Do not repeat '-schema'/'_schema' inside 'schema/' ({file_path.name})."
                ),
            )
        )

    if lower_stem.startswith(CATCHALL_PREFIXES) and ext in SOURCE_EXTENSIONS:
        findings.append(
            AuditFinding(
                severity="REVIEW",
                rule_id="catchall-prefix",
                path=rel_path,
                line=None,
                message=(
                    f"Filename '{file_path.name}' uses a generic prefix; "
                    "verify whether a concrete boundary name applies."
                ),
            )
        )

    if not is_framework_route_file(rel_path, file_path.name):
        if ext == ".vue" and not PASCAL_CASE_RE.match(stem):
            findings.append(
                AuditFinding(
                    severity="STRUCTURAL",
                    rule_id="vue-casing",
                    path=rel_path,
                    line=None,
                    message=f"Vue SFC '{file_path.name}' should use PascalCase.vue.",
                )
            )
        elif ext == ".ts" and not is_valid_ts_stem(stem, ts_casing):
            expected = {
                "auto": "kebab-case (or PascalCase for single-type/entity files)",
                "kebab": "kebab-case",
                "pascal": "PascalCase",
            }[ts_casing]
            findings.append(
                AuditFinding(
                    severity="STRUCTURAL",
                    rule_id="ts-casing",
                    path=rel_path,
                    line=None,
                    message=f"TypeScript file '{file_path.name}' should use {expected}.",
                )
            )
        elif ext == ".tsx" and not (
            PASCAL_CASE_RE.match(stem) or KEBAB_DOT_RE.match(stem)
        ):
            findings.append(
                AuditFinding(
                    severity="STRUCTURAL",
                    rule_id="tsx-casing",
                    path=rel_path,
                    line=None,
                    message=(
                        f"TSX file '{file_path.name}' should use PascalCase.tsx "
                        "(components) or kebab-case.tsx (hooks/helpers)."
                    ),
                )
            )
        elif ext in (".rs", ".py") and not (
            SNAKE_CASE_RE.match(stem)
            or (
                ext == ".py"
                and stem in ("__init__", "__main__", "__version__", "conftest")
            )
        ):
            findings.append(
                AuditFinding(
                    severity="STRUCTURAL",
                    rule_id="snake-casing",
                    path=rel_path,
                    line=None,
                    message=f"Module '{file_path.name}' should use snake_case.",
                )
            )

    if ext in (".vue", ".tsx") and VAGUE_COMPONENT_FILENAME_RE.match(stem):
        findings.append(
            AuditFinding(
                severity="REVIEW",
                rule_id="vague-component-filename",
                path=rel_path,
                line=None,
                message=(
                    f"Component '{file_path.name}' ends with a vague container/shape suffix; "
                    "name the concrete interaction or information role instead."
                ),
            )
        )

    # Flag only mechanical repetition of 2+ ancestor directory segments (not single-parent IDE disambiguation)
    dir_parts = [p.lower().replace("-", "_") for p in Path(rel_path).parts[:-1]]
    normalized_stem = lower_stem.replace("-", "_")
    if len(dir_parts) >= 2 and ext in SOURCE_EXTENSIONS and not normalized_stem.startswith("test_"):
        two_segment_prefix = f"{dir_parts[-2]}_{dir_parts[-1]}_"
        if normalized_stem.startswith(two_segment_prefix):
            findings.append(
                AuditFinding(
                    severity="REVIEW",
                    rule_id="redundant-path-prefix",
                    path=rel_path,
                    line=None,
                    message=(
                        f"Filename '{file_path.name}' mechanically repeats multi-segment parent path "
                        f"'{dir_parts[-2]}/{dir_parts[-1]}/'; shorten to its local responsibility."
                    ),
                )
            )

    return findings


def audit_source_contents(file_path: Path, rel_path: str) -> list[AuditFinding]:
    findings: list[AuditFinding] = []
    if file_path.suffix not in SOURCE_EXTENSIONS:
        return findings

    try:
        content = file_path.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return findings

    in_tests = is_test_path(rel_path, file_path.name)
    lines = content.splitlines()
    seen_neg_bools: set[str] = set()

    for line_number, line in enumerate(lines, start=1):
        stripped = line.strip()
        if stripped.startswith(("//", "#", "*", "/*")):
            continue

        for match in COMPOUND_VERB_RE.finditer(line):
            identifier = match.group(1)
            findings.append(
                AuditFinding(
                    severity="REVIEW",
                    rule_id="compound-verb-intent",
                    path=rel_path,
                    line=line_number,
                    message=(
                        f"'{identifier}' appears to combine two intents; "
                        "split separate user-visible actions or name the single primary intent."
                    ),
                )
            )

        if not in_tests:
            for match in VAGUE_EXPORT_SUFFIX_RE.finditer(line):
                identifier = match.group(1)
                if identifier in EXEMPT_DOMAIN_SYMBOLS:
                    continue
                findings.append(
                    AuditFinding(
                        severity="REVIEW",
                        rule_id="vague-exported-suffix",
                        path=rel_path,
                        line=line_number,
                        message=(
                            f"Exported symbol '{identifier}' ends with a vague container/payload suffix; "
                            "verify whether a concrete domain role name is clearer."
                        ),
                    )
                )

            for match in NEGATIVE_BOOL_RE.finditer(line):
                identifier = match.group(1)
                if identifier in EXEMPT_NEG_BOOLS or identifier in seen_neg_bools:
                    continue
                seen_neg_bools.add(identifier)
                findings.append(
                    AuditFinding(
                        severity="REVIEW",
                        rule_id="negative-boolean",
                        path=rel_path,
                        line=line_number,
                        message=(
                            f"'{identifier}' looks like a negative boolean; "
                            "prefer positive phrasing to prevent double-negation bugs."
                        ),
                    )
                )

            for match in UNTYPED_NUMERIC_FIELD_RE.finditer(line):
                identifier = match.group(1)
                findings.append(
                    AuditFinding(
                        severity="REVIEW",
                        rule_id="untyped-numeric-unit",
                        path=rel_path,
                        line=line_number,
                        message=(
                            f"Numeric field/parameter '{identifier}' omits a unit suffix; "
                            "prefer explicit units such as '*Ms', '*Sec', '*Bytes', or '*_seconds'."
                        ),
                    )
                )

    if not in_tests:
        for match in MULTILINE_FUNC_SIGNATURE_RE.finditer(content):
            if re.match(r"^[ \t]*pub\s*\(\s*super\s*\)", match.group(0)):
                continue
            fn_name, param_list = match.group(1), match.group(2)
            if fn_name.startswith("_") or fn_name.endswith("_id") or fn_name.endswith("Id"):
                continue
            if has_bare_id_param(param_list):
                line_number = content[: match.start()].count("\n") + 1
                findings.append(
                    AuditFinding(
                        severity="REVIEW",
                        rule_id="bare-id-param",
                        path=rel_path,
                        line=line_number,
                        message=(
                            f"Public function '{fn_name}' takes a bare 'id' parameter; "
                            "prefer an entity-scoped identifier (e.g. 'workspaceId' / 'workspace_id')."
                        ),
                    )
                )

    return findings


def _git_repo_root(cwd: Path) -> Path:
    top_proc = subprocess.run(
        ["git", "rev-parse", "--show-toplevel"],
        cwd=cwd,
        capture_output=True,
        text=True,
    )
    if top_proc.returncode != 0:
        raise RuntimeError(f"Git repository not found at {cwd}.")
    return Path(top_proc.stdout.strip()).resolve()


def _filter_under_target(paths: Iterable[Path], target: Path) -> list[Path]:
    matched: list[Path] = []
    for candidate in paths:
        if not candidate.is_file():
            continue
        if target.is_file():
            if candidate == target:
                matched.append(candidate)
        else:
            try:
                candidate.relative_to(target)
                matched.append(candidate)
            except ValueError:
                continue
    return sorted(set(matched))


def collect_git_changed_files(target: Path, base_ref: str | None = None) -> list[Path]:
    """Return existing changed files under target (working tree or diff against base_ref)."""
    cwd = target if target.is_dir() else target.parent
    repo_root = _git_repo_root(cwd)
    candidates: list[Path] = []

    if base_ref:
        diff_proc = subprocess.run(
            ["git", "diff", "--name-only", "--diff-filter=ACMR", f"{base_ref}...HEAD"],
            cwd=repo_root,
            capture_output=True,
            text=True,
        )
        if diff_proc.returncode != 0:
            diff_proc = subprocess.run(
                ["git", "diff", "--name-only", "--diff-filter=ACMR", f"{base_ref}..HEAD"],
                cwd=repo_root,
                capture_output=True,
                text=True,
            )
        if diff_proc.returncode != 0:
            raise RuntimeError(
                f"Failed to diff against git base ref '{base_ref}': {diff_proc.stderr.strip()}"
            )
        for rel_line in diff_proc.stdout.splitlines():
            rel_line = rel_line.strip().strip('"')
            if rel_line:
                candidates.append((repo_root / rel_line).resolve())
    else:
        status_proc = subprocess.run(
            ["git", "status", "--porcelain", "-uall"],
            cwd=repo_root,
            capture_output=True,
            text=True,
            check=True,
        )
        for raw_line in status_proc.stdout.splitlines():
            if len(raw_line) < 4:
                continue
            path_part = raw_line[3:].strip()
            if " -> " in path_part:
                path_part = path_part.split(" -> ", 1)[1]
            candidates.append((repo_root / path_part.strip('"')).resolve())

    return _filter_under_target(candidates, target)


def walk_changed_files(
    target: Path,
    changed_files: list[Path],
    include_review: bool,
    ts_casing: str,
    ignore_patterns: list[str],
) -> list[AuditFinding]:
    findings: list[AuditFinding] = []
    base = target if target.is_dir() else target.parent

    for file_path in changed_files:
        rel = str(file_path.relative_to(base))
        parts = Path(rel).parts
        if any(
            part.startswith(".") or is_ignored_path(part, rel, ignore_patterns)
            for part in parts
        ):
            continue

        stem, ext = strip_known_suffix(file_path.name)
        findings.extend(audit_filename(file_path, stem, ext, rel, ts_casing))

        if ext in SOURCE_EXTENSIONS:
            for sibling in file_path.parent.iterdir():
                if sibling.is_dir() and sibling.name.lower() == stem.lower():
                    findings.append(
                        AuditFinding(
                            severity="STRUCTURAL",
                            rule_id="sibling-stem-collision",
                            path=rel,
                            line=None,
                            message=(
                                f"File '{file_path.name}' shares stem '{stem}' with sibling "
                                f"directory '{sibling.name}/'. Consolidate into the directory."
                            ),
                        )
                    )
                    break

        if include_review:
            findings.extend(audit_source_contents(file_path, rel))

    if not include_review:
        findings = [f for f in findings if f.severity == "STRUCTURAL"]
    return findings


def walk_target(
    target: Path,
    include_review: bool,
    ts_casing: str,
    ignore_patterns: list[str],
) -> list[AuditFinding]:
    findings: list[AuditFinding] = []
    if target.is_file():
        stem, ext = strip_known_suffix(target.name)
        findings.extend(audit_filename(target, stem, ext, target.name, ts_casing))
        if include_review:
            findings.extend(audit_source_contents(target, target.name))
        return findings

    for current_root, dir_names, _ in os.walk(target):
        root_path = Path(current_root)
        kept_dirs: list[str] = []
        for d in dir_names:
            rel_dir = str((root_path / d).relative_to(target))
            if not d.startswith(".") and not is_ignored_path(d, rel_dir, ignore_patterns):
                kept_dirs.append(d)
        dir_names[:] = kept_dirs

        findings.extend(
            audit_directory_entries(root_path, target, ts_casing, ignore_patterns)
        )

        if include_review:
            for entry in sorted(root_path.iterdir(), key=lambda p: p.name.lower()):
                rel = str(entry.relative_to(target))
                if (
                    entry.is_file()
                    and entry.suffix in SOURCE_EXTENSIONS
                    and not is_ignored_path(entry.name, rel, ignore_patterns)
                ):
                    findings.extend(audit_source_contents(entry, rel))

    if not include_review:
        findings = [f for f in findings if f.severity == "STRUCTURAL"]
    return findings


def format_markdown(findings: Iterable[AuditFinding]) -> str:
    items = list(findings)
    if not items:
        return "No structural naming defects or review candidates found."

    structural = [f for f in items if f.severity == "STRUCTURAL"]
    review = [f for f in items if f.severity == "REVIEW"]
    lines: list[str] = [
        f"Summary: {len(structural)} structural defects, {len(review)} semantic review candidates.",
        "",
    ]

    for heading, group in (
        ("## Structural Defects (Deterministic)", structural),
        ("## Semantic Review Candidates (Verify in Context)", review),
    ):
        if not group:
            continue
        lines.append(heading)
        lines.append("")
        for item in group:
            loc = f"{item.path}:{item.line}" if item.line is not None else item.path
            lines.append(f"- `{loc}` [{item.rule_id}]: {item.message}")
        lines.append("")

    return "\n".join(lines).rstrip()


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Audit file/module naming structure and surface semantic review candidates."
    )
    parser.add_argument("target", type=Path, help="File or directory to audit")
    parser.add_argument(
        "--format",
        choices=("md", "json"),
        default="md",
        help="Output format (default: md)",
    )
    parser.add_argument(
        "--ts-casing",
        choices=("auto", "kebab", "pascal"),
        default="auto",
        help="TypeScript file casing mode: auto accepts kebab-case and PascalCase (default: auto)",
    )
    parser.add_argument(
        "--changed-only",
        action="store_true",
        help="Audit only git modified, staged, and untracked files under target",
    )
    parser.add_argument(
        "--base",
        default=None,
        help="Audit files changed relative to a git base ref (e.g. origin/main) for CI PR checks",
    )
    parser.add_argument(
        "--ignore",
        action="append",
        default=[],
        help="Additional directory or glob pattern to ignore (repeatable; also reads .namingignore)",
    )
    parser.add_argument(
        "--structural-only",
        action="store_true",
        help="Report only deterministic structural defects",
    )
    parser.add_argument(
        "--fail-on-structural",
        action="store_true",
        help="Exit with code 1 if any structural defects are found",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv if argv is not None else sys.argv[1:])
    target = args.target.resolve()
    if not target.exists():
        print(f"Target path does not exist: {target}", file=sys.stderr)
        return 2

    ignore_patterns = load_ignore_patterns(target, args.ignore)
    if args.changed_only or args.base:
        try:
            changed_files = collect_git_changed_files(target, base_ref=args.base)
        except RuntimeError as exc:
            print(str(exc), file=sys.stderr)
            return 2
        findings = walk_changed_files(
            target,
            changed_files,
            include_review=not args.structural_only,
            ts_casing=args.ts_casing,
            ignore_patterns=ignore_patterns,
        )
    else:
        findings = walk_target(
            target,
            include_review=not args.structural_only,
            ts_casing=args.ts_casing,
            ignore_patterns=ignore_patterns,
        )

    if args.format == "json":
        print(json.dumps([asdict(f) for f in findings], indent=2, ensure_ascii=False))
    else:
        print(format_markdown(findings))

    if args.fail_on_structural and any(f.severity == "STRUCTURAL" for f in findings):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
