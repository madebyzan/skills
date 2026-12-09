"""Line-preserving source preprocessing and balanced delimiter helpers."""

from __future__ import annotations

import re

HTML_COMMENT_RE = re.compile(r"<!--.*?-->", re.DOTALL)
VUE_SCRIPT_BLOCK_RE = re.compile(
    r"<script\b[^>]*>(.*?)</script>", re.IGNORECASE | re.DOTALL
)
RUST_INLINE_TEST_MOD_RE = re.compile(
    r"#\[cfg\(\s*test\s*\)\]\s*(?:#\[[^\]]*\]\s*)*(?:pub(?:\([^)]*\))?\s+)?mod\s+[A-Za-z_][A-Za-z0-9_]*\s*\{",
    re.MULTILINE,
)
JS_REGEX_PRECEDING_KEYWORDS = frozenset(
    {
        "return",
        "case",
        "throw",
        "in",
        "instanceof",
        "of",
        "typeof",
        "void",
        "delete",
        "new",
        "yield",
        "await",
        "else",
        "do",
    }
)
JS_REGEX_PRECEDING_CHARS = frozenset("([{=,:;!&|?*%^~")


def _blank_preserving_newlines(chunk: str) -> str:
    return "".join("\n" if ch == "\n" else " " for ch in chunk)


def _advance_escape(source: str, out: list[str], index: int) -> int:
    """Advance past a backslash escape inside a string, preserving escaped newlines."""
    n = len(source)
    if index + 1 < n:
        if source[index + 1] == "\n":
            out[index + 1] = "\n"
            return index + 2
        if source[index + 1] == "\r" and index + 2 < n and source[index + 2] == "\n":
            out[index + 2] = "\n"
            return index + 3
        return index + 2
    return index + 1


def _scan_js_regex_end(source: str, start: int) -> int:
    """Return index right after a JS/TS regex literal (including flags), or -1 if invalid."""
    n = len(source)
    j = start + 1
    in_char_class = False
    while j < n:
        c = source[j]
        if c in ("\n", "\r"):
            return -1
        if c == "\\":
            if j + 1 < n and source[j + 1] not in ("\n", "\r"):
                j += 2
                continue
            return -1
        if c == "[":
            in_char_class = True
            j += 1
            continue
        if c == "]":
            in_char_class = False
            j += 1
            continue
        if c == "/" and not in_char_class:
            j += 1
            while j < n and source[j].isalpha():
                j += 1
            return j
        j += 1
    return -1


def _scan_js_template_literal(source: str, out: list[str], start: int) -> int:
    """Blank a JS/TS template literal (including nested `${...}` expressions), preserving newlines."""
    n = len(source)
    i = start + 1
    while i < n:
        ch = source[i]
        if ch == "\n":
            out[i] = "\n"
            i += 1
            continue
        if ch == "\\":
            i = _advance_escape(source, out, i)
            continue
        if ch == "`":
            return i + 1
        if ch == "$" and i + 1 < n and source[i + 1] == "{":
            # Reuse the full TS lexer for `${...}` (comments, strings, regexes, nested templates)
            i = _scan_ts_range(source, out, i + 2, emit_code=False, stop_on_rbrace=True)
            continue
        i += 1
    return n


