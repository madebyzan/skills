"""Line-preserving source preprocessing and balanced delimiter helpers."""

from __future__ import annotations

import re

VUE_SCRIPT_BLOCK_RE = re.compile(
    r"<script\b[^>]*>(.*?)</script>", re.IGNORECASE | re.DOTALL
)
RUST_INLINE_TEST_MOD_RE = re.compile(
    r"#\[cfg\(\s*test\s*\)\]\s*(?:pub(?:\([^)]*\))?\s+)?mod\s+[A-Za-z_][A-Za-z0-9_]*\s*\{",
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


def extract_vue_script_blocks(source: str) -> str:
    """Keep only <script> blocks in a Vue SFC while preserving exact line numbers."""
    chunks: list[str] = []
    cursor = 0
    for match in VUE_SCRIPT_BLOCK_RE.finditer(source):
        start, end = match.span(1)
        chunks.append(_blank_preserving_newlines(source[cursor:start]))
        chunks.append(source[start:end])
        cursor = end
    chunks.append(_blank_preserving_newlines(source[cursor:]))
    return "".join(chunks)


def find_matching_delimiter(text: str, open_index: int, open_ch: str, close_ch: str) -> int:
    """Return index of matching close delimiter, or -1 if unbalanced."""
    depth = 0
    for idx in range(open_index, len(text)):
        ch = text[idx]
        if ch == open_ch:
            depth += 1
        elif ch == close_ch:
            depth -= 1
            if depth == 0:
                return idx
    return -1


def strip_rust_inline_tests(source: str) -> str:
    """Blank out inline `#[cfg(test)] mod ... { ... }` blocks preserving newlines."""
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


def strip_c_style_comments_and_strings(
    source: str, *, language: str
) -> str:
    """Replace comments, string literals, and JS/TS regex literals with spaces while preserving line numbers.

    Supports TypeScript/JavaScript (`//`, `/* */`, `"..."`, `'...'`, `` `...` ``, `/regex/flags`)
    and Rust (`//`, `/* */` including nested block comments, `"..."`, `r#"..."#`,
    and char literals without breaking Rust lifetimes like `'a` or `'static`).
    """
    n = len(source)
    out = [" "] * n
    i = 0
    regex_allowed = True

    while i < n:
        ch = source[i]
        nxt = source[i + 1] if i + 1 < n else ""

        # Line comment //
        if ch == "/" and nxt == "/":
            i += 2
            while i < n and source[i] != "\n":
                i += 1
            continue

        # Block comment /* ... */ (nested in Rust)
        if ch == "/" and nxt == "*":
            depth = 1
            i += 2
            while i < n and depth > 0:
                if source[i] == "\n":
                    out[i] = "\n"
                if language == "rust" and source[i] == "/" and i + 1 < n and source[i + 1] == "*":
                    depth += 1
                    i += 2
                    continue
                if source[i] == "*" and i + 1 < n and source[i + 1] == "/":
                    depth -= 1
                    i += 2
                    continue
                i += 1
            continue

        # JS/TS regex literal /pattern/flags
        if ch == "/" and language == "typescript" and regex_allowed:
            regex_end = _scan_js_regex_end(source, i)
            if regex_end != -1:
                i = regex_end
                regex_allowed = False
                continue

        # Rust raw string r"...", r#"..."#, br#"..."#
        if language == "rust" and (
            ch == "r" or (ch == "b" and nxt == "r")
        ):
            j = i + (2 if ch == "b" else 1)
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

        # Double-quoted string "..."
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
            regex_allowed = False
            continue

        # Single-quoted string (TS/JS) or char literal (Rust, avoiding lifetimes like 'a)
        if ch == "'":
            if language == "rust":
                # Char literal: 'x' or '\n' or '\u{...}'
                if i + 2 < n and source[i + 1] != "\\" and source[i + 2] == "'":
                    i += 3
                    continue
                if i + 2 < n and source[i + 1] == "\\":
                    j = i + 2
                    while j < n and source[j] != "'" and source[j] != "\n":
                        j += 1
                    if j < n and source[j] == "'":
                        i = j + 1
                        continue
                out[i] = ch
                i += 1
                continue
            i += 1
            while i < n:
                if source[i] == "\n":
                    out[i] = "\n"
                if source[i] == "\\":
                    i = _advance_escape(source, out, i)
                    continue
                if source[i] == "'":
                    i += 1
                    break
                i += 1
            regex_allowed = False
            continue

        # JS/TS template literal `...`
        if ch == "`" and language == "typescript":
            i += 1
            while i < n:
                if source[i] == "\n":
                    out[i] = "\n"
                if source[i] == "\\":
                    i = _advance_escape(source, out, i)
                    continue
                if source[i] == "`":
                    i += 1
                    break
                i += 1
            regex_allowed = False
            continue

        # Track JS/TS lexical context for `/` (regex literal vs division)
        if language == "typescript":
            if ch.isalpha() or ch in ("_", "$"):
                j = i + 1
                while j < n and (source[j].isalnum() or source[j] in ("_", "$")):
                    j += 1
                word = source[i:j]
                for k in range(i, j):
                    out[k] = source[k]
                regex_allowed = word in JS_REGEX_PRECEDING_KEYWORDS
                i = j
                continue
            if ch.isdigit():
                out[i] = ch
                regex_allowed = False
                i += 1
                continue
            if ch == "=" and nxt == ">":
                out[i] = ch
                out[i + 1] = nxt
                regex_allowed = True
                i += 2
                continue
            if ch in ("+", "-"):
                if nxt == ch:
                    out[i] = ch
                    out[i + 1] = nxt
                    regex_allowed = False
                    i += 2
                    continue
                out[i] = ch
                regex_allowed = True
                i += 1
                continue
            if not ch.isspace():
                regex_allowed = ch in JS_REGEX_PRECEDING_CHARS

        out[i] = ch
        i += 1

    return "".join(out)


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
            # Avoid treating `=>` arrow as closing angle bracket unless depth > 0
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
