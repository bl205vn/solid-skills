# Measuring a source change

Use the levels and decisions in [the workflow](../SKILL.md#measure-and-decide). The script is a standard-library Python 3.8+ CLI. Git is needed only for Git discovery. It reads the current contents on disk. It does not save a baseline or compare revisions.

## Capture comparable results

Run from the same project directory with unchanged options, once before touching each target and again after the final edit. Substitute real paths. For example, with two Python targets, retain the first output in the session or in a temporary location outside the scan.

```text
python "<skill_dir>/scripts/file_metrics.py" "src/orders.py" "tests/test_orders.py" --review --top 0 --json
python "<skill_dir>/scripts/file_metrics.py" --git-changed --review --top 0 --json
python "<skill_dir>/scripts/file_metrics.py" . --top 0
```

The first command provides comparable snapshots. The second is a cross-check for missed paths. A clean checkout may have zero matches before editing. The third is a broad inventory for tasks that warrant it. Default output shows up to 30 files ranked by estimated code lines. `--top 0` shows all. The summary includes all matches even if rows are truncated.

Compare by file and enclosing symbol, using line numbers to disambiguate. Inspect additions, removals, moved methods and partial definitions together. A file going from 810 to 795 still needs Strict Review. Example justification for keeping it together:

> The currency table fell from 810 to 795 lines. The importer looks up one sorted list by code. Splitting by region would scatter cross-region duplicates and complicate lookup. The remaining risk is a missed duplicate. The full key uniqueness and import round-trip checks passed.

Use actual results. “Legacy file” or “cleaner” alone explains no decision.

## Discovery and coverage

- Explicit paths and Git results are combined and deduplicated by resolved path. With neither, scan the working directory. `--git-changed` uses Git status across the repository including staged, unstaged and untracked files, even from a subdirectory. It reads the working copy once, including unstaged edits over the index. Renames use the destination. Deleted files, ignored untracked files and directories such as submodules have no row through Git discovery. Review deletions from the baseline and diff. Check the index separately if delivering staged contents.
- `--ext py,js,tmx` replaces the built-in extension list (dotfiles and extensionless names such as `.env`, `Makefile` and `Dockerfile` also match by name). `--include-all` bypasses extension checks. Directory scans and Git discovery prune default exclusions such as `build`, `vendor` and `node_modules` (`packages` is scanned by default for monorepos and Unity). `--exclude generated,lib/cache,src/debug.py` adds file or directory names anywhere and paths relative to each scan root or Git root, case-insensitively. Changed files hidden by exclusions during `--git-changed` are listed in `note` and are not measured unless passed explicitly. Explicitly named files bypass exclusions but still need a matching extension or `--include-all`. Plain directory walks do not apply Git ignore rules.
- Check `files_scanned`, `files_shown`, `files`, `note`, `function_method` and each `function_note` against the intended set. Missing explicit inputs, unavailable Git and skipped reads can leave valid rows and exit zero. Data, config and markup formats (such as `.json`, `.csv`, `.ini`, `.env`, `.xml`, `.tmx`, `.yaml`, `.toml`, `.md`) are opt-in via `--ext` or `--include-all` so default directory scans stay focused on code. Retry explicit paths with the appropriate extension option. Check for uncommitted user edits before attributing changes to this task.

## What the numbers mean

- `total` counts physical lines, including blanks and comments. LF, CRLF and CR delimit lines. A final line without a terminator counts. `blank` counts whitespace-only lines. Text uses UTF-8 with optional BOM and replacement for invalid bytes. A NUL in the first 4096 bytes causes a skip, which can include UTF-16 text.
- `code` counts lines that still have non-whitespace characters after language-specific line and block comments are blanked while preserving string literals (`//`, `/* */`, `#`, `--`, `--[[ ]]`, `;`, `<!-- -->`, `<# #>`, `=begin/=end`, `#=/=#`, POD, `REM`). `max_indent` is maximum leading whitespace on those lines, one unit per tab plus spaces rounded up in groups of two or four by language.
- Control-flow nesting tracks enclosing control constructs. Cyclomatic complexity concerns independent execution paths. Cognitive complexity scores difficulty following control flow according to a particular model. The script measures none of these. Review branches directly. Only apply a numerical nesting rule with a reliable language-aware measurement and a defined project rule.
- `--review` adds `file_review`, `functions`, `function_method` and `function_note`. Levels are `normal`, `warning` and `strict`. Each function entry has `name`, starting `line`, `total` and `review`; methods, block lambdas/closures and nested definitions are included and spans can overlap.
  - `function_method: "ast"` — exact Python AST spans from `def` or `async def` through the final statement inclusive, excluding decorators and trailing comments (lambdas excluded).
  - `function_method: "heuristic"` — syntax-masked structural estimates (including Unicode identifiers and JSX text quotes) across brace languages (C, C++, C#, Java, JS/TS, Go, Rust, Kotlin, Swift, Dart, PHP, Scala, Groovy, Zig, Solidity, R, Perl, shell, PowerShell, SCSS, shaders, plus `<script>` regions in HTML/Vue/Svelte), `end`-aligned languages (Ruby, Lua, Elixir, Julia) and indentation-scoped GDScript. Macros, unusual formatting or single-expression arrows/lambdas without `{}` can be omitted or approximate; inspect the function lines directly when a touched function is absent from `functions`, `function_note` warns of unbalanced structure, or a touched span sits near 60 or 120 lines.
  - `function_method: "none"` — formats without functions (CSS, JSON/JSONC, XML/TMX, YAML, TOML, INI, `.env`, CSV/TSV, Markdown) return `functions: []` with no error note.
  - `function_method: null` with `functions: null` and a `function_note` — unmeasured language (such as SQL or batch) or Python parse failure.

## If measurement is incomplete

Record the cause. Use a project parser or editor line numbers on the complete source, including the declaration through its last body line. For example, lines 30 through 89 span 60 lines. Compare the same definition on both sides and inspect the enclosing flow. Count files directly when needed. If the original snapshot was missed, recover the actual prior contents only when reliable. HEAD may lack local edits. Never infer complete sizes from a snippet. Mark the remaining gap **Blocked / Unverified** if equivalent evidence is unavailable. A complete fallback can satisfy the review unless the project explicitly mandates a particular tool.
