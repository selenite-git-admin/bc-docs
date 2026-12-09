---
uid: DEC-fea2a6
title: "Proofs and pins: pins are governed records, a proof evaluates from Canonical Objects, proof artifacts name their exact subject, an input correction leaves derived metrics out of date"
description: "The owner-agreed rules of 2026-11-30 on proofs and pins: proof pins and plane pins are governed insert-only records, never code constants, and a plane's choice is held in one record (RL-32, with RL-26 merged); the Demoed proof of a metric evaluates from Canonical Objects through the metric contract's concept bindings, and a derived metric reads its pinned inputs' snapshots (RL-34); every certificate, attestation, proof, pin and digest names its subject by uid and version in typed columns (RL-35); an input metric correction goes live and the derived metrics pinning the old input are out of date and keep running (RL-33, the amber pattern); a read returns one row per business identity and period and one snapshot per declared snapshot key (RL-24). Amends DEC-afedb9 Q8 (R19, R20) and R4. Proposed."
status: in_progress
date: 2026-11-30T16:05:00.000Z
project: bc-docs
domain: metrics
subdomain: mcf/demoed-proof
focus: proof inputs, pins and subjects
amends: DEC-afedb9
related_adrs: [DEC-afedb9, DEC-69b802, DEC-47c3fb, DEC-3d5070, DEC-eb612b, DEC-c3e57f, DEC-79b62f]
---

# Proofs and pins: pins are governed records, a proof evaluates from Canonical Objects, proof artifacts name their exact subject

> **Amendment (decided 2026-12-07).** DEC-e48fde amends this record at these points. (a) Decision 7; R5: "Per business identity and period" becomes per source record, declared combination or derived canonical grain, within the pinned canonical contract version and map version. (b) Decision 7, metric read; R5: The read stays. The text now states what may replace a Metric Snapshot. While the result is open, a later Metric Snapshot may replace it. Once the result is final, only a corrected result may replace it. Decision 6 stays: a derived metric keeps its pinned input version. DEC-e48fde was decided on 2026-12-07 (desk request 858) and its amendment applies; the Foundation text was updated in the same landing (FND-ERR-019, closed). The amending record governs the parts it amends; the rest of this ADR's text stands.

> **Amendment (proposed 2026-12-09, not in force).** DEC-XXXXXL would amend this record at Decision 6, third bullet, and R4: at activation, the derived metric contract version also needs eligible demo evidence with at least two different values that agree with its locked reference, and no "not tested by the demo data" mark. FND-ERR-021 (open) holds the Foundation texts. Until DEC-XXXXXL is decided, this record stands as written.

*Recorded in DevHub as D709. Part of the rulebook ADR package of 2026-11-30 (with DEC-3d5070, DEC-07fcff, DEC-e9b646, DEC-56d140, DEC-3d8726 and DEC-24e06e, and FND-ERR-016). The owner's rulings are in barecount-devhub `artifacts/operator-review/DECISIONS-workflow-review.md` (branch `claude/operator-review-content`), entries "Decision batches approved" (RL-26 merged into RL-32), "Batch C approved" (RL-34), "Shortlist inspection continued" (RL-33, "amber pattern"), "All remaining drafts agreed" and "Auditor round 1 on the rulebook" (item 2, RL-33). The rule texts are frozen at barecount-devhub commit `7d936a08` (`artifacts/chief/rulebook-auditor-review-2026-11-30/batch-B.json`); RL-33 and RL-24 are cited in their round-3 text (`round3-rules.json` in the same folder).*

## Context

DEC-afedb9 (decided) rules what a proof names (R7), that a metric evaluation refuses a canonical contract version its proof does not name (R8), and that a derived metric reads its inputs' snapshots (R18). Three agreed rules about the proof and its pins have no decided ADR line.

