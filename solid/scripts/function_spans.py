"""Function span measurement for every supported language.

measure_functions returns (spans, note, method):
  spans   list of {name, line, total}; [] when there are none; None when not measured
  note    why spans are missing or may be incomplete, else None
  method  "ast" (exact Python parse), "heuristic" (estimated from syntax), "none"
          (the format has no functions) or None (not measured)
"""

from __future__ import annotations

import ast
import re
from pathlib import Path

from brace_spans import ANONYMOUS, estimate_brace_spans
from source_masking import blank, mask_source

_REGION_PATTERNS = {
    "script": re.compile(r"<script\b[^>]*>(.*?)(?:</script\s*>|\Z)", re.I | re.S),
    "php": re.compile(r"<\?(?:php\b|=)?(.*?)(?:\?>|\Z)", re.I | re.S),
}
_BRACE_STRATEGIES = {"c_like", "js", "keyword"}
_SAME_LEVEL_CONTINUATION = re.compile(r"(?:rescue|ensure|else|elsif|catch|after)\b")
_END = re.compile(r"end\b")


def measure_functions(path: Path, source: bytes, text: str, code_only: str, spec):
    """`text` has normalized line breaks; `code_only` is `text` with comments and strings blanked."""
    strategy = spec.spans if spec else None
    if strategy is None:
        label = spec.name if spec else (path.suffix or path.name)
        return None, f"Function spans are not measured for {label} files.", None
    if strategy == "none":
        return [], None, "none"
    if strategy == "python":
        return _python_spans(path, source)
    if spec.regions:
        code_only = mask_source(_keep_regions(text, spec.regions), spec.region_tokens)[1]
    if strategy in _BRACE_STRATEGIES:
        spans, note = estimate_brace_spans(code_only, spec)
    elif strategy == "end":
        spans, note = _end_aligned_spans(code_only, spec.patterns)
    else:
        spans, note = _indented_spans(code_only, spec.patterns[0])
    return spans, note, "heuristic"


def _python_spans(path: Path, source: bytes):
    try:
        tree = ast.parse(source, filename=str(path))
    except (SyntaxError, ValueError, RecursionError) as exc:
        return None, f"Cannot parse Python: {exc}", None
    functions = [
        {"name": node.name, "line": node.lineno, "total": node.end_lineno - node.lineno + 1}
        for node in ast.walk(tree)
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
    ]
    return sorted(functions, key=lambda f: f["line"]), None, "ast"


def _keep_regions(text: str, kind: str) -> str:
    """Blank everything outside <script> or <?php ?> regions, keeping offsets."""
    parts, pos = [], 0
    for match in _REGION_PATTERNS[kind].finditer(text):
        parts.append(blank(text[pos:match.start(1)]))
        parts.append(match.group(1))
        pos = match.end(1)
    parts.append(blank(text[pos:]))
    return "".join(parts)


def _indent(line: str) -> int:
    expanded = line.expandtabs(4)
    return len(expanded) - len(expanded.lstrip())


def _first_name(match: re.Match) -> str:
    for key in ("name", "target"):
        value = match.groupdict().get(key)
        if value:
            return value
    return ANONYMOUS


def _end_aligned_spans(code_only: str, patterns: tuple[str, ...]):
    """`def`/`function` ... `end`, where `end` starts a line at the opener's indentation."""
    opener, one_liner = re.compile(patterns[0]), re.compile(patterns[1])
    lines = code_only.split("\n")
    spans, unmatched = [], 0
    for index, line in enumerate(lines):
        match = opener.search(line)
        if match is None:
            continue
        if one_liner.search(line[match.end():]) and not _next_line_deeper(lines, index):
            last = index
        else:
            last = _aligned_end(lines, index)
        if last is None:
            unmatched += 1
            continue
        spans.append({"name": _first_name(match), "line": index + 1, "total": last - index + 1})
    note = f"{unmatched} function end(s) not found at the opening indentation." if unmatched else None
    return spans, note


def _next_line_deeper(lines: list[str], index: int) -> bool:
    for line in lines[index + 1:]:
        if line.strip():
            return _indent(line) > _indent(lines[index])
    return False


def _aligned_end(lines: list[str], index: int) -> int | None:
    indent = _indent(lines[index])
    for number in range(index + 1, len(lines)):
        stripped = lines[number].strip()
        if not stripped or _indent(lines[number]) > indent:
            continue
        if _indent(lines[number]) < indent:
            return None
        if _END.match(stripped):
            return number
        if not _SAME_LEVEL_CONTINUATION.match(stripped):
            return None
    return None


def _indented_spans(code_only: str, pattern: str):
    """`func name(...):` followed by its more-indented body; trailing blanks excluded."""
    opener = re.compile(pattern)
    lines = code_only.split("\n")
    spans = []
    for index, line in enumerate(lines):
        match = opener.match(line)
        if match is None:
            continue
        header_end = _header_end(lines, index, match.end() - 1)
        last = header_end
        for number in range(header_end + 1, len(lines)):
            if not lines[number].strip():
                continue
            if _indent(lines[number]) <= _indent(line):
                break
            last = number
        spans.append({"name": match.group("name"), "line": index + 1, "total": last - index + 1})
    return spans, None


def _header_end(lines: list[str], index: int, column: int) -> int:
    """Line where the parameter list opened at (index, column) closes."""
    depth = 0
    for number in range(index, len(lines)):
        segment = lines[number][column:] if number == index else lines[number]
        for char in segment:
            if char == "(":
                depth += 1
            elif char == ")":
                depth -= 1
                if depth == 0:
                    return number
    return index