def _scan_ts_range(
    source: str,
    out: list[str],
    start: int,
    *,
    emit_code: bool,
    stop_on_rbrace: bool,
) -> int:
    """Lex TypeScript/JavaScript code, blanking comments/strings/regexes while preserving newlines."""
    n = len(source)
    i = start
    brace_depth = 1 if stop_on_rbrace else 0
    regex_allowed = True
    prev_non_ws = ""

    while i < n:
        ch = source[i]
        nxt = source[i + 1] if i + 1 < n else ""

        # Line comment //
        if ch == "/" and nxt == "/":
            i += 2
            while i < n and source[i] != "\n":
                i += 1
            continue

        # Block comment /* ... */
        if ch == "/" and nxt == "*":
            i += 2
            while i < n:
                if source[i] == "\n":
                    out[i] = "\n"
                if source[i] == "*" and i + 1 < n and source[i + 1] == "/":
                    i += 2
                    break
                i += 1
            continue

        # Regex literal /pattern/flags
        if ch == "/" and regex_allowed:
            regex_end = _scan_js_regex_end(source, i)
            if regex_end != -1:
                i = regex_end
                regex_allowed = False
                prev_non_ws = "/"
                continue

        # Quoted strings "..." or '...'
        if ch in ('"', "'"):
            quote = ch
            i += 1
            while i < n:
                if source[i] == "\n":
                    out[i] = "\n"
                if source[i] == "\\":
                    i = _advance_escape(source, out, i)
                    continue
                if source[i] == quote:
                    i += 1
                    break
                i += 1
            regex_allowed = False
            prev_non_ws = quote
            continue

        # Template literal `...`
        if ch == "`":
            i = _scan_js_template_literal(source, out, i)
            regex_allowed = False
            prev_non_ws = "`"
            continue

        # Track brace balance when inside a template `${...}` interpolation
        if stop_on_rbrace:
            if ch == "{":
                brace_depth += 1
            elif ch == "}":
                brace_depth -= 1
                if brace_depth == 0:
                    return i + 1

        # Identifiers / keywords
        if ch.isalpha() or ch in ("_", "$"):
            j = i + 1
            while j < n and (source[j].isalnum() or source[j] in ("_", "$")):
                j += 1
            word = source[i:j]
            if emit_code:
                for k in range(i, j):
                    out[k] = source[k]
            regex_allowed = prev_non_ws != "." and (word in JS_REGEX_PRECEDING_KEYWORDS)
            prev_non_ws = word[-1]
            i = j
            continue

        if ch.isdigit():
            if emit_code:
                out[i] = ch
            regex_allowed = False
            prev_non_ws = ch
            i += 1
            continue

        if ch == "=" and nxt == ">":
            if emit_code:
                out[i] = ch
                out[i + 1] = nxt
            regex_allowed = True
            prev_non_ws = ">"
            i += 2
            continue

        if ch in ("+", "-"):
            if nxt == ch:
                if emit_code:
                    out[i] = ch
                    out[i + 1] = nxt
                regex_allowed = False
                prev_non_ws = ch
                i += 2
                continue
            if emit_code:
                out[i] = ch
            regex_allowed = True
            prev_non_ws = ch
            i += 1
            continue

        if ch == "\n":
            out[i] = "\n"
        elif emit_code:
            out[i] = ch
        if not ch.isspace():
            regex_allowed = ch in JS_REGEX_PRECEDING_CHARS
            prev_non_ws = ch
        i += 1

    return i


def strip_typescript(source: str) -> str:
    """Replace TS/JS comments, string literals, template literals, and regexes with spaces."""
    out = [" "] * len(source)
    _scan_ts_range(source, out, 0, emit_code=True, stop_on_rbrace=False)
    return "".join(out)


def strip_rust(source: str) -> str:
    """Replace Rust comments, strings, raw/byte/c strings, and char literals with spaces."""
    n = len(source)
    out = [" "] * n
    i = 0

    while i < n:
        ch = source[i]
        nxt = source[i + 1] if i + 1 < n else ""

        # Line comment //
        if ch == "/" and nxt == "/":
            i += 2
            while i < n and source[i] != "\n":
                i += 1
            continue

        # Nested block comment /* ... */
        if ch == "/" and nxt == "*":
            depth = 1
            i += 2
            while i < n and depth > 0:
                if source[i] == "\n":
                    out[i] = "\n"
                if source[i] == "/" and i + 1 < n and source[i + 1] == "*":
                    depth += 1
                    i += 2
                    continue
                if source[i] == "*" and i + 1 < n and source[i + 1] == "/":
                    depth -= 1
                    i += 2
                    continue
                i += 1
            continue

        # Raw strings: r"...", r#"..."#, br#"..."#, cr#"..."#
        if ch == "r" or (ch in ("b", "c") and nxt == "r"):
            j = i + (2 if ch in ("b", "c") else 1)
            hashes = 0
            while j < n and source[j] == "#":
                hashes += 1
                j += 1
            if j < n and source[j] == '"':
                j += 1
                closing = '"' + ("#" * hashes)
                close_pos = source.find(closing, j)
                end_pos = n if close_pos == -1 else close_pos + len(closing)
                for k in range(i, end_pos):
                    if source[k] == "\n":
                        out[k] = "\n"
                i = end_pos
                continue

        # Double-quoted string "..." (also covers b"..." and c"...")
        if ch == '"':
            i += 1
            while i < n:
                if source[i] == "\n":
                    out[i] = "\n"
                if source[i] == "\\":
                    i = _advance_escape(source, out, i)
                    continue
                if source[i] == '"':
                    i += 1
                    break
                i += 1
            continue

        # Char literal ('x', '\n', '\'', '\\', '\x7f', '\u{...}') while preserving lifetimes ('a, 'static)
        if ch == "'":
            if i + 2 < n and source[i + 1] != "\\" and source[i + 2] == "'":
                i += 3
                continue
            if i + 3 < n and source[i + 1] == "\\":
                j = i + 3
                while j < n and source[j] != "'" and source[j] != "\n":
                    j += 1
                if j < n and source[j] == "'":
                    i = j + 1
                    continue
            out[i] = ch
            i += 1
            continue

        out[i] = ch
        i += 1

    return "".join(out)