- **Pins in code.** `PLANE_CC_VERSION_BINDINGS` (`src/database/plane/plane-cc-version-binding.ts`) and `PLANE_METRIC_VERSION_BINDINGS` (`plane-metric-version-binding.ts`) are code constants at served bc-core `99fd52cf` and at origin/main `3dcca0de`. `src/boundary/reader-runtime/resolved-admission-context.ts` (line 377) still reads the canonical constant at run time. The governed records `demo.world_label_cc_pin` and `demo.world_label_metric_pin` exist, refuse UPDATE and DELETE, and were backfilled from the constants. The prove chapter says "No door: a code change per metric" (`prove-a-metric-version-on-the-demo-world.md`, line 98).
- **Proof inputs.** A proof compares a produced snapshot with the locked reference (`demo.oracle_custody`). That read is the comparison, not an input. No rule refuses a proof input taken from a stored snapshot outside the derived-metric case.
- **Input corrections and derived metrics.** DEC-afedb9 Q8 (R20, point 22) holds an input metric correction until every derived metric that pins the old input is checked again. The owner, 2026-11-30, during the shortlist inspection: "RL-33 agreed, 'amber pattern' (an input correction activates; derived metrics pinning the old input are out of date and keep running)". After auditor round 1 he confirmed it ("Agree all five as recommended", item 2): "the amber pattern replaces DEC-afedb9 Q8 on input corrections (the correction goes live; derived metrics pinning the old input are out of date and keep running; a new derived version is checked before it adopts the corrected input)".
- **One answer per key.** DEC-afedb9 R4 says "every read returns, per period, the latest row that no later row replaces". Many invoices share a period, so a canonical read keeps one row per business identity and period. At bc-core origin/main `386457fb`, `compositeOutput` (`src/boundary/metric-snapshot-target.ts`, line 68) declares the snapshot key `[period, legal_entity_id]` for a `canonical_id_v1` version, so two legal entities in one period hold two valid snapshots. The auditor's findings on RL-24 (gen-e55b70, rounds 1 and 2) name both. The owner's Q3 ruling (one table per kind with replacement rows) is unchanged.
- **Typed subjects.** `demo.metric_proof_pin` and `mcf.demoed_bridge_proof_attestation` name their subjects in typed columns. `mcf.certification_record` names its subject by `primitive_type`, `subject_kind` and one `primitive_id`, with no foreign key and no version column: a partial breach.

## Decision

1. **Pins are governed records, not code.** Proof pins and plane pins are governed records. They are written through an insert-only door that keeps history. No pin is a constant in code.
2. **One record per plane choice** (RL-26, merged into RL-32 by the owner). The canonical contract version and the Source-Canonical Contract Map version that a plane uses are recorded in exactly one governed record. No second record and no code constant holds the same choice. A bc-core CI parity check verifies this.
3. **A proof evaluates from Canonical Objects.** The Demoed proof of a metric evaluates the declared formula inputs from Canonical Objects, through the concept bindings of the metric contract. It never reads a stored Metric Snapshot, or a value outside those bindings, as an input.
4. **The derived-metric exception.** A derived metric's proof reads the Metric Snapshots of its pinned, proven input versions (DEC-afedb9 R18; RL-33). Every other proof evaluates from Canonical Objects.
5. **Proof artifacts name their exact subject.** Every certificate, attestation, proof, pin and digest names its subject by uid and version in typed columns, never only inside JSON. A digest changes when any of its inputs changes. The act that consumes the artifact refuses it when the subject in hand differs.
6. **An input correction leaves derived metrics out of date** (amends DEC-afedb9 Q8, R19 and R20; the owner, 2026-11-30, "amber pattern").
   - An input metric correction goes live without waiting for the derived metrics that pin the old input version.
   - Each derived metric that pins the old input version is marked out of date in chain status (DEC-24e06e Decision 10) and keeps running on its pin. Its value does not change.
   - A new derived metric contract version adopts the corrected input. It is activated only when every input version it pins is proven and active, and its own value matches the locked reference.
   - DEC-afedb9 R19 stays as the activation condition. It is checked when a derived version is activated. A later supersession of a pinned input does not deactivate the derived version.
   - DEC-afedb9 R20 and Q8 point 22 are replaced by this decision.
7. **One answer per key** (amends DEC-afedb9 R4 and Q3 point 3).
   - A canonical read returns, per business identity and period, the one row that no other row replaces.
   - A metric read returns, per complete declared snapshot key, the one snapshot that no other snapshot replaces. The snapshot key holds the period, the legal entity and every further dimension that the metric contract declares.
   - After a correction, the earlier version serves until the corrected version is proven and active (DEC-afedb9 R9). Replaced rows stay queryable as history.

