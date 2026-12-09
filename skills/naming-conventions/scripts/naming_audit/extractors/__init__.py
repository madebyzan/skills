"""Language symbol extractor router."""

from __future__ import annotations

from pathlib import Path

from naming_audit.extractors.python_ast import extract_python_symbols
from naming_audit.extractors.rust import extract_rust_symbols
from naming_audit.extractors.typescript import extract_typescript_symbols
from naming_audit.models import ExtractedSymbols


def extract_symbols_for_file(file_path: Path, source: str) -> ExtractedSymbols:
    suffix = file_path.suffix.lower()
    if suffix == ".py":
        return extract_python_symbols(source)
    if suffix == ".vue":
        return extract_typescript_symbols(source, is_vue=True)
    if suffix in (".ts", ".tsx"):
        return extract_typescript_symbols(source, is_vue=False)
    if suffix == ".rs":
        return extract_rust_symbols(source)
    return ExtractedSymbols()
