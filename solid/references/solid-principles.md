# SOLID Principles

Apply SOLID to concrete design decisions. Class boundaries are one way to express a contract; prefer a direct function, parameter or module when it protects the same boundary more clearly with less ceremony.

## S — Single Responsibility Principle (SRP)

Group operations and state that change for the same stakeholder or business reason; separate independent change drivers (such as domain pricing vs database persistence vs invoice formatting).
- **Check:** Do unrelated change requests repeatedly hit this unit? Would splitting clarify ownership or scatter one cohesive workflow across files?

## O — Open/Closed Principle (OCP)

Protect stable callers from repeated edits when policies vary independently, without pre-building extension points for hypothetical needs.
- **How to apply:** Keep a local conditional while variants stay local. Introduce a narrow policy contract (function or interface) when new variants repeatedly force edits across stable callers. Keep variant selection and unknown-variant handling explicit at the boundary. Bug fixes and changed contracts modify existing code directly.

## L — Liskov Substitution Principle (LSP)

Subtypes, interface implementations and duck-typed replacements must honor the observable behavioral contract of the base abstraction—not merely its method signatures.
- **How to apply:** Accept all promised inputs (no strengthened preconditions, such as secretly requiring a new membership field), preserve postconditions, invariants and allowed state transitions (e.g., a discount policy promising a nonnegative discount must never return a negative value that raises the price), and preserve failure/exception semantics. Run shared contract checks across implementations, including edge and invalid inputs.

## I — Interface Segregation Principle (ISP)

Shape narrow interfaces around what each client actually calls so implementations never need dummy no-ops or `Not supported` throws.
- **Check:** An unsupported-operation throw or unused mock stub signals an over-wide contract or client mismatch. Inspect actual callers and promised behavior before splitting or changing a published interface.

## D — Dependency Inversion Principle (DIP) & Ownership

High-level policy should define the contract it needs rather than importing low-level vendor or infrastructure mechanisms directly.
- **How to apply:** Let caller needs shape the dependency—passing a simple function (`sendEmail(to, message)`) often suffices where a class interface adds nothing. Wire concrete providers in construction/composition code.
- **Check ownership:** Inspect imports and data shapes, not just interface names. If a vendor-specific payload or ORM row leaks across an interface into domain policy, the policy remains coupled to infrastructure.

## Quick Reference

| Principle | Core rule | Red flag |
| --- | --- | --- |
| **SRP** | One reason to change | Unrelated stakeholders repeatedly require edits in the same unit |
| **OCP** | Isolate demonstrated variation | Adding one variant forces edits across unrelated stable callers |
| **LSP** | Behavioral substitutability | Callers type-check implementations or special-case errors/return ranges |
| **ISP** | Client-shaped contracts | Empty methods or `Not implemented` / `Not supported` throws |
| **DIP** | Policy owns its boundary types | Business rules import vendor SDKs or accept vendor-specific payloads |
