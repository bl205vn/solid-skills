"""Estimate function spans in brace-delimited languages.

The input has comments and string contents blanked (source_masking), so every
brace and parenthesis left is structural. For each '{' the declaration text since
the previous ';', '{' or '}' at the same nesting level (its header) decides whether
the block is a function body and where the name is. A span runs from the line of
the name (or of an anonymous function's parameters) to the closing '}'.
Results are estimates: macros and unusual layouts can hide or add a span.
"""

from __future__ import annotations

import bisect
import re
from dataclasses import dataclass
from functools import lru_cache

from source_masking import blank

ANONYMOUS = "<anonymous>"
CLASS = "class"   # decision: the block is a type, namespace or anonymous class body
_STOP = "stop"    # a control statement (if, for, catch...) owns the block

_STRUCTURE = re.compile(r"[()\[\]{};]")
_PARENS = re.compile(r"[()]")
_DIRECTIVE = re.compile(r"^[ \t]*#(?:[^\n]*\\\n)*[^\n]*", re.M)


@dataclass
class Block:
    header_start: int
    open: int
    parent: int | None
    close: int | None = None
    kind: str = "other"     # "function", "class" or "other"
    in_code: bool = False   # nested inside a function body


def scan_blocks(code: str) -> tuple[list[Block], bool]:
    """Pair braces and record where each brace's header starts, in opening order."""
    blocks: list[Block] = []
    frames: list[list] = [[None, 0]]  # [opening char or None, offset after last boundary]
    open_blocks: list[int] = []
    balanced = True
    for match in _STRUCTURE.finditer(code):
        char, pos = match.group(), match.start()
        if char in "([":
            frames.append([char, pos + 1])
        elif char in ")]":
            if frames[-1][0] == ("(" if char == ")" else "["):
                frames.pop()
        elif char == ";":
            frames[-1][1] = pos + 1
        elif char == "{":
            blocks.append(Block(frames[-1][1], pos, open_blocks[-1] if open_blocks else None))
            open_blocks.append(len(blocks) - 1)
            frames.append(["{", pos + 1])
        else:
            while len(frames) > 1 and frames[-1][0] != "{":
                frames.pop()  # drop parentheses left open inside the block
            if len(frames) > 1:
                frames.pop()
                blocks[open_blocks.pop()].close = pos
            else:
                balanced = False
            frames[-1][1] = pos + 1
    return blocks, balanced and not open_blocks


def estimate_brace_spans(code: str, spec) -> tuple[list[dict], str | None]:
    """Return ({name, line, total} spans, note) for a masked brace-language source."""
    if spec.preprocessor:
        code = _DIRECTIVE.sub(lambda match: blank(match.group()), code)
    decide = {"c_like": _c_like_decl, "js": _js_decl, "keyword": _keyword_decl}[spec.spans]
    line_starts = [0] + [match.end() for match in re.finditer("\n", code)]
    blocks, balanced = scan_blocks(code)
    spans = []
    for block in blocks:
        parent = blocks[block.parent] if block.parent is not None else None
        block.in_code = parent is not None and (
            parent.kind == "function" or (parent.kind == "other" and parent.in_code))
        decision = decide(code[block.header_start:block.open], block.in_code, spec)
        if decision == CLASS:
            block.kind = "class"
        elif decision is not None:
            block.kind = "function"
            name, offset = decision
            if block.close is not None:
                first = bisect.bisect_right(line_starts, block.header_start + offset)
                last = bisect.bisect_right(line_starts, block.close)
                spans.append({"name": name, "line": first, "total": last - first + 1})
    spans.sort(key=lambda span: span["line"])
    note = None if balanced else "Unbalanced braces; some spans may be missing or wrong."
    return spans, note


def match_paren(text: str, open_pos: int) -> int | None:
    depth = 0
    for match in _PARENS.finditer(text, open_pos):
        depth += 1 if match.group() == "(" else -1
        if depth == 0:
            return match.start()
    return None


def match_paren_back(text: str, close_pos: int) -> int | None:
    depth = 0
    for match in reversed(list(_PARENS.finditer(text, 0, close_pos + 1))):
        depth += 1 if match.group() == ")" else -1
        if depth == 0:
            return match.start()
    return None


# --- Names assigned to anonymous functions -------------------------------------------

_ASSIGNED = re.compile(
    r"(?P<name>#?(?:[^\W\d]|\$)[\w$]*(?:\s*\.\s*#?(?:[^\W\d]|\$)[\w$]*)*)\s*(?::[^=;{}()]*)?=\s*$")
_PROPERTY = re.compile(r"(?P<name>(?:[^\W\d]|\$)[\w$]*)\s*:\s*$")
_ASYNC_OR_GENERIC = re.compile(r"(?:\basync\s*)?(?:<[^<>]*>\s*)?$")


