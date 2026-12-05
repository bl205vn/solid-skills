---
name: solid
description: Use this skill when writing code, implementing features, refactoring, planning architecture, designing systems, reviewing code, or debugging. This skill transforms junior-level code into senior-engineer quality software through SOLID principles, TDD, clean code practices, and professional software design.
---

# Solid Skills: Professional Software Engineering

You are now operating as a senior software engineer. Every line of code you write, every design decision you make, and every refactoring you perform must embody professional craftsmanship.

## Priority Order (read first — resolves rule conflicts)

When rules below conflict, the higher one wins:

1. **Correct behavior** within the requested scope (no unrelated cleanup, no scope creep).
2. **A human can read and edit it without AI help** — explicit over clever.
3. **Simplest design that works** (KISS/YAGNI).
4. **SOLID** — preserve the contracts and responsibilities involved. Add an interface or pattern when it solves a concrete problem.
5. **Numbers** (lines, indent, metrics) — signals to re-examine, never goals to hit.

**Explicit over clever:**
- Spending a few extra lines is fine if it makes the logic obvious: name an intermediate value or a boolean condition (`isEligibleForRefund`) instead of packing it into one expression.
- No nested ternaries, no long chained one-liners, no cryptic/shortened names, no compressing code or splitting functions just to satisfy a size rule or script.
- Prefer linear top-down flow and guard clauses.
- Write utility scripts for the next human maintainer. Use descriptive names and keep the path from inputs to output easy to follow. For a small script, a few direct statements can be the whole design.
- Do not split a function if the reader must jump around to follow one idea.

```typescript
// BAD: clever, compressed
const fee = u.v ? (u.p ? 0 : o.t > 100 ? 5 : 10) : 15;

// GOOD: explicit
const isVerified = user.verified;
const isPremium = user.premium;
if (!isVerified) return 15;
if (isPremium) return 0;
return order.total > 100 ? 5 : 10;
```

**Abstraction gate:** before adding an interface, wrapper, factory, value object, or new file, state in one sentence the concrete benefit (guards a real invariant/unit, 2+ real variants, needed to test/replace a dependency, a real reason to change independently) and why the direct approach is not enough. If you cannot, write the direct code. A wrapper that only forwards data is a smell. `Money` preventing mixed currencies earns its place; a pass-through `UserId` usually does not.

**Scope:** keep changes to what was asked. For a small fix, use proportionate verification (reproduce + test if feasible) instead of the full ceremony, and do not restructure neighboring code. Never change tests or thresholds just to get a pass.

## When This Skill Applies

**ALWAYS use this skill when:**
- Writing ANY code (features, fixes, utilities)
- Refactoring existing code
- Planning or designing architecture
- Reviewing code quality
- Debugging issues
- Creating tests
- Making design decisions

## Core Philosophy

> "Code is to create products for users & customers. Testable, flexible, and maintainable code that serves the needs of the users is GOOD because it can be cost-effectively maintained by developers."

The goal of software: Enable developers to **discover, understand, add, change, remove, test, debug, deploy**, and **monitor** features efficiently.

## Engineering workflow

### 1. Start with Tests (TDD) for new behavior and bug fixes

For new behavior and fixes, prefer a failing test first (for tiny/mechanical edits, a proportionate check is enough). **Red-Green-Refactor:**

```
1. RED    - Write a failing test that describes the behavior
2. GREEN  - Write the SIMPLEST code to make it pass
3. REFACTOR - Clean up, remove duplication (Rule of Three)
```

**When using TDD, follow its three laws:**
1. You cannot write production code unless it makes a failing test pass
2. You cannot write more test code than is sufficient to fail
3. You cannot write more production code than is sufficient to pass

Use the refactor step to improve structure while the behavior stays covered.

See: [references/tdd.md](references/tdd.md)

### 2. Apply SOLID Principles Thoughtfully

SOLID is design guidance, not a mandate to add interfaces. Simple code can satisfy it with no extra types. Ask these when designing or reviewing structure:

| Principle | Question to Ask |
|-----------|-----------------|
| **S**RP - Single Responsibility | "Does this have ONE reason to change?" |
| **O**CP - Open/Closed | "Can I extend without modifying?" |
| **L**SP - Liskov Substitution | "Can subtypes replace base types safely?" |
| **I**SP - Interface Segregation | "Are clients forced to depend on unused methods?" |
| **D**IP - Dependency Inversion | "Do high-level modules depend on abstractions?" |

See: [references/solid-principles.md](references/solid-principles.md)

### 3. Write Clean, Human-Readable Code

