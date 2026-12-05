# Sources and adaptation notes

Prepared and revised on 2026-10-28. This package contains independently written operational guidance informed by the sources below. It does not bundle upstream code or reproduce an upstream skill verbatim. References record provenance; the instructions can be used without access to those websites or any private repository.

## SOLID: primary design references

- Robert C. Martin, [Solid Relevance](https://blog.cleancoder.com/uncle-bob/2020/10/18/Solid-Relevance.html), 2020-10-18: an explanation of all five principles, including substitution beyond class inheritance and dependencies directed toward abstractions.
- Robert C. Martin, [The Single Responsibility Principle](https://blog.cleancoder.com/uncle-bob/2014/05/08/SingleReponsibilityPrinciple.html), 2014-05-08: responsibilities and the stakeholder or business reasons that drive changes.
- Robert C. Martin, [An Open and Closed Case](https://blog.cleancoder.com/uncle-bob/2013/03/08/AnOpenAndClosedCase.html), 2013-03-08: strategic protection against changes; OCP does not forbid all source modifications.
- Barbara Liskov and Jeannette M. Wing, [A Behavioral Notion of Subtyping](https://www.cs.cmu.edu/~wing/publications/LiskovWing94.pdf), 1994: behavioral substitution, preconditions, postconditions, invariants, and history constraints.

These sources support the software-design guidance in [references/engineering.md](references/engineering.md). The task workflow, practical examples, and non-software analogies are this package's adaptation, not quotations, endorsements, or claims of certification by those authors. Other tutorial examples were considered during development; the primary sources above take precedence when explanations conflict.

## Karpathy Guidelines

- [Upstream SKILL.md](https://github.com/multica-ai/andrej-karpathy-skills/blob/main/skills/karpathy-guidelines/SKILL.md)
- Repository: `multica-ai/andrej-karpathy-skills`.
- The upstream skill describes itself as derived from Andrej Karpathy's observations. This package does not claim authorship or endorsement by Karpathy or that repository's maintainers.
- Its frontmatter declares MIT. The upstream license declaration is not a license grant for unrelated material or an endorsement of this adaptation.

Ideas carried forward: clarify material assumptions, prefer simple solutions, constrain changes to the assignment, and use observable completion criteria. The adaptation extends these ideas beyond coding, allows reasonable autonomous decisions, and selects verification according to the task instead of imposing a fixed test-first sequence.

## Experience from a private project

Some practical guidance was distilled from a private project maintained by this package's maintainer. That project is not a publicly accessible reference or a dependency of this skill.

The relevant lessons are documented directly in this package: distinguish advisory warnings from hard gates, separate legacy debt from new regressions, assess responsibilities before splitting files, and recognize the limits of heuristic checks. Private repository identifiers, internal file paths, project source, and credentials are not included here. Project-specific thresholds and policies are not imposed on other projects.

## Packaging references

- [OpenAI: Build skills](https://learn.chatgpt.com/docs/build-skills)
- [OpenAI: Custom instructions with AGENTS.md](https://learn.chatgpt.com/docs/agent-configuration/agents-md)

The portable entry point uses YAML `name` and `description` followed by Markdown. Support for discovery, automatic activation, and persistent instructions remains application-specific.
