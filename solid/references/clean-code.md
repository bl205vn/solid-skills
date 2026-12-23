# Clean Code Practices

> Parts of this guide are based on concepts from the **"Clean Code" course summary** by [Academind GmbH / Maximilian Schwarzmuller](https://academind.com) (c) 2020.

## Contents

- [Naming principles](#naming-principles) — consistency, domain terms, specificity, searchability
- [Functions & Methods](#functions--methods) — clear inputs, reasonable splits, side effects
- [Control Structures](#control-structures) — positive checks, guards, avoiding deep nesting
- [Classes & Objects](#classes--objects) · [Object design exercises](#object-design-exercises)
- [Comments](#comments) · [Formatting](#formatting) · [Review questions](#review-questions)

## Naming principles

### 1. Consistency and context

Start with the term a maintainer would search for. Use it consistently from folder and file to entry point, decision and test. Distinguish a user from a customer when the domain does. Preserve names that form part of a public contract.

### 2. Understandability
Use the feature's vocabulary.

```typescript
// BAD: Technical
const arr = users.filter(u => u.isActive);

// GOOD: Domain language
const activeUsers = users.filter(user => user.isActive);
```

### 3. Specificity
Avoid vague names: `data`, `info`, `manager`, `handler`, `processor`, `utils`

```typescript
// BAD: Vague
class DataManager { }
function processInfo(data) { }

// GOOD: Specific
class OrderRepository { }
function validatePayment(payment) { }
```

### 4. Brevity (but not at cost of clarity)
Short names are good only if meaning is preserved.

```typescript
// BAD: Too cryptic
const usrLst = getUsrs();

// BAD: Unnecessarily long
const listOfAllActiveUsersInTheSystem = getActiveUsers();

// GOOD: Brief but clear
const activeUsers = getActiveUsers();
```

### 5. Searchability
Names should be unique enough to grep/search.

```typescript
// BAD: Common word, hard to search
const data = fetch();

// GOOD: Unique, searchable
const orderSummary = fetchOrderSummary();
```

### 6. Pronounceability
You should be able to say it in conversation.

```typescript
// BAD
const genymdhms = generateYearMonthDayHourMinuteSecond();

// GOOD
const timestamp = generateTimestamp();
```

### 7. Austerity
Avoid unnecessary filler words.

```typescript
// BAD: Redundant
const userData = user; // 'Data' adds nothing
class UserClass { }    // 'Class' adds nothing

// GOOD
const user = findUser(id);
class User { }
```

---

## Functions & Methods

Functions are the building blocks of any codebase. Clean functions are **small, focused, and readable**.

### Keep inputs and operations clear

Use explicit parameters when callers can tell what each value means. Group fields that form a domain concept or are easy to transpose. Hidden state can make even a zero-argument function difficult to follow.

Keep related steps together when their order tells the story. Extract a step when its name explains a decision or a distinct operation better than its implementation does.

### Split Functions Reasonably

Don't extract just for the sake of extraction. **Three warning signs** of bad splits:
1. You're just **renaming the operation** (e.g., `buildUser()` that just calls `new User()`)
2. You need to **scroll more** to follow a simple function
3. You **can't find a good name** because the original name is already taken

```typescript
// OVER-SPLIT: Too many trivial extractions
function createUser(email, password) {
  validateInput(email, password);
  saveUser(email, password);
}
function saveUser(email, password) {
  const user = buildUser(email, password);
  user.save();
}
function buildUser(email, password) {
  return new User(email, password);  // just renaming!
}

// BETTER: Meaningful splits only
function createUser(email, password) {
  validateInput(email, password);
  const user = new User(email, password);
  user.save();
}
```

**Two rules of thumb for when to split:**
1. Extract code that works on the **same functionality** / is closely related
2. Extract code that requires **more interpretation** than the surrounding code

### Avoid Unexpected Side Effects

A side effect is unexpected when the function name doesn't imply it.

```typescript
// Unexpected effect in a validation function
function validateUserInput(email, password) {
  if (!isEmail(email) || passwordIsInvalid(password)) {
    throw new Error('Invalid input!');
  }
  createSession();  // unexpected!
}

// After removing createSession from validateUserInput, call it once here.
function validateAndInitSession(email, password) {
  validateUserInput(email, password);
  createSession();
}
```

---

## Control Structures

Control structures (`if`, `for`, `while`, `switch`) can lead to suboptimal code. Three areas to focus on:

### Prefer Positive Checks

Use positive wording in conditions when possible.

```typescript
// Positive check for the invalid state
if (isEmpty(blogContent)) {
  // throw error
}

// LESS CLEAR: Negated positive - extra interpretation
if (!hasContent(blogContent)) {
  // throw error
}
```

Exception: sometimes a negative check is cleaner when there are multiple valid states.

```typescript
// GOOD: Negative check avoids listing all invalid states
if (!isOpen(transaction)) {
  // throw error
}
```

### Avoid Deep Nesting

Deeply nested code is hard to read and error-prone. Strategies to flatten:

#### 1. Use Guards & Fail Fast

```typescript
// BAD: Deep nesting
function messageUser(user, message) {
  if (user) {
    if (message) {
      if (user.acceptsMessages) {
        const success = user.sendMessage(message);
        if (success) {
          console.log('Message sent!');
        }
      }
    }
  }
}

// GOOD: Guard clause, fail fast
function messageUser(user, message) {
  if (!user || !message || !user.acceptsMessages) {
    return;
  }
  const success = user.sendMessage(message);
  if (success) {
    console.log('Message sent!');
  }
}
```

#### 2. Extract Control Structures into Functions

```typescript
// BAD: Nested control structure
function connectDatabase(uri) {
  if (!uri) {
    throw new Error('An URI is required!');
  }
  const db = new Database(uri);
  let success = db.connect();
  if (!success) {
    if (db.fallbackConnection) {
      return db.fallbackConnectionDetails;
    } else {
      throw new Error('Could not connect!');
    }
  }
  return db.connectionDetails;
}

// GOOD: Extract nested logic
function connectDatabase(uri) {
  validateUri(uri);

  const db = new Database(uri);
  let success = db.connect();
  if (success) {
    return db.connectionDetails;
  } else {
    return connectFallbackDatabase(db);
  }
}
```

#### 3. Make dispatch explicit

Keep a straightforward branch for local variation. When several callers repeat the same dispatch, consider centralizing that decision. Before replacing independent checks with a factory, verify what happens if **both** options match or neither does. Returning the first match can silently drop work.

#### 4. Preserve failure semantics

Follow the caller's error contract. Changing a returned failure into an exception or catching and logging it can break recovery. When flattening conditions, preserve evaluation order, short-circuiting, cleanup and any visible effects.

## Classes & Objects

### Objects vs Data Containers

Distinguish between **objects** (hide data, expose behavior) and **data containers** (expose data, no behavior).

```typescript
// Data Container: exposes data publicly
class UserData {
  public name: string;
  public age: number;
}

// Object: hides data, exposes behavior
class User {
  private name: string;
  private age: number;

  constructor(name: string, age: number) {
    this.name = name;
    this.age = age;
  }

  greet() {
    console.log(`Hi! I'm ${this.name} and I'm ${this.age} years old.`);
  }
}
```

A record can carry plain data. An object can protect an invariant. Choose according to the caller's needs.

### Class cohesion

Look for rules and state that must change together. Field usage is a clue. Split only when the resulting responsibilities are easier to locate and understand and the boundary preserves ownership.

## Object design exercises

Object Calisthenics can help explore alternative designs. For production code, choose a change based on the difficulty a caller or maintainer actually faces.

- A guard clause can expose a main path. Keep an ordinary if/else when the two branches read naturally.
- A value object can protect a unit or prevent a caller from swapping IDs. A plain value or collection works for straightforward data transfer.
- A long chain deserves attention when it makes callers depend on internal structure. A clear sequence of collection operations can stay together.
- Group fields and methods by what changes together. Line counts, indentation and field counts alone give no reason to split a cohesive component.

## Comments

### When to Write Comments

Explain intent, constraints, or a non-obvious algorithm when that helps the next maintainer.

Code explains what and how. Comments explain business reasons, non-obvious decisions, or warnings.

```typescript
// BAD: Explains what (redundant)
// Add 1 to counter
counter++;

// GOOD: Explains why
// Compensate for 0-based indexing in legacy API
counter++;
```

### Prefer Self-Documenting Code

Instead of commenting, rename to make intent clear.

```typescript
// BAD: Comment needed
// Check if user can access premium features
if (user.subscriptionLevel >= 2 && !user.isBanned) { }

// GOOD: Self-documenting
if (user.canAccessPremiumFeatures()) { }
```

---

## Formatting

### Vertical Spacing
- Related code together
- Blank lines between concepts
- Most important/public at top

### Horizontal Spacing
- Consistent indentation
- Space around operators
- Follow the project's formatter. Break a line where it exposes a decision or intermediate value.

### Storytelling
Code should read top-to-bottom like a story. High-level at top, details below.

```typescript
class OrderProcessor {
  // Public API first
  process(order: Order): ProcessResult {
    this.validate(order);
    this.calculateTotals(order);
    return this.save(order);
  }

  // Supporting methods below, in order of appearance
  private validate(order: Order): void { ... }
  private calculateTotals(order: Order): void { ... }
  private save(order: Order): ProcessResult { ... }
}
```

---

## Review questions

Can a reader trace the normal path and failures? Do names and comments explain significant choices? Would an extraction clarify a distinct operation or send the reader elsewhere to finish the same thought?
