---
uid: DEC-c7762c
title: "Concept grounding of metric groups: the grounding additions (amends DEC-6187a8 and DEC-61850f)"
description: "Second amendment of the concept-grounding grammar commitment: eight grounding additions (pinned measure context, canonical governed values carried forward, pre-write refusal of an unmapped code at canonical evaluation, one population, a total adds like with like, observed vs holding-at-P vs result concepts, a counting key that individuates, a part carried before it is grounded), with FND-ERR-011; allowed values become typed rows. No invariant is added."
status: implemented
date: 2026-11-29T13:49:40.000Z
project: bc-docs
domain: metrics
subdomain: foundation/contract-grammar
focus: concept grounding additions
amends: DEC-6187a8, DEC-61850f
related_adrs: [DEC-b01ed4, DEC-3926bf, DEC-c4c742, DEC-1918d0, DEC-79b62f]
---

# Concept grounding of metric groups: the grounding additions

> **Amendment (decided 2026-11-30).** DEC-47c3fb amends additions 1, 2 and 8 (FND-ERR-012, FND-ERR-013); DEC-5b01b8 amends addition 3's value check (checked against the pinned canonical contract version, never the registry). The amending record governs the parts it amends; the rest of this ADR's text stands.

> **Amendment (decided 2026-12-07).** DEC-e48fde amends this record at these points. (a) Addition 2: Admission applies the code map. The canonical boundary no longer does. After a code change, the platform admits the source records in scope again. (b) Addition 3 and the owner's ruling Q1 it carries: Admission refuses the source record with an untranslated code. The whole canonical evaluation run is no longer refused. "Whole or absent" is kept by R7 and, for refused source records, by R11. (c) Addition 3, values from a master: "The active rows of its master" becomes the exact master value set that each contract version pins. (d) Addition 7: The source record's identity is the counting key. A canonical grain value may repeat. DEC-e48fde was decided on 2026-12-07 (desk request 858) and its amendment applies; the Foundation text was updated in the same landing (FND-ERR-019, closed). The amending record governs the parts it amends; the rest of this ADR's text stands.

*Recorded in DevHub as D697. The second amendment of the grammar commitment adopted by DEC-6187a8. The full rule text, its evidence, the design per unit and the dispositions are in the batch D design package, barecount-devhub `artifacts/chief/batch-D-design-package-2026-11-29.md`, revision 4.1 at `0a14a90b` (sections 3.2, 3.3, 10 and 11).*

## Context

DEC-6187a8 adopted the grammar commitment "Concept grounding of metric groups" on 2026-11-26. The first area's hygiene study (customer invoices, barecount-devhub `artifacts/chief/concept-hygiene-study-customer-invoices-2026-11-29.md`), its red team and the auditor's round 1 (2026-11-29) found eight things the grammar leaves unstated, and one execution defect: a declared `reject` stores an unmapped code as empty, and the run goes on. DEC-61850f stores allowed values as a JSON list and requires one for status and strategic-filter versions (D6.1); typed rows replace both. DEC-6187a8 Decision 6 orders "the sweep of all groups"; the owner replaced that with area by area on 2026-11-27.

The auditor answered the package three times on gen-82719f: 01 (CHANGES REQUIRED, three blockers: the refusal placement of an unmapped code, the total member of an unsigned mixed-sign group, the carry-forward of a produced code), 02 (the three resolved as design requirements; one new blocker, B4, the sign integrity of a repeated code; two wording fixes), and 03, under operator grant `2026-11-29T05-51-43-780Z-2cd9e0c5` (B4 closed as a design requirement; revision 4 ACCEPTED WITH BOUNDARY). The auditor's boundary: accepted design wording is not landing authority, proof cases are proposed tests, and the B4 vectors are proved against the real database guard and every concept authoring door at implementation review.

The owner ruled the package's questions on 2026-11-29 (barecount-devhub `artifacts/operator-review/DECISIONS-workflow-review.md`, branch `claude/operator-review-content`): entry `b128ef61` (Q1, Q2, Q3, Q5, Q11, Q29 and the set Q6 to Q10, Q12 to Q16, "Agreed, all seven"), with the Chief's process decisions in the same entry (Q4, Q17 to Q28); entry `93ffd0ce` (a carried value whose predecessor has no sign may declare its sign once); entries `d4df0bd2` and `f49ed04e` (a new definition version is realized by a new metric contract joined by supersession).

## Decision

1. **Adoption.** The eight grounding additions of the package's section 3.2 (3.2.1 to 3.2.8) are adopted as a subsection, "Grounding additions", of the grammar commitment in `the-contract-grammar.md` (Metric Directory Member family), with Foundation erratum FND-ERR-011. The enforcement detail of additions 1, 2, 4 and 7 is in `business-concept-registry.md` (sections 5 and 8). Coordinated edits: `metric-directory.md` section 6 (the total member) and `the-evaluation-boundaries.md` (the canonical boundary's pre-write refusal of addition 3). The additions are:
   1. The measure's context is a pinned part (3.2.1).
   2. Governed values are canonical, and a produced code is never silently renamed (3.2.2).
   3. A value outside its governed set is refused at canonical evaluation, before any object is written (3.2.3).
   4. The grain is one population (3.2.4).
   5. A total adds like with like (3.2.5).
   6. Observed, holding at P, and result concepts are different (3.2.6).
   7. A count needs a key that tells records apart (3.2.7).
   8. A part is carried before it is grounded (3.2.8).
