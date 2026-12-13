"""Deterministic filesystem and filename structural rules."""

from __future__ import annotations

import os
import re
from pathlib import Path
from typing import Iterable

from naming_audit.discovery import (
    SOURCE_EXTENSIONS,
    is_ignored_path,
    is_test_path,
    strip_known_suffix,
)
from naming_audit.models import AuditFinding
from naming_audit.preprocess import strip_typescript

KEBAB_DOT_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*(?:\.[a-z0-9]+(?:-[a-z0-9]+)*)*$")
PASCAL_CASE_RE = re.compile(r"^[A-Z][A-Za-z0-9]*$")
SNAKE_CASE_RE = re.compile(r"^[a-z0-9]+(?:_[a-z0-9]+)*$")
STEM_TOKEN_RE = re.compile(r"[A-Z]+(?=[A-Z][a-z]|\d|$)|[A-Z]?[a-z]+|\d+")

CATCHALL_FILE_STEMS = frozenset(
    {"utils", "util", "helpers", "helper", "common", "misc", "shared"}
)
CATCHALL_DIR_NAMES = frozenset({"types", "utils", "common", "helpers", "misc"})
CATCHALL_PREFIXES = ("core-", "base-", "common-", "core_", "base_", "common_")
MODEL_ROLE_TOKENS = frozenset({"model", "models"})
DISCOURAGED_TS_ROLE_TOKENS = frozenset({"types", "service"})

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
        "index.tsx",
    }
)

VAGUE_COMPONENT_FILENAME_RE = re.compile(
    r"^[A-Z][A-Za-z0-9]+(?:Card|Box|Widget|Panel|Manager|Detail|Details)$"
)
TS_RUNTIME_VALUE_RE = re.compile(
    r"^\s*(?:export\s+(?:default\s+)?)?(?:(?:async\s+)?(?:function|const|let|var|class|enum)\b|default\s+(?!interface\b|type\b))",
    re.MULTILINE,
)


def split_stem_tokens(stem: str) -> list[str]:
    """Split a filename stem across kebab-case, snake_case, dot.role, and PascalCase/camelCase."""
    return [token.lower() for token in STEM_TOKEN_RE.findall(stem)]


def is_pure_type_ts_file(file_path: Path) -> bool:
    """Return True when a non-empty TS/TSX file declares only static types and no runtime values."""
    try:
        source = file_path.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return False
    stripped = strip_typescript(source)
    return bool(stripped.strip()) and not TS_RUNTIME_VALUE_RE.search(stripped)


def is_framework_route_file(rel_path: str, filename: str) -> bool:
    """Return True for Next.js, Nuxt, SvelteKit, or Remix file-based route conventions."""
    if "[" in filename and "]" in filename:
        return True
    if filename.startswith("+"):
        return True
    parts = {part.lower() for part in Path(rel_path).parts[:-1]}
    return bool(parts & ROUTE_DIR_NAMES and filename.lower() in FRAMEWORK_ROUTE_FILES)


def is_valid_ts_stem(stem: str, ts_casing: str) -> bool:
    if ts_casing == "kebab":
        return bool(KEBAB_DOT_RE.match(stem))
    if ts_casing == "pascal":
        return bool(PASCAL_CASE_RE.match(stem))
    return bool(KEBAB_DOT_RE.match(stem) or PASCAL_CASE_RE.match(stem))


def audit_filename(
    file_path: Path, stem: str, ext: str, rel_path: str, ts_casing: str
) -> list[AuditFinding]:
    findings: list[AuditFinding] = []
    parent_name = file_path.parent.name
    lower_stem = stem.lower()
    stem_tokens = split_stem_tokens(stem)
    role_token = stem_tokens[-1] if stem_tokens else ""
    normalized_rel = rel_path.replace(os.sep, "/")

    if file_path.name in ("index.ts", "index.tsx") and not is_framework_route_file(
        rel_path, file_path.name
    ):
        is_package_entry = normalized_rel in (
            "index.ts",
            "index.tsx",
            "src/index.ts",
            "src/index.tsx",
        ) or normalized_rel.endswith(("/src/index.ts", "/src/index.tsx"))
        findings.append(
            AuditFinding(
                severity="REVIEW" if is_package_entry else "STRUCTURAL",
                rule_id="no-index-barrel",
                path=rel_path,
                line=None,
                message=(
                    f"Verify whether '{file_path.name}' is an intentional package entry point; otherwise import named owners directly."
                    if is_package_entry
                    else f"Avoid feature '{file_path.name}' barrel files; import named owners directly."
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
        if role_token == "database":
            findings.append(
                AuditFinding(
                    severity="STRUCTURAL",
                    rule_id="forbidden-ts-suffix",
                    path=rel_path,
                    line=None,
                    message=(
                        f"Frontend file '{file_path.name}' uses the 'database' role; "
                        "frontend layers should not imply direct database authority."
                    ),
                )
            )
        elif role_token in DISCOURAGED_TS_ROLE_TOKENS:
            findings.append(
                AuditFinding(
                    severity="REVIEW",
                    rule_id="discouraged-ts-suffix",
                    path=rel_path,
                    line=None,
                    message=(
                        f"Filename '{file_path.name}' uses the '{role_token}' role; "
                        "verify it is a real domain noun (like 'object-types') rather than a generic dump."
                    ),
                )
            )
        elif (
            role_token in MODEL_ROLE_TOKENS
            and not is_test_path(rel_path, file_path.name)
            and is_pure_type_ts_file(file_path)
        ):
            findings.append(
                AuditFinding(
                    severity="STRUCTURAL",
                    rule_id="pure-type-model-file",
                    path=rel_path,
                    line=None,
                    message=(
                        f"Filename '{file_path.name}' uses the '{role_token}' role but contains only static types; "
                        "co-locate types with their owning module, split by responsibility, "
                        "or reserve the 'model' role for shared domain structures paired with pure runtime model logic."
                    ),
                )
            )

    if parent_name == "schema" and role_token == "schema":
        findings.append(
            AuditFinding(
                severity="STRUCTURAL",
                rule_id="redundant-schema-suffix",
                path=rel_path,
                line=None,
                message=f"Do not repeat the 'schema' role inside 'schema/' ({file_path.name}).",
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


def audit_directory_entries(
    root: Path, base: Path, ts_casing: str, ignore_patterns: Iterable[str]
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
