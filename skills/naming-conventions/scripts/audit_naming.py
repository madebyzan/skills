#!/usr/bin/env python3
"""Structural naming auditor and semantic review pre-scanner.

Detects deterministic filesystem/naming defects (stem collisions, feature
barrels, catch-all buckets, language casing mismatches, redundant schema
suffixes) and surfaces high-signal semantic review candidates using
language-aware extractors (Python stdlib AST, balanced-delimiter TypeScript/Vue
and Rust parsers) over a unified symbol model.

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
import json
import os
import sys
from dataclasses import asdict
from pathlib import Path
from typing import Iterable

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from naming_audit.discovery import (  # noqa: E402
    SOURCE_EXTENSIONS,
    collect_git_changed_files,
    is_ignored_path,
    is_test_path,
    load_ignore_patterns,
    strip_known_suffix,
)
from naming_audit.extractors import extract_symbols_for_file  # noqa: E402
from naming_audit.models import AuditFinding, AuditOptions  # noqa: E402
from naming_audit.rules.semantics import audit_semantics  # noqa: E402
from naming_audit.rules.structure import (  # noqa: E402
    audit_directory_entries,
    audit_filename,
)


def audit_source_file(file_path: Path, rel_path: str) -> list[AuditFinding]:
    if file_path.suffix.lower() not in SOURCE_EXTENSIONS:
        return []
    try:
        source = file_path.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return []
    symbols = extract_symbols_for_file(file_path, source)
    return audit_semantics(
        symbols, rel_path, in_tests=is_test_path(rel_path, file_path.name)
    )


def walk_changed_files(
    target: Path, changed_files: list[Path], options: AuditOptions
) -> list[AuditFinding]:
    findings: list[AuditFinding] = []
    base = target if target.is_dir() else target.parent

    for file_path in changed_files:
        rel = str(file_path.relative_to(base))
        parts = Path(rel).parts
        if any(
            part.startswith(".") or is_ignored_path(part, rel, options.ignore_patterns)
            for part in parts
        ):
            continue

        stem, ext = strip_known_suffix(file_path.name)
        findings.extend(audit_filename(file_path, stem, ext, rel, options.ts_casing))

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

        if options.include_review:
            findings.extend(audit_source_file(file_path, rel))

    if not options.include_review:
        findings = [f for f in findings if f.severity == "STRUCTURAL"]
    return findings


def walk_target(target: Path, options: AuditOptions) -> list[AuditFinding]:
    findings: list[AuditFinding] = []
    if target.is_file():
        stem, ext = strip_known_suffix(target.name)
        findings.extend(audit_filename(target, stem, ext, target.name, options.ts_casing))
        if options.include_review:
            findings.extend(audit_source_file(target, target.name))
    else:
        for current_root, dir_names, _ in os.walk(target):
            root_path = Path(current_root)
            kept_dirs: list[str] = []
            for d in dir_names:
                rel_dir = str((root_path / d).relative_to(target))
                if not d.startswith(".") and not is_ignored_path(
                    d, rel_dir, options.ignore_patterns
                ):
                    kept_dirs.append(d)
            dir_names[:] = kept_dirs

            findings.extend(
                audit_directory_entries(
                    root_path, target, options.ts_casing, options.ignore_patterns
                )
            )

            if options.include_review:
                for entry in sorted(root_path.iterdir(), key=lambda p: p.name.lower()):
                    rel = str(entry.relative_to(target))
                    if (
                        entry.is_file()
                        and entry.suffix.lower() in SOURCE_EXTENSIONS
                        and not is_ignored_path(entry.name, rel, options.ignore_patterns)
                    ):
                        findings.extend(audit_source_file(entry, rel))

    if not options.include_review:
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

    options = AuditOptions(
        ts_casing=args.ts_casing,
        include_review=not args.structural_only,
        ignore_patterns=load_ignore_patterns(target, args.ignore),
    )

    if args.changed_only or args.base:
        try:
            changed_files = collect_git_changed_files(target, base_ref=args.base)
        except RuntimeError as exc:
            print(str(exc), file=sys.stderr)
            return 2
        findings = walk_changed_files(target, changed_files, options)
    else:
        findings = walk_target(target, options)

    if args.format == "json":
        print(json.dumps([asdict(f) for f in findings], indent=2, ensure_ascii=False))
    else:
        print(format_markdown(findings))

    if args.fail_on_structural and any(f.severity == "STRUCTURAL" for f in findings):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
