---
uid: DEC-fea2a6
title: "Proofs and pins: pins are governed records, a proof evaluates from Canonical Objects, proof artifacts name their exact subject"
description: "The owner-agreed rules of 2026-11-30 on proofs and pins: proof pins and plane pins are governed insert-only records, never code constants, and a plane's choice is held in one record (RL-32, with RL-26 merged); the Demoed proof of a metric evaluates from Canonical Objects through the metric contract's concept bindings, and a derived metric reads its pinned inputs' snapshots (RL-34); every certificate, attestation, proof, pin and digest names its subject by uid and version in typed columns (RL-35). Proposed."
status: proposed
date: 2026-11-30T16:05:00.000Z
project: bc-docs
domain: metrics
subdomain: mcf/demoed-proof
focus: proof inputs, pins and subjects
related_adrs: [DEC-afedb9, DEC-69b802, DEC-47c3fb, DEC-3d5070, DEC-eb612b, DEC-c3e57f, DEC-79b62f]
---

# Proofs and pins: pins are governed records, a proof evaluates from Canonical Objects, proof artifacts name their exact subject

*Recorded in DevHub as D709. Part of the rulebook ADR package of 2026-11-30 (with DEC-3d5070, DEC-07fcff, DEC-e9b646, DEC-56d140, DEC-3d8726 and DEC-24e06e, and FND-ERR-016). The owner's rulings are in barecount-devhub `artifacts/operator-review/DECISIONS-workflow-review.md` (branch `claude/operator-review-content`), entries "Decision batches approved" (RL-26 merged into RL-32), "Batch C approved" (RL-34) and "All remaining drafts agreed". The rule texts are frozen at barecount-devhub commit `7d936a08` (`artifacts/chief/rulebook-auditor-review-2026-11-30/batch-B.json`).*

## Context

DEC-afedb9 (decided) rules what a proof names (R7), that a metric evaluation refuses a canonical contract version its proof does not name (R8), and that a derived metric reads its inputs' snapshots (R18). Three agreed rules about the proof and its pins have no decided ADR line.

- **Pins in code.** `PLANE_CC_VERSION_BINDINGS` (`src/database/plane/plane-cc-version-binding.ts`) and `PLANE_METRIC_VERSION_BINDINGS` (`plane-metric-version-binding.ts`) are code constants at served bc-core `99fd52cf` and at origin/main `3dcca0de`. `src/boundary/reader-runtime/resolved-admission-context.ts` (line 377) still reads the canonical constant at run time. The governed records `demo.world_label_cc_pin` and `demo.world_label_metric_pin` exist, refuse UPDATE and DELETE, and were backfilled from the constants. The prove chapter says "No door: a code change per metric" (`prove-a-metric-version-on-the-demo-world.md`, line 98).
- **Proof inputs.** A proof compares a produced snapshot with the locked reference (`demo.oracle_custody`). That read is the comparison, not an input. No rule refuses a proof input taken from a stored snapshot outside the derived-metric case.
- **Typed subjects.** `demo.metric_proof_pin` and `mcf.demoed_bridge_proof_attestation` name their subjects in typed columns. `mcf.certification_record` names its subject by `primitive_type`, `subject_kind` and one `primitive_id`, with no foreign key and no version column: a partial breach.

## Decision

1. **Pins are governed records, not code.** Proof pins and plane pins are governed records. They are written through an insert-only door that keeps history. No pin is a constant in code.
2. **One record per plane choice** (RL-26, merged into RL-32 by the owner). The canonical contract version and the Source-Canonical Contract Map version that a plane uses are recorded in exactly one governed record. No second record and no code constant holds the same choice. A bc-core CI parity check verifies this.
3. **A proof evaluates from Canonical Objects.** The Demoed proof of a metric evaluates its numerator and denominator from Canonical Objects, through the concept bindings of the metric contract. It never reads a stored Metric Snapshot, or a value outside those bindings, as an input.
4. **The derived-metric exception.** A derived metric's proof reads the Metric Snapshots of its pinned, proven input versions (DEC-afedb9 R18; RL-33). Every other proof evaluates from Canonical Objects.
5. **Proof artifacts name their exact subject.** Every certificate, attestation, proof, pin and digest names its subject by uid and version in typed columns, never only inside JSON. A digest changes when any of its inputs changes. The act that consumes the artifact refuses it when the subject in hand differs.

## Rules

- **R1 (RL-32, RUL-c91be7).** Proof pins and plane pins are governed records, written through an insert-only door that keeps history. No pin is a constant in code. The canonical contract version and the Source-Canonical Contract Map version that a plane uses are recorded in exactly one governed record.
- **R2 (RL-34, RUL-e5b82d).** The Demoed proof of a metric evaluates its numerator and denominator from Canonical Objects, through the concept bindings of the metric contract. It never reads a stored Metric Snapshot or a value outside those bindings as an input. A derived metric is the one exception: it reads the Metric Snapshots of its pinned, proven input versions.
- **R3 (RL-35, RUL-704df6).** Every certificate, attestation, proof, pin and digest names its subject by uid and version in typed columns. A digest changes when any of its inputs changes. The act that consumes the artifact refuses it when the subject in hand differs.

## Consequences

- The two code constants and their run-time read are known breaches. They are removed when the plane's pin and the active canonical contract version become one governed record after tenant removal (the owner's batch C ruling on RL-30, a task).
- `mcf.certification_record` needs typed subject and version columns. That is a bc-db migration under the owner's database yes.
- The prove chapter's line "No door: a code change per metric" is corrected when the pin door is built.

## Foundation

No Foundation statement changes. R1 applies Invariant III and Invariant IV to pins. R2 applies Invariant I: a proof evaluates meaning once, from the Canonical Objects. R3 applies Invariant IV and Invariant VI: a reference names its version, and the proof is emitted with its subject.

## Foundation gate (DEC-79b62f)

1. **Location.** E (governed records for pins and artifacts) and D (what a proof reads).
2. **Not upper.** The metric contract already declares its concept bindings; the proof only follows them.
3. **Not lower.** A code constant is the lower-layer compensation this record removes.
4. **Design act.** The pin record, the typed subject columns and the proof's input rule are named.

## Boundary

This record authorizes no code change, schema change, migration, contract act or live apply. This record's status change needs the owner's recorded grant.