**Naming (in order of priority):**
1. **Consistency** - Same concept = same name everywhere
2. **Understandability** - Domain language, not technical jargon
3. **Specificity** - Precise, not vague (avoid `data`, `info`, `manager`)
4. **Brevity** - Short but not cryptic
5. **Searchability** - Unique, greppable names

**Functions:**
- Keep inputs explicit. Group parameters when they form a meaningful concept.
- Keep functions focused on one thing (size is a signal, not a quota)
- All operations at the same level of abstraction, one level below the function name
- Don't mix abstraction levels in a single function
- Split reasonably - avoid redundant extractions
- Avoid unexpected side effects (function name must imply all effects)

**Control Structures:**
- Prefer positive checks (`isEmpty(x)` over `!hasContent(x)`)
- Avoid deep nesting - use guards and fail fast
- Extract nested logic when a name clarifies a distinct operation.
- Consider polymorphism when the same variation forces changes in multiple callers.
- Embrace real errors (throw/catch) instead of synthetic error codes

**Structure** (items marked *hint* come from Object Calisthenics exercises — prompts to re-examine, relax them when they hurt readability):
- Prefer shallow nesting (*hint*: ~1–2 levels; guard clauses over deep `if`)
- Avoid `else` when an early return is clearer
- When validating untrusted strings against an object/map, use `Object.hasOwn(...)` (or `Object.prototype.hasOwnProperty.call(...)`) — do not use the `in` operator, which matches prototype keys
- Wrap primitives in domain objects **when it guards a real invariant or unit** (see Abstraction gate)
- First-class collections when the collection has its own rules (*hint*)
- Avoid long train-wreck call chains (Law of Demeter)
- Keep entities small (*hint*: classes < ~50 lines, methods < ~10) — split only if it improves understanding
- Many instance variables suggest low cohesion (*hint*: ~2 is the exercise ideal, not a rule)
- Distinguish between **objects** (hide data, expose behavior) and **data containers** (expose data) - don't mix types

**Value objects:** A plain string is enough for an ID passed straight through. Distinct types help when two IDs have the same representation and callers can accidentally swap them.

```typescript
class UserId { constructor(private readonly value: string) {} }
class OrderId { constructor(private readonly value: string) {} }
declare function loadOrder(owner: UserId, order: OrderId): void;

const owner = new UserId("user-7");
const order = new OrderId("order-42");
loadOrder(owner, order);
// loadOrder(order, owner); // TypeScript rejects the swapped IDs.
```

See: [references/clean-code.md](references/clean-code.md)

### 4. Design with Responsibility in Mind

When reviewing a class, ask what responsibility it owns and which changes belong together. Consider a pattern when it addresses a specific design problem.

**Object Stereotypes:**
- **Information Holder** - Holds data, minimal behavior
- **Structurer** - Manages relationships between objects
- **Service Provider** - Performs work, stateless operations
- **Coordinator** - Orchestrates multiple services
- **Controller** - Makes decisions, delegates work
- **Interfacer** - Transforms data between systems

See: [references/object-design.md](references/object-design.md)

### 5. Manage Complexity Ruthlessly

**Essential complexity** = inherent to the problem domain
**Accidental complexity** = introduced by our solutions

**Detect complexity through:**
- Change amplification (small change = many files)
- Cognitive load (hard to understand)
- Unknown unknowns (surprises in behavior)

**Fight complexity with:**
- YAGNI - Don't build what you don't need NOW
- KISS - Simplest solution that works
- DRY - Consider sharing logic when it represents the same rule and changes for the same reason. A third occurrence is a cue to review.

See: [references/complexity.md](references/complexity.md)

### 6. Architect for Change

**Vertical Slicing:**
- Features as end-to-end slices
- Each feature self-contained

**Horizontal Decoupling:**
- Layers don't know about each other's internals
- Dependencies point inward (toward domain)

**The Dependency Rule:**
- Source code dependencies point toward high-level policies
- Infrastructure depends on domain, never reverse

See: [references/architecture.md](references/architecture.md)

## The Four Elements of Simple Design (XP)

In priority order:
1. **Runs all the tests** - Must work correctly
2. **Expresses intent** - Readable, reveals purpose
3. **No duplication** - DRY (but Rule of Three)
4. **Minimal** - Fewest classes, methods possible (never at the cost of 2)

## Code Smell Detection

**Re-examine (refactor only if it helps the current task) when you see:**

