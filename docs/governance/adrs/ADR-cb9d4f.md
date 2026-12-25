---
uid: DEC-cb9d4f
title: "Rulebook vocabulary: Source-Canonical Contract Map, Metric Directory and Metric Catalog, six contract kinds, Business Field and Canonical Field retired"
description: "The owner's vocabulary rulings of 2026-11-30: the Source-Canonical Contract Map replaces 'source mapping'; the Metric Directory holds definitions and is reference only (RL-102), the Metric Catalog holds the executable metric contract versions; there are six contract kinds; Business Field and Canonical Field are retired for business concept. Records that RL-104 is DEC-5b01b8 R1. Amends the wording of DEC-47c3fb, DEC-5b01b8 and DEC-afedb9. With FND-ERR-015."
status: implemented
date: 2026-11-30T12:00:00.000Z
project: bc-docs
domain: contracts
subdomain: foundation/vocabulary
focus: rulebook vocabulary
amends: DEC-47c3fb, DEC-5b01b8, DEC-afedb9
related_adrs: [DEC-b53011, DEC-49ea38, DEC-69b802, DEC-02f5a9, DEC-b5c7ff, DEC-5a9dee, DEC-53dc2d]
---

# Rulebook vocabulary: Source-Canonical Contract Map, Metric Directory and Metric Catalog, six contract kinds, Business Field and Canonical Field retired

*Recorded in DevHub as D707. Part of the rulebook correction package of 2026-11-30 (with DEC-b53011, DEC-49ea38 and DEC-69b802, and FND-ERR-014 and FND-ERR-015). The owner's rulings are in barecount-devhub `artifacts/operator-review/DECISIONS-workflow-review.md` (branch `claude/operator-review-content`), entries "'Source mapping' renamed: Source-Canonical Contract Map", "Glossary usage: allowed and prohibited forms; RL-103", "Glossary: two rulings" and "Glossary: a locked vocabulary" (which records RL-102 (RUL-961a00)).*

## Context

- **"Source mapping"** was the name DEC-47c3fb gave the per-source object of a canonical contract. The owner: "source mapping is misleading confusing when stated stand alone. it must always stated source system mapped to what?" Then: "Source-Canonical Contract Map?" (accepted).
- **Metric Directory and Metric Catalog** are two different things, and the owner noted the distinction was not well adopted. The grammar's taxonomy says the Metric Directory Member and the Business Concept Registry "create authority alongside the contract families", which can be read as run-time authority.
- **Contract kinds:** the glossary seed counted five; the owner ruled "count intervention as sixth".
- **Business Field and Canonical Field** were superseded as identity primitives by DEC-02f5a9; the owner ruled "retire both".

## Decision

1. **Source-Canonical Contract Map.** The per-source wiring object of a canonical contract (DEC-b53011) is the **Source-Canonical Contract Map**. It replaces "source mapping" and the Canonical Mapping's wiring role. It is always written with both ends, for example "Odoo 19 EE → Customer Invoice"; "SCCM" is used in technical text only. It is not the field map inside an observation contract (a source field or code to a business concept), and it is not realization (a Metric Directory definition to a metric contract version).
2. **Metric Directory and Metric Catalog.**
   - **Metric Directory:** the governed definitions of metrics, their groups and members, with their intent and grounded parts (the Metric Directory Member family). It is reference only: it is read at authoring and at realization, and never at run time.
   - **Metric Catalog:** the metric contract versions (MCF Metric Contract family) that realize directory members. They are executable: a metric evaluation applies a metric contract version.
