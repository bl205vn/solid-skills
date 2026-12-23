"""Blank comments and string literals while keeping every offset and line break.

mask_source returns two copies of the text: one without comments (used to count
code lines) and one without comments or string contents (used to find braces,
parentheses and declarations). Token kinds are named here and chosen per
language in source_languages.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from functools import lru_cache
from typing import Callable, Optional

EndFinder = Callable[[str, int], Optional[int]]


@dataclass(frozen=True)
class TokenKind:
    opener: str        # regex that recognises the token at its first character
    comment: bool      # comments disappear from both outputs, strings only from the code copy
    end: EndFinder     # returns the exclusive end offset, or None when this is not a token


def blank(chunk: str) -> str:
    """Replace every character except line breaks with a space."""
    return "\n".join(" " * len(part) for part in chunk.split("\n"))


def _regex_end(pattern: str, flags: int = 0) -> EndFinder:
    compiled = re.compile(pattern, flags)

    def end(text: str, start: int) -> int | None:
        match = compiled.match(text, start)
        return match.end() if match and match.end() > start else None

    return end


def _nested_end(opener: str, closer: str) -> EndFinder:
    pattern = re.compile(re.escape(opener) + "|" + re.escape(closer))

    def end(text: str, start: int) -> int:
        depth = 0
        for match in pattern.finditer(text, start):
            depth += 1 if match.group() == opener else -1
            if depth == 0:
                return match.end()
        return len(text)

    return end


# A JavaScript '/' starts a regex literal only where an expression can begin.
_REGEX_LITERAL = re.compile(r"/(?![*/])(?:\\.|\[(?:\\.|[^\]\\\n])*\]|[^/\\\n\[])+/[A-Za-z]*")
_REGEX_AFTER_CHARS = "(,=:[!&|?{;+-*%~^"
_REGEX_AFTER_WORDS = {
    "return", "typeof", "case", "do", "else", "in", "of", "void", "yield",
    "await", "delete", "instanceof", "new", "throw",
}


def _js_regex_end(text: str, start: int) -> int | None:
    before = text[max(0, start - 40):start].rstrip()
    if before and before[-1] not in _REGEX_AFTER_CHARS:
        word = re.search(r"(?:[^\W\d]|\$)[\w$]*$", before)
        if not word or word.group() not in _REGEX_AFTER_WORDS:
            return None  # division
    match = _REGEX_LITERAL.match(text, start)
    return match.end() if match else None


_TEMPLATE_STOP = re.compile(r"\\.|`|\$\{", re.S)
_INTERPOLATION_STOP = re.compile(r"[{}`\"']")
_JS_QUOTED = {
    '"': re.compile(r'"(?:\\.|[^"\\\n])*"', re.S),
    "'": re.compile(r"'(?:\\.|[^'\\\n])*'", re.S),
}
_JS_STRING_AFTER_WORDS = (_REGEX_AFTER_WORDS - {"do", "in", "of", "new"}) | {"import", "from"}


def _js_string_end(text: str, start: int) -> int | None:
    """End of a JS string, or None for a stray quote in JSX text (e.g. Don't, 5\" screen)."""
    word = re.search(r"[\w$]+$", text[max(0, start - 40):start])
    if word and word.group() not in _JS_STRING_AFTER_WORDS:
        return None
    match = _JS_QUOTED[text[start]].match(text, start)
    return match.end() if match else None


def _template_end(text: str, start: int) -> int:
    """End of a JavaScript template literal, including nested ${...} code."""
    pos = start + 1
    while True:
        match = _TEMPLATE_STOP.search(text, pos)
        if match is None:
            return len(text)
        if match.group() == "`":
            return match.end()
        pos = _interpolation_end(text, match.end()) if match.group() == "${" else match.end()


def _interpolation_end(text: str, pos: int) -> int:
    depth = 1
    while True:
        match = _INTERPOLATION_STOP.search(text, pos)
        if match is None:
            return len(text)
        char = match.group()
        if char == "`":
            pos = _template_end(text, match.start())
        elif char in "\"'":
            pos = _js_string_end(text, match.start()) or match.end()
        else:
            depth += 1 if char == "{" else -1
            if depth == 0:
                return match.end()
            pos = match.end()


TOKEN_KINDS: dict[str, TokenKind] = {
    # Comments
    "slash_line": TokenKind(r"//", True, _regex_end(r"//[^\n]*")),
    "hash_line": TokenKind(r"#", True, _regex_end(r"#[^\n]*")),
    "hash_word": TokenKind(r"(?:^|(?<=[\s;|&(]))#", True, _regex_end(r"#[^\n]*")),
    "dash_line": TokenKind(r"--", True, _regex_end(r"--[^\n]*")),
    "semi_line": TokenKind(r";", True, _regex_end(r";[^\n]*")),
    "rem_line": TokenKind(r"(?i:rem\b)|::", True, _regex_end(r"[^\n]*")),
    "c_block": TokenKind(r"/\*", True, _regex_end(r"/\*.*?(?:\*/|\Z)", re.S)),
    "c_block_nested": TokenKind(r"/\*", True, _nested_end("/*", "*/")),
    "html_block": TokenKind(r"<!--", True, _regex_end(r"<!--.*?(?:-->|\Z)", re.S)),
    "ps_block": TokenKind(r"<#", True, _regex_end(r"<#.*?(?:#>|\Z)", re.S)),
    "lua_block": TokenKind(r"--\[=*\[", True, _regex_end(r"--\[(=*)\[.*?(?:\]\1\]|\Z)", re.S)),
    "ruby_block": TokenKind(r"^=begin\b", True,
                            _regex_end(r"=begin\b.*?(?:^=end\b[^\n]*|\Z)", re.S | re.M)),
    "pod_block": TokenKind(r"^=[A-Za-z]", True,
                           _regex_end(r"=[A-Za-z].*?(?:^=cut\b[^\n]*|\Z)", re.S | re.M)),
    "julia_block": TokenKind(r"#=", True, _nested_end("#=", "=#")),
    # Strings
    "triple_dq": TokenKind(r'"""', False, _regex_end(r'"""(?:\\.|[^\\])*?(?:"""|\Z)', re.S)),
    "triple_sq": TokenKind(r"'''", False, _regex_end(r"'''(?:\\.|[^\\])*?(?:'''|\Z)", re.S)),
    "cs_verbatim": TokenKind(r'(?:\$@|@\$?)"', False, _regex_end(r'(?:\$@|@\$?)"(?:[^"]|"")*"?')),
    "cpp_raw": TokenKind(r'(?<![\w])(?:u8|[uUL])?R"', False,
                         _regex_end(r'(?:u8|[uUL])?R"([^()\\\s]{0,16})\(.*?\)\1"', re.S)),
    "rust_raw": TokenKind(r'(?<![\w])b?r#*"', False, _regex_end(r'b?r(#*)".*?(?:"\1|\Z)', re.S)),
    "lua_long": TokenKind(r"\[=*\[", False, _regex_end(r"\[(=*)\[.*?(?:\]\1\]|\Z)", re.S)),
    "dq": TokenKind(r'"', False, _regex_end(r'"(?:\\.|[^"\\\n])*"?', re.S)),
    "sq": TokenKind(r"'", False, _regex_end(r"'(?:\\.|[^'\\\n])*'?", re.S)),
    "char": TokenKind(r"'", False, _regex_end(r"'(?:\\.[^'\n]{0,9}|[^'\\\n])'")),
    "dq_multi": TokenKind(r'"', False, _regex_end(r'"(?:\\.|[^"\\])*"?', re.S)),
    "sq_multi": TokenKind(r"'", False, _regex_end(r"'(?:\\.|[^'\\])*'?", re.S)),
    "sq_raw_multi": TokenKind(r"'", False, _regex_end(r"'[^']*'?")),
    "sq_doubled": TokenKind(r"'", False, _regex_end(r"'(?:[^']|'')*'?")),
    "ps_dq": TokenKind(r'"', False, _regex_end(r'"(?:`.|""|[^"`])*"?', re.S)),
    "template": TokenKind(r"`", False, _template_end),
    "bt_raw": TokenKind(r"`", False, _regex_end(r"`[^`]*`?")),
    "js_dq": TokenKind(r'"', False, _js_string_end),
    "js_sq": TokenKind(r"'", False, _js_string_end),
    "js_regex": TokenKind(r"/", False, _js_regex_end),
}


@lru_cache(maxsize=None)
def _locator(tokens: tuple[str, ...], line_start_comments: bool) -> re.Pattern | None:
    """One regex whose match ends where the next comment or string begins."""
    parts = []
    for index, name in enumerate(tokens):
        kind = TOKEN_KINDS[name]
        prefix = r"^[ \t]*" if kind.comment and line_start_comments else ""
        parts.append(f"(?P<t{index}>{prefix}(?={kind.opener}))")
    return re.compile("|".join(parts), re.M) if parts else None


def mask_source(text: str, tokens: tuple[str, ...],
                line_start_comments: bool = False) -> tuple[str, str]:
    """Return (text without comments, text without comments or string contents)."""
    locator = _locator(tuple(tokens), line_start_comments)
    if locator is None:
        return text, text
    visible: list[str] = []
    code: list[str] = []
    pos = 0
    while True:
        match = locator.search(text, pos)
        if match is None:
            break
        start = match.end()
        kind = TOKEN_KINDS[tokens[int(match.lastgroup[1:])]]
        end = kind.end(text, start)
        if end is None:  # e.g. a Rust lifetime or a division sign
            visible.append(text[pos:start + 1])
            code.append(text[pos:start + 1])
            pos = start + 1
            continue
        visible.append(text[pos:start])
        code.append(text[pos:start])
        hidden = blank(text[start:end])
        visible.append(hidden if kind.comment else text[start:end])
        code.append(hidden)
        pos = end
    visible.append(text[pos:])
    code.append(text[pos:])
    return "".join(visible), "".join(code)
