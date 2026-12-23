---
name: solid
description: Use when writing, debugging, refactoring or reviewing source code. Preserve behavior and make features easy for a new maintainer to find, trace and change. Check size, design tradeoffs and verification evidence on edits.
---

# Solid

A programmer who knows the language should be able to find a feature by name, follow its decisions and change it safely without AI. Prefer correct behavior within scope, then a clear path for that reader, then the simplest design that preserves relevant contracts. Brevity, file count, patterns and scores cannot establish quality.

For a question or review, inspect the relevant evidence and report findings by impact and location. Do not edit. For implementation, the checks below are **required for every source change**, including tests and one-line fixes. Scale the work to the risk. A small fix can take two targeted measurements, a direct check and a short reread. No formal plan, extra framework or repository-wide audit is implied.

## Before editing

- Identify the requested outcome, behavior to preserve and a check that would expose a wrong result. Inspect project rules, existing edits, entry point, callers and tests. Resolve assumptions from evidence. Ask only about material unresolved choices.
- Follow a feature term from a directory, file or symbol through input, decisions, state, dependencies, effects and failures. Find who owns the rule and how other consumers use it. For a bug, reproduce it when feasible and trace the first incorrect value before adding a special case.
- Before adding a function or feature, search the project for existing code that does the job: names, synonyms, input/output types and the owner of the data. Report the terms searched, the closest matches (`file:line`) and whether you reuse, extend or write new, with the reason. Do not merge code that only looks similar but changes for different reasons.
- Measure the actual working files and touched functions **before** changing them. Note existing hot spots, competing responsibilities and hidden dependencies. For refactors, capture representative behavior first.

## During implementation

- Make the most direct sufficient change at the owner. Preserve local conventions, public contracts, validation, error behavior, effect order and unrelated user work. Keep a shared rule accessible to its real consumers. Avoid building future options or taking on unrelated cleanup.
- Use searchable feature names in paths and symbols, descriptive variables and explicit intermediate steps. Keep related decisions together. Prefer a guard when it clarifies the main path. Comments should explain constraints or intent.
- Every new abstraction or dependency MUST solve a present problem. Identify what becomes easier or safer than a direct call. Reject needless one-to-one interfaces, forwarding helpers, factories, services, facades, managers and coordinators. For mutable state, identify owner, writers, lifetime, reset and cleanup. For events, make registration, ordering and failure propagation traceable.
- Apply SOLID where it matters. Group work by reason to change, extend for demonstrated variation, preserve substitution guarantees, shape interfaces around clients and keep policy independent of infrastructure. A function can express a boundary. Explain concrete conflicts with scope or project rules.

## Measure and decide

Run the bundled [file_metrics.py](scripts/file_metrics.py) from the project directory with the real skill and source paths. Repeat on the final working files. Save the first results for comparison. Add files to the baseline before touching them. Record additions and deletions as such and pair renames.

```text
python "<skill_dir>/scripts/file_metrics.py" "path/to/source.py" --review --top 0
```

Check every expected path, count and diagnostic. Compare physical `Total` and changed function spans using the **higher** level reached on either side, even for inherited or shrinking code. Apply each level to the affected unit.

| Level | File / function, inclusive | Required decision |
| --- | --- | --- |
| Warning | 400 / 60 lines | Inspect growth, cohesion and any new branch, state or dependency. Decide whether keeping or extracting makes the next edit clearer. |
| Strict Review | 800 / 120 lines | Also trace callers and the whole responsibility across files. Compare keeping it with a concrete alternative. Explain the chosen boundary, cost, risk and relevant check in the result, even when size stays flat. |

These are review triggers. Before adding code to a 400+ line file, confirm it shares the file's reason to change; at 800+ lines, place genuinely separate responsibilities elsewhere instead of growing a god file. A cohesive table or linear flow may stay intact. Project hard limits still apply. NEVER compress expressions, strip useful comments, split by quota, hide a partial class across files, bundle globals or move logic behind events to improve a score. Assess the combined flow.

The script reports physical `Total` for any text file. Pass target paths explicitly; when an expected path has no row (for example `.json`, `.csv`, `.ini`, `.env`, `.tmx`, or a path listed as excluded in `note`), rerun with `--ext <ext>` or `--include-all` instead of reading the file to count lines. Use reported function `line` and `total` to read targeted slices of large files, widening as needed for callers, shared state or file-level review. Function spans are exact (`ast`) for parseable Python, estimated (`heuristic`) for common code languages (C/C++, C#, Java, JS/TS, Go, Rust, Kotlin, Swift, Dart, PHP, Ruby, Lua, GDScript, shell/PowerShell, embedded `<script>` in HTML/Vue/Svelte), and `none` for data/style/markup formats. Verify a touched function's lines directly with editor line numbers or a local parser when `function_method` is `null`, the function is missing from `functions` (never assume an omitted function is short), `function_note` warns, or a `heuristic` span sits near 60/120; file levels still come from `Total`. If the script itself fails, count complete files directly. Report unavailable evidence explicitly. `MaxIndent` measures whitespace only. See [measurement details](references/metrics.md) for Git, JSON, filters and fallback.

## After implementation

1. Compare measurements and reread the diff **and affected module**. Search by the feature term again. Trace a normal and relevant failure path to the place a newcomer would edit. Check whether repeated patches, scattered dependencies or extra hops made the whole feature harder to change. Remove complexity introduced without benefit.
2. Run project-required checks and focused checks against the final code. Exercise the original failure, relevant boundaries and preserved behavior. Inspect output, exit status and actual coverage of the requirement. Fix issues you introduced and repeat affected checks and measurements.
3. Distinguish pre-existing issues using evidence. Report out-of-scope debt or unsafe changes with impact and a narrow remedy. Never weaken tests or thresholds to obtain a pass.

## Completion gate

Report the change, concise before/after evidence, checks actually run and material gaps. Use these outcomes per finding. The weakest unresolved required check governs the overall claim.

- **Passed** — required reviews and checks support the requested behavior and scope.
- **Justified exception** — a reviewed design tradeoff remains. Name the unit, responsibility, flow, alternative, cost and evidence. This cannot waive a broken contract, mandatory project check or missing evidence.
- **Failed** — evidence shows a regression, unmet requirement or gate violation.
- **Blocked / Unverified** — a required check lacks adequate evidence even after fallback. State why and what remains to verify.

MUST NOT claim completion or compliance with a required check missing or failed. A successful command alone proves neither behavior nor maintainability.

## Read only for the decision at hand

Skip these when the rules above already settle the change; open only the specific reference needed for an active design or testing tradeoff.

- [Clean code](references/clean-code.md) and [code smells](references/code-smells.md) for naming, control flow and suspicious extractions.
- [SOLID](references/solid-principles.md) and [object design](references/object-design.md) for contracts, state and lifetimes.
- [Complexity](references/complexity.md), [architecture](references/architecture.md) and [patterns](references/design-patterns.md) for shared rules, module boundaries and indirection.
- [Testing](references/testing.md) for evidence and [TDD](references/tdd.md) when working test-first.
