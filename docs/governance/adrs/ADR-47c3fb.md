---
uid: DEC-47c3fb
title: "One universal canonical contract per entity, meaning only; one Source-Canonical Contract Map per source type"
description: "The owner's D1 and D2 rulings of 2026-11-30: a canonical contract holds meaning only, one per entity, one active version; everything per-source lives in a Source-Canonical Contract Map of a source type; metric directory groups pin entity and concept versions only. With FND-ERR-012 and FND-ERR-013."
status: in_progress
date: 2026-11-30T05:28:00.000Z
project: bc-docs
domain: contracts
subdomain: foundation/contract-grammar
focus: canonical contract meaning-only and Source-Canonical Contract Map per source type
amends: DEC-3785f8, DEC-7a8cbc, DEC-a57eb8, DEC-093e56, DEC-3926bf, DEC-6e951e, DEC-f5018a, DEC-02f5a9, DEC-6187a8, DEC-c7762c
supersedes: DEC-97bb94
related_adrs: [DEC-1b32a9, DEC-17112b, DEC-79b62f, DEC-5b01b8, DEC-afedb9, DEC-b7d985]
---

# One universal canonical contract per entity, meaning only; one Source-Canonical Contract Map per source type

> **Amendments (decided 2026-11-30).** DEC-b53011 amends Decisions 1, 2 and 4 and rules R1 and R3: the canonical contract is the evaluation map in concept terms, and the Source-Canonical Contract Map carries the wiring only; joins, source fields and code translations are the observation contract's. DEC-cb9d4f renames the "Source-Canonical Contract Map" the Source-Canonical Contract Map; this text uses the new name. The amending records govern the parts they amend; the rest of this ADR's text stands.

> **Amendment (decided 2026-12-02).** DEC-485cd0 amends Decision 5 for metric contract versions only: once the split lands, a metric contract version pins canonical contract versions and fields. Decision 6 and R6 (the Directory pins entity and concept versions only), R7 read through the pin (RL-04 (RUL-3a3522) version 2) and R8 stay. DEC-485cd0 was decided on 2026-12-02 (desk request 772) and its amendment applies; the Foundation text was updated in the same landing (FND-ERR-017, closed).

> **Amendment (decided 2026-12-07).** DEC-e48fde amends this record at these points. Decision 2; R3: "Legal-entity derivation inputs" leave the source mapping. DEC-e48fde was decided on 2026-12-07 (desk request 858) and its amendment applies; the Foundation text was updated in the same landing (FND-ERR-019, closed). The amending record governs the parts it amends; the rest of this ADR's text stands.

> **Amendment (decided 2026-12-16).** DEC-ef91cc amends this record at Decision 5 and R5: the list of declarations above the canonical boundary no longer names the concept registry, and R5 is read through the amended list. DEC-ef91cc was decided on 2026-12-16 (desk request 1008) and its amendment applies; the Foundation text was updated first (FND-ERR-025, closed). The amending record governs the parts it amends; the rest of this ADR's text stands.

*Recorded in DevHub as D698. Part of the rulebook package of 2026-11-30 (with DEC-5b01b8, DEC-afedb9, DEC-b7d985, DEC-53dc2d and DEC-69bde7, and Foundation errata FND-ERR-012 and FND-ERR-013). The owner's rulings are in barecount-devhub `artifacts/operator-review/DECISIONS-workflow-review.md` (branch `claude/operator-review-content`, commit `770acd24`), entries "Rules study, D1 ruled" and "Rules study, D2 to D5 ruled as recommended". The evidence is in the studies of the same day in `artifacts/chief/` on that branch: `source-agnostic-study-2026-11-30.md` (S1 to S8), `rule-contradictions-study-2026-11-30.md` (R01 to R33) and `rules-merged-list-2026-11-30.md` (C-09, K-02, K-03, K-04).*

## Context

