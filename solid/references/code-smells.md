# Code Smells & Anti-Patterns

Treat every smell remedy below as a candidate, not an automatic rule. First identify a concrete cost to a caller or maintainer, keep any refactor within scope, and verify preserved behavior afterward.

## Smell catalog and decision rules

| Category / Smell | Real symptom | Scoped remedy and caveat |
| --- | --- | --- |
| **Long Method** *(Bloater)* | Distinct operations obscure the main flow | Extract an operation whose name clarifies a decision. Keep a linear flow together when each step leads naturally to the next. |
| **Large Class / Divergent Change** | Independent responsibilities change for different stakeholders or reasons | Separate responsibilities that evolve independently; do not split one stateful workflow across partial files. |
| **Shotgun Surgery** *(Change Preventer)* | One rule change requires coordinated edits across scattered files | Consolidate the shared rule or state under one clear owner. |
| **Long Parameter List / Data Clumps** | Callers repeatedly pass the same cohesive group of values | Group the concept into a parameter record/type when it clarifies call sites and prevents transposing arguments. |
| **Primitive Obsession** | Callers mix up units/IDs or enforce the same constraint inconsistently | Introduce a narrow value type or shared validator; keep plain primitives where contracts are already clear. |
| **Switch Statements / Parallel Hierarchies** | Adding a variant requires matching edits across multiple switches or class trees | Use polymorphism or a shared dispatch boundary when callers must vary together; keep a clear local `switch` as written. |
| **Refused Bequest** *(OO Abuser)* | Subclass inherits operations or contracts it cannot honor | Replace inheritance with composition or delegation rather than throwing `Not implemented`. |
| **Duplicate Code** *(Dispensable)* | One business rule must be updated in multiple places | Share the rule at a boundary reachable by its real consumers; leave superficially similar code separate if it changes for different reasons. |
| **Speculative Generality / Dead Code** | Unused hooks, `Not implemented` interface methods, or unreachable branches | Delete unreachable code and uncalled interface methods; keep an abstraction only when callers need a real substitution boundary. |
| **Feature Envy** *(Coupler)* | Function manipulates another object's data more than its own | Move the rule to the data owner (operating on the collaborator instance actually supplied by the caller). |
| **Inappropriate Intimacy** | Callers mutate another component's internal collections or fields directly | Encapsulate the operation on the owner (e.g., `inventory.reserve(items)`). Moving from item-by-item mutation to all-or-nothing reservation changes partial-failure semantics—check duplicate keys/SKUs and atomicity. |
| **Message Chains / Middle Man** | Callers traverse unstable internal paths, or a class only forwards calls | Expose a domain query when the owner truly owns that decision; inline pure delegating wrappers and avoid forwarding every nested field just to hide dots. |

## Review apparent improvements

- **Shorter files.** Follow one behavior through all partial definitions. If the same state still changes in the same places and the reader now needs three files, the split added work.
- **Shorter functions.** Compare `step1`, `step2` and a shared cursor with an ordered parse that names the grammar decisions. Keep a helper when its name and contract remove a detail the caller can safely forget.
- **Fewer dependencies on paper.** A global registry, wrapper or event can conceal the same dependencies. Identify the real writers, subscribers and failure paths. Verify ordering and cleanup.
- **Fewer lines.** Check whether dense expressions hide evaluation order, comments conceal an unclear owner or tests lost an important assertion.

Repair introduced problems within scope. Report unrelated findings separately. For behavior-sensitive refactors, compare returned values, mutations and errors before and after.
