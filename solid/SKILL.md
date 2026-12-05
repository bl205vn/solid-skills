---
name: solid
description: Use when writing, debugging, refactoring, or reviewing code. Choose a readable implementation, preserve behavior, and apply SOLID to concrete design decisions.
---

# Solid

## Priorities

1. Deliver correct behavior within the requested scope. A review or question calls for findings; an implementation request calls for a verified change.
2. Write code a person can follow and edit without AI. Keep inputs, decisions, effects, and error paths visible.
3. Choose the simplest implementation that meets the current requirement. Reuse existing capabilities and conventions. Leave hypothetical features for a real use case.
4. Preserve applicable SOLID contracts. An interface, class, or pattern earns its place through a concrete benefit.
5. Treat size and indentation as review signals. Respect explicit project gates. Preserve readable formatting, useful comments, and meaningful tests.

## Work through the change

**Understand.** Read the affected entry point and callers. Identify the observable outcome, behavior to preserve, and a check that would catch a wrong result.

**Choose.** Start with the direct approach. Before introducing an abstraction, identify the problem it solves: protecting a unit, keeping two IDs distinct, isolating an external dependency, or handling actual variation. Explain a significant design tradeoff briefly. Similar-looking code warrants sharing when the copies express the same rule and should change together.

**Implement.** Use descriptive names and the project's language idioms. Expand abbreviations when their meaning is unclear to the reader. Split a dense expression into steps when its conditions or effects are hard to follow. Prefer a guard clause when it makes the main path clearer. For a small utility script, a few direct statements from input to output can be the whole design. Extract a helper when its name makes the caller easier to understand.

For example, a fee rule can be written as `verified ? (premium ? 0 : total > 100 ? 5 : 10) : 15`. The same decisions are easier to change individually here:

```javascript
function shippingFee(verified, premium, total) {
  if (!verified) return 15;
  if (premium) return 0;
  return total > 100 ? 5 : 10;
}
```

**Verify.** For a bug, reproduce the failure when practical and exercise the same case after the fix. For a refactor, check the behavior callers rely on. Use project-required tests and focused checks for boundaries and failures. Report what actually ran and any important untested path.

## Apply SOLID where relevant

- **SRP:** Keep operations together when they change for the same reason.
- **OCP:** Use an extension point for demonstrated variation. A targeted bug fix can change existing code.
- **LSP:** A replacement must accept the promised inputs and preserve observable results, failures, and state guarantees.
- **ISP:** Give each client the capabilities it needs.
- **DIP:** Keep business policy independent of infrastructure details. A function, callback, or module can express the boundary.

## Optional file metrics

When a file looks unusually long, grows substantially during a change, or is being considered for a split, consider running the script on that file if the measurement would help. Base any split on which responsibilities belong together.

For a file-length question, report `Total` (including comments and blanks). With Python and a shell, run the bundled [file_metrics.py](scripts/file_metrics.py) from the **project** directory. Replace the quoted script path below with its actual location in the skill:

```text
python "<skill_dir>/scripts/file_metrics.py" . --top 0
python "<skill_dir>/scripts/file_metrics.py" --git-changed --json
```

The default display shows up to 30 matching files ranked by estimated code lines. Use `--top 0` for all matches. `MaxIndent` measures leading whitespace. Check the scanned file count and any Git note. If Python, shell access, or the script itself is unavailable, review the supplied source directly. Give an exact line count only when you can count the complete file.

## References

Read the relevant reference when a decision needs more detail. Routine edits can use the guidance above on its own.

| Decision | Reference |
| --- | --- |
| Naming and flow, or a suspected design problem | [Clean code](references/clean-code.md), [Code smells](references/code-smells.md) |
| Contracts, responsibilities, and dependencies | [SOLID](references/solid-principles.md), [Object design](references/object-design.md) |
| Duplication, module boundaries, or an actual pattern choice | [Complexity](references/complexity.md), [Architecture](references/architecture.md), [Patterns](references/design-patterns.md) |
| Choosing checks or working test-first | [Testing](references/testing.md), [TDD](references/tdd.md) |
