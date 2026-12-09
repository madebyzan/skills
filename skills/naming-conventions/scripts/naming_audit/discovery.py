"""Filesystem discovery, ignore matching, and git diff scoping."""

from __future__ import annotations

import fnmatch
import os
import subprocess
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


def _read_ignore_file(ignore_file: Path, *, relative_prefix: str = "") -> list[str]:
    patterns: list[str] = []
    if not ignore_file.is_file():
        return patterns
    for raw_line in ignore_file.read_text(encoding="utf-8", errors="ignore").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        cleaned = line.rstrip("/")
        patterns.append(cleaned)
        if relative_prefix and cleaned.startswith(f"{relative_prefix}/"):
            patterns.append(cleaned[len(relative_prefix) + 1 :])
    return patterns


def load_ignore_patterns(target: Path, cli_ignores: Iterable[str]) -> tuple[str, ...]:
    patterns = list(cli_ignores)
    base_dir = target if target.is_dir() else target.parent
    patterns.extend(_read_ignore_file(base_dir / ".namingignore"))

    # Also honor a repo-root .namingignore when auditing a subdirectory (e.g. `./src`)
    try:
        repo_root = _git_repo_root(base_dir)
    except RuntimeError:
        repo_root = None

    if repo_root is not None and repo_root != base_dir:
        try:
            rel_prefix = base_dir.relative_to(repo_root).as_posix()
        except ValueError:
            rel_prefix = ""
        patterns.extend(_read_ignore_file(repo_root / ".namingignore", relative_prefix=rel_prefix))

    return tuple(dict.fromkeys(patterns))


def is_ignored_path(name: str, rel_path: str, ignore_patterns: Iterable[str]) -> bool:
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
