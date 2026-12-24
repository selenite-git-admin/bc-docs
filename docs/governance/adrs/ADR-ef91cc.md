---
uid: DEC-ef91cc
title: "The Business Concept Registry is a shared authoring dictionary, not a declaration above the canonical boundary"
description: "Owner ruling 2026-12-16: amends DEC-47c3fb Decision 5 and R5. The registry is on neither side of the canonical boundary; concepts never name a source-bound object; one reference-only table, concept_registry.concept_source_reference, may relate a concept to a source catalog field for authoring; no evaluation, run, proof, contract or Metric Directory object reads it (RL-01, machine-checked). With FND-ERR-025."
status: implemented
date: 2026-12-16T02:36:10.589Z
project: bc-docs
domain: contracts
subdomain: foundation/contract-grammar
focus: registry shared dictionary; concept_source_reference read ban
amends: DEC-47c3fb
related_adrs: [DEC-ddc13e, DEC-5b01b8, DEC-02f5a9, DEC-b7d985, DEC-79b62f]
---

# The Business Concept Registry is a shared authoring dictionary, not a declaration above the canonical boundary

*Recorded in DevHub as D724 (unit SES-4a8cad, task TSK-604c8d). The owner's ruling, 2026-12-16, in chat: "registry as shared dictionary, amend foundation". The Foundation erratum is FND-ERR-025.*

**Decided.** The owner decided this record on the bc-exchange desk, 2026-12-16: desk request 1008, grant id `2026-12-16T03-07-37-441Z-4c057c20`, text sha256 `4c057c20558578ca9eb2411089f7e4d163ca54fd080293523ad478320bd691cd`. The auditor accepted the wording at bc-docs `76ed27ca4bc3e6a98fd377faf097980147e8fcc5` on thread gen-cd5a3c, reply 03, and merged it as `756b5f177795d4c8e1f5d5fce5f85bbf45392c42` (pull request 333).

## Context

DEC-47c3fb Decision 5 listed the concept registry above the canonical boundary, which forbade any concept-to-source link inside the registry. DEC-ddc13e had already put one advisory link there (`concept_registry.concept_source_reference`), and RL-01 (RUL-3f9a21) left it unclassified. The owner ruled the registry is a shared dictionary that both sides author against, so the link stays in the registry as a reference only.

What keeps metrics source-agnostic is not where the link sits. It is that nothing which evaluates, runs, proves or declares meaning reads it. This record makes that read ban a machine-checked rule.

## Decision

This record amends DEC-47c3fb. An owner ruling enters the rulebook by a decision record (DEC-b7d985 Decision 5).

1. **The boundary list.** Above the canonical boundary are metric contracts, the Metric Directory and intervention contracts. DEC-47c3fb Decision 5 no longer lists the concept registry, and R5 is read through the amended list.
2. **The registry is a shared dictionary.** The Business Concept Registry is a shared authoring dictionary. It belongs to neither the source side nor the canonical side, and it is not an authoritative object (Invariant II orders authoritative objects only). Observation contracts on the source side, and canonical and metric contracts on the canonical side, are authored against the same concepts.
3. **Concepts never name a source.** A concept and its versions never name a source-bound object. Adding a source, or a link to one of its fields, writes no new concept version.
4. **One reference-only link.** The table `concept_registry.concept_source_reference` (DEC-ddc13e) may relate a concept to a source catalog field, for authoring. The source catalog (`source.source_field`) is the platform's product catalog per source system version. Example: Open Invoice relates to fields of SAP x.x, Odoo y.y and Oracle z.z. The link is advisory and carries no meaning.
5. **The read ban.** No evaluation, scheduled run, proof, contract (observation, canonical, metric, intervention) or Metric Directory object reads `concept_source_reference`. RL-01 checks it by machine, with a database row (bc-db `tools/check-layer-references.sh`) and a code row (a bc-core `src/__architecture__/` gate). Only the authoring service and the authoring generators that propose draft contracts for review read it.
6. **The live read is fixed.** `metric_directory.v_member_concept_coverage` reads the table for its `has_soft_ref` column. `metric_directory.v_member_realizability` and bc-core `src/registry/metric-directory/metric-directory.service.ts` read that view. A bc-db migration in the same batch removes the read, under its own database yes. The rule carries no exception.

## Rules

- **R1.** Above the canonical boundary (metric contracts, the Metric Directory, intervention contracts), no declaration references a source-bound object. Only listed evidence rows may.
- **R2.** A concept and its versions never name a source-bound object. The only registry table that relates a concept to a source is `concept_registry.concept_source_reference`, to `source.source_field`.
- **R3.** No evaluation, scheduled run, proof, contract or Metric Directory object reads `concept_registry.concept_source_reference`.

## What changes in the record this one amends

| ADR | What changes | What stays |
|---|---|---|
| DEC-47c3fb | Decision 5: the list above the canonical boundary drops "the concept registry". R5 keeps its words and is read through the amended list. R2 and R3 of this record state the registry's own rule. | Decisions 1 to 4 and 6 to 8; R1 to R4 and R6 to R8. Decision 7 and R8 hold: a link row sits in the registry, not above the boundary, and writes no new version. |

DEC-5b01b8 (no run reads the registry) stands. DEC-ddc13e invariant 1 ("evaluation never reads it") stands and R3 widens it to contracts and the Metric Directory.

## Foundation

The Contract Grammar, "Source agnosticism above the canonical boundary", and a new Vocabulary subsection, "The registry is a shared dictionary (FND-ERR-025)". FND-ERR-025 names each affected statement.

## Foundation gate (DEC-79b62f)

1. **Location.** B: what each declaration may reference.
2. **Not upper.** The owner's ruling is the A-level statement.
3. **Not lower.** Moving the table out of the registry would keep the same reads under another name.
4. **Design act.** The boundary list and the read ban are the missing declarations.

## Boundary

This record authorizes no code change, schema change, rulebook act or live apply. Its status change and the Foundation landing need the owner's recorded grant. The RL-01 amendment is a rulebook act (RL-130 (RUL-138d4e)) under its own grant.

*Status reconciled 2026-12-24 (DEC-623f8f Amendment 1): implemented. bc-db 0157 and 0215 are applied. The bc-core spec rl01-source-reference-readers and the bc-db layer reference check refuse a read. Read at bc-core f754bf41 and bc-db 337f5de8, with the migration ledger and the rulebook read on 2026-12-24.*