3. **Six contract kinds:** source, admission, observation, canonical, metric and intervention. The intervention contract governs actions on metric results (the action boundary). The Source-Canonical Contract Map, the Metric Directory and the Business Concept Registry are not contract kinds.
4. **Business Field and Canonical Field are retired** for **business concept** (DEC-02f5a9; FND-ERR-013). They name the superseded primitives and their legacy tables only. "Business object" is retired for **entity** (DEC-02f5a9).
5. **RL-104 (RUL-40cb96) is already decided.** "The concept registry is never read at run time" is DEC-5b01b8 R1 ("No evaluation, scheduled run or proof reads a `concept_registry` table or function"). No new rule line is added; the register maps RL-104 to DEC-5b01b8 R1.
6. **The rename applies to the rulebook text of 2026-11-30.** In Foundation, in `docs/implementation/business-concept-registry.md`, in DEC-47c3fb, DEC-5b01b8, DEC-afedb9, FND-ERR-012 and FND-ERR-013, and in the amendment notices that landing added to DEC-02f5a9, DEC-093e56, DEC-3785f8, DEC-3926bf, DEC-3f6b1b, DEC-6e951e, DEC-7a8cbc, DEC-97bb94 and DEC-a57eb8, "source mapping" reads "Source-Canonical Contract Map" (bc-docs PR 282, merge `4e68fdae`). Older records that use "source mapping" in other senses are not rewritten.

## Rules

- **R1 (RL-102).** The Metric Directory is reference only: no evaluation, scheduled run or proof reads a Metric Directory group, member or spec; a run applies only a pinned metric contract version.
- **R2.** The per-source wiring object of a canonical contract is named "Source-Canonical Contract Map" with both ends, never "source mapping" alone.
- **R3.** There are six contract kinds: source, admission, observation, canonical, metric and intervention.
- **R4.** "Business Field", "Canonical Field" and "business object" are used only for the superseded primitives and their legacy tables; new text says "business concept" and "entity".

The rules files are not written by this landing (register unit U1, DEC-53dc2d). The glossary (DevHub PR 461, and `rulebook.term` in bc-db migration 0102) carries the terms; RL-103 ("Prohibited terms are refused") is the scan that enforces R2 and R4.

## What changes in each ADR this record amends

| ADR | Status | What changes | What stays |
|---|---|---|---|
| DEC-47c3fb | decided; wording | "source mapping" reads "Source-Canonical Contract Map" throughout. | Its decisions, as amended by DEC-b53011. |
| DEC-5b01b8 | decided; wording | "source mapping" reads "Source-Canonical Contract Map" (R3). | Every rule. |
| DEC-afedb9 | decided; wording | "source mapping" reads "Source-Canonical Contract Map" (rules R5 and R7 and their text). | Every rule. |

The wording is changed in place in those three records, with a notice under each title naming this record; a rename changes no rule.

## Foundation

FND-ERR-015 names each affected statement: `the-contract-grammar.md` (Artifact classification; the Source-Canonical Contract Map section; Source agnosticism; Metric Directory Member family; every use of "source mapping"), `the-evaluation-boundaries.md` (every use of "source mapping") and `docs/implementation/business-concept-registry.md`. No invariant is added.

## Foundation gate (DEC-79b62f)

1. **Location.** B (the names the contract grammar uses).
2. **Not upper.** Nothing above B names these objects.
3. **Not lower.** A glossary scan (RL-103) enforces the names; it is a net, and this record is the declaration it reads.
4. **Design act.** The names and the Directory/Catalog definitions are declared here.

## Boundary

This record authorizes no schema change, migration, contract act or live apply. This record's status change needs the owner's recorded grant.

*Status reconciled 2026-12-03 (DEC-623f8f Amendment 1): in_progress — 'Source-Canonical Contract Map' used across bc-docs (221 refs). Left: Business Field/Canonical Field retirement in code, 0117.*

*Status reconciled 2026-12-24 (DEC-623f8f Amendment 1): implemented. RL-102 reads enforced. The retired forms are in the prohibited-forms export that the RL-103 check reads. bc-db 0117 belongs to DEC-47c3fb. Read at bc-core f754bf41 and bc-db 337f5de8, with the migration ledger and the rulebook read on 2026-12-24.*

## Rule uids

The rules this record names by code, with their uids.

| Code | Uid | State |
|---|---|---|
| RL-103 | RUL-824c8b | listed |