2. **No invariant is added**, and no further explanatory bullet under Invariant I.
3. **Allowed values are typed rows.** DEC-61850f's JSON storage and its D6.1 requirement are replaced by a deferred row-or-master check.
4. **Order.** DEC-6187a8 Decision 6 item (5) reads "the groups, area by area, customer invoices first".
5. **Member-side JSON.** The member-side JSON columns of the package's section 2.5 follow DEC-6187a8 Decision 5's retirement rule: kept for history, new writes refused.

An average is not a new rule: the adopted grammar already limits base measure kinds to `entity_count`, `count_distinct` and `sum` and names the derived `ratio`. The package gives an average as an implementation example only (auditor, gen-82719f-01, on 3.2.9).

## Owner rulings this record carries

| Ruling (entry `b128ef61` unless named) | Where it is expressed |
|---|---|
| Q1: a code no value map covers refuses the whole canonical run before any write, with durable Evidence; the population is whole or absent | addition 3; `the-evaluation-boundaries.md`, canonical boundary |
| Q2: the business sign is declared on the document type's value rows (`value_sign`, -1 or +1) and each amount concept version is marked signed or unsigned magnitude; a group that exposes a total needs a signed amount | addition 5; `business-concept-registry.md` section 5 |
| `93ffd0ce` (1): a carried value whose predecessor row has no sign may declare its sign once, from unknown to -1 or +1; changing a declared sign stays refused and needs a governed successor meaning | `business-concept-registry.md` section 5 |
| Q3: a produced code is carried forward unchanged; a code changes only where its meaning is wrong, by a coordinated reviewed change with successor contracts; never a silent rename | addition 2; `business-concept-registry.md` section 5 |
| Q5: credit memos are part of the Customer Invoice population, document type an axis | consequences (an act of the first area, not Foundation text) |
| Q11: `tax type` values are `output`, `input`, `exempt` | consequences (an act of the first area, not Foundation text) |
| Q29: Customer stocks at a past date are held until a Customer contract stamps effective facts and an as-of predicate is specified | addition 6; consequences |
| The set (Q6 to Q10, Q12 to Q16) | consequences (acts of the first area, not Foundation text) |
| `d4df0bd2`, `f49ed04e`: a new definition version is realized by a new metric contract joined to its predecessor by supersession | consequences (Customer Invoice Count's re-placement) |

## Consequences

- No live total member changes: the Customer Invoice contracts admit no payments; `customer_payment` leaves the allowed values by one concept version.
- Unsigned Customer Invoice sums become per-type groups with no total; a total needs the signed concept. Credit memos stay in the Customer Invoice population, with the document type as an axis (Q5).
- Produced codes such as `partially-paid` are carried forward until a coordinated change.
- One unmapped source code holds a whole canonical run until a successor observation contract maps it. The resolver's `reject` fix is its own engine unit, reviewed by the auditor, landed before the first area is evaluated (Q17).
- The next Customer Invoice contract version carries the legal entity in its grain key, after a restore proof.
- Most Customer Invoice concepts need a contract version that carries them before a group can name them.
- Customer stocks at P are held until a Customer canonical contract stamps effective facts and an `as_of` predicate is specified (Q29).
- The first area's registry acts follow the owner's set: `debit` and `credit` replace `S` and `H`; the fiscal-year correction is finished; Receivable Application gains an identity-bearing identifier, entity and contract key corrected together; `tax type` values are `output`, `input`, `exempt`; the other items of the set as ruled. Each is its own act under its own gate.
- Customer Invoice Count's versions and proof are unchanged (immutable). Its re-placement under its grounded group is a new definition version, realized by a new metric contract joined by supersession (batches E and H; the auditor has no part, grant `ead781aa`).

## Relations

- **Amends DEC-6187a8**: Decision 4's rule text (the grounding additions) and Decision 6's order (item 5).
- **Amends DEC-61850f**: allowed-value storage, and the D6.1 requirement.
- **Aligns DEC-b01ed4**: its three closed-set judges read value rows and the pinned version; addition 3 closes the NULL path they leave open.
- **Aligns DEC-3926bf**: addition 6 keeps gross and binary apart from residual.
- **Aligns DEC-c4c742**: addition 6 and Q29: a stock at P only through a governed `as_of` selection over stamped effective facts.
- **Aligns DEC-1918d0**: one home per value: the context on the parent; the value map at one boundary; and two actor roles, each with its own home: the recommendation originator in `recommendation_intake`, the confirmer in `certification_record`.
- **Supersedes** none.

## Platform version

This record is the platform-version record that `the-authority-model.md` requires for a Foundation-level change (item 1: a new platform version declared through ADR; item 2: FND-ERR-011, naming each affected statement; item 3: the coordinated edits to `the-contract-grammar.md`, `business-concept-registry.md`, `metric-directory.md` section 6 and `the-evaluation-boundaries.md`). It follows DEC-6187a8, the record of the previous change to this commitment. The repository keeps no numbered Foundation version, so none is assigned.

## Foundation gate (DEC-79b62f)

1. **Location.** B for the grammar additions (missing declarations); A for the registry rules; the canonical boundary's own declared refusal for addition 3, enforced in D (the resolver executes the declaration).
2. **Not upper.** Nothing above A and B declares these.
3. **Not lower.** A refusal in the group commands alone (C to F) would compensate for registry and contract declarations that are wrong or missing, and a refusal at the metric boundary alone would check meaning after the canonical boundary.
4. **Design act**, plus one execution fix (D).

## Boundary

This record authorizes no schema change, migration, concept act, contract act, directory act or live apply. The owner's landing go and this record's status change each need a recorded grant.

*Status reconciled 2026-12-03 (DEC-623f8f Amendment 1): implemented — Re-verified at origin/main: 'Grounding additions' in the-contract-grammar.md; FND-ERR-011 present; bc-db 0098/0101 applied.*