def extract_vue_script_blocks(source: str) -> str:
    """Keep only non-commented <script> blocks in a Vue SFC while preserving exact line numbers."""
    without_html_comments = HTML_COMMENT_RE.sub(
        lambda m: _blank_preserving_newlines(m.group(0)), source
    )
    chunks: list[str] = []
    cursor = 0
    for match in VUE_SCRIPT_BLOCK_RE.finditer(without_html_comments):
        start, end = match.span(1)
        chunks.append(_blank_preserving_newlines(without_html_comments[cursor:start]))
        chunks.append(without_html_comments[start:end])
        cursor = end
    chunks.append(_blank_preserving_newlines(without_html_comments[cursor:]))
    return "".join(chunks)


def find_matching_delimiter(text: str, open_index: int, open_ch: str, close_ch: str) -> int:
    """Return index of matching close delimiter, or -1 if unbalanced."""
    depth = 0
    for idx in range(open_index, len(text)):
        ch = text[idx]
        if ch == open_ch:
            depth += 1
        elif ch == close_ch:
            if close_ch == ">" and idx > open_index and text[idx - 1] == "=":
                continue
            depth -= 1
            if depth == 0:
                return idx
    return -1


def skip_optional_generics(text: str, start: int) -> int:
    """Skip optional whitespace and balanced `<...>` generic arguments, returning next index."""
    n = len(text)
    idx = start
    while idx < n and text[idx].isspace():
        idx += 1
    if idx < n and text[idx] == "<":
        close_idx = find_matching_delimiter(text, idx, "<", ">")
        if close_idx != -1:
            idx = close_idx + 1
            while idx < n and text[idx].isspace():
                idx += 1
    return idx


def strip_rust_inline_tests(source: str) -> str:
    """Blank out inline `#[cfg(test)] mod ... { ... }` blocks preserving newlines.

    Expects comments and string literals to be stripped first so braces inside strings
    cannot skew delimiter balancing.
    """
    result = list(source)
    for match in RUST_INLINE_TEST_MOD_RE.finditer(source):
        brace_open = match.end() - 1
        brace_close = find_matching_delimiter(source, brace_open, "{", "}")
        if brace_close == -1:
            continue
        for idx in range(match.start(), brace_close + 1):
            if result[idx] != "\n":
                result[idx] = " "
    return "".join(result)


def split_top_level_commas(text: str) -> list[tuple[str, int]]:
    """Split a parameter list on top-level commas, returning (segment, offset_in_text)."""
    segments: list[tuple[str, int]] = []
    paren_depth = 0
    brace_depth = 0
    bracket_depth = 0
    angle_depth = 0
    start = 0

    for idx, ch in enumerate(text):
        if ch == "(":
            paren_depth += 1
        elif ch == ")":
            paren_depth = max(0, paren_depth - 1)
        elif ch == "{":
            brace_depth += 1
        elif ch == "}":
            brace_depth = max(0, brace_depth - 1)
        elif ch == "[":
            bracket_depth += 1
        elif ch == "]":
            bracket_depth = max(0, bracket_depth - 1)
        elif ch == "<":
            angle_depth += 1
        elif ch == ">":
            if idx > 0 and text[idx - 1] == "=":
                continue
            angle_depth = max(0, angle_depth - 1)
        elif (
            ch == ","
            and paren_depth == 0
            and brace_depth == 0
            and bracket_depth == 0
            and angle_depth == 0
        ):
            segments.append((text[start:idx], start))
            start = idx + 1

    if start <= len(text):
        segments.append((text[start:], start))
    return segments


def split_top_level_equals(text: str) -> tuple[str, str]:
    """Split a parameter declaration on top-level `=` (ignoring `=>`), returning (lhs, default)."""
    paren_depth = 0
    brace_depth = 0
    bracket_depth = 0
    angle_depth = 0
    n = len(text)

    for idx, ch in enumerate(text):
        if ch == "(":
            paren_depth += 1
        elif ch == ")":
            paren_depth = max(0, paren_depth - 1)
        elif ch == "{":
            brace_depth += 1
        elif ch == "}":
            brace_depth = max(0, brace_depth - 1)
        elif ch == "[":
            bracket_depth += 1
        elif ch == "]":
            bracket_depth = max(0, bracket_depth - 1)
        elif ch == "<":
            angle_depth += 1
        elif ch == ">":
            if idx > 0 and text[idx - 1] == "=":
                continue
            angle_depth = max(0, angle_depth - 1)
        elif (
            ch == "="
            and paren_depth == 0
            and brace_depth == 0
            and bracket_depth == 0
            and angle_depth == 0
        ):
            if idx + 1 < n and text[idx + 1] in (">", "="):
                continue
            if idx > 0 and text[idx - 1] in ("=", "!", "<", ">"):
                continue
            return text[:idx].strip(), text[idx + 1 :].strip()

    return text.strip(), ""
