---
uid: DEC-49ea38
title: "Canonical resolution binds at canonical evaluation; metric formulas aggregate across Canonical Objects"
description: "The owner's ruling of 2026-11-30: DEC-35b34b is reversed precisely. Its R1 and R3 stand for metric aggregation across Canonical Objects; its R2 is reversed: a canonical contract's resolution rules bind at canonical evaluation, over concepts, and replace join reduce. Metric meaning is forbidden in canonical resolution. Names the boundary rule: canonical resolution and metric aggregation are different acts. Amends DEC-35b34b. With FND-ERR-014."
status: implemented
date: 2026-11-30T12:00:00.000Z
project: bc-docs
domain: contracts
subdomain: aggregation
focus: canonical resolution versus metric aggregation
amends: DEC-35b34b
related_adrs: [DEC-b53011, DEC-69b802, DEC-47c3fb, DEC-d72560, DEC-9361cd, DEC-637072, DEC-c0290f, DEC-79b62f]
---

# Canonical resolution binds at canonical evaluation; metric formulas aggregate across Canonical Objects

> **Amendment (decided 2026-12-07).** DEC-e48fde amends this record at these points. Decision 3, item 5; R1: `assert_equal` still stops the evaluation. The disagreement is now a fault in the declaration and stops the whole run. DEC-e48fde was decided on 2026-12-07 (desk request 858) and its amendment applies; the Foundation text was updated in the same landing (FND-ERR-019, closed). The amending record governs the parts it amends; the rest of this ADR's text stands.

*Recorded in DevHub as D705. Part of the rulebook correction package of 2026-11-30 (with DEC-b53011, DEC-69b802 and DEC-cb9d4f, and FND-ERR-014 and FND-ERR-015). The owner: "yes reverse DEC-35b34b, read the remaining SOPs first - I am aligned. But crucial question is what led DEC-35b34b to be written?" (barecount-devhub `artifacts/operator-review/DECISIONS-workflow-review.md`, branch `claude/operator-review-content`). The answer is section 6 of the Chief's study `artifacts/chief/canonical-contract-convergence-study-2026-11-30.md` on that branch.*

## Context: why DEC-35b34b was written

1. **D301 and D302 put rules in the wrong place.** DEC-d72560 (D301) put `resolution_rule_code` on `cc_field_mapping`, the Business Field to Canonical Field translation table. DEC-9361cd (D302) let one Business Field map to several Canonical Fields, each with a rule. (DEC-35b34b's own reference list names D302 as DEC-9a5dc0; that record is D586, and the correct record for D302 is DEC-9361cd.) Authors then used those rules to write **metric meaning**. DEC-35b34b's own example: "number of active customer accounts" was `receivable_hdr_amount` with rule `count_where_not_null`. A count of accounts is a metric's definition, not the resolution of a Canonical Object.
2. **The rules never ran where they belong.** The translation ran inside the metric service at metric evaluation (`metric.service.translatePayload`), as a pure rename that ignored every rule. Resolution of N Source Objects into one Canonical Object was never built at the canonical boundary. The rules were dead metadata, and 11 of 20 producing metrics were wrong (for example `active_customer_rate = 100` in every group; DEC-35b34b, Context).
3. **DEC-35b34b fixed the symptom.** It chose Option B, "no runtime changes": metric formulas became the only aggregation authority (R1) and the rules became documentary (R2). R1 is right for aggregation across Canonical Objects. But the record treated two acts as one "double aggregation":
   - (a) **canonical resolution:** N Source Objects of one business document reduced into one Canonical Object;
   - (b) **metric aggregation:** many Canonical Objects in a period or group reduced into one value.

   It rejected Option A because "grain is a metric-engine concern". That is the error: the grain is the Canonical Object's identity (canonical contract SOP, CR-CC-004).
4. **The result is today's drift.** With the canonical rules declared dead, the canonical resolver still needed reductions (the residual lines of one invoice must be summed). bc-core `5452080d` (canonical-v2 "Unit 0") put them back as `join_semantics[].reduce` (`sum`, `latest_by`) keyed on **source fields**, inside the canonical contract body. At bc-core main `3dcca0de`, `src/boundary/ccv2-canonical-resolver.service.ts` applies `reduce` and never reads `resolution_rules`. Live (read-only, 2026-11-30): two canonical contract versions (`cc-das36` 5.0.0 and 5.1.0) carry a `sum` reduce on `amount_residual_currency`; all 129 live resolution rules are `assert_equal`.

In one line: metric meaning was written into the canonical mapping, canonical resolution was never built at its boundary, and the fix removed the boundary's authority instead of building it.

## Decision

1. **D335-R1 stands for metric aggregation.** Metric formulas aggregate across Canonical Objects: SUM, AVG, COUNT, MIN, MAX, and filters over Canonical Objects.
2. **D335-R3 stands.** COUNT_DISTINCT is a metric formula aggregation.
3. **D335-R2 is reversed for canonical resolution.** A canonical contract's `resolution_rules[]` bind at canonical evaluation. They are declared over concepts, and they reduce the N Source Objects that the grain composes into one Canonical Object to one value per concept (`sum`, `average`, `latest`, `earliest`, `assert_equal`, preference by input role). They replace `join_semantics[].reduce`. A rule that does not bind is not a rule: no canonical contract version declares a documentary resolution rule.
4. **Metric meaning is forbidden in canonical resolution.** A count, a filter or a ratio that defines a metric is never a canonical resolution rule or a field mapping rule (`count_where_not_null`, `count_distinct` and filtered mappings on Business Field to Canonical Field translations were the original modelling error). The CR-QG-CC-010 gate of D335-R2, which checked metric formulas against `count_*` mapping rules, has no premise left and is retired with R2.
5. **D335-R5 is restated.** `assert_equal` is checked at canonical evaluation: Source Objects composed into one Canonical Object that disagree on an `assert_equal` concept fail that evaluation, with Evidence. It is no longer "preserved implicitly" by metric grouping.
6. **D335-R4 and D335-R6 stand** for metric formulas: a metric reads canonical values and chooses its own aggregation; `latest` within a metric group stays a metric formula choice.
7. **The boundary rule (named).** "Canonical resolution and metric aggregation are different acts at different boundaries; neither carries the other's meaning." Canonical resolution reduces the inputs of one Canonical Object at the canonical boundary; metric aggregation reduces many Canonical Objects into a value at the metric boundary.

**Amend, not supersede.** DEC-35b34b's R1, R3, R4 and R6 stay in force, and its diagnosis of the silent-wrong values stays true. Only R2 (and R5's reasoning) is reversed. A whole-record supersession would retire rules that stand, so this record amends DEC-35b34b, which stays `decided` with a notice under its title. Status operates on whole records, never clauses; a partial change is an in-body governed amendment (the DEC-ecd55c pattern, as DEC-0d5b39 states in its lineage matrix).

