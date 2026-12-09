"""Scope-aware AST symbol extractor for Python source files (stdlib ast)."""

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
UNWRAPPABLE_WRAPPER_NAMES = frozenset({"Optional", "Union", "Annotated", "ClassVar", "Final"})


def _annotation_text(node: ast.expr | None) -> str:
    if node is None:
        return ""
    try:
        return ast.unparse(node)
    except Exception:
        return ""


def _collect_leaf_type_names(node: ast.expr | None) -> set[str]:
    """Recursively unwrap Optional[T], Union[T, None], T | None, and Annotated[T, ...]."""
    if node is None:
        return set()
    if isinstance(node, ast.Name):
        return {node.id}
    if isinstance(node, ast.Attribute):
        return {node.attr}
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.BitOr):
        return _collect_leaf_type_names(node.left) | _collect_leaf_type_names(node.right)
    if isinstance(node, ast.Subscript):
        wrapper = ""
        if isinstance(node.value, ast.Name):
            wrapper = node.value.id
        elif isinstance(node.value, ast.Attribute):
            wrapper = node.value.attr
        if wrapper in UNWRAPPABLE_WRAPPER_NAMES:
            if isinstance(node.slice, ast.Tuple):
                # For Annotated[T, meta...], only the first element is the type
                if wrapper == "Annotated" and node.slice.elts:
                    return _collect_leaf_type_names(node.slice.elts[0])
                names: set[str] = set()
                for elt in node.slice.elts:
                    names |= _collect_leaf_type_names(elt)
                return names
            return _collect_leaf_type_names(node.slice)
    return set()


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
        leaf_types = _collect_leaf_type_names(arg.annotation)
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
                is_boolean=("bool" in leaf_types) or is_bool_default,
                is_numeric=bool(leaf_types & NUMERIC_TYPE_NAMES),
                is_keyword_only=False,
                is_destructured=False,
                line=arg.lineno,
            )
        )

    for arg, default_node in zip(func_node.args.kwonlyargs, func_node.args.kw_defaults):
        type_text = _annotation_text(arg.annotation)
        leaf_types = _collect_leaf_type_names(arg.annotation)
        is_bool_default = isinstance(default_node, ast.Constant) and isinstance(
            default_node.value, bool
        )
        params.append(
            ParamDecl(
                name=arg.arg,
                type_text=type_text,
                is_boolean=("bool" in leaf_types) or is_bool_default,
                is_numeric=bool(leaf_types & NUMERIC_TYPE_NAMES),
                is_keyword_only=True,
                is_destructured=False,
                line=arg.lineno,
            )
        )

    return tuple(params)


class _PythonSymbolVisitor(ast.NodeVisitor):
    """Walk Python AST with lexical scope tracking so local closures are never treated as public APIs."""

    def __init__(self) -> None:
        self.types: list[TypeDecl] = []
        self.functions: list[FuncDecl] = []
        self.fields: list[FieldDecl] = []
        self._scope_stack: list[str] = ["module"]
        self._boundary_stack: list[bool] = [True]

    def _in_public_container(self) -> bool:
        return self._scope_stack[-1] in ("module", "class") and all(self._boundary_stack)

    def visit_ClassDef(self, node: ast.ClassDef) -> None:
        is_boundary = self._in_public_container() and not node.name.startswith("_")
        self.types.append(
            TypeDecl(
                name=node.name,
                kind="class",
                line=node.lineno,
                is_boundary=is_boundary,
            )
        )
        self._scope_stack.append("class")
        self._boundary_stack.append(is_boundary)
        self.generic_visit(node)
        self._scope_stack.pop()
        self._boundary_stack.pop()

    def _visit_func(self, node: ast.FunctionDef | ast.AsyncFunctionDef) -> None:
        decorated = _has_boundary_decorator(node.decorator_list)
        is_boundary = decorated or (
            self._in_public_container() and not node.name.startswith("_")
        )
        self.functions.append(
            FuncDecl(
                name=node.name,
                line=node.lineno,
                is_boundary=is_boundary,
                is_external_trait_impl=False,
                params=_extract_params(node),
            )
        )
        self._scope_stack.append("function")
        self._boundary_stack.append(False)
        self.generic_visit(node)
        self._scope_stack.pop()
        self._boundary_stack.pop()

    def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
        self._visit_func(node)

    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef) -> None:
        self._visit_func(node)

    def visit_AnnAssign(self, node: ast.AnnAssign) -> None:
        if self._in_public_container() and isinstance(node.target, ast.Name):
            leaf_types = _collect_leaf_type_names(node.annotation)
            is_bool = "bool" in leaf_types
            is_num = bool(leaf_types & NUMERIC_TYPE_NAMES)
            if is_bool or is_num:
                self.fields.append(
                    FieldDecl(
                        name=node.target.id,
                        type_text=_annotation_text(node.annotation),
                        is_boolean=is_bool,
                        is_numeric=is_num,
                        line=node.lineno,
                    )
                )

    def visit_Assign(self, node: ast.Assign) -> None:
        if (
            self._in_public_container()
            and isinstance(node.value, ast.Constant)
            and isinstance(node.value.value, bool)
        ):
            for target in node.targets:
                if isinstance(target, ast.Name):
                    self.fields.append(
                        FieldDecl(
                            name=target.id,
                            type_text="bool",
                            is_boolean=True,
                            is_numeric=False,
                            line=node.lineno,
                        )
                    )


def extract_python_symbols(source: str) -> ExtractedSymbols:
    try:
        tree = ast.parse(source)
    except SyntaxError:
        return ExtractedSymbols()

    visitor = _PythonSymbolVisitor()
    visitor.visit(tree)
    return ExtractedSymbols(
        types=tuple(visitor.types),
        functions=tuple(visitor.functions),
        fields=tuple(visitor.fields),
    )
