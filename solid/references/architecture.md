# Architecture a maintainer can navigate

## Start at the feature

Use a term a user, issue or test would mention. Search paths, exported symbols, route names and registrations. Follow a successful input and a failure to the decision that controls the result. Check both callers and downstream effects. A newcomer should be able to tell where to make the next change without knowing the project's history.

For example, a receipt total displays incorrectly. Search for `Receipt`. Follow `ReceiptPreview` → `calculateReceiptTotal` → `formatCurrency` → render. A tax-rule change belongs with calculation. A decimal separator belongs with formatting. If search leads only to a comment above `Phase3.run`, preserve a feature-named entry point or registration and name the actual decision. Adding a forwarding class just to create a search hit increases the work of tracing.

For framework callbacks, trace both registration and invocation. For asynchronous work, locate the producer, payload, consumers, ordering, cancellation, retry and error owner where relevant. A direct call is usually clearer for one required synchronous result. For independent subscribers, verify that a failed notification cannot silently change the promised outcome of a completed operation.

## Pick a boundary from the next change

| Observation | Smallest useful response |
| --- | --- |
| One linear import reads, validates and writes in a clear order | Keep the sequence together. Isolate a rule if it changes independently. |
| A feature spans several conventional layers | Retain the conventions. Use matching feature vocabulary across the route, implementation and tests. |
| One feature repeatedly touches unrelated modules | Identify which files change for the same reason. Consider grouping those operations when the task permits. |
| Two features share a business rule hidden in one screen | Give the rule to the narrowest owner both can depend on. Keep each screen's presentation local. |
| Business logic interprets vendor-specific rows | Translate at the integration boundary. Give policy the facts it needs through a function, record or existing interface. |
| Several partial files manipulate one object | Inspect the combined state, call order and change drivers. Separate generated code where the toolchain requires it. |

A feature-first directory can keep changes local. A layered repository can be equally searchable. Do not introduce a directory tree, domain model, public barrel, service per feature or shared utilities package without a concrete need.

## Policy and infrastructure

Layered designs separate presentation, rules and storage where these change independently. In ports-and-adapters or Clean Architecture, the inner policy defines what it needs. The outer adapter translates and implements that contract. Construction code can wire concrete dependencies. Inspect imports and data types as well as call direction.

For example, an exporter that needs selected rows can accept rows directly. Introducing a repository just to return those rows would duplicate an existing boundary. A second storage provider with a different schema may justify a reader contract. Preserve ordering, missing-value behavior and error semantics for both.

Middleware can centralize cross-cutting rules such as authorization. Verify which routes activate it, when it runs and how errors reach callers. Avoid hiding feature decisions in global interception or shared mutable context.

## Verify the boundary

- Trace the same feature term after the edit. Compare the places a maintainer must visit, state they must remember and callers affected by a rule change.
- Check imports, cycles, registrations, public exports, resource paths, object cleanup and failure propagation as applicable. Confirm other consumers still behave correctly.
- When a new integration is uncertain, exercise a thin end-to-end path in a safe test environment. Use [testing guidance](testing.md) to choose the evidence. A stubbed example proves only the path it exercises.
- Record a lasting architecture decision when the project expects it or the tradeoff is significant. State the constraint, alternatives, choice, cost and evidence. Keep routine decisions in the change summary.
