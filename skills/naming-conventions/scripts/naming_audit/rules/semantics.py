"""Language-agnostic semantic review rules operating on ExtractedSymbols IR."""

from __future__ import annotations

import re

from naming_audit.models import AuditFinding, ExtractedSymbols

VAGUE_TYPE_SUFFIX_RE = re.compile(
    r"^[A-Za-z_][A-Za-z0-9_]*?(?:Card|Box|Widget|Panel|Manager|Detail|Details|Data|Entry|Record|Info|Summary|Service)$"
)
COMPOUND_VERB_NAME_RE = re.compile(
    r"^(?:[a-z][a-z0-9_]*_and_[a-z0-9_]+|[a-z][A-Za-z0-9]*And[A-Z][A-Za-z0-9]*)$"
)
NEGATIVE_BOOL_NAME_RE = re.compile(
    r"^(?:isNot[A-Z][A-Za-z0-9]*|is_not_[a-z0-9_]+|"
    r"disable[A-Z][A-Za-z0-9]*|disable_[a-z0-9_]+|"
    r"no[A-Z][A-Za-z0-9]*|no_[a-z0-9_]+|"
    r"hide[A-Z][A-Za-z0-9]*|hide_[a-z0-9_]+|"
    r"skip[A-Z][A-Za-z0-9]*|skip_[a-z0-9_]+|"
    r"without[A-Z][A-Za-z0-9]*|without_[a-z0-9_]+)$"
)
UNTYPED_NUMERIC_NAMES = frozenset(
    {
        "timeout",
        "delay",
        "ttl",
        "interval",
        "maxSize",
        "max_size",
        "minSize",
        "min_size",
        "latency",
        "debounce",
        "cooldown",
    }
)
UNTYPED_NUMERIC_SUFFIX_RE = re.compile(
    r"(?:Timeout|_timeout|Delay|_delay|Interval|_interval|Ttl|_ttl|Latency|_latency|Debounce|_debounce|Cooldown|_cooldown)$"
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


def _is_untyped_numeric_name(name: str) -> bool:
    return name in UNTYPED_NUMERIC_NAMES or bool(UNTYPED_NUMERIC_SUFFIX_RE.search(name))


def _is_non_action_and_name(name: str) -> bool:
    """Return True for constructors/prepositions where 'and' joins nouns (e.g. from_a_and_b)."""
    for prefix in ("from_", "with_", "between_"):
        if name.startswith(prefix):
            return True
    for prefix in ("from", "with", "between"):
        if name.startswith(prefix) and len(name) > len(prefix) and name[len(prefix)].isupper():
            return True
    return False


def audit_semantics(
    symbols: ExtractedSymbols, rel_path: str, *, in_tests: bool
) -> list[AuditFinding]:
    findings: list[AuditFinding] = []
    seen_neg_bools: set[str] = set()
    seen_untyped_nums: set[tuple[int, str]] = set()

    # 1. Vague exported type/class/struct/enum/trait suffixes (never functions)
    if not in_tests:
        for type_decl in symbols.types:
            if not type_decl.is_boundary:
                continue
            if type_decl.name in EXEMPT_DOMAIN_SYMBOLS:
                continue
            if VAGUE_TYPE_SUFFIX_RE.match(type_decl.name):
                findings.append(
                    AuditFinding(
                        severity="REVIEW",
                        rule_id="vague-exported-suffix",
                        path=rel_path,
                        line=type_decl.line,
                        message=(
                            f"Exported {type_decl.kind} '{type_decl.name}' ends with a vague container/payload suffix; "
                            "verify whether a concrete domain role name is clearer."
                        ),
                    )
                )

    # 2. Function-level rules (compound verbs, bare id, multi positional booleans, boundary params)
    for func in symbols.functions:
        if in_tests or func.is_external_trait_impl or not func.is_boundary:
            continue

        if COMPOUND_VERB_NAME_RE.match(func.name) and not _is_non_action_and_name(func.name):
            findings.append(
                AuditFinding(
                    severity="REVIEW",
                    rule_id="compound-verb-intent",
                    path=rel_path,
                    line=func.line,
                    message=(
                        f"'{func.name}' appears to combine two intents; "
                        "split separate user-visible actions or name the single primary intent."
                    ),
                )
            )

        if not (func.name.endswith("_id") or func.name.endswith("Id")):
            for param in func.params:
                if not param.is_destructured and param.name == "id":
                    findings.append(
                        AuditFinding(
                            severity="REVIEW",
                            rule_id="bare-id-param",
                            path=rel_path,
                            line=func.line,
                            message=(
                                f"Boundary function '{func.name}' takes a bare 'id' parameter; "
                                "prefer an entity-scoped identifier (e.g. 'workspaceId' / 'workspace_id')."
                            ),
                        )
                    )
                    break

        positional_bools = [
            param.name
            for param in func.params
            if param.is_boolean and not param.is_keyword_only and not param.is_destructured
        ]
        if len(positional_bools) >= 2:
            joined = ", ".join(positional_bools)
            findings.append(
                AuditFinding(
                    severity="REVIEW",
                    rule_id="multi-positional-booleans",
                    path=rel_path,
                    line=func.line,
                    message=(
                        f"Boundary function '{func.name}' takes {len(positional_bools)} positional boolean flags "
                        f"({joined}); prefer a named options object, struct, or explicit operations."
                    ),
                )
            )

        for param in func.params:
            if param.is_boolean and NEGATIVE_BOOL_NAME_RE.match(param.name):
                if param.name not in EXEMPT_NEG_BOOLS and param.name not in seen_neg_bools:
                    seen_neg_bools.add(param.name)
                    findings.append(
                        AuditFinding(
                            severity="REVIEW",
                            rule_id="negative-boolean",
                            path=rel_path,
                            line=param.line,
                            message=(
                                f"'{param.name}' looks like a negative boolean; "
                                "prefer positive phrasing to prevent double-negation bugs."
                            ),
                        )
                    )
            if param.is_numeric and _is_untyped_numeric_name(param.name):
                key = (param.line, param.name)
                if key not in seen_untyped_nums:
                    seen_untyped_nums.add(key)
                    findings.append(
                        AuditFinding(
                            severity="REVIEW",
                            rule_id="untyped-numeric-unit",
                            path=rel_path,
                            line=param.line,
                            message=(
                                f"Numeric parameter '{param.name}' omits a unit suffix; "
                                "prefer explicit units such as '*Ms', '*Sec', '*Bytes', or '*_seconds'."
                            ),
                        )
                    )

    # 3. Field-level rules (negative booleans & untyped numeric fields)
    if not in_tests:
        for field in symbols.fields:
            if field.is_boolean and NEGATIVE_BOOL_NAME_RE.match(field.name):
                if field.name not in EXEMPT_NEG_BOOLS and field.name not in seen_neg_bools:
                    seen_neg_bools.add(field.name)
                    findings.append(
                        AuditFinding(
                            severity="REVIEW",
                            rule_id="negative-boolean",
                            path=rel_path,
                            line=field.line,
                            message=(
                                f"'{field.name}' looks like a negative boolean; "
                                "prefer positive phrasing to prevent double-negation bugs."
                            ),
                        )
                    )
            if field.is_numeric and _is_untyped_numeric_name(field.name):
                key = (field.line, field.name)
                if key not in seen_untyped_nums:
                    seen_untyped_nums.add(key)
                    findings.append(
                        AuditFinding(
                            severity="REVIEW",
                            rule_id="untyped-numeric-unit",
                            path=rel_path,
                            line=field.line,
                            message=(
                                f"Numeric field '{field.name}' omits a unit suffix; "
                                "prefer explicit units such as '*Ms', '*Sec', '*Bytes', or '*_seconds'."
                            ),
                        )
                    )

    return findings
