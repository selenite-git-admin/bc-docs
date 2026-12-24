---
uid: DEC-b30e9b
title: "At runtime no rule inspects a result; correctness comes from inputs and results are compared only at proof"
description: "The owner's ruling of 2026-12-02: no rule inspects a result at runtime; correctness comes from declared, pinned, admitted inputs and a deterministic evaluator; results are compared only at proof, once per metric version."
status: in_progress
date: 2026-12-02T03:28:37.465Z
project: bc-docs
domain: metrics
subdomain: runtime-correctness
focus: inputs not results: no result gate on a live run, results compared only at proof
---

# At runtime no rule inspects a result; correctness comes from inputs and results are compared only at proof

## Context

The sweep of 119 active rules (168 enforcement rows) found the rulebook already close to the principle: three rows carry result-side wording and none is enforced today, and two mechanisms outside the rulebook inspect results. Ruling the principle now keeps the next rule from adding a result gate, and keeps correctness a property of declared, pinned inputs and a deterministic evaluator.

## Decision

**Principle (the owner's ruling).** "At runtime, no rule inspects a result to accept, refuse or alter it. Correctness comes only from the inputs (declared, pinned, admitted) and a deterministic evaluator. Results are compared only at proof, once per metric version, as a test of the mechanism, never as a gate on a live run."

**Provenance.** The owner ruled in chat to the Chief on 2026-12-02, about 03:27Z (the Chief read the time with `date -u`). The wording is the Chief's proposed wording, adopted as proposed. The owner ruled again in chat, 2026-12-02 03:32Z (read with `date -u`), on the two questions that the sweep raised: the contract grammar thresholds and the wider admission actions. Both rulings follow the recommendations and are recorded below. A third ruling at 03:36Z (date -u) kept the shape checks GL-003 and GL-007 as quarantining rules. The owner's recorded grant is desk request 770; it decided this record (see Decided below).

**Decided.** The owner decided this record from proposed to decided in his own grant on the bc-exchange desk, recorded 2026-12-02T05:07:30Z: desk request 770, grant id `2026-12-02T05-07-30-921Z-21e6c17c`, text sha256 `21e6c17c7de17f6aa1947b683f35e1e3d14cc83d661e5389ba0354bcb7f807ce`, at bc-docs main `205f972a3d209052e3e0570fb5f133e7406129de`. The grant scopes move 4: GL-003 (a field value against its declared type, line 240) and GL-007 (primary key uniqueness, line 244) are the admission envelope rules defined in bc-core `src/registry/contracts/contract-envelope.builder.ts`; the master data quality rule GL-007 on column presence in the genesis vocabulary seed is not part of this ruling. The same grant approves FND-ERR-018 as an open erratum, filed in the same landing; the change of the Foundation text is its own later landing.

**The five moves (all as proposed in the sweep note, barecount-devhub `artifacts/chief/p1-tracker/OWNER-POINT-INPUT-NOT-OUTPUT-SWEEP-2026-12-02.md`).**
1. RL-110 row 2 (RUL-b88e53): the determinism check runs at proof only, once per metric version. The rule text no longer says "run refused, at the determinism check".
2. RL-125 (RUL-018cff): whether a version changes a value is recorded once, at proof, on the version. At runtime the tenant move checks only that the notice exists.
3. RL-33 value half (RUL-3f51aa): activation reads the recorded proof that the value matches the locked reference. It does not compute or compare a value at runtime (already ruled as E4).
4. Admission contract rules: a rule that checks the declared shape of a record may still quarantine: the declared type of a field (GL-003) and the uniqueness of a primary key (GL-007), because the type is part of the declared shape and a record's key is its identity (owner ruling, 03:36Z). Every other field rule and record rule (`field_rules[]`, `record_rules[]`), `outcome_thresholds` (the batch hold on a failure percentage) and `validation_policy` (warn, quarantine or block on values) are report only. None of those has a refusing action. `structural_validation` (unknown or missing field quarantine) stays: it checks a record against the declared shape, which is the input mechanism.
5. `onThresholdCrossing` in bc-core `src/boundary/boundary-ticket.service.ts`: report only. It raises a ticket and refuses nothing. It has no caller today.

**What stays.** `structural_validation` stays (move 4). The Metric Contract `thresholds` and the Intervention Contract threshold or comparison conditions in the contract grammar stay (see Consequences). Input-side refusals stay: a source value with no translation (RL-12, RL-13, RL-14), a pin that the proof does not name (RL-30), a total across legal entities with different currencies (RL-41), a period whose canonical run was refused (RL-63). They check declared inputs and recorded outcomes, not a computed value. Chain status marks stay marks (RL-19).

## Consequences

A threshold never accepts, refuses or alters the metric's value; it is how the next object (the Action Object) is evaluated, with the Metric Snapshot as its pinned input.

## Foundation gate (DEC-79b62f)

1. **Why this location.** B, contract semantics: what a rule may inspect and when.
2. **Why not an upper layer.** Foundation already says no other operation reinterprets meaning (Invariant I) and that evidence is not an operational input (Invariant VI). Neither names a result gate on a live run. A sharpening erratum is proposed separately (FND-ERR-018, draft only, not filed).
3. **Why not a lower layer.** A code-only removal of each result check would leave the next rule free to add one.
4. **Design act or execution act (DEC-c48b0f).** Design act. The rule amendments, the chapter change and the code removals are its execution.

## Boundary

This record authorizes no rule amendment, database change, code change or serve move. Rule amendments go through the one rule-amend desk request.

Rule uids for the codes named above: RL-12 (RUL-a89634), RL-13 (RUL-40d601), RL-14 (RUL-7f4741), RL-19 (RUL-95dc6b), RL-30 (RUL-77f051), RL-41 (RUL-f4bb0b), RL-63 (RUL-c5de37).

*Status reconciled 2026-12-24 (DEC-623f8f Amendment 1): in_progress. The determinism check at proof is built (bc-core demo-commit-determinism.ts). TSK-664c24 and TSK-d2afca carry the outcome thresholds that admission still holds. Read at bc-core f754bf41 and bc-db 337f5de8, with the migration ledger and the rulebook read on 2026-12-24.*
