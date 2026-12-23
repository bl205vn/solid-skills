# Clean Code Practices

> Informed in part by concepts from the **"Clean Code" course summary** by [Academind GmbH / Maximilian Schwarzmuller](https://academind.com) (c) 2020.

## Naming principles

- **Consistency and context:** Start with the term a maintainer would search for and carry it from folder and file to entry point, decision and test. Distinguish domain terms when the domain does (e.g., user vs customer). Preserve names that belong to a public contract.
- **Domain specificity and searchability:** Use domain vocabulary (`activeUsers`, `orderSummary`, `validatePayment`) rather than technical placeholders or vague buckets (`arr`, `data`, `info`, `manager`, `handler`, `processor`, `utils`). Keep names grep-searchable and pronounceable.
- **Brevity without noise:** Avoid cryptic abbreviations (`usrLst`) and redundant filler (`userData`, `UserClass`).

## Functions and side effects

- **Clear inputs:** Use explicit parameters when callers can tell what each value means. Group fields that form a domain concept or are easy to transpose. Watch for hidden mutable state, which makes even a zero-argument function hard to trace.
- **Reasonable splits:** Keep related steps together when their sequence tells the story. Extract a function when it isolates cohesive work or hides a step that needs noticeably more interpretation than surrounding code. Avoid bad splits that:
  1. Merely rename a single operation (`buildUser` wrapping `new User`),
  2. Force extra scrolling/jumping to follow one simple thought, or
  3. Have no natural name without stealing the parent function's name.
- **No hidden side effects:** A function must not perform effects its name conceals (such as `validateUserInput` silently creating a session). Separate validation/queries from state transitions or name the combined orchestration explicitly.

## Control flow and failure semantics

- **Readable conditions and guards:** Prefer positive conditions (`isEmpty(content)` over `!hasContent(content)`), except when a single negated state (`!isOpen(tx)`) is clearer than listing multiple invalid states. Use guard clauses to fail fast and flatten deep nesting when that exposes the main path; keep a plain `if/else` when both branches carry equal weight.
- **Explicit dispatch:** Keep a straightforward local branch for local variation. Centralize dispatch when several callers repeat the same decision. Before replacing independent `if` checks with a single factory or first-match lookup, verify what happens when **both** conditions match or neither matches—returning only the first match can silently drop work.
- **Preserved failure contracts:** Respect the caller's error model. Turning a returned error value into a thrown exception (or catching and logging instead of propagating) breaks recovery. When flattening or extracting branches, preserve evaluation order, short-circuiting, cleanup and visible effects.

## Objects, data, comments and layout

- **Data records vs invariant objects:** Use plain records/containers to carry data and behavior-exposing objects to enforce invariants. Group fields and methods by rules and state that change together; field usage is a clue, whereas line, field or indent counts alone never justify splitting a cohesive unit.
- **Pragmatic design heuristics:** Value objects help when units or IDs can be confused; plain primitives suffice for simple data transfer. Long chains need attention only when callers depend on unstable internal structure rather than a clear collection pipeline.
- **Comments and storytelling:** Prefer renaming or extracting an explanatory predicate (`user.canAccessPremiumFeatures()`) over commenting unclear code. Write comments for *why*—business constraints, non-obvious algorithms or legacy caveats—not *what*. Order files top-to-bottom from public entry points to supporting helpers in call order, following the project formatter.

## Review questions

Can a reader trace the normal path and failures? Do names and comments explain significant choices? Would an extraction clarify a distinct operation or send the reader elsewhere to finish the same thought?