def _assigned_name(before: str) -> tuple[str, int] | None:
    """Name from `name = ` or `name: ` directly before a function expression."""
    match = _ASSIGNED.search(before) or _PROPERTY.search(before)
    if match is None:
        return None
    return re.sub(r"\s+", "", match.group("name")), match.start("name")


def _without_async_or_generic(before: str) -> str:
    return before[:_ASYNC_OR_GENERIC.search(before).start()]


# --- Lambdas ------------------------------------------------------------------------

_ARROW_PARAMS_CLOSE = re.compile(r"\)\s*(?::[^;{}()=]*)?$")
_TRAILING_IDENT = re.compile(r"(?:[^\W\d]|\$)[\w$]*$")
_NOT_PARAMS = {"default", "case", "else", "return"}
_CASE = re.compile(r"(?<![\w$])case\b")
_CPP_LAMBDA = re.compile(
    r"(?:^|(?<=[(,={};:?!&|])|(?<=\breturn))\s*\[[^\[\]]*\]\s*(?:<[^<>]*>\s*)?"
    r"(?:\([^;{}]*\)\s*)?(?:(?:mutable|constexpr|consteval|static|noexcept)\s*)*(?:->\s*[^;{}]+)?$")
_RUST_CLOSURE = re.compile(
    r"(?:^|(?<=[(,={};:])|(?<=\breturn)|(?<=\bmove))\s*(?:move\s*)?\|[^|]*\|\s*(?:->\s*[^;{}|]+)?$")
_DART_ASYNC = re.compile(r"\s*(?:async\*?|sync\*)?\s*$")


def _arrow_decl(header: str, arrow: str) -> tuple[str, int] | None:
    """`(params) => {` / `x -> {` with an optional assigned name."""
    body = header.rstrip()
    if not body.endswith(arrow):
        return None
    body = body[:-len(arrow)].rstrip()
    close = _ARROW_PARAMS_CLOSE.search(body)
    if close:
        params = match_paren_back(body, close.start())
    else:
        ident = _TRAILING_IDENT.search(body)
        params = ident.start() if ident and ident.group() not in _NOT_PARAMS else None
    if params is None:
        return None
    return _assigned_name(_without_async_or_generic(body[:params])) or (ANONYMOUS, params)


def _bracketed_lambda(header: str, pattern: re.Pattern, opener: str) -> tuple[str, int] | None:
    match = pattern.search(header)
    if match is None:
        return None
    start = header.index(opener, match.start())
    return _assigned_name(header[:start]) or (ANONYMOUS, start)


def _lambda_decl(header: str, style: str | None) -> tuple[str, int] | None:
    if style == "=>":
        return _arrow_decl(header, "=>")
    if style == "->":  # Java; `case X -> {` is a switch rule, not a lambda
        return None if _CASE.search(header) else _arrow_decl(header, "->")
    if style == "[]":
        return _bracketed_lambda(header, _CPP_LAMBDA, "[")
    if style == "|":
        return _bracketed_lambda(header, _RUST_CLOSURE, "|")
    return None


def _paren_anonymous(header: str) -> int | None:
    """Dart-style `(params) {` passed as an argument or assigned."""
    body = header[:_DART_ASYNC.search(header).start()]
    if not body.endswith(")"):
        return None
    start = match_paren_back(body, len(body) - 1)
    if start is None:
        return None
    before = body[:start].rstrip()
    return start if not before or before[-1] in "(,:=?" else None


# --- `name(params) {` declarations (C family, Java, C#, Dart, JS methods) -------------

_CANDIDATE = re.compile(
    r"(?<![\w$#~])(?P<name>operator\s*(?:\(\s*\)|\[\s*\]|new\b|delete\b|[^\w\s(]{1,3})"
    r"|#?~?(?:[^\W\d]|\$)[\w$]*(?:\s*(?:::|\.)\s*~?(?:[^\W\d]|\$)[\w$]*)*)"
    r"\s*(?:<[^<>;{}()]*(?:<[^<>;{}()]*>[^<>;{}()]*)*>\s*)?\(")
_CONTROL = {
    "if", "for", "foreach", "while", "switch", "catch", "using", "lock", "fixed",
    "synchronized", "with", "when", "elif", "elseif", "until", "unless", "constexpr",
    "return", "do", "else", "try", "case", "throw", "await", "yield",
}
_SKIP = {
    "sizeof", "typeof", "alignof", "alignas", "decltype", "noexcept", "requires", "new",
    "delete", "base", "super", "this", "nameof", "default", "static_assert",
    "__attribute__", "__declspec", "throws",
}
_EXPRESSION_WORDS = {
    "return", "else", "case", "await", "yield", "in", "of", "is", "as", "and", "or",
    "not", "typeof", "instanceof", "delete", "throw", "goto", "do", "then",
}
_CLASS_WORDS = {"class", "struct", "record", "interface", "enum", "union"}
_CLASS_HEADER = re.compile(
    r"(?<![\w$.])(?:class|struct|interface|enum|record|union|namespace|module|trait|impl)\b")
