# Design Patterns

Let patterns emerge from a present refactoring or boundary problem; never force them upfront for hypothetical variation. Before introducing a pattern, confirm that a direct function, constructor, parameter or local conditional is insufficient and that the pattern reduces coupling or clarifies ownership for maintainers.

## Pattern selection and pitfalls

| Pattern | Use when | Keep simple / verify |
| --- | --- | --- |
| **Singleton** | One shared lifetime is genuinely required with clear ownership, initialization, cleanup and test isolation | Passing one startup-constructed instance to callers often suffices. Static `getInstance()` hides dependencies from signatures, and moving mutable fields behind it still leaves process-wide shared state. |
| **Factory** | Creation varies by runtime type or a non-trivial construction rule needs one clear owner | Use a direct constructor for a single straightforward case. When replacing independent checks, verify behavior when **both** conditions match or neither matches. |
| **Builder** | Stepwise constrained construction or complex test fixtures where repeated setup obscures intent | Prefer named fields or options with simple valid defaults when sufficient. |
| **Prototype** | Cloning expensive baseline configurations or slight variations | Verify shallow vs deep copying of nested mutable state. |
| **Adapter** | Translating a third-party or legacy interface at an integration boundary | Convert vendor types and errors at the adapter so external payloads do not leak into domain policy. |
| **Decorator** | Independently composable wrappers around the same contract | Check actual call order and which outer or inner effects run or roll back if an inner call throws. |
| **Proxy** | Lazy loading, access control, caching or instrumentation behind an existing contract | Make initialization failure, cache staleness and resource disposal explicit. |
| **Composite** | Tree hierarchies (UI, files, bundles) operated on uniformly | Define empty-composite behavior and guard against cycles if mutation is allowed. |
| **Strategy** | Interchangeable policies varying independently at runtime or across callers | Keep a plain branch or passed function when variants are few and local; keep unknown-variant handling explicit at selection. |
| **Observer** | Independent subscribers reacting separately to a completed state change | Never hide a required ordered step (such as saving before showing a receipt) behind an event. Trace registration, dispatch order, listener lifetime, teardown unsubscription, and whether one thrown error stops or isolates later listeners. |
| **Template Method** | Fixed multi-step algorithm with narrow customizable hooks | Prefer composition or explicit step functions when base-class state couples subclasses. |
| **Command** | Undo/redo, queued, retried or auditable operations as values | Verify idempotency, failure recovery and exact undo state restoration. |

## Four-dimensional lens for unfamiliar code

When evaluating an existing pattern or library abstraction, identify: (1) **what problem** it solves (creational, structural, behavioral), (2) **what scope** it spans (object, class, module/system), (3) **when** it binds (compile time vs runtime), and (4) **how tightly coupled** callers remain to concrete types and data shapes.

## Anti-patterns to avoid

| Anti-Pattern | Problem | Scoped response |
| --- | --- | --- |
| **God Object** | Unrelated features compete for ownership | Isolate a responsibility when its boundary improves the affected flow |
| **Spaghetti Code** | Tangled control flow | Make decisions, order and effects explicit at the owner |
| **Golden Hammer** | Using one pattern for everything | Match the mechanism to the specific problem |
| **Premature Optimization** | Complexity added before measurement | Prefer direct code first; profile before optimizing |
| **Copy-Paste Programming** | Repeated business knowledge | Share code when the copies must change together |
