---
uid: DEC-afedb9
title: "Corrections, history, one active version and proof for canonical and metric contracts"
description: "The owner's rulings Q3, Q4, Q5, Q7 and Q8 of 2026-11-30: one table per kind with replacement rows and re-evaluation of past periods as a new act; a proof names its versions and serving equals proven; one active version and a handing-over state; the demo world plane as the only plane; derived metrics. Settles C-02, C-03, C-04, C-05 and C-15."
status: in_progress
date: 2026-11-30T05:28:00.000Z
project: bc-docs
domain: contracts
subdomain: foundation/contract-lifecycle
focus: corrections, history, one-active, proof
amends: DEC-3f6b1b, DEC-b36e15, DEC-e99811
related_adrs: [DEC-47c3fb, DEC-5b01b8, DEC-6187a8, DEC-c4c742, DEC-a57eb8, DEC-093e56]
---

# Corrections, history, one active version and proof for canonical and metric contracts

> **Amendment (decided 2026-11-30).** DEC-cb9d4f renames the "source mapping" the Source-Canonical Contract Map; this text uses the new name, and no rule changes. DEC-69b802 amends Q3 points 2, 4, 5 and 6, Q4 points 7 and 9, and rules R6 and R7 for a derived (tier 2) canonical contract: its Canonical Object records the input Canonical Object versions it read and no Source-Canonical Contract Map version; after a correction of it or of any input, its past periods are evaluated again from the current input Canonical Objects; and a proof of a metric that reads it names every canonical contract version in its graph and each tier 1 Source-Canonical Contract Map version. Everything here stays as written for tier 1. The amending record governs the parts it amends; the rest of this ADR's text stands.