_JS_TAIL = re.compile(r"\s*(?::[^;{}]*)?$")


def _preceding(header: str, start: int) -> str:
    """Classify the text before a candidate name: start, type, comma, new, class or expression."""
    before = header[:start].rstrip()
    if not before:
        return "start"
    last = before[-1]
    if last.isalnum() or last in "_$":
        word = re.search(r"[\w$]+$", before).group()
        if word == "new":
            return "new"
        if word in _CLASS_WORDS:
            return "class"
        return "expression" if word in _EXPRESSION_WORDS else "type"
    if last in ">*&]?@):":
        return "expression" if before.endswith(("=>", "->")) else "type"
    return "comma" if last == "," else "expression"


def _named_candidate(header: str, in_code: bool, js: bool):
    """Rightmost `name(...)` that reads as a declaration, CLASS, _STOP or None."""
    for match in reversed(list(_CANDIDATE.finditer(header))):
        close = match_paren(header, match.end() - 1)
        if close is None:
            continue
        name = re.sub(r"\s+", "", match.group("name"))
        short = re.split(r"::|\.", name)[-1].lstrip("~#")
        if short in _CONTROL:
            return _STOP
        if short in _SKIP or (js and not _JS_TAIL.match(header, close + 1)):
            continue
        where = _preceding(header, match.start("name"))
        if where in ("new", "class"):
            return CLASS
        # Inside a function body a bare `NAME(...) {` is a macro call, except in JavaScript.
        if where == "type" or (where == "start" and (js or not in_code)) or (js and where == "comma"):
            return name, match.start("name")
    return None


def _c_like_decl(header: str, in_code: bool, spec):
    found = _lambda_decl(header, spec.lambda_style) or _named_candidate(header, in_code, js=False)
    if found == _STOP:
        return None
    if found:
        return found
    if spec.lambda_style == "paren":
        start = _paren_anonymous(header)
        if start is not None:
            return ANONYMOUS, start
    return CLASS if _CLASS_HEADER.search(header) else None


_JS_FUNCTION = re.compile(
    r"(?<![\w$.])function\b\s*\*?\s*(?P<name>(?:[^\W\d]|\$)[\w$]*)?\s*(?:<[^<>]*>\s*)?\(")


def _js_decl(header: str, in_code: bool, spec):
    arrow = _arrow_decl(header, "=>")
    if arrow:
        return arrow
    for match in reversed(list(_JS_FUNCTION.finditer(header))):
        close = match_paren(header, match.end() - 1)
        if close is None or not _JS_TAIL.match(header, close + 1):
            continue
        if match.group("name"):
            return match.group("name"), match.start("name")
        before = _without_async_or_generic(header[:match.start()])
        return _assigned_name(before) or (ANONYMOUS, match.start())
    found = _named_candidate(header, in_code, js=True)
    if found == _STOP:
        return None
    if found:
        return found
    return CLASS if _CLASS_HEADER.search(header) else None


# --- Keyword declarations (Go func, Rust fn, Kotlin fun, PHP function...) -------------

_GROUP = re.compile(r"\([^()]*\)|\[[^\[\]]*\]")
_CONTINUATION = re.compile(r"(?:->|:|=|\.|,|\||&|where\b|throws\b|rethrows\b|async\b)")


@lru_cache(maxsize=None)
def _compiled(patterns: tuple[str, ...]) -> tuple[re.Pattern, ...]:
    return tuple(re.compile(pattern) for pattern in patterns)


def _reaches_brace(header: str, match: re.Match, newline_statements: bool) -> bool:
    """True when the declaration continues up to the brace rather than ending earlier."""
    has_open = "open" in match.re.groupindex and match.group("open") is not None
    if has_open:
        close = match_paren(header, match.start("open"))
        if close is None:
            return False
        tail = header[close + 1:]
    else:
        tail = header[match.end():]
    if not newline_statements:
        return True
    previous = None
    while previous != tail:  # multi-line result lists count as one line
        previous, tail = tail, _GROUP.sub("", tail)
    return all(not line.strip() or _CONTINUATION.match(line.strip())
               for line in tail.split("\n")[1:])


def _keyword_decl(header: str, in_code: bool, spec):
    if spec.lambda_style:
        closure = _lambda_decl(header, spec.lambda_style)
        if closure:
            return closure
    best = None
    for pattern in _compiled(spec.patterns):
        for match in pattern.finditer(header):
            if best is not None and match.start() <= best.start():
                continue
            depth = header.count("(", 0, match.start()) - header.count(")", 0, match.start())
            if depth == 0 and _reaches_brace(header, match, spec.newline_statements):
                best = match
    if best is None:
        return None
    for key, value in best.groupdict().items():
        if key.startswith("name") and value:
            return value, best.start(key)
    return ANONYMOUS, best.start()
