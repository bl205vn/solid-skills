# Test-Driven Development

Use this loop when the project or user requires TDD or test-first work fits the risk. For other changes choose [appropriate checks](testing.md). The usual [source review](../SKILL.md#measure-and-decide) covers the final change, including test files. Repeating the entire review for each red/green step is unnecessary.

## The Core Loop

```
RED → GREEN → REFACTOR → RED → ...
```

### RED Phase
Write a failing test that describes the behavior you want. The test should:
- Use domain language, not technical jargon
- Describe WHAT, not HOW
- Be a concrete example, not an abstract statement

```typescript
// BAD: Abstract
it('can add numbers', () => { ... });

// GOOD: Concrete example
it('when adding 2 + 3, returns 5', () => { ... });
```

### GREEN Phase
Write the **simplest possible code** to make the test pass. Two strategies:

1. **Fake It** - Return a hardcoded value
   ```typescript
   add(a: number, b: number): number {
     return 5; // Simplest thing!
   }
   ```

2. **Obvious Implementation** - If you know the solution
   ```typescript
   add(a: number, b: number): number {
     return a + b;
   }
   ```

During a TDD exercise, a constant can be a temporary first step. Check additional inputs and implement the required behavior before delivery.

### REFACTOR Phase
This is where **design happens**. Look for:
- Duplication that represents the same rule
- Distinct operations whose names would clarify the caller
- Poor names to improve
- Complex conditions to simplify

## Constraints within a test-first cycle

1. When changing behavior, start with a failing test. For a behavior-preserving refactor, start with passing characterization tests and keep them green.
2. Observe the expected failure. A missing API can be the intended failure. A broken runner or unrelated import error cannot verify a regression.
3. **No more production code** than sufficient to pass the one failing test

## Triangulation

Choose an additional input that distinguishes a general rule from a shortcut. If zero is a valid count, test zero, an absent value and an ordinary count. Confirm that the example fails for the intended reason before the fix. After refactoring, run it again along with relevant existing tests.

For duplicated rules see [complexity](complexity.md). For test structure, naming and doubles see [testing](testing.md).

## Classic vs Mockist TDD

**Classic (Detroit/Chicago) TDD:**
- Test with real dependencies
- Higher confidence, slower tests
- Best for: Pure functions, integration tests

**Mockist (London) TDD:**
- Mock external dependencies
- Faster tests, more isolated
- Best for: Classes with infrastructure dependencies

Prefer deterministic real collaborators when practical. A mock can exercise timeout handling without verifying the provider's actual timeout behavior.

## Common Mistakes

1. **Missing the red step during TDD** - Confirm that the test exposes the intended failure.
2. **Writing too much test** - Just enough to fail
3. **Writing too much code** - Just enough to pass
4. **Skipping design review** - Inspect the result and refactor only when there is a concrete gain
5. **Testing implementation** - Test behavior, not how it's done
6. **Abstract test names** - Use concrete examples
7. **Extracting too early** - Check whether the copies really change together