## Rules

- **R1.** A canonical contract's resolution rules bind at canonical evaluation and reduce the Source Objects that its grain composes into one Canonical Object, one value per concept.
- **R2.** A canonical contract body declares no reduction keyed on a source field; `join_semantics[].reduce` is replaced by a resolution rule over concepts.
- **R3.** A canonical resolution rule or field mapping never carries a metric's meaning: no count, filter or ratio that defines a metric.
- **R4.** Aggregation across Canonical Objects (SUM, AVG, COUNT, COUNT_DISTINCT, MIN, MAX, filters) is declared only in a metric contract formula.
- **R5.** Canonical resolution and metric aggregation are different acts at different boundaries; neither carries the other's meaning.

The rules files are not written by this landing (register unit U1, DEC-53dc2d).

## What changes in DEC-35b34b

| Part | Effect |
|---|---|
| D335-R1 | Stands, for aggregation across Canonical Objects |
| D335-R2 | Reversed: canonical resolution rules bind at canonical evaluation over concepts; CR-QG-CC-010 retired |
| D335-R3 | Stands |
| D335-R4 | Stands |
| D335-R5 | Restated: `assert_equal` is checked at canonical evaluation |
| D335-R6 | Stands, for metric formulas |
| Option A's rejection reason ("grain is a metric-engine concern") | Withdrawn: the grain is the Canonical Object's identity |

DEC-35b34b carries a short notice under its title pointing here. This record is decided (grant 717, 2026-11-30) and governs the parts it amends.

## Consequences

- The canonical contract SOP's drift row "`cc_field_mapping` resolution rules are documentary" is replaced: the canonical contract's resolution rules bind at canonical evaluation; the resolver does not yet apply them (FND-ERR-014).
- The live `sum` reduce on `cc-das36` becomes a `sum` resolution rule over the residual amount concept in the split's canonical contract version (batch D). That is engine and canonical contract work under its own gates.

## Foundation

FND-ERR-014 names each affected statement. The boundary rule is added to `the-evaluation-boundaries.md` as a named rule beside the boundary-independent rules; `the-contract-grammar.md` (Canonical Contract) states where resolution rules bind. No invariant is added: the rule applies Invariant I (meaning is evaluated once) to the canonical and metric boundaries.

## Foundation gate (DEC-79b62f)

1. **Location.** B (contract semantics: which contract kind declares which reduction).
2. **Not upper.** A cannot declare a reduction over business identity; only a contract can.
3. **Not lower.** The resolver's reduce (D) and the documentary rules were compensations for a declaration B did not honour.
4. **Design act.** The declaration is named: resolution rules bind at canonical evaluation; metric formulas own aggregation across Canonical Objects.

## Boundary

This record authorizes no schema change, migration, contract act, engine change, serve move or live apply. This record's status change needs the owner's recorded grant.

*Status reconciled 2026-12-24 (DEC-623f8f Amendment 1): implemented. The canonical-v3 evaluator applies resolution rules over concepts at canonical evaluation (canonical-v3-resolution.ts). bc-core f344931f removed the canonical-v2 resolver that held join reduce. Read at bc-core f754bf41 and bc-db 337f5de8, with the migration ledger and the rulebook read on 2026-12-24.*
