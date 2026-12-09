"""Balanced-delimiter symbol extractor for Rust source files."""

from __future__ import annotations

import re

from naming_audit.models import (
    ExtractedSymbols,
    FieldDecl,
    FuncDecl,
    ParamDecl,
    TypeDecl,
)
from naming_audit.preprocess import (
    find_matching_delimiter,
    skip_optional_generics,
    split_top_level_commas,
    strip_rust,
    strip_rust_inline_tests,
)

RUST_IMPL_START_RE = re.compile(r"\bimpl\b")
RUST_TYPE_DECL_RE = re.compile(
    r"\b(pub(?:\s*\(\s*(?:crate|super|in\s+[^)]+)\s*\))?)\s+"
    r"(struct|enum|trait|type)\s+([A-Za-z_][A-Za-z0-9_]*)\b"
)
RUST_FN_HEADER_RE = re.compile(
    r"^[ \t]*((?:#\[[^\]]*\]\s*)*)"
    r"(pub(?:\s*\(\s*(?:crate|super|in\s+[^)]+)\s*\))?\s+)?"
    r"(?:const\s+|async\s+|unsafe\s+|extern\s+)*fn\s+([A-Za-z_][A-Za-z0-9_]*)\b",
    re.MULTILINE,
)
RUST_BOOL_FIELD_RE = re.compile(
    r"\b([A-Za-z_][A-Za-z0-9_]*)\s*:\s*(?:Option<\s*)?bool\b"
)
RUST_NUM_FIELD_RE = re.compile(
    r"\b([A-Za-z_][A-Za-z0-9_]*)\s*:\s*(?:Option<\s*)?"
    r"(?:u16|u32|u64|u128|i16|i32|i64|i128|usize|isize|f32|f64)\b"
)
RUST_NUMERIC_TOKENS = frozenset(
    {"u16", "u32", "u64", "u128", "i16", "i32", "i64", "i128", "usize", "isize", "f32", "f64"}
)


def _line_number(text: str, offset: int) -> int:
    return text.count("\n", 0, offset) + 1


def _is_boundary_visibility(vis_text: str) -> bool:
    vis = vis_text.strip()
    if not vis:
        return False
    if re.match(r"^pub\s*\(\s*super\s*\)$", vis):
        return False
    return vis.startswith("pub")


def _find_trait_impl_spans(cleaned: str) -> list[tuple[int, int]]:
    """Locate `{ ... }` spans of `impl<...> Trait<...> for Target<...> { ... }` blocks."""
    spans: list[tuple[int, int]] = []
    n = len(cleaned)
    for match in RUST_IMPL_START_RE.finditer(cleaned):
        idx = skip_optional_generics(cleaned, match.end())
        # Scan header up to top-level `{` or `;` looking for top-level `for`
        angle_depth = 0
        paren_depth = 0
        bracket_depth = 0
        has_for_keyword = False
        brace_open = -1
        while idx < n:
            ch = cleaned[idx]
            if ch == "<":
                angle_depth += 1
            elif ch == ">":
                if not (idx > 0 and cleaned[idx - 1] == "="):
                    angle_depth = max(0, angle_depth - 1)
            elif ch == "(":
                paren_depth += 1
            elif ch == ")":
                paren_depth = max(0, paren_depth - 1)
            elif ch == "[":
                bracket_depth += 1
            elif ch == "]":
                bracket_depth = max(0, bracket_depth - 1)
            elif angle_depth == 0 and paren_depth == 0 and bracket_depth == 0:
                if ch == "{":
                    brace_open = idx
                    break
                if ch == ";":
                    break
                if (
                    cleaned[idx : idx + 3] == "for"
                    and (idx == 0 or not (cleaned[idx - 1].isalnum() or cleaned[idx - 1] == "_"))
                    and (idx + 3 >= n or not (cleaned[idx + 3].isalnum() or cleaned[idx + 3] == "_"))
                ):
                    has_for_keyword = True
            idx += 1
        if has_for_keyword and brace_open != -1:
            brace_close = find_matching_delimiter(cleaned, brace_open, "{", "}")
            if brace_close != -1:
                spans.append((brace_open, brace_close))
    return spans


