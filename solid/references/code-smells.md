# Code Smells & Anti-Patterns

## Contents

- [What Are Code Smells?](#what-are-code-smells)
- [The Five Categories](#the-five-categories) — Bloaters, OO Abusers, Change Preventers, Dispensables, Couplers
- [The Seven Most Common Code Smells](#the-seven-most-common-code-smells) — Long Method, Large Class, Feature Envy, Primitive Obsession, Switch Statements, Inappropriate Intimacy, Speculative Generality
- [Review apparent improvements](#review-apparent-improvements)

## What Are Code Smells?

Treat the remedies below as candidates. First identify a real cost to a caller or maintainer. Keep changes within scope and check behavior after applying a remedy.

## The Five Categories

### 1. Bloaters
Code that has grown too large.

| Smell | Symptom | Refactoring |
|-------|---------|-------------|
| **Long Method** | Distinct operations obscure the main flow | Extract an operation when its name helps the reader |
| **Large Class** | Independent reasons to change | Separate responsibilities that evolve independently |
| **Long Parameter List** | Callers repeatedly pass the same meaningful group | Consider a parameter object for that concept |
| **Data Clumps** | Same group of variables appear together | Extract Class |
| **Primitive Obsession** | Callers mix up units or repeat validation | Use a value object to enforce the rule |

### 2. Object-Orientation Abusers
Misuse of OO principles.

| Smell | Symptom | Refactoring |
|-------|---------|-------------|
| **Switch Statements** | Adding a variant requires coordinated edits to multiple switches | Consider polymorphism for that variation |
| **Parallel Inheritance** | Adding subclass requires adding another | Merge Hierarchies |
| **Refused Bequest** | Subclass doesn't use parent methods | Replace Inheritance with Delegation |
| **Alternative Classes** | Different interfaces, same concept | Rename, Extract Superclass |

### 3. Change Preventers
Code that makes changes difficult.

| Smell | Symptom | Refactoring |
|-------|---------|-------------|
| **Divergent Change** | One class changed for many reasons | Extract Class (SRP) |
| **Shotgun Surgery** | One change touches many classes | Move Method/Field together |
| **Parallel Inheritance** | (see above) | Merge Hierarchies |

### 4. Dispensables
Code that can be removed.

| Smell | Symptom | Refactoring |
|-------|---------|-------------|
| **Comments** | Explaining bad code | Rename, Extract Method |
| **Duplicate Code** | One rule must be updated in several places | Share that rule with its actual consumers |
| **Dead Code** | Unreachable code | Delete |
| **Speculative Generality** | "Just in case" code | Delete (YAGNI) |
| **Lazy Class** | Class that does almost nothing | Inline Class |

### 5. Couplers
Excessive coupling between classes.

| Smell | Symptom | Refactoring |
|-------|---------|-------------|
| **Feature Envy** | Method uses another class's data extensively | Move Method |
| **Inappropriate Intimacy** | Classes know too much about each other | Move Method, Extract Class |
| **Message Chains** | Callers rely on a changing internal path | Expose the decision at its owner when that reduces coupling |
| **Middle Man** | Class only delegates | Inline Class |

---

## The Seven Most Common Code Smells

### 1. Long Method

**Symptom:** Independent operations make the main flow difficult to follow. A linear utility script can stay together when each step naturally leads to the next.

```typescript
// SMELL
function processOrder(order: Order) {
  // Validate
  if (!order.items.length) throw new Error('Empty');
  if (!order.customer) throw new Error('No customer');

  // Calculate
  let total = 0;
  for (const item of order.items) {
    total += item.price * item.quantity;
    if (item.discount) {
      total -= item.discount;
    }
  }

  // Apply tax
  const taxRate = getTaxRate(order.customer.state);
  total = total * (1 + taxRate);

  // Save
  db.orders.insert({ ...order, total });

  // Notify
  emailService.send(order.customer.email, 'Order confirmed');
}

// REFACTORED
function processOrder(order: Order) {
  validateOrder(order);
  const total = calculateTotal(order);
  saveOrder(order, total);
  notifyCustomer(order);
}
```

### 2. Large Class

**Symptom:** The class serves independent responsibilities that change for different reasons.

```typescript
// SMELL: God class
class User {
  // User data
  name: string;
  email: string;

  // Authentication
  login() { }
  logout() { }
  resetPassword() { }

  // Preferences
  setTheme() { }
  setLanguage() { }

  // Notifications
  sendEmail() { }
  sendSMS() { }

  // Billing
  charge() { }
  refund() { }
}

// REFACTORED: Separate classes
class User { name: string; email: string; }
class AuthService { login(); logout(); resetPassword(); }
class UserPreferences { setTheme(); setLanguage(); }
class NotificationService { sendEmail(); sendSMS(); }
class BillingService { charge(); refund(); }
```

### 3. Feature Envy

**Symptom:** Method uses another class's data more than its own.

```typescript
// SMELL: Order envies Customer
class Order {
  calculateShipping(customer: Customer): number {
    if (customer.country === 'US') {
      if (customer.state === 'CA') return 10;
      return 15;
    }
    return 25;
  }
}

// If the customer owns this rule, keep using the customer supplied by the caller.
class Customer {
  getShippingCost(): number {
    if (this.country === 'US') {
      if (this.state === 'CA') return 10;
      return 15;
    }
    return 25;
  }
}

class Order {
  calculateShipping(customer: Customer): number {
    return customer.getShippingCost();
  }
}
```

### 4. Primitive Obsession

**Symptom:** Inputs get transposed or callers enforce the same constraint inconsistently. Keep plain values where the contract is clear.

```typescript
// SMELL
function createUser(email: string, age: number, zipCode: string) {
  // Suppose several entry points repeat these checks.
  if (!email.includes('@')) throw new Error();
  if (age < 0) throw new Error();
}

// REFACTORED: Value objects
class Email {
  constructor(private value: string) {
    if (!value.includes('@')) throw new Error();
  }
}

class Age {
  constructor(private value: number) {
    if (value < 0) throw new Error();
  }
}

function createUser(email: string, age: number, zipCode: string) {
  const checkedEmail = new Email(email);
  const checkedAge = new Age(age);
  // Continue creation with checkedEmail, checkedAge and the original zipCode.
}
```

### 5. Switch Statements

**Symptom:** Several callers repeat the same dispatch and must change together. A clear local switch can stay as written.

```typescript
// SMELL
function getArea(shape: Shape): number {
  switch (shape.type) {
    case 'circle': return Math.PI * shape.radius ** 2;
    case 'rectangle': return shape.width * shape.height;
    case 'triangle': return 0.5 * shape.base * shape.height;
  }
}

function getPerimeter(shape: Shape): number {
  switch (shape.type) { // Same switch again!
    case 'circle': return 2 * Math.PI * shape.radius;
    // ...
  }
}

// REFACTORED: Polymorphism
interface Shape {
  getArea(): number;
  getPerimeter(): number;
}

class Circle implements Shape {
  constructor(private radius: number) {}
  getArea(): number { return Math.PI * this.radius ** 2; }
  getPerimeter(): number { return 2 * Math.PI * this.radius; }
}
```

### 6. Inappropriate Intimacy

**Symptom:** Classes know too much about each other's internals.

```typescript
// SMELL
class Order {
  process() {
    const inventory = new Inventory();
    // Reaching into inventory's internals
    for (const item of this.items) {
      const stock = inventory.stockLevels[item.sku];
      if (stock.quantity < item.quantity) {
        throw new Error('Out of stock');
      }
      inventory.stockLevels[item.sku].quantity -= item.quantity;
    }
  }
}

// Alternative when the contract requires all-or-nothing reservation.
// This changes partial failure behavior. Check duplicate SKUs and atomicity.
class Inventory {
  reserve(items: OrderItem[]): ReserveResult {
    // Sum quantities per SKU. In a shared store, check and deduct atomically.
    const totals = sumQuantitiesBySku(items);
    for (const item of totals) {
      if (!this.canReserve(item)) {
        return ReserveResult.outOfStock(item);
      }
    }
    this.deductStock(totals);
    return ReserveResult.success();
  }
}

class Order {
  process(inventory: Inventory) {
    const result = inventory.reserve(this.items);
    if (!result.isSuccess()) {
      throw new OutOfStockError(result.failedItem);
    }
  }
}
```

### 7. Speculative Generality

**Symptom:** "Just in case" abstractions that aren't used.

```typescript
// SMELL: Over-engineered for hypothetical needs
interface PaymentProcessor {
  process(): void;
  rollback(): void;
  audit(): void;
  generateReport(): void;
  scheduleRecurring(): void;
}

class StripeProcessor implements PaymentProcessor {
  process() { /* actual code */ }
  rollback() { throw new Error('Not implemented'); }
  audit() { throw new Error('Not implemented'); }
  generateReport() { throw new Error('Not implemented'); }
  scheduleRecurring() { throw new Error('Not implemented'); }
}

// Keep this contract only if callers need a substitution boundary.
// Otherwise call the concrete processor directly.
interface PaymentProcessor {
  process(): void;
}

class StripeProcessor implements PaymentProcessor {
  process() { /* actual code */ }
}
// Add other methods when actually needed
```

---

## Review apparent improvements

- **Shorter files.** Follow one behavior through all partial definitions. If the same state still changes in the same places and the reader now needs three files, the split added work.
- **Shorter functions.** Compare `step1`, `step2` and a shared cursor with an ordered parse that names the grammar decisions. Keep a helper when its name and contract remove a detail the caller can safely forget.
- **Fewer dependencies on paper.** A global registry, wrapper or event can conceal the same dependencies. Identify the real writers, subscribers and failure paths. Verify ordering and cleanup.
- **Fewer lines.** Check whether dense expressions hide evaluation order, comments conceal an unclear owner or tests lost an important assertion.

Repair introduced problems within scope. Report unrelated findings separately. For behavior-sensitive refactors compare returned values, mutations and errors before and after. The sketches above omit integration details and are not interchangeable patches.
