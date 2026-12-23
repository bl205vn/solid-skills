"""Per-language rules: comment and string syntax, indent width and function span strategy.

Add a language by adding one LanguageSpec and its file extensions to LANGUAGES.
Span strategies are implemented in function_spans and brace_spans:
  python  exact spans from the Python AST
  c_like  brace bodies after `name(...)` declarations (C, C++, C#, Java, Dart...)
  js      like c_like plus `function`, arrow functions and object methods
  keyword brace bodies after a declaration keyword (Go `func`, Rust `fn`...)
  end     `def`/`function` ... `end` aligned at the same indentation (Ruby, Lua...)
  indent  body is the following more-indented lines (GDScript)
  none    the format has no functions (data, styles, markup)
  None    functions exist but are not measured
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class LanguageSpec:
    name: str
    tokens: tuple[str, ...] = ()        # source_masking.TOKEN_KINDS names, in match priority
    line_start_comments: bool = False   # comments count only at line start (markup, config)
    indent_width: int = 4               # spaces per MaxIndent level
    spans: str | None = None            # strategy name, see module docstring
    patterns: tuple[str, ...] = ()      # declaration regexes for keyword, end and indent strategies
    lambda_style: str | None = None     # "=>", "->", "[]", "|" or "paren" block lambdas
    newline_statements: bool = False    # statements may end at a line break without ';'
    preprocessor: bool = False          # ignore '#' directive lines when matching braces
    regions: str | None = None          # "script" or "php": only these regions hold measured code
    region_tokens: tuple[str, ...] = () # tokens for code inside regions
    by_default: bool = True             # scanned without --ext or --include-all


C_TOKENS = ("c_block", "slash_line", "dq", "char")
JS_TOKENS = ("c_block", "slash_line", "template", "js_dq", "js_sq", "js_regex")
MARKUP_TOKENS = ("html_block",)

_C = LanguageSpec("c", C_TOKENS, spans="c_like", preprocessor=True)
_CPP = LanguageSpec("c++", ("c_block", "slash_line", "cpp_raw", "dq", "char"),
                    spans="c_like", lambda_style="[]", preprocessor=True)
_CSHARP = LanguageSpec("c#", ("c_block", "slash_line", "triple_dq", "cs_verbatim", "dq", "char"),
                       spans="c_like", lambda_style="=>", preprocessor=True)
_JAVA = LanguageSpec("java", ("c_block", "slash_line", "triple_dq", "dq", "char"),
                     spans="c_like", lambda_style="->")
_GROOVY = LanguageSpec("groovy", ("c_block", "slash_line", "triple_dq", "triple_sq", "dq", "sq"),
                       spans="c_like")
_DART = LanguageSpec("dart", ("c_block_nested", "slash_line", "triple_dq", "triple_sq", "dq", "sq"),
                     indent_width=2, spans="c_like", lambda_style="paren")
_JS = LanguageSpec("javascript", JS_TOKENS, indent_width=2, spans="js")
_SHADER = LanguageSpec("shader", C_TOKENS, spans="c_like", preprocessor=True)

_GO = LanguageSpec("go", ("c_block", "slash_line", "bt_raw", "dq", "char"), spans="keyword",
                   newline_statements=True, patterns=(
                       r"(?<![\w.])func\b\s*(?:\([^()]*\)\s*)?(?P<name>[^\W\d]\w*)?\s*"
                       r"(?:\[[^\]]*\]\s*)?(?P<open>\()",))
_RUST = LanguageSpec("rust", ("c_block_nested", "slash_line", "rust_raw", "dq", "char"),
                     spans="keyword", lambda_style="|", patterns=(
                         r"(?<![\w])fn\s+(?P<name>[^\W\d]\w*)\s*(?:<[^{};]*?>\s*)?(?P<open>\()",))
_SWIFT = LanguageSpec("swift", ("c_block_nested", "slash_line", "triple_dq", "dq"), spans="keyword",
                      newline_statements=True, patterns=(
                          r"(?<![\w.])func\s+(?P<name>[^\W\d]\w*|[^\s\w(<]+)\s*"
                          r"(?:<[^{}]*?>\s*)?(?P<open>\()",
                          r"(?<![\w.])(?P<name>init)[?!]?\s*(?:<[^{}]*?>\s*)?(?P<open>\()",
                          r"(?<![\w.])(?P<name>subscript)\s*(?:<[^{}]*?>\s*)?(?P<open>\()",
                          r"(?<![\w.])(?P<name>deinit)\s*$"))
_KOTLIN = LanguageSpec("kotlin", ("c_block_nested", "slash_line", "triple_dq", "dq", "char"),
                       spans="keyword", newline_statements=True, patterns=(
                           r"(?<![\w.])fun\s+(?:<[^{}]*?>\s*)?(?:[\w.<>?]+\.)?"
                           r"(?P<name>[^\W\d]\w*|`[^`]+`)\s*(?P<open>\()",
                           r"(?<![\w.])fun\s*(?P<open>\()",
                           r"(?<![\w.])(?P<name>constructor)\s*(?P<open>\()",
                           r"(?<![\w.])(?P<name>init)\s*$"))
_SCALA = LanguageSpec("scala", ("c_block_nested", "slash_line", "triple_dq", "dq", "char"),
                      indent_width=2, spans="keyword", newline_statements=True, patterns=(
                          r"(?<![\w.])def\s+(?P<name>[^\W\d]\w*|[^\s\w(\[:]+)\s*"
                          r"(?:\[[^{}]*?\]\s*)?(?P<open>\()?",))
_PHP = LanguageSpec("php", ("c_block", "slash_line", "hash_line", "dq_multi", "sq_multi"),
                    spans="keyword", regions="php",
                    region_tokens=("c_block", "slash_line", "hash_line", "dq_multi", "sq_multi"),
                    patterns=(r"(?<![\w$>])function\s*&?\s*(?P<name>[^\W\d]\w*)?\s*(?P<open>\()",))
_SOLIDITY = LanguageSpec("solidity", C_TOKENS, spans="keyword", patterns=(
    r"(?<![\w.])(?:function|modifier)\s+(?P<name>\w+)\s*(?P<open>\()",
    r"(?<![\w.])(?P<name>constructor|receive|fallback)\s*(?P<open>\()"))
_ZIG = LanguageSpec("zig", ("slash_line", "dq", "char"), spans="keyword", patterns=(
    r"(?<![\w.])fn\s+(?P<name>[^\W\d]\w*)\s*(?P<open>\()",))
_R = LanguageSpec("r", ("hash_line", "dq_multi", "sq_multi", "bt_raw"), indent_width=2,
                  spans="keyword", newline_statements=True, patterns=(
                      r"(?:(?P<name>(?:[^\W\d_]|\.)[\w.]*)\s*(?:<<?-|=)\s*)?(?<![\w.])function\s*(?P<open>\()",
                      r"(?<![\w.])\\\s*(?P<open>\()"))
_PERL = LanguageSpec("perl", ("pod_block", "hash_word", "dq_multi", "sq_multi"), spans="keyword",
                     patterns=(
                         r"(?<![\w$@%&])sub\s+(?P<name>[\w:']+)\s*(?:\([^)]*\)\s*)?"
                         r"(?::\s*\w+(?:\([^)]*\))?\s*)*$",
                         r"(?<![\w$@%&])sub\s*(?:\([^)]*\)\s*)?$"))
_SHELL = LanguageSpec("shell", ("hash_word", "dq_multi", "sq_raw_multi"), spans="keyword",
                      newline_statements=True, patterns=(
                          r"(?:^|(?<=[\s;&|]))(?:function\s+(?P<name>[^\s(){};|&]+)(?:\s*\(\s*\))?"
                          r"|(?P<name2>[^\W\d][\w.:@-]*)\s*\(\s*\))\s*$",))
_POWERSHELL = LanguageSpec("powershell", ("ps_block", "hash_line", "ps_dq", "sq_doubled"),
                           spans="keyword", newline_statements=True, patterns=(
                               r"(?i)(?<![\w-])(?:function|filter|workflow)\s+(?P<name>[\w.:-]+)\s*"
                               r"(?:\([^)]*\)\s*)?$",))

_RUBY = LanguageSpec("ruby", ("ruby_block", "hash_line", "dq_multi", "sq_multi"), indent_width=2,
                     spans="end", patterns=(
                         r"^\s*(?:(?:private|protected|public|module_function)\s+)?def\s+"
                         r"(?P<name>(?:self\.)?[^\W\d]\w*[?!=]?|[^\s(;]+)",
                         r"^(?:\s*\([^)]*\))?\s*=(?!=)|\bend\b[\s;)]*$"))
_LUA = LanguageSpec("lua", ("lua_block", "dash_line", "lua_long", "dq", "sq"), indent_width=2,
                    spans="end", patterns=(
                        r"(?:(?:local\s+)?(?P<target>[^\W\d][\w.:]*)\s*=\s*)?(?<![\w.:])function\b\s*"
                        r"(?P<name>[^\W\d][\w.:]*)?\s*\(",
                        r"\bend\b[\s,;)}]*$"))
_ELIXIR = LanguageSpec("elixir", ("hash_line", "triple_dq", "dq_multi", "sq_multi"), indent_width=2,
                       spans="end", patterns=(
                           r"^\s*(?:def|defp|defmacro|defmacrop|defguard|defguardp|defn|defnp)\s+"
                           r"(?P<name>[^\W\d]\w*[?!]?)",
                           r",\s*do:"))
_JULIA = LanguageSpec("julia", ("julia_block", "hash_line", "triple_dq", "dq_multi", "char"),
                      spans="end", patterns=(
                          r"^\s*(?:@\w+\s+)*(?:function|macro)\s+(?P<name>[^\W\d][\w.!]*)",
                          r"\bend\b\s*$"))
_PYTHON = LanguageSpec("python", ("hash_line", "triple_dq", "triple_sq", "dq", "sq"), spans="python")
_GDSCRIPT = LanguageSpec("gdscript", ("hash_line", "triple_dq", "triple_sq", "dq", "sq"),
                         spans="indent", patterns=(
                             r"^[ \t]*(?:static\s+)?func\s+(?P<name>[^\W\d]\w*)\s*\(",))

_SQL = LanguageSpec("sql", ("c_block", "dash_line", "sq_doubled", "dq"))
_HTML = LanguageSpec("html", MARKUP_TOKENS, line_start_comments=True, indent_width=2,
                     spans="js", regions="script", region_tokens=JS_TOKENS)
_VUE = LanguageSpec("vue", ("html_block", "c_block", "slash_line"), line_start_comments=True,
                    indent_width=2, spans="js", regions="script", region_tokens=JS_TOKENS)
_CSS = LanguageSpec("css", ("c_block", "dq", "sq"), indent_width=2, spans="none")
_SCSS = LanguageSpec("scss", ("c_block", "slash_line", "dq", "sq"), indent_width=2,
                     spans="keyword", patterns=(
                         r"@(?:mixin|function)\s+(?P<name>[\w-]+)\s*(?:\([^)]*\)\s*)?$",))

# Data and markup formats: Total and comment-aware Code only.
_JSON = LanguageSpec("json", ("dq",), indent_width=2, spans="none", by_default=False)
_JSONC = LanguageSpec("jsonc", ("c_block", "slash_line", "dq"), indent_width=2, spans="none",
                      by_default=False)
_XML = LanguageSpec("xml", MARKUP_TOKENS, line_start_comments=True, indent_width=2, spans="none",
                    by_default=False)
_YAML = LanguageSpec("yaml", ("hash_word", "dq", "sq"), indent_width=2, spans="none",
                     by_default=False)
_TOML = LanguageSpec("toml", ("hash_line", "triple_dq", "triple_sq", "dq", "sq"), spans="none",
                     by_default=False)
_INI = LanguageSpec("ini", ("semi_line", "hash_line"), line_start_comments=True, spans="none",
                    by_default=False)
_HASH_CONFIG = LanguageSpec("config", ("hash_line",), line_start_comments=True, spans="none",
                            by_default=False)
_TABLE = LanguageSpec("table", (), spans="none", by_default=False)
_MARKDOWN = LanguageSpec("markdown", MARKUP_TOKENS, line_start_comments=True, spans="none",
                         by_default=False)
_BATCH = LanguageSpec("batch", ("rem_line",), line_start_comments=True, by_default=False)

LANGUAGES: dict[LanguageSpec, tuple[str, ...]] = {
    _C: (".c", ".h"),
    _CPP: (".cpp", ".cc", ".cxx", ".c++", ".hpp", ".hh", ".hxx", ".ino", ".cu", ".cuh"),
    _CSHARP: (".cs",),
    _JAVA: (".java",),
    _GROOVY: (".groovy", ".gradle"),
    _DART: (".dart",),
    _JS: (".js", ".jsx", ".mjs", ".cjs", ".ts", ".tsx", ".mts", ".cts"),
    _SHADER: (".glsl", ".vert", ".frag", ".geom", ".comp", ".hlsl", ".cginc", ".shader"),
    _GO: (".go",),
    _RUST: (".rs",),
    _SWIFT: (".swift",),
    _KOTLIN: (".kt", ".kts"),
    _SCALA: (".scala",),
    _PHP: (".php", ".phtml"),
    _SOLIDITY: (".sol",),
    _ZIG: (".zig",),
    _R: (".r",),
    _PERL: (".pl", ".pm"),
    _SHELL: (".sh", ".bash", ".zsh", ".ksh"),
    _POWERSHELL: (".ps1", ".psm1"),
    _RUBY: (".rb", ".rake"),
    _LUA: (".lua",),
    _ELIXIR: (".ex", ".exs"),
    _JULIA: (".jl",),
    _PYTHON: (".py", ".pyw", ".pyi"),
    _GDSCRIPT: (".gd",),
    _SQL: (".sql",),
    _HTML: (".html", ".htm", ".xhtml"),
    _VUE: (".vue", ".svelte"),
    _CSS: (".css",),
    _SCSS: (".scss", ".less"),
    _JSON: (".json", ".tmj", ".tsj"),
    _JSONC: (".jsonc", ".json5"),
    _XML: (".xml", ".tmx", ".svg", ".xaml", ".csproj", ".props", ".targets", ".resx", ".plist"),
    _YAML: (".yaml", ".yml"),
    _TOML: (".toml",),
    _INI: (".ini", ".cfg", ".conf", ".editorconfig"),
    _HASH_CONFIG: (".env", ".properties", ".gitignore", ".dockerignore", ".makefile",
                   ".dockerfile"),
    _TABLE: (".csv", ".tsv"),
    _MARKDOWN: (".md", ".markdown"),
    _BATCH: (".bat", ".cmd"),
}

EXTENSIONS: dict[str, LanguageSpec] = {
    ext: spec for spec, exts in LANGUAGES.items() for ext in exts
}
DEFAULT_EXTENSIONS = frozenset(ext for ext, spec in EXTENSIONS.items() if spec.by_default)

# Unknown text files keep the historical rule: '//' and '/*' comments only at line start.
FALLBACK_SPEC = LanguageSpec("text", ("c_block", "slash_line"), line_start_comments=True)


def file_type_keys(path: Path) -> tuple[str, ...]:
    """Lookup keys for a path: its suffix, plus '.name' for dotfiles and extensionless names
    such as '.env', 'Makefile' or 'Dockerfile' ('.makefile', '.dockerfile')."""
    name = path.name.lower()
    keys = [path.suffix.lower()] if path.suffix else []
    if name.startswith(".env.") or name == ".env":
        keys.append(".env")
    elif not path.suffix or name.startswith("."):
        keys.append(name if name.startswith(".") else f".{name}")
    return tuple(keys)


def language_for(path: Path) -> LanguageSpec | None:
    for key in reversed(file_type_keys(path)):
        if key in EXTENSIONS:
            return EXTENSIONS[key]
    return None