The docs say a canonical contract is source-agnostic (DEC-1b32a9, DEC-f5018a, DEC-17112b). The code does the opposite: every non-archived canonical contract version carries its source legs in its body (`observation_references`, `join_semantics` keyed on source field names, raw-signal derivation inputs naming source fields). Live `bc_platform_dev` on 2026-11-30 holds 25 canonical contract versions, 23 of them on non-archived contracts, and all 25 carry `observation_references` (source-agnostic study S1, re-read live). DEC-3785f8 Decision 3 and DEC-02f5a9 §2 accept per-source content inside the canonical contract body. So today a new observation contract version, or a second source, makes a new canonical contract version: the bodies of Customer Invoice (`cc-das36`) 4.0.0 and 5.1.0 differ only in `observation_references` and `join_semantics`; their other 10 body keys are equal (live query, 2026-11-30).

That is safe for a declaration that binds concepts, and unsafe for one that pins a canonical contract version. The grammar's grounding text (DEC-6187a8 Decision 4, DEC-c7762c additions 1 and 8) requires metric groups to pin canonical contract versions, which makes the directory source-dependent (study S2). B2 revision 1 followed that text and was caught only by reading (study section 4).

The owner ruled on 2026-11-30: "B can not be an option at all. metric versions are NOT source specific. Only ONE MCV is active at any given time." Option (a) was ruled: one universal canonical contract per entity, holding only meaning, with one active version; one Source-Canonical Contract Map per source type. D2 was ruled "as recommended": the grounding additions are corrected so groups pin only entity and concept versions, and source agnosticism is written into Foundation as an explicit rule.

## Decision

1. **A canonical contract holds meaning only.** One canonical contract per entity. Its body declares the entity, the selected concepts, a grain key bound to the entity's identity-bearing concepts (DEC-5b01b8 says what it carries), the semantic rules and the temporal gate. It names no observation contract, source contract, source field, source table, join or code translation. One version is active at a time (DEC-afedb9).

2. **A Source-Canonical Contract Map per source type holds everything per-source.** For each source type that feeds an entity there is one Source-Canonical Contract Map, versioned and immutable on publish. It holds:
   - the observation contract versions it reads, and which one is primary;
   - the joins between them, keyed on their source fields;
   - the source fields each selected concept comes from;
   - the code translations, by reference: The observation contract, which belongs to one source, declares the code translation; the Source-Canonical Contract Map names those observation contract versions. (DEC-5b01b8);
   - the per-source raw-signal cases (DEC-3785f8 Decision 3);
   - the legal-entity derivation inputs (today read by the scope check from the canonical contract body);
   - the source-named posting-date and currency cross-check inputs (DEC-6e951e D2).

   The last three were not in the ruling's list; they are added because the scope check and the resolver read them from the canonical contract body today (study R09, merged list K-03).

3. **A Source-Canonical Contract Map is scoped to a source type, never to a tenant.** "Source type" is one declared, governed identity (for example a source system and its version); its exact grain is settled by the split's design unit. A tenant, when there is one, selects the Source-Canonical Contract Map through its registered source. While there is no tenant, the demo world plane pins the Source-Canonical Contract Map version it read (DEC-afedb9, Q7). This replaces DEC-f5018a's "tenant-scoped" wording.

4. **Canonical evaluation applies a canonical contract version together with one Source-Canonical Contract Map version.** Each Canonical Object records both versions. The Source-Canonical Contract Map replaces, for its purpose, the Canonical Mapping that DEC-02f5a9 eliminated as an identity layer; it is not an identity mapping and it carries no meaning.

5. **Source agnosticism above the canonical boundary.** Above the canonical boundary (metric contracts, the metric directory, the concept registry, intervention contracts), no declaration references a source-bound object: a source system, source contract, admission contract, observation contract, Source-Canonical Contract Map, Reader, Flavor, connection, source table or field name, or source code literal. A canonical contract version is no longer source-carrying once the split lands, but declarations above the boundary still do not pin one: they pin entity and concept versions. Only evidence rows that record what an act read may name source-bound objects.

6. **Groups and members pin entity and concept versions only (D2, FND-ERR-012).** A metric directory group version, member version, one-step reach, measure context and event input pins entity versions and concept versions only, never a canonical contract version or a Canonical Object version set. The fit of a carried concept is checked at realization against the Source-Canonical Contract Map the member is realized and proven against, and the result is recorded as evidence of that act. A gap in another Source-Canonical Contract Map is reported as a diagnostic for that mapping and refuses nothing.

