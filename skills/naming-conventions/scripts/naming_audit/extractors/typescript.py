"""Balanced-delimiter symbol extractor for TypeScript, TSX, and Vue SFC files."""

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
    extract_vue_script_blocks,
    find_matching_delimiter,
    split_top_level_commas,
    strip_c_style_comments_and_strings,
)

TS_TYPE_DECL_RE = re.compile(
    r"\bexport\s+(?:default\s+)?(interface|type|class|enum)\s+([A-Za-z_][A-Za-z0-9_]*)\b"
)
TS_FUNC_HEADER_RE = re.compile(
    r"^[ \t]*export\s+(?:default\s+)?(?:async\s+)?function\s+([A-Za-z_][A-Za-z0-9_]*)\s*"
    r"(?:<[^>]*>)?\s*\(",
    re.MULTILINE,
)
TS_ARROW_HEADER_RE = re.compile(
    r"^[ \t]*export\s+const\s+([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(?:async\s*)?"
    r"(?:<[^>]*>)?\s*\(",
    re.MULTILINE,
)
TS_BOOL_FIELD_RE = re.compile(
    r"\b([A-Za-z_][A-Za-z0-9_]*)\s*(?:\??\s*:\s*boolean\b|=\s*(?:true|false)\b)"
)
TS_NUM_FIELD_RE = re.compile(r"\b([A-Za-z_][A-Za-z0-9_]*)\s*\??\s*:\s*number\b")


def _line_number(text: str, offset: int) -> int:
    return text.count("\n", 0, offset) + 1


def _parse_ts_params(
    cleaned_source: str, param_text: str, param_start_offset: int
) -> tuple[ParamDecl, ...]:
    params: list[ParamDecl] = []
    for raw_segment, seg_offset in split_top_level_commas(param_text):
        segment = raw_segment.strip()
        if not segment:
            continue
        line = _line_number(cleaned_source, param_start_offset + seg_offset)
        if segment.startswith(("{", "[")):
            params.append(
                ParamDecl(
                    name="",
                    type_text="",
                    is_boolean=False,
                    is_numeric=False,
                    is_keyword_only=False,
                    is_destructured=True,
                    line=line,
                )
            )
            continue

        # Strip optional leading `...` or accessibility modifiers
        cleaned_seg = re.sub(r"^(?:public|private|protected|readonly)\s+", "", segment)
        cleaned_seg = cleaned_seg.lstrip(".")
        name_match = re.match(r"^([A-Za-z_][A-Za-z0-9_]*)\s*(\??)\s*(?::\s*([^=]+))?(?:=\s*(.+))?$", cleaned_seg, re.DOTALL)
        if not name_match:
            continue
        name = name_match.group(1)
        type_text = (name_match.group(3) or "").strip()
        default_text = (name_match.group(4) or "").strip()
        type_tokens = {tok.strip() for tok in type_text.split("|")}
        is_bool = ("boolean" in type_tokens) or default_text in ("true", "false")
        is_num = "number" in type_tokens
        params.append(
            ParamDecl(
                name=name,
                type_text=type_text,
                is_boolean=is_bool,
                is_numeric=is_num,
                is_keyword_only=False,
                is_destructured=False,
                line=line,
            )
        )
    return tuple(params)


def extract_typescript_symbols(source: str, *, is_vue: bool = False) -> ExtractedSymbols:
    script_source = extract_vue_script_blocks(source) if is_vue else source
    cleaned = strip_c_style_comments_and_strings(script_source, language="typescript")

    types: list[TypeDecl] = []
    for match in TS_TYPE_DECL_RE.finditer(cleaned):
        types.append(
            TypeDecl(
                name=match.group(2),
                kind=match.group(1),
                line=_line_number(cleaned, match.start(2)),
                is_boundary=True,
            )
        )

    functions: list[FuncDecl] = []
    for header_re, require_arrow in ((TS_FUNC_HEADER_RE, False), (TS_ARROW_HEADER_RE, True)):
        for match in header_re.finditer(cleaned):
            open_paren = match.end() - 1
            close_paren = find_matching_delimiter(cleaned, open_paren, "(", ")")
            if close_paren == -1:
                continue
            if require_arrow:
                after = cleaned[close_paren + 1 : close_paren + 120]
                if "=>" not in after:
                    continue
            param_text = cleaned[open_paren + 1 : close_paren]
            params = _parse_ts_params(cleaned, param_text, open_paren + 1)
            functions.append(
                FuncDecl(
                    name=match.group(1),
                    line=_line_number(cleaned, match.start(1)),
                    is_boundary=True,
                    is_external_trait_impl=False,
                    params=params,
                )
            )

    fields: list[FieldDecl] = []
    for match in TS_BOOL_FIELD_RE.finditer(cleaned):
        fields.append(
            FieldDecl(
                name=match.group(1),
                type_text="boolean",
                is_boolean=True,
                is_numeric=False,
                line=_line_number(cleaned, match.start(1)),
            )
        )
    for match in TS_NUM_FIELD_RE.finditer(cleaned):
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
