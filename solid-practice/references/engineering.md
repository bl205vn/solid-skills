# Engineering: practical structure and verification

Read for software design, implementation, debugging, configuration changes, or review. Apply the five principles to the affected design, proportionately to the task. Follow the host's instruction hierarchy and authorized scope; report a conflict with SOLID rather than silently declaring a conflicting requirement compliant.

## Inspect the affected path

Identify existing conventions, callers, dependencies, relevant tests, and local modifications before editing. For a bug, trace the failing behavior or construct a minimal reproduction when feasible. Do not redesign the surrounding system just because a defect is nearby.

Choose testing based on the change:

- For behavioral bugs, a regression test that fails before the fix is useful when the environment supports it at reasonable cost.
- For nontrivial logic, cover relevant normal, boundary, and failure behavior with the existing test approach.
- For refactoring, establish evidence of current behavior and check that it remains intact afterward.
- For a small presentational or mechanical edit, targeted inspection, syntax checking, or a visual comparison may be enough unless project policy requires more.
- Respect mandatory project testing. Do not require universal TDD, build a test framework for every trivial edit, or write tests that simply restate implementation details.

If a baseline test already fails, report it and determine whether the task affects it. A mocked service test is not evidence that the real service works; a static check is not an interactive UI test.

## Preserve all five SOLID principles

Use Martin's explanations as the design foundation, with the Liskov-Wing behavioral model for substitution. Primary references and the boundary between source material and this adaptation are in [SOURCES.md](../SOURCES.md). The guidance is self-contained; reading external sources is not required for each task.

### S — Single Responsibility

Group behavior that changes for the same stakeholder or business reason; separate behavior driven by independent reasons. A cohesive responsibility can contain several operations. Neither one method per class nor one arbitrary number of lines defines SRP.

For example, book metadata, report formatting, and file persistence have different change drivers. Assess those drivers before extracting modules; do not fragment operations that must evolve together.

### O — Open/Closed

Protect stable behavior behind suitable extension points so relevant new variations can be added without repeatedly editing unrelated working logic. Choose boundaries from actual requirements and evidence of variation, not hypothetical future features.

Bug fixes, deliberate contract changes, and improving an unsuitable boundary can require editing existing code. OCP is not a blanket ban on modification. For an existing exporter registry, add a supported exporter through its contract instead of scattering format branches through callers; do not build a plugin framework for every small conditional.

### L — Liskov Substitution

An implementation must honor the behavioral promises of the abstraction used by its callers. This applies to subclasses, interface implementations, and implicit or duck-typed contracts, not merely matching method signatures.

At a substitution boundary, check accepted inputs and preconditions, promised results and postconditions, invariants, and observable failure or state-change behavior. A replacement must not demand stronger preconditions or weaken promised outcomes. Test relevant implementations against the same contract where practical.

For example, a read operation promising a complete document cannot substitute a preview and report success. Mutable square setters that also change the other dimension cannot satisfy a rectangle contract promising independent dimensions. Redesign the abstraction or keep such types separate; do not patch every caller with special cases to conceal an incompatible substitute.

### I — Interface Segregation

Shape contracts around what their clients need. A consumer should not acquire obligations or dependencies on unrelated operations merely to use one capability. Small means focused on a client role, not a fixed method count.

For example, a document reader should not require delete or publish methods from its provider. Separate those capabilities when clients differ; avoid unsupported-operation stubs solely to satisfy a broad interface. One implementation may legitimately implement several focused interfaces.

### D — Dependency Inversion

Keep high-level policy independent of low-level mechanisms. Both sides should rely on contracts expressing the policy's needs; concrete adapters conform to those contracts. Avoid defining the abstraction in terms of a particular database schema, UI framework, or vendor response shape.

For example, invoice calculation can use a storage contract without importing SQL queries or a vendor SDK. The application assembly code may select and connect concrete adapters. An interface keyword or a dependency-injection container alone does not establish DIP; inspect which module owns the contract and which direction imports and knowledge flow. Functions, callbacks, or structural protocols can express the boundary without adding classes.

### Application and conflicts

For each principle relevant to the affected change, identify the actual responsibility, extension point, contract, client, or dependency involved. Report substantive concerns rather than issuing a five-item ceremony for every edit. If no substitution relationship is involved, do not manufacture one to demonstrate LSP.

Do not justify a demonstrated violation solely with "keep it simple", short files, or passing tests. Repair it within the authorized scope when feasible. If scope, compatibility, or a higher-priority requirement prevents that, state the principle, concrete effect, and smallest remedy; obtain a decision when necessary. An accepted tradeoff remains a disclosed exception, not proof of SOLID compliance. Do not expand a small task into unrelated architectural cleanup.

## Keep the implementation proportionate

Follow the language and project paradigm: functional code does not need classes merely to express SOLID concepts. The following choices support implementation; they do not replace the five principles above.

- Extract a component when it has a coherent responsibility and a usable interface, especially when it changes or can be tested independently.
- Prefer explicit inputs and visible effects. Fewer parameters are not automatically better if the alternative hides state in globals or unnecessary objects.
- Introduce value objects when validation, invariants, units, or domain operations justify them. Raw primitives and ordinary collections are acceptable where they remain clear and safe.
- Use polymorphism, configuration, or a pattern when it simplifies actual variation. A small conditional is often sufficient.
- Reuse shared knowledge when it is genuinely the same concept. Similar syntax or identical function names alone do not establish duplication. Repetition count is a clue, not an extraction law.
- Keep helpful explanations of intent, constraints, and non-obvious behavior. Do not delete comments just to shorten a file.

## Treat size as a review signal

There is no universal maximum number of lines for a function, class, or file. Do not import another project's thresholds into this one.

If a size checker exists:

1. Determine exactly what it counts: physical lines, nonblank lines, generated content, or another measure. Read its actual severity and baseline behavior.
2. Treat an advisory near-limit warning as a prompt to consider future growth. Do not turn it into a new mandatory refactor.
3. Respect an existing hard gate. When it blocks a necessary change, identify a cohesive extraction within scope or explain the conflict and seek the required decision. Do not silently relax the gate.
4. Separate legacy debt from regressions introduced by the task. Do not force unrelated debt cleanup into a small fix.
5. Never satisfy a size rule by compressing formatting, removing useful documentation, hiding logic, or moving arbitrary chunks into numbered files.

Before splitting, evaluate:

- Which responsibilities can be named and understood independently?
- Which code and state usually change together and should stay together?
- Will the split reduce what a reader must understand, or add circular imports, shared mutable state, and pass-through wrappers?
- Can callers use a small interface without knowing the extracted module's internals?
- Which checks will detect accidental behavior changes?

For example, separating request handling, data comparison, and UI rendering can be useful when those responsibilities actually exist. A long cohesive table or declarative stylesheet may have a different tradeoff. Physical line count alone does not decide either case.

## Interpret automated checks honestly

Regex-based role detection, duplicated-name checks, and HTML-sink scans are heuristics. Examine flagged code before declaring an architectural or security defect. Heuristics can produce both false positives and false negatives.

Preserve meaningful gates and report their results accurately. Do not add exemptions, raise a baseline, or weaken tests merely to suppress a finding. Any legitimate policy change needs the authorization and evidence required by the project.

After a structural change, check relevant behavior, imports and exports, resource references, and lifecycle cleanup as applicable. Review the diff for accidental scope expansion. Report what the checks establish and what remains untested.
