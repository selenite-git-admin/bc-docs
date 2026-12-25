---
id: diagram-index
title: "Diagram Index"
status: drafting
authority: reference
---

# Diagram Index

This reference lists each diagram file in `docs/assets/diagrams/` and the chapters that declare it in frontmatter `diagrams:`. The chapter text is the specification; a diagram is a navigation aid. The rules for diagrams are in [Documentation System](../development/documentation-system.md).

Diagrams drawn inline in a chapter have no SVG file and are not listed here. Diagrams under `_deferred/` are not listed either.

| Diagram | Title | What it shows | Declaring chapters |
|---|---|---|---|
| [`DG-architecture-composition`](../assets/diagrams/DG-architecture-composition.svg) | Architecture: Repository Composition | The repositories that compose the platform, what each one owns, and the direction of dependency | [Architecture](../implementation/architecture.md) |
| [`DG-architecture-conceptual`](../assets/diagrams/DG-architecture-conceptual.svg) | Architecture: Conceptual View | Sources, the four evaluation boundaries inside BareCount, and delivery of authoritative state | [Architecture](../implementation/architecture.md) |
| [`DG-architecture-layers`](../assets/diagrams/DG-architecture-layers.svg) | Architecture: Layers and Surfaces | Two interaction surfaces, three planes within Trust, and two ownership boundaries | [Architecture](../implementation/architecture.md) |
| [`DG-architecture-two-db`](../assets/diagrams/DG-architecture-two-db.svg) | Architecture: Two-Database Topology | The platform database and the tenant database, their ownership, and the one direction of authority | [Architecture](../implementation/architecture.md) |
| [`DG-binding-chain`](../assets/diagrams/DG-binding-chain.svg) | Binding Chain | How a source table field resolves through the contract families to a metric formula variable | [The Contract Grammar](../foundation/the-contract-grammar.md), [Contract Chain Assembly](../operating-model/contract-chain-assembly.md) |
| [`DG-catalog-hierarchy`](../assets/diagrams/DG-catalog-hierarchy.svg) | Source Catalog Hierarchy | The six tiers from source provider to source field, with the catalog verification log | [Sources and the Catalog](../operating-model/sources-and-the-catalog.md) |
| [`DG-evaluation-boundaries`](../assets/diagrams/DG-evaluation-boundaries.svg) | The Four Evaluation Boundaries | For each boundary: the input, the contract gate, the output object and the Evidence emitted | [The Evaluation Boundaries](../foundation/the-evaluation-boundaries.md) |
| [`DG-object-model`](../assets/diagrams/DG-object-model.svg) | Object Model | The progression objects and the proof objects, with their governing contracts | [The Object Model](../foundation/the-object-model.md) |
