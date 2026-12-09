"""Core data models for the naming auditor."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class AuditFinding:
    severity: str  # "STRUCTURAL" | "REVIEW"
    rule_id: str
    path: str
    line: int | None
    message: str


@dataclass(frozen=True)
class TypeDecl:
    name: str
    kind: str  # "interface" | "type" | "class" | "struct" | "enum" | "trait"
    line: int
    is_boundary: bool


@dataclass(frozen=True)
class ParamDecl:
    name: str
    type_text: str
    is_boolean: bool
    is_numeric: bool
    is_keyword_only: bool
    is_destructured: bool
    line: int


@dataclass(frozen=True)
class FuncDecl:
    name: str
    line: int
    is_boundary: bool
    is_external_trait_impl: bool
    params: tuple[ParamDecl, ...]


@dataclass(frozen=True)
class FieldDecl:
    name: str
    type_text: str
    is_boolean: bool
    is_numeric: bool
    line: int


@dataclass(frozen=True)
class ExtractedSymbols:
    types: tuple[TypeDecl, ...] = ()
    functions: tuple[FuncDecl, ...] = ()
    fields: tuple[FieldDecl, ...] = ()


@dataclass(frozen=True)
class AuditOptions:
    ts_casing: str = "auto"
    include_review: bool = True
    ignore_patterns: tuple[str, ...] = ()