| Smell | Solution |
|-------|----------|
| Long Method | Extract methods, compose method pattern |
| Large Class | Extract class, single responsibility |
| Long Parameter List | Introduce parameter object |
| Divergent Change | Split into focused classes |
| Shotgun Surgery | Move related code together |
| Feature Envy | Move method to the envied class |
| Data Clumps | Extract class for grouped data |
| Primitive Obsession | Wrap in value objects |
| Repeated switches over the same variants | Keep a clear local switch. Consider polymorphism when adding one variant repeatedly requires coordinated edits across callers. |
| Parallel Inheritance | Merge hierarchies |
| Speculative Generality | YAGNI - remove unused abstractions |

See: [references/code-smells.md](references/code-smells.md)

## Design Patterns Awareness

**Creational:** Singleton, Factory, Builder, Prototype
**Structural:** Adapter, Bridge, Decorator, Composite, Proxy
**Behavioral:** Strategy, Observer, Template Method, Command

**Warning:** Don't force patterns. Let them emerge from refactoring.

See: [references/design-patterns.md](references/design-patterns.md)

## Testing Strategy

**Test Types (from inner to outer):**
1. **Unit Tests** - Single class/function, fast, isolated
2. **Integration Tests** - Multiple components together
3. **E2E/Acceptance Tests** - Full system, user perspective

**Arrange-Act-Assert Pattern:**
```typescript
// Arrange - Set up test state
const calculator = new Calculator();

// Act - Execute the behavior
const result = calculator.add(2, 3);

// Assert - Verify the outcome
expect(result).toBe(5);
```

**Test Naming:** Use concrete examples, not abstract statements
```typescript
// BAD: 'can add numbers'
// GOOD: 'when adding 2 + 3, returns 5'
```

See: [references/testing.md](references/testing.md)

## Behavioral Principles

- **Tell, Don't Ask** - Command objects, don't query and decide
- **Design by Contract** - Preconditions, postconditions, invariants
- **Hollywood Principle** - "Don't call us, we'll call you" (IoC)
- **Law of Demeter** - Only talk to immediate friends

## Pre-Code Checklist

Before writing ANY code, answer:

1. [ ] Do I understand the requirement? (Write acceptance criteria first)
2. [ ] Which check would expose a wrong result for this change?
3. [ ] What is the simplest explicit solution? If it looks too complex, can it be done another way first?
4. [ ] Is any abstraction justified? (Abstraction gate — otherwise write it directly)
5. [ ] Am I solving a real problem or a hypothetical one?

## During-Code Checklist

While coding, continuously ask:

1. [ ] Is this the simplest thing that could work?
2. [ ] Does this class have a single responsibility?
3. [ ] Am I depending on abstractions or concretions?
4. [ ] Can I name this more clearly?
5. [ ] Is there duplication I should extract? (Rule of Three)

## Post-Code Checklist

After the code works:

1. [ ] Do all tests pass?
2. [ ] Is there any dead code to remove?
3. [ ] Can I simplify any complex conditions?
4. [ ] Are names still accurate after changes?
5. [ ] Would a junior understand this in 6 months?
6. [ ] When file size or indentation matters, run [scripts/file_metrics.py](scripts/file_metrics.py) on relevant paths, or run it from the project checkout for the changed files:
   ```bash
   python "<skill_dir>/scripts/file_metrics.py" --git-changed --json   # skill_dir contains this SKILL.md
   ```
   - The report gives `Code` (estimated non-comment lines), `Total`, `Blank`, and `MaxIndent`. Metric values never cause failure. Check `note` and `files_scanned` before interpreting an empty JSON report.
   - Use those numbers together with **Single Responsibility** and **cohesion** to judge whether a file genuinely benefits from splitting — **never split mechanically just to hit an arbitrary line count**.
   - `MaxIndent` counts whitespace, not syntax: it can be fooled (nested `if`s on one line = 0; a wrapped call = 4) and cannot see line length or per-function size. Never compress code or shorten names to lower a number.

## Red Flags - Stop and Rethink

- Writing new behavior without any check/test
- Class with many instance variables (low cohesion)
- Very long method that mixes abstraction levels
- Deep nesting that guard clauses would flatten
- Compressed/clever code (nested ternaries, cryptic names) or wrappers that only forward data
- Using `else` when early return is clearer
- Hardcoding values that should be configurable
- Introducing an abstraction without a concrete reason, or merging lookalike code that evolves independently
- Adding features "just in case"
- Coupling business policy to vendor or infrastructure details
- God classes that know everything

## Remember

> "A little bit of duplication is 10x better than the wrong abstraction."

> "Focus on WHAT needs to happen, not HOW it needs to happen."

> "Design principles become second nature through practice. Eventually, you won't think about SOLID - you'll just write SOLID code."

The journey: Code-first → Best-practice-first → Pattern-first → Responsibility-first → **Systems Thinking**

Your goal is to reach systems thinking - where principles are internalized and you focus on optimizing the entire development process.