7. **A second source changes only rows at or below the canonical boundary.** Adding a source type, a Source-Canonical Contract Map or an observation contract version writes no new version of any metric contract, directory group, directory member, concept or canonical contract.

8. **This reverses bc-core `5452080d` (canonical-v2 "Unit 0"),** which put the legs into the canonical contract version without an ADR (ADR extraction study F5). The split is its own batch D unit. Its required test, reworded from the ruling because a new canonical contract version writes new rows (merged list K-02): evaluation under the split's meaning-only canonical contract version and its Source-Canonical Contract Map yields, for every past period, Canonical Objects equal in content (business keys, values, concept versions) to those under the predecessor, proved on a restore; and every metric returns the same value for every past period.

## Rules

- **R1.** A canonical contract version names no observation contract, source contract, source field, join or code translation; those belong to the Source-Canonical Contract Map of a source type.
- **R2.** There is exactly one canonical contract per entity.
- **R3.** A Source-Canonical Contract Map carries every per-source input canonical evaluation reads: observation contract versions, joins, source fields, raw-signal cases, legal-entity derivation inputs and source-named cross-check inputs. The observation contract, which belongs to one source, declares the code translation; the Source-Canonical Contract Map names those observation contract versions.
- **R4.** A Source-Canonical Contract Map is scoped to one declared source type and never names a tenant.
- **R5.** Above the canonical boundary, no declaration references a source-bound object by foreign key, column, routine body or JSON value; only listed evidence rows may.
- **R6.** A metric directory group version, member version, step, measure context or event input pins entity versions and concept versions only, never a canonical contract version or a Canonical Object version set.
- **R7.** A member's realization checks carried concepts against the Source-Canonical Contract Map it is realized and proven against, records the result as evidence, and reports a gap in any other Source-Canonical Contract Map as a diagnostic without refusing.
- **R8.** Adding a source type, a Source-Canonical Contract Map or an observation contract version writes no new version of a metric contract, directory group, directory member, concept or canonical contract.

The rules files (`docs/governance/rules/RULES-47c3fb.json`) are not written by this landing; they come with register unit U1 (DEC-53dc2d).

## What changes in each ADR this record supersedes or amends