def _in_any_span(offset: int, spans: list[tuple[int, int]]) -> bool:
    return any(start <= offset <= end for start, end in spans)


def _parse_rust_params(
    cleaned: str, param_text: str, param_start_offset: int
) -> tuple[ParamDecl, ...]:
    params: list[ParamDecl] = []
    for raw_segment, seg_offset in split_top_level_commas(param_text):
        segment = raw_segment.strip()
        if not segment:
            continue
        if re.match(r"^(?:&(?:'[a-z_]+\s+)?(?:mut\s+)?|mut\s+)?self\b", segment):
            continue
        line = _line_number(cleaned, param_start_offset + seg_offset)
        segment = re.sub(r"^(?:#\[[^\]]*\]\s*)+", "", segment)
        if ":" not in segment:
            continue
        left, right = segment.split(":", 1)
        left_clean = re.sub(r"^(?:mut|ref)\s+", "", left.strip())
        if not re.match(r"^[A-Za-z_][A-Za-z0-9_]*$", left_clean):
            params.append(
                ParamDecl(
                    name="",
                    type_text=right.strip(),
                    is_boolean=False,
                    is_numeric=False,
                    is_keyword_only=False,
                    is_destructured=True,
                    line=line,
                )
            )
            continue
        type_text = right.strip()
        inner_type = re.sub(r"^Option<\s*(.+?)\s*>$", r"\1", type_text).strip()
        params.append(
            ParamDecl(
                name=left_clean,
                type_text=type_text,
                is_boolean=inner_type == "bool",
                is_numeric=inner_type in RUST_NUMERIC_TOKENS,
                is_keyword_only=False,
                is_destructured=False,
                line=line,
            )
        )
    return tuple(params)


def extract_rust_symbols(source: str) -> ExtractedSymbols:
    stripped = strip_rust(source)
    cleaned = strip_rust_inline_tests(stripped)
    trait_impl_spans = _find_trait_impl_spans(cleaned)

    types: list[TypeDecl] = []
    for match in RUST_TYPE_DECL_RE.finditer(cleaned):
        vis = match.group(1)
        types.append(
            TypeDecl(
                name=match.group(3),
                kind=match.group(2),
                line=_line_number(cleaned, match.start(3)),
                is_boundary=_is_boundary_visibility(vis),
            )
        )

    functions: list[FuncDecl] = []
    for match in RUST_FN_HEADER_RE.finditer(cleaned):
        attrs = match.group(1) or ""
        vis = match.group(2) or ""
        fn_name = match.group(3)
        open_paren = skip_optional_generics(cleaned, match.end())
        if open_paren >= len(cleaned) or cleaned[open_paren] != "(":
            continue
        close_paren = find_matching_delimiter(cleaned, open_paren, "(", ")")
        if close_paren == -1:
            continue
        is_trait_impl = _in_any_span(match.start(3), trait_impl_spans)
        is_tauri_cmd = "tauri::command" in attrs
        is_boundary = is_tauri_cmd or _is_boundary_visibility(vis)
        param_text = cleaned[open_paren + 1 : close_paren]
        params = _parse_rust_params(cleaned, param_text, open_paren + 1)
        functions.append(
            FuncDecl(
                name=fn_name,
                line=_line_number(cleaned, match.start(3)),
                is_boundary=is_boundary,
                is_external_trait_impl=is_trait_impl,
                params=params,
            )
        )

    fields: list[FieldDecl] = []
    for match in RUST_BOOL_FIELD_RE.finditer(cleaned):
        if _in_any_span(match.start(1), trait_impl_spans):
            continue
        fields.append(
            FieldDecl(
                name=match.group(1),
                type_text="bool",
                is_boolean=True,
                is_numeric=False,
                line=_line_number(cleaned, match.start(1)),
            )
        )
    for match in RUST_NUM_FIELD_RE.finditer(cleaned):
        if _in_any_span(match.start(1), trait_impl_spans):
            continue
        fields.append(
            FieldDecl(
                name=match.group(1),
                type_text="number",
                is_boolean=False,
                is_numeric=True,
                line=_line_number(cleaned, match.start(1)),
            )
        )

    return ExtractedSymbols(
        types=tuple(types),
        functions=tuple(functions),
        fields=tuple(fields),
    )
