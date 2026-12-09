"""AST-based symbol extractor for Python source files (stdlib ast)."""

from __future__ import annotations

import ast

from naming_audit.models import (
    ExtractedSymbols,
    FieldDecl,
    FuncDecl,
    ParamDecl,
    TypeDecl,
)

BOUNDARY_DECORATOR_NAMES = frozenset(
    {"get", "post", "put", "patch", "delete", "route", "api_route", "command", "tool"}
)
NUMERIC_TYPE_NAMES = frozenset({"int", "float"})


def _annotation_text(node: ast.expr | None) -> str:
    if node is None:
        return ""
    try:
        return ast.unparse(node)
    except Exception:
        return ""


def _is_bool_annotation(type_text: str) -> bool:
    tokens = {tok.strip() for tok in type_text.replace("|", ",").split(",")}
    return "bool" in tokens


def _is_numeric_annotation(type_text: str) -> bool:
    tokens = {tok.strip() for tok in type_text.replace("|", ",").split(",")}
    return bool(tokens & NUMERIC_TYPE_NAMES)


def _has_boundary_decorator(decorators: list[ast.expr]) -> bool:
    for dec in decorators:
        target = dec.func if isinstance(dec, ast.Call) else dec
        if isinstance(target, ast.Attribute) and target.attr in BOUNDARY_DECORATOR_NAMES:
            return True
        if isinstance(target, ast.Name) and target.id in BOUNDARY_DECORATOR_NAMES:
            return True
    return False


def _extract_params(
    func_node: ast.FunctionDef | ast.AsyncFunctionDef,
) -> tuple[ParamDecl, ...]:
    params: list[ParamDecl] = []
    pos_args = list(func_node.args.posonlyargs) + list(func_node.args.args)
    pos_defaults_offset = len(pos_args) - len(func_node.args.defaults)

    for idx, arg in enumerate(pos_args):
        if idx == 0 and arg.arg in ("self", "cls"):
            continue
        type_text = _annotation_text(arg.annotation)
        default_node = (
            func_node.args.defaults[idx - pos_defaults_offset]
            if idx >= pos_defaults_offset
            else None
        )
        is_bool_default = isinstance(default_node, ast.Constant) and isinstance(
            default_node.value, bool
        )
        params.append(
            ParamDecl(
                name=arg.arg,
                type_text=type_text,
                is_boolean=_is_bool_annotation(type_text) or is_bool_default,
                is_numeric=_is_numeric_annotation(type_text),
                is_keyword_only=False,
                is_destructured=False,
                line=arg.lineno,
            )
        )

    for arg, default_node in zip(func_node.args.kwonlyargs, func_node.args.kw_defaults):
        type_text = _annotation_text(arg.annotation)
        is_bool_default = isinstance(default_node, ast.Constant) and isinstance(
            default_node.value, bool
        )
        params.append(
            ParamDecl(
                name=arg.arg,
                type_text=type_text,
                is_boolean=_is_bool_annotation(type_text) or is_bool_default,
                is_numeric=_is_numeric_annotation(type_text),
                is_keyword_only=True,
                is_destructured=False,
                line=arg.lineno,
            )
        )

    return tuple(params)


def extract_python_symbols(source: str) -> ExtractedSymbols:
    try:
        tree = ast.parse(source)
    except SyntaxError:
        return ExtractedSymbols()

    types: list[TypeDecl] = []
    functions: list[FuncDecl] = []
    fields: list[FieldDecl] = []

    for node in ast.walk(tree):
        if isinstance(node, ast.ClassDef):
            types.append(
                TypeDecl(
                    name=node.name,
                    kind="class",
                    line=node.lineno,
                    is_boundary=not node.name.startswith("_"),
                )
            )
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            is_boundary = (not node.name.startswith("_")) or _has_boundary_decorator(
                node.decorator_list
            )
            functions.append(
                FuncDecl(
                    name=node.name,
                    line=node.lineno,
                    is_boundary=is_boundary,
                    is_external_trait_impl=False,
                    params=_extract_params(node),
                )
            )
        elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
            type_text = _annotation_text(node.annotation)
            is_bool = _is_bool_annotation(type_text)
            is_num = _is_numeric_annotation(type_text)
            if is_bool or is_num:
                fields.append(
                    FieldDecl(
                        name=node.target.id,
                        type_text=type_text,
                        is_boolean=is_bool,
                        is_numeric=is_num,
                        line=node.lineno,
                    )
                )
        elif isinstance(node, ast.Assign) and isinstance(node.value, ast.Constant):
            if isinstance(node.value.value, bool):
                for target in node.targets:
                    if isinstance(target, ast.Name):
                        fields.append(
                            FieldDecl(
                                name=target.id,
                                type_text="bool",
                                is_boolean=True,
                                is_numeric=False,
                                line=node.lineno,
                            )
                        )

    return ExtractedSymbols(
        types=tuple(types),
        functions=tuple(functions),
        fields=tuple(fields),
    )