## Rules

- **R1 (RL-32, RUL-c91be7).** Proof pins and plane pins are governed records, written through an insert-only door that keeps history. No pin is a constant in code. The canonical contract version and the Source-Canonical Contract Map version that a plane uses are recorded in exactly one governed record.
- **R2 (RL-34, RUL-e5b82d).** The Demoed proof of a metric evaluates the declared formula inputs from Canonical Objects, through the concept bindings of the metric contract. It never reads a stored Metric Snapshot or a value outside those bindings as an input. A derived metric is the one exception: it reads the Metric Snapshots of its pinned, proven input versions (RL-33).
- **R3 (RL-35, RUL-704df6).** Every certificate, attestation, proof, pin and digest names its subject by uid and version in typed columns. A digest changes when any of its inputs changes. The act that consumes the artifact refuses it when the subject in hand differs.
- **R4 (RL-33, RUL-3f51aa).** A derived metric reads the Metric Snapshots of the input metric contract versions it pins. It never evaluates its inputs again or selects a current version. A derived metric contract version is activated only when every pinned input version is proven and active, and its own value matches the locked reference. An input correction goes live without waiting for its derived metrics. Every derived metric that pins the old input version is marked out of date in chain status and keeps running on its pin. A new derived metric contract version that adopts the corrected input is checked against the locked reference before activation. This amends DEC-afedb9 Q8, rules R19 and R20, for input corrections.
- **R5 (RL-24, RUL-7e6ca7, the read clause).** A canonical read returns, per business identity and period, the one row that no other row replaces. A metric read returns, per complete declared snapshot key, the one snapshot that no other snapshot replaces; the key holds the period, the legal entity and every further declared dimension.

## What changes in each ADR this record amends

| ADR | Status | What changes | What stays |
|---|---|---|---|
| DEC-afedb9 | decided | Q8 point 22 and R20 are replaced by Decision 6: an input correction goes live, and the derived metrics that pin the old input are out of date and keep running. R19 and Q8 point 21 are checked at activation only. Q3 point 3 and R4 read as Decision 7: one row per business identity and period, one snapshot per complete declared snapshot key. | Q3 to Q7 otherwise; R18 (a derived metric reads its inputs' snapshots); R1 to R3 and R5 to R17. |

DEC-afedb9 carries a short notice under its title pointing here. This record is decided (grant 721, 2026-12-01) and governs the parts it amends.

## Consequences

- The two code constants and their run-time read are known breaches. They are removed when the plane's pin and the active canonical contract version become one governed record after tenant removal (the owner's batch C ruling on RL-30, a task).
- `mcf.certification_record` needs typed subject and version columns. That is a bc-db migration under the owner's database yes.
- The prove chapter's line "No door: a code change per metric" is corrected when the pin door is built.

## Foundation

FND-ERR-016 names the grammar row "One answer per period", which R5 corrects; `the-contract-grammar.md` is updated in this landing. No other Foundation statement changes. R1 applies Invariant III and Invariant IV to pins. R2 applies Invariant I: a proof evaluates meaning once, from the Canonical Objects. R3 applies Invariant IV and Invariant VI: a reference names its version, and the proof is emitted with its subject. R4 applies Invariant I and Invariant III: a derived metric references its inputs' recorded snapshots and never evaluates them again. R5 applies Invariant III: replaced rows stay as history.

## Foundation gate (DEC-79b62f)

1. **Location.** E (governed records for pins and artifacts; the read per key) and D (what a proof reads), with B for R4 (what a correction of an input metric contract does to the derived metric contracts that pin it).
2. **Not upper.** The metric contract already declares its concept bindings; the proof only follows them.
3. **Not lower.** A code constant is the lower-layer compensation this record removes.
4. **Design act.** The pin record, the typed subject columns, the proof's input rule, the out-of-date state of a derived metric on a superseded input and the snapshot key of a read are named.

## Boundary

This record authorizes no code change, schema change, migration, contract act or live apply. This record's status change needs the owner's recorded grant.

*Status reconciled 2026-12-03 (DEC-623f8f Amendment 1): in_progress — bc-db 0114 pins name versions, 0126 proof pin MCV applied. Left: 0116 unapplied; code-constant pins.*
