# Testing Strategy

## Choose evidence by risk

Identify the observable promise and a failure that the check must catch. For a small fix, run the existing focused assertion or a reproducible example. For a refactor, compare the same inputs, outputs, errors and effects before and after. Verify state isolation, ordering or cleanup when affected. Run required project checks.

Read the actual result after the last edit. Check selected tests, skips, failures and exit status. A passing mock cannot verify the real integration. A build cannot verify rendered output. Compare baseline failures separately. If a change broke behavior, fix it and rerun the affected checks. See the [completion gate](../SKILL.md#completion-gate).

## Choose the cheapest level that can expose the defect

Use the testing pyramid as a cost model rather than a fixed ratio:
- **Unit tests** exercise one coherent behavior quickly. Use real collaborators when they are simple and deterministic; isolate only expensive, stateful or nondeterministic dependencies.
- **Integration tests** verify real boundaries where systems meet: persistence, queries, serialization, process wiring and external contracts.
- **End-to-end / acceptance tests** cover critical user workflows across the assembled system where lower-level checks cannot prove wiring or rendered behavior.

## Structure, naming and fixtures

- **Arrange–Act–Assert (AAA):** Keep setup, execution and verification distinct. Writing backwards from the assertion clarifies the minimum arrangement needed.
- **Concrete domain names:** State the scenario and promised outcome in domain terms (e.g., `calculates 20% discount for premium users`, `returns error when cart is empty`), never vague technical labels (`should work correctly`, `handles edge case`).
- **Test builders:** Introduce a builder or helper only when repeated setup obscures the behavior under test and its defaults remain valid across callers.

## Test doubles and layer focus

- **Domain rules and value objects:** Test directly with no mocks, covering valid values, boundaries and invariant violations.
- **Application orchestration:** Test coordination, ordering and error propagation with controlled dependencies (fakes, spies or narrow stubs), and verify real wiring separately when changed.
- **Infrastructure adapters and fakes:** Run integration checks against a real test database/transport where feasible. When an in-memory fake stands in for an adapter, run shared **contract tests** against both the fake and the real implementation so semantics (missing keys, duplicates, errors) cannot drift.

## Common testing mistakes

| Mistake | Problem | Remedy |
| --- | --- | --- |
| Testing implementation details | Brittle failures on safe refactors | Assert observable outputs, state transitions and errors |
| Over-mocking | Proves mock wiring rather than real behavior | Prefer deterministic real objects; verify real boundaries |
| Shared mutable state across tests | Order-dependent flaky results | Isolate state, clocks and cleanup per test |
| Weak or missing assertions | Passing run hides broken output or side effects | Assert the exact promised value, effect and failure contract |
| Unfocused slow runs | Drops feedback or skips relevant checks | Run targeted checks during edits, then required suite gates |
