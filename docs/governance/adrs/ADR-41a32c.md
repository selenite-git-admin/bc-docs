---
uid: DEC-41a32c
title: "Canonical contract format: no semantic rules or derivations until a run evaluates them, a flat output, dictionary names, one legal entity"
description: "Closes the open parts of the canonical-v3 body. For now it holds no semantic rules and no derivations; its output is a flat list of its own fields; each output field takes its concept's dictionary name; the record's own legal entity is carried in one place. Amends DEC-b53011 and DEC-7d2f8c. No Foundation text or rule word changes."
status: implemented
date: 2026-12-30T17:12:42.148Z
project: bc-docs
domain: contracts
subdomain: contracts/canonical
focus: canonical contract format
amends: DEC-b53011, DEC-7d2f8c
related_adrs: [DEC-47c3fb, DEC-5b01b8, DEC-e48fde, DEC-49ea38, DEC-40066c]
---

# Canonical contract format: no semantic rules or derivations until a run evaluates them, a flat output, dictionary names, one legal entity

## Context

Three parts of the canonical-v3 body are open: `derivations`, `semantic_rules` and `resolved_schema`. The name of an output field is free text. A source field name can therefore sit in a canonical contract, which RL-10 (RUL-f79cea) and RL-37 (RUL-c74518) forbid. A list of forbidden words did not stop this.

Every run already refuses a version that holds a derivation or a semantic rule. Such a version can be authored and never used.

Foundation requires a decision record for a change to a contract family's format (`the-contract-grammar.md:403`). The owner approved the four points below, with both conditions, on 2026-12-30: "Yes, approve". That answer does not cover the live database change (bc-db 0284 and 0285), which keeps its own request.

## Decision

- **Point 1: no semantic rules and no derivations, for now.** Both keys stay in the format and must be empty.
- **Point 2: the output is a flat list of the contract's own fields.** `resolved_schema` names exactly the selected fields. It holds no nested object, reference, pattern or default.
- **Point 3: each output field takes its business concept's dictionary name,** in lower case with underscores. "Document number" gives `document_number`. For a reference, the name is its reference role.
- **Point 4: the record's own legal entity is carried in one place only,** and no rule chooses between two. If two inputs give different legal entities, the run stops.

The canonical contract check refuses anything else, at create, at approval and at every move into force. The database refuses the same at approval and at every move into force.

## What each point rests on

Lines are from bc-docs `1da741d`.

| Point | Foundation | What is our own choice |
|---|---|---|
| 1 | Semantic rules are part of a canonical contract (`the-contract-grammar.md:217`, `the-evaluation-boundaries.md:130`). Its list of body elements names no derivations (`:213` to `:218`). | Keeping both empty until a run evaluates them. |
| 2 | `resolved_schema` is the output shape (`:217`). The body names only entities, concepts and its output fields (`:213`). | That the shape is flat. Nothing reads a nested field today. |
| 3 | The body translates concepts to Canonical Contract Fields (`:214`), and those fields carry no source-bound object (`:267`). | **The naming rule itself. It is stricter than Foundation, which does not ask for it.** |
| 4 | Admission ties the source company to the legal entity (`the-evaluation-boundaries.md:98`). | Refusing a second place in the contract, so that RL-37 can be checked. |

## When the limits end

- **Semantic rules:** when a run evaluates them.
- **Derivations:** when a run evaluates them.

Each ends on its own. The change that builds the evaluation also reopens that part of the format, under its own decision record. Points 2, 3 and 4 have no end condition.

## What follows for authors

- An author does not choose an output field's name. It comes from the concept.
- A concept's name is fixed when the concept is created. A bad name needs a **new concept**, and a new canonical contract version that selects it.
- The dictionary is read only at authoring acts, never by a run (DEC-5b01b8).
- No live version changes: `bc_platform_dev` held no canonical contract version on 2026-12-30.

## What changes in earlier records

No accepted record fixes the full canonical-v3 body. Two fix parts of it:

| Record | Part | What changes | What stands |
|---|---|---|---|
| DEC-b53011 | Decision 1 and R1 | `semantic_rules[]` is empty until a run evaluates it. `resolved_schema` is flat. The translation to canonical fields uses the concept's dictionary name. | The canonical contract as the evaluation map, and the four layers |
| DEC-7d2f8c | Decision 1 | A canonical contract holds no derived field until a run evaluates derivations. | The canonical contract as the home of a derivation, with one hop only |

Nothing is superseded. The records that add derivation functions stand, unused until derivations reopen. **No Foundation text and no rule word changes.**

## Status

Implemented on 2026-12-31. The bc-core change that closes the format is served at `fd0d1515`. bc-db 0285 is applied as ledger event 258.
