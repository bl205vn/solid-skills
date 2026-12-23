# SOLID Principles

## Contents

- [Overview](#overview)
- [S - Single Responsibility Principle (SRP)](#s---single-responsibility-principle-srp)
- [O - Open/Closed Principle (OCP)](#o---openclosed-principle-ocp)
- [L - Liskov Substitution Principle (LSP)](#l---liskov-substitution-principle-lsp)
- [I - Interface Segregation Principle (ISP)](#i---interface-segregation-principle-isp)
- [D - Dependency Inversion Principle (DIP)](#d---dependency-inversion-principle-dip)
- [Quick Reference](#quick-reference)

## Overview

SOLID helps structure software to be flexible, maintainable, and testable. Apply a principle to a concrete design decision. The class examples illustrate possible boundaries. Prefer a direct function or module when it protects the same contract more clearly.

## S - Single Responsibility Principle (SRP)

> "A class should have one, and only one, reason to change."

### Problem It Solves
God objects that do everything - hard to test, hard to change, hard to understand.

### How to Apply
Group operations that change for the same stakeholder or business reason. Separate independent change drivers.

```typescript
// BAD: Multiple responsibilities
class Order {
  calculateTotal(): number { ... }
  saveToDatabase(): void { ... }    // Persistence
  generateInvoice(): string { ... } // Presentation
}

// GOOD: Single responsibility each
class Order {
  private items: OrderItem[] = [];

  addItem(item: OrderItem): void { ... }
  calculateTotal(): number { ... }
}

class OrderRepository {
  save(order: Order): Promise<void> { ... }
}

class InvoiceGenerator {
  generate(order: Order): Invoice { ... }
}
```

### Detection Questions
- Does this class have multiple reasons to change?
- Would separating the operations clarify the rule or scatter one cohesive workflow?
- Would different stakeholders request changes to different parts?

---

## O - Open/Closed Principle (OCP)

> "Software entities should be open for extension but closed for modification."

### Problem It Solves
Having to modify existing, tested code every time requirements change. Risk of breaking working features.

### How to Apply
Keep a local conditional for simple cases. The following extension design applies when shipping policies vary independently and edits repeatedly affect stable callers. Bug fixes can change existing logic.

```typescript
// A local conditional is sufficient while the variants stay local
class ShippingCalculator {
  calculate(type: string, value: number): number {
    if (type === 'standard') return value < 50 ? 5 : 0;
    if (type === 'express') return 15;
    throw new Error('Unknown shipping method');
  }
}

// GOOD: Open for extension
interface ShippingMethod {
  calculateCost(orderValue: number): number;
}

class StandardShipping implements ShippingMethod {
  calculateCost(orderValue: number): number {
    return orderValue < 50 ? 5 : 0;
  }
}

class ExpressShipping implements ShippingMethod {
  calculateCost(orderValue: number): number {
    return 15;
  }
}

// Add new shipping by creating new class, not modifying existing
class SameDayShipping implements ShippingMethod {
  calculateCost(orderValue: number): number {
    return 25;
  }
}
```

### Architectural Insight
Use an existing extension point when it fits. Keep selection and handling of unknown methods explicit. Modify existing code for fixes or when the boundary itself needs to change.

---

## L - Liskov Substitution Principle (LSP)

> "Subtypes must be substitutable for their base types without altering program correctness."

### Problem It Solves
Subclasses that break expectations, requiring type-checking and special cases.

### How to Apply
Check observable promises across subclasses, implementations and implicit protocols. A replacement must accept promised inputs, preserve results, invariants and allowed state transitions, and honor failure semantics.

For example, a discount policy promises a nonnegative discount for every eligible order. Returning a negative value raises the final price. Requiring a new membership field also breaks existing callers. Run the same contract checks against each implementation, including eligibility boundaries and invalid inputs. Matching signatures alone cannot prove substitution.

---

## I - Interface Segregation Principle (ISP)

> "Clients should not be forced to depend on methods they do not use."

### Problem It Solves
Fat interfaces that force partial implementations, empty methods, or throws.

### How to Apply
Split large interfaces into smaller, cohesive ones. Clients depend only on what they need.

```typescript
// BAD: Fat interface
interface WarehouseDevice {
  printLabel(orderId: string): void;
  scanBarcode(): string;
  packageItem(orderId: string): void;
}

class BasicPrinter implements WarehouseDevice {
  printLabel(orderId: string): void { /* works */ }
  scanBarcode(): string { throw new Error("Not supported"); } // Forced!
  packageItem(orderId: string): void { throw new Error("Not supported"); }
}

// GOOD: Segregated interfaces
interface LabelPrinter {
  printLabel(orderId: string): void;
}

interface BarcodeScanner {
  scanBarcode(): string;
}

interface ItemPackager {
  packageItem(orderId: string): void;
}

class BasicPrinter implements LabelPrinter {
  printLabel(orderId: string): void { /* only what it does */ }
}
```

### Detection
An unsupported operation can signal a client mismatch. Check the promised behavior and actual clients before changing a contract.

---

## D - Dependency Inversion Principle (DIP)

> "High-level modules should not depend on low-level modules. Both should depend on abstractions."

### Problem It Solves
Tight coupling to specific implementations (databases, APIs, frameworks). Hard to test, hard to swap.

### How to Apply
Let the caller's needs define the contract. In the example below, order confirmation needs a way to send a message. A script can accept a function such as `sendEmail(to, message)` as a parameter. The application supplies the provider-specific implementation. The class-based example expresses the same boundary with an interface.

```typescript
// BAD: Direct dependency on concrete class
class OrderService {
  private emailService = new SendGridEmailService(); // Locked in!

  confirmOrder(email: string): void {
    this.emailService.send(email, "Order confirmed");
  }
}

// GOOD: Depend on abstraction
interface EmailService {
  send(to: string, message: string): void;
}

class OrderService {
  constructor(private emailService: EmailService) {}

  confirmOrder(email: string): void {
    this.emailService.send(email, "Order confirmed");
  }
}

// Now can inject any implementation
new OrderService(new SendGridEmailService());
new OrderService(new SESEmailService());
new OrderService(new MockEmailService()); // For tests!
```

### Check ownership

Read imports and data shapes. A vendor-specific payload leaking into pricing policy keeps the policy coupled even behind an interface. Construction code can wire concrete providers. Test the contract at the boundary.

## Quick Reference

| Principle | One-Liner | Red Flag |
|-----------|-----------|----------|
| SRP | One reason to change | Unrelated stakeholders repeatedly require edits here |
| OCP | Protect stable behavior | One new variant requires edits in unrelated callers |
| LSP | Subtypes are substitutable | Type-checking in calling code |
| ISP | Small, focused interfaces | Empty method implementations |
| DIP | Depend on abstractions | Business rules import vendor-specific mechanisms |
