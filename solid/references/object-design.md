# Object-Oriented Design

## Responsibility-Driven Design (RDD)

Define objects and modules by their **responsibilities**—what each unit *knows*, *does* and *decides*—rather than raw data fields. Common roles (*Information Holder*, *Structurer*, *Service Provider*, *Coordinator*, *Controller*, *Interfacer*) help describe boundaries. When reviewing a class or module, ask:
1. What responsibility does it own for its callers?
2. Which operations change together, and which change for independent reasons?

Apply a new boundary only when it solves a concrete problem found in those answers; a cohesive class can keep its current structure.

## Tell, Don't Ask and Encapsulation

Place state-changing operations on the owner of the invariant (`account.withdraw(amount)` or `order.addItem(...)` recalculating totals internally, rather than callers reading fields and mutating arrays or balances from outside). Reading plain records or projections for presentation remains appropriate.

## State ownership and lifetime

Trace creation, reads, writes, invalidation and disposal. A static collection inside a singleton remains process-wide. If filters belong to one document or window, store them on that document/window instance and test two concurrent instances plus close and reopen. For genuinely shared caches, specify keys, concurrency, invalidation and cleanup. Keep immutable constants distinct from shared mutable state.

## Design by Contract (DbC)

Make each boundary's **preconditions** (valid inputs/state before calling), **postconditions** (guaranteed state and return/error outcome after calling, leaving state unchanged on rejected operations) and **invariants** (properties that always hold, such as a nonnegative balance or capped order total) explicit and testable.

## Composition, Polymorphism and Law of Demeter

- **Composition over inheritance:** Prefer injecting a focused policy (`DiscountPolicy`) over subclass hierarchies that couple child code to parent internals or force unnatural `is-a` relationships. Reserve inheritance for genuine behavioral subtypes or required framework hooks.
- **Local conditionals vs polymorphism:** Keep a direct `if`/`switch` while variants are local. Introduce polymorphic dispatch when variants evolve independently across callers, keeping variant selection and unknown-variant errors explicit at the boundary.
- **Law of Demeter:** Check whether `a.getB().getC()` couples callers to an internal structure that changes independently. Expose a direct query (`order.getShippingCity()`) when the outer owner owns that choice; avoid adding pass-through getters for every nested field, which only adds another hop to search.

## Value Objects, Entities and Aggregates

- **Value Objects** (`Money`, `DateRange`): Immutable, identity-free, compared by attributes, enforcing domain rules on construction and operations (such as currency matching on `add`). Use plain primitives when no invariant or unit-confusion risk exists.
- **Entities** (`User`, `Order`): Persist identity across controlled state transitions; compare by identity rather than mutable attributes.
- **Aggregates:** Group closely invariant-coupled objects behind one **aggregate root**. External callers mutate children only through root methods (`order.addItem(...)`) so cross-item invariants hold atomically and rejected mutations leave the aggregate unchanged.