| ADR | Status | What changes | What stays |
|---|---|---|---|
| DEC-97bb94 | superseded | Its body list ("canonical contract body must declare `source_dependencies[]`, `join_context`, `canonical_mapping[]`") moves out of the canonical contract into the Source-Canonical Contract Map. | N Source Objects may feed one Canonical Object (the N:1 cardinality of FND-ERR-004); the join happens at canonical evaluation, never in a Reader. |
| DEC-3785f8 | implemented; Decision 3 amended | Decision 3: "the CC declares that source's cases explicitly" becomes "the Source-Canonical Contract Map of that source type declares its cases". Decision 2 (a): a raw-signal input must be observed by an observation contract version the Source-Canonical Contract Map names, not "an active observation-v2 leg of this CC's chain". The portability test now also forbids a new canonical contract version. | Decisions 1, 2 (b) and (c) and 4: value normalization is canonical evaluation; raw signals never appear in field selection or metric contracts. |
| DEC-7a8cbc | decided; amended | Realization (c) clauses (ii), (v) and (vi): the `resolve_source_entity_binding` derivation, its raw input on "the CC's single PRIMARY observation leg" and the leg checks live in the Source-Canonical Contract Map. Clause (i) stays on the canonical contract (the reference concept it selects). Decision 5's parity: activation checks the Source-Canonical Contract Map's pinned primary observation contract version. | The identity carrier, the as-of rule, the refusals and the tests. |
| DEC-a57eb8 | decided; amended | Decision 1, "Where the declaration lives": which source fields realize the identity-bearing concepts is declared by the Source-Canonical Contract Map (through its observation contract versions); which concepts are identity-bearing is carried by the canonical contract version as its identifying key (DEC-5b01b8), not read from the registry at evaluation. | The doctrine: the complete source key is identity; the reporting period is a dimension; fail closed both ways. |
| DEC-093e56 | decided; amended | "One pinned CC leg" reads "one observation contract version pinned by the Source-Canonical Contract Map"; leg scoping is the Source-Canonical Contract Map's. | The one-run grouping, the lowest admission id, row-local agreement and the deferred items. |
| DEC-3926bf | decided; amended | D1 and Amendment 2: the reconciliation observation and its join to the invoice are declared in the Source-Canonical Contract Map of the source type (Odoo), not in the invoice canonical contract; the canonical contract keeps the meaning of `clearing_date` and of residual-as-of-P. | The source-agnostic meaning of clearing and residual, and the gross versus residual distinction. |
| DEC-6e951e | decided; amended | D1's two secondary observation legs on the currency master, their joins and the source-named cross-check inputs live in the Source-Canonical Contract Map. D2's "new major cc-das36 version" projects meaning fields only. | Currency is observed, never converted; the policies and the fail-closed gate. |
| DEC-f5018a | implemented; amended | Scope: the mapping is per source type, not per tenant; `tenant_id` is not a key of the Source-Canonical Contract Map. | The split itself: a universal canonical contract and a separate per-source artifact. DEC-1b32a9 is restored, unchanged. |
| DEC-02f5a9 | decided; §2 amended | §2, last bullet: per-source field resolution (source fields, joins, code translations, per-source cases) is authored in the observation contracts and the Source-Canonical Contract Map, never in the canonical contract. Meaning-level resolution (reduction over grain, semantic rules) stays in the canonical contract. | The registry model; the elimination of the Canonical Mapping as an identity layer. |
| DEC-6187a8 | decided; Decision 4 amended | The last sentence of Decision 4: a one-step reach and an event input pin the target and event entity and concept versions; the canonical contract versions and Canonical Object versions an evaluation resolved are recorded in Lineage, not pinned in the declaration. | Every other part of the commitment. |
| DEC-c7762c | decided; additions 1, 2 and 8 amended | Addition 1: the context step pins the parent's entity and concept versions, not "the parent's exact canonical contract version set". Addition 8: "selected by its own pinned canonical contract version when the group is opened" becomes a check at realization against the bound Source-Canonical Contract Map, recorded as evidence. Addition 2 (a produced code changes): the successor contracts are a new concept version, a successor observation contract version and a Source-Canonical Contract Map version, not a canonical contract version (FND-ERR-013). Addition 3's value check is amended by DEC-5b01b8. | Additions 4 to 7, and the pre-write refusal of addition 3. |

Each amended ADR carries a short notice under its title pointing here. This record is decided (grant 713, 2026-11-30) and governs the parts it amends.

## Foundation

This record is the platform-version record that `the-authority-model.md` requires for a Foundation-level change: FND-ERR-012 (the grounding pins) and FND-ERR-013 (the canonical contract and its Source-Canonical Contract Map) name each affected statement, and the coordinated edits are in `the-contract-grammar.md`, `the-evaluation-boundaries.md` and `the-invariants.md`. No invariant is added: R5 is the consequence of Invariants I and IV at the canonical boundary, stated as a grammar rule.

## Foundation gate (DEC-79b62f)

1. **Location.** B (contract semantics: what a canonical contract and a Source-Canonical Contract Map declare) and C (the Source-Canonical Contract Map is the binding).
2. **Not upper.** A, the source, emits what it emits; nothing above B declares where per-source content lives.
3. **Not lower.** Checking source references at D to F would be a net, not a declaration. The resolver is changed to read the declaration, not bypassed.
4. **Design act.** The missing declaration is named here: the Source-Canonical Contract Map, and the meaning-only canonical contract.

## Boundary

This record authorizes no schema change, migration, contract act, meta-schema change, serve move or live apply. The split is its own unit with its own gates. This record's status change needs the owner's recorded grant.

*Status reconciled 2026-12-03 (DEC-623f8f Amendment 1): in_progress — bc-db 0108, 0109 (one active CC), 0115 (Source-Canonical Contract Map) applied; DEC-97bb94 superseded. Left: 0116-0118 not applied (canonical_mapping still live); bc-core use of SCCM.*