> **Amendment (decided 2026-12-01).** DEC-fea2a6 amends this ADR: Q8 point 22 and R20 are replaced by Decision 6: an input correction goes live, and the derived metrics that pin the old input are out of date and keep running. R19 and Q8 point 21 are checked at activation only. Q3 point 3 and R4 read as Decision 7: one row per business identity and period, one snapshot per complete declared snapshot key. What stays: Q3 to Q7 otherwise; R18 (a derived metric reads its inputs' snapshots); R1 to R3 and R5 to R17. The amending record governs the parts it amends; the rest of this ADR's text stands.

> **Amendment (decided 2026-12-02).** DEC-485cd0 amends Decisions 4 and 9, R8 and R9: a metric evaluation refuses a canonical contract version that its metric contract version does not pin; a canonical contract version cannot become active while a metric on its predecessor has no proven metric contract version that pins it and realizes the same Metric Directory definition. DEC-485cd0 was decided on 2026-12-02 (desk request 772) and its amendment applies; the Foundation text was updated in the same landing (FND-ERR-017, closed).

> **Amendment (decided 2026-12-07).** DEC-e48fde amends this record at these points. (a) Q3 points 3, 4 and 5 (R4, R5, R6): One answer per source record or declared combination, within the pinned canonical contract version and map version. A third reason for a new version. Past periods of a derived entity come from the pinned inputs. (b) Q4 point 9 (R9); read with points 11 to 13 (R11, R12): A corrected version becomes active with its derived successors as one set. The limit of one active version and one version that hands over stays. (c) Q3 points 3 and 5 (R4, R6), for Metric Snapshots: Past Canonical Objects are still evaluated again. A final result gets a corrected result only where a recorded mistake made the final result wrong. A newer concept version alone corrects no final result. DEC-e48fde was decided on 2026-12-07 (desk request 858) and its amendment applies; the Foundation text was updated in the same landing (FND-ERR-019, closed). The amending record governs the parts it amends; the rest of this ADR's text stands.

> **Amendment (proposed 2026-12-09, not in force).** DEC-XXXXXL would amend this record at Q8 point 21 and R19: a derived metric also needs eligible demo evidence with at least two different values that agree with its locked reference, and no "not tested by the demo data" mark. FND-ERR-021 (open) holds the Foundation texts. Until DEC-XXXXXL is decided, this record stands as written.

*Recorded in DevHub as D700. Part of the rulebook package of 2026-11-30, with FND-ERR-013. The owner's rulings are in barecount-devhub `artifacts/operator-review/DECISIONS-workflow-review.md` (branch `claude/operator-review-content`, commit `770acd24`, and commit `95ac3a67` for "Q3 wording widened"), entries "The 10 rule decisions, Q3 agreed", "Q3 wording widened", "Q4 agreed", "Q5 agreed", "Q7 agreed" and "Q8 agreed: derived metrics, revised". The contradictions they settle are C-02, C-03, C-04, C-05 and C-15 in `artifacts/chief/rules-merged-list-2026-11-30.md` on that branch.*

## Context

- **History (C-02).** Canonical Object tables are made per canonical contract version (bc-core `src/schema-provisioner/fact-table-name.ts` derives `so_/co_/ms_/ao_<contract>_<version>`), and a metric on the tenant plane reads only the newest active version's table ("newest wins", `src/boundary/co-candidate-reader.ts`). So each canonical contract successor either drops every earlier period from every metric, or needs a re-evaluation of history that no rule names. Invariant V and `the-evaluation-boundaries.md` forbid re-evaluating "a prior Canonical Object version" under a newer canonical contract version (study R04).
- **Proof (C-03).** The demo plane pins a canonical contract version that need not be the served one: live, `demo.world_label_cc_pin` pins Customer Invoice (`cc-das36`) 5.1.0 for three world labels, 5.0.0 for one and 4.0.0 for one, while 5.0.0 and 5.1.0 are `pending_provisioning` and the active versions are 3.0.0 and 4.0.0 (live query, 2026-11-30; study R07). A later canonical contract successor changes the values of a certified metric, and no rule asks for a new proof.
- **One active (C-04).** "One active version" (D1; grammar, legacy lifecycle) conflicts with the 48-hour hand-over window of a replaced canonical contract version (bc-core `src/registry/contracts/contract-hand-over-window.ts`, cited there as D305; no ADR was found for the window), which never ends by itself. Live, Customer Invoice (`cc-das36`) 3.0.0 and 4.0.0 and Journal Entry Line (`cc-x13pb`) 2.0.0 and 3.0.0 are both `active`; the older version of each has `supersede_after` 2026-10-26 (live query, 2026-11-30; study R05). The database holds one current metric contract version per metric contract only, not per directory member (R15).
- **Derived metrics (C-05).** A version reaches `active` only when Demoed, and a composite metric is refused on the demo plane, so a derived metric can never become active (R26). The owner noted "derived are majority". Live on 2026-11-30, 60 of the 143 metric directory groups are of class `derived`, and 11 of the 23 groups on the Customer Invoice grain (live query by `class_code` and grain entity). The "21 of 38" figure of the ruling entry counts the Customer Invoice area, whose membership is not recorded in the database, so it is not restated here.
- **No tenants (C-15).** The owner directed that the tenant databases be removed. The demo plane already runs admission, canonical evaluation, metric evaluation and proof with no tenant (Chief's live read, Q7 entry).

The owner on Q3: "Canonical contract version changes only when a mistake/error needs fixing … it will create 2 sets of metric snapshots? IMO we have only one legit table."

The owner widened the Q3 wording later the same day (entry "Q3 wording widened", commit `95ac3a67` on that branch): "A canonical contract gets a new version only to fix a mistake or to adopt a newer concept version; never for a source change (that goes in the Source-Canonical Contract Map) and never for a new meaning (that is a new entity or concept). Both cases go through the same correction path: past periods evaluated again from the kept Source Objects, metrics proven again before it goes live, the old version serving meanwhile."

## Decision

### Q3. One table per kind, corrections by replacement, and past periods evaluated again

1. **One table per kind.** Canonical Objects are kept in one table per entity; Metric Snapshots in one table per metric. No table is made per contract version.
2. **Each row records the canonical or metric contract version that produced it** (and, for a Canonical Object, the Source-Canonical Contract Map version, DEC-47c3fb).
3. **A correction adds rows; it never edits or deletes.** A correcting row points to the row it replaces and records the reason. Every read returns one answer per period: the latest row that no later row replaces. Replaced rows stay queryable as history (Invariant III).
4. **A new canonical contract version only fixes a mistake or adopts a newer concept version** (DEC-5b01b8 Decision 4). It is never made for a source change, which goes in the Source-Canonical Contract Map (DEC-47c3fb), and never for a new meaning, which is a new entity or a new concept. Both cases are a correction and go through the same correction path: past periods are evaluated again from the kept Source Objects (rule 5), every active metric that reads it is proven again before it goes live (rule 9), and the old version serves meanwhile.
5. **After a canonical contract correction (either case of rule 4), past periods are evaluated again.** All past periods are evaluated from the kept Source Objects under the corrected version, as a new recorded act with its own Evidence and Lineage. Its rows replace the earlier rows by rule 3.
6. **This is not the replay Invariant V forbids.** The forbidden acts are: re-evaluating a prior Canonical Object version (its input is the earlier Canonical Object); reproducing an identical object to reassert history; reconstructing past state for audit; treating a backfill as the original act. The act of rule 5 reads Source Objects, not Canonical Objects; it produces new rows with new identity, its own Evidence and a recorded reason; the earlier rows and their Evidence stay unchanged and remain what audit reads for what happened then. It is a new evaluation, never presented as the original one.

### Q4. A proof names what it proved, and serving equals proven

7. **A proof names exactly what it proved:** the metric contract version, the canonical contract version it read and the Source-Canonical Contract Map version.
8. **A metric is evaluated only on the canonical contract version its proof names,** and refuses otherwise.
9. **A canonical contract correction goes live only after every active metric that reads it is proven again on the corrected version.** The old version serves until then.
10. **A new source needs only its own Source-Canonical Contract Map proof.** Its metrics are not proven again: a metric is proven once per meaning.

### Q5. One active version, and a handing-over state

11. **Handing over is its own state, not active.** A version handing over only finishes runs already started; no new run selects it.
12. **Exactly one active version** per canonical contract, and exactly one active metric contract version per directory member, across all the metric contracts that realize it. The database enforces both.
13. **At most one handing-over version** per canonical contract at a time. A second correction waits until the current hand-over ends, and is held by the proof gate of rule 9.
14. **Retirement at the end of the window is automatic and recorded.**
15. **The two live doubles** (Customer Invoice 3.0.0 and 4.0.0; Journal Entry Line 2.0.0 and 3.0.0) close through one recorded act. The migration needs the owner's database yes; the closing act needs a grant.
16. **The method.** The platform does not foresee every scenario. It holds a small set of structural invariants (one active, at most one handing over, append-only with replacement, serve only what is proven), so that every scenario is either valid or refused. Scenarios become tests of these invariants, not new rules.

### Q7. With no tenants, the demo world plane is the only plane

17. **With no tenants, the demo world plane is the only plane,** and a platform with no tenants is a valid served state.
18. **Removing a tenant removes only its tenant databases and its tenant rows,** never the demo world, its locked reference or the source the demo world reads.
19. **Refusal Evidence has a durable home on the demo plane** before the last tenant is removed.

### Q8. Derived metrics

20. **A derived metric references its input metrics and never re-computes them** (Invariant I).
21. **A derived metric becomes active** when every input it pins is proven and active on those exact versions, and its own value matches the locked reference from the same source.
22. **A correction of an input cascades:** every derived metric pinning it is checked again before the correction goes live.

## Rules

- **R1.** Canonical Objects are kept in one table per entity and Metric Snapshots in one table per metric, never one table per contract version.
- **R2.** Every Canonical Object row and Metric Snapshot row records the canonical or metric contract version that produced it.
- **R3.** A correction adds rows that name the rows they replace and the reason; no row is updated or deleted.
- **R4.** Every read returns, per period, the latest row that no later row replaces.
- **R5.** A new canonical contract version is made only to fix a mistake in the current version or to adopt a newer concept version, never for a source change or a new meaning; either case is a correction under R6 and R9.
- **R6.** After a canonical contract correction, every past period is evaluated again from the kept Source Objects as a new recorded act with its own Evidence, and the earlier rows stay unchanged.
- **R7.** A proof names the metric contract version, the canonical contract version and the Source-Canonical Contract Map version it proved.
- **R8.** A metric evaluation refuses when the canonical contract version it would read is not the one its proof names.
- **R9.** A canonical contract version cannot become active while an active metric that reads it has no proof on it.
- **R10.** Adding a source needs only that Source-Canonical Contract Map's proof; no metric is proven again.
- **R11.** A version in the handing-over state is not active and is selected by no new run.
- **R12.** At most one version of a canonical contract is active, and at most one is handing over.
- **R13.** At most one metric contract version is active per directory member.
- **R14.** The end of a hand-over window retires the version automatically by a recorded act.
- **R15.** A platform with no tenants is a valid served state.
- **R16.** Removing a tenant touches no demo world, locked reference or source.
- **R17.** Every plane on which canonical evaluation runs has a durable store for refusal Evidence.
- **R18.** A derived metric reads its inputs' Metric Snapshots and never re-computes them.
- **R19.** A derived metric becomes active only when every input version it pins is proven and active and its own value matches the locked reference.
- **R20.** A correction of an input metric cannot go live until every derived metric pinning it is checked again.

The rules files are not written by this landing (register unit U1, DEC-53dc2d).

## What changes in each ADR this record amends

| ADR | What changes | What stays |
|---|---|---|
| DEC-3f6b1b | A plane pins the canonical contract version and the Source-Canonical Contract Map version its proof read; the proof gate of rule 9 governs which version serves, so the proof and serving no longer diverge. | Plane-scoped resolution on the demo plane. |
| DEC-b36e15 | Its tie rule ("two non-superseded versions resolve to the highest semver") no longer applies: two active versions of one canonical contract are refused (rule 12). | Pool readiness binds to the declaration. |
| DEC-e99811 | A derived metric's own value is checked against the locked reference (rule 21). | The locked reference is the only expected-value source. |

The composite refusal on the demo plane (bc-core `composite-metric-evaluation.service.ts`, DEC-1bb88e act H, an ADR that is not on bc-docs main) is replaced in the engine change of batch D step 5.

## Foundation

FND-ERR-013 names the Foundation statements these rules change, and the coordinated edits are in `the-contract-grammar.md` (Versioning; Lifecycle; MCF Metric Contract family), `the-evaluation-boundaries.md` (canonical and metric boundaries) and `the-invariants.md` (Invariant V). No invariant is added.

## Foundation gate (DEC-79b62f)

1. **Location.** B (contract semantics: what a correction is, what a proof binds, what "active" means) and E (one table per kind; the one-active constraints).
2. **Not upper.** The source and the registry are not at fault.
3. **Not lower.** A read-side filter that picks one of several per-version tables (F) would compensate for the missing rule.
4. **Design act.**

## Boundary

This record authorizes no schema change, migration, closing act, tenant removal, code change or live apply. The one-active indexes and the one-table-per-kind store are bc-db migrations, each needing the owner's database yes. The status change of this record needs the owner's recorded grant.

*Status reconciled 2026-12-03 (DEC-623f8f Amendment 1): in_progress — bc-db 0106 one active version, 0109, 0111 never deleted, 0114 pins name versions applied; 12 rules loaded. Left: 0116/0118 unapplied; past-period re-evaluation act.*
