---
uid: DEC-e8c6ed
title: "The chain-status checks: one list of every check that makes chain status read blocked or refuses an activation"
description: "One short list of the checks that make chain status read blocked or refuse an activation, with the owner's ruling that a Directory member is certified only while its chain status is not blocked; a check not on the list blocks nothing."
status: in_progress
date: 2026-12-02T03:58:32.991Z
project: bc-docs
domain: metrics
subdomain: chain-status
focus: the one list of chain-status and activation checks (RL-44)
supersedes: DEC-a7f3d2
---

# The chain-status checks: one list of every check that makes chain status read blocked or refuses an activation

## Context

Rule RL-44 (RUL-8dfacf) needs one in-force ADR that lists every check that can make chain status read blocked for a metric contract version or refuse its activation, and that states whether chain status is part of the certified state of a Metric Directory member. No such ADR exists. This record states what the code does at bc-core origin/main c6bc3e52 (read 2026-12-02) and what decided records say. It adds no new check. Corroboration: DEC-45200d section 6 (the schedule check), DEC-b01ed4 G1 to G3 and DEC-6e951e D4 (the declaration checks), DEC-542722 (PE-MC-11).

## Decision

1. **The checks that chain status records.** Chain status is a persisted diagnostic over the live substrate, written by an explicit act and never by a read. For each active metric contract version it records these checks (bc-core `src/registry/mcf/mcv-chain-status.service.ts`, the judge from line 466):
   - `bindings_resolve` (line 486): every input binding resolves. It fails when a target is missing or withdrawn, and reads amber when a pinned concept or an input pin is out of date.
   - `grain_cc_active` (line 500): the grain entity has exactly one active canonical contract. It is vacuous for a pure derived composition, and fails with none or more than one.
   - `schedule_cc_active` (line 503), for a schedule metric only: the event entity of its schedule has exactly one active canonical contract (DEC-45200d section 6).
   - `spec_assembles` (line 519): the evaluator's own spec assembly passes (DEC-b01ed4 G1).
   - `currency_policy_supported` (line 520): the declared currency policy is supported by the active canonical contract of the grain (DEC-b01ed4 G2).
   - `closed_set_conformance` (line 521): every closed-set value in a filter or a formula comparison is a canonical value (DEC-b01ed4 G2).
   - `pe_current` (line 536): the latest proof evaluations cover the current evaluator version's check set with a pass. A missing secondary check reads amber when the metric has no metric inputs.
   - `self_verification` (line 538): the latest self-verification passes and its fixture is not stale, or a current covered Demoed bridge head stands in for it.
   - `correction_proven` (line 533, judged in `chain-status-correction.ts`): present only when an input correction waits on the pinned graph. It reads amber until a passed proof covers the correction (RL-108 (RUL-698341)). The code has held it since 2026-12-23 (bc-core `4819ce98`). This list has held it since 2026-12-24.
   `bindings_resolve` and `grain_cc_active` read the declarations of the old shape today. The metric contract version rules of DEC-485cd0 and RL-19 (RUL-95dc6b) recast them on the pinned canonical contract version and its fields. That recast changes what the two checks read and adds no check.
2. **The verdict** (lines 540 to 543). Chain status reads red when any check fails, amber when none fails and any check reads amber, and green otherwise. Four causes read amber. A pinned concept or input pin is out of date (`bindings_resolve`). A pinned canonical contract version is handing over (`grain_cc_active`, `schedule_cc_active`). A secondary proof check is missing (`pe_current`). An input correction waits (`correction_proven`). The rulebook words the three as blocked, out of date and ready (RL-131 (RUL-3123e8)). Out of date does not stop a run (RL-19).
3. **What refuses an act today.**
   - Activation requires a green chain. `admitMetric` and `readmitCorrectedMetric` recompute chain status inside the act and refuse unless it is green and has a dependency fingerprint (`src/registry/mcf/mcf-cert-writer.service.ts:1100-1109`, called at lines 3173 and 3301). Every check that fails, and every amber verdict, therefore refuses activation.
   - Certification (`request_audit`, line 2875), `admit` (line 3153) and `readmit` (line 3268) recompute the three declaration checks (`spec_assembles`, `currency_policy_supported`, `closed_set_conformance`) at the point of use and refuse while any fails (`src/registry/mcf/metric-lifecycle-gate.ts:91`; only a `fail` value refuses, `metric-declaration-checks.ts:98`).
   - A chain-status row records a dependency fingerprint. An absent, old or mismatched fingerprint reads stale and never green (`src/registry/mcf/chain-status-fingerprint.ts:118-127`). An absent fingerprint refuses activation (`mcf-cert-writer.service.ts:1103`).
   - Activation refuses unless a current Demoed record of the exact version exists (`assertCandidateDemoedInTx`, line 1115). This check is not part of chain status.
   - DEC-542722 (decided) calls the chain-declaration proof check PE-MC-11 the sole chain coupling at activation. The code at the commit above also refuses on the items listed above in this decision. This record does not change DEC-542722.
   **Refusals of the two activation acts in bc-core.** Added 2026-12-24, read at bc-core `f754bf41` in `mcf-cert-writer.service.ts`. This part records what the code does and adds no check. `admitMetric` and `readmitCorrectedMetric` refuse in these cases.
   - The framework policy named by the certificate is not active (`assertActiveMcfPolicy`).
   - Another request claimed the idempotency key.
   - The version is not in `audit_pending` (`lockMcvAndAssertState`).
   - For `admitMetric`, the version is retired (`assertNotRetiredInTx`).
   - A stored pin no longer holds (`assertStoredPins`, RL-03 (RUL-133ad6)).
   - No effective decision exists, or it is not PASS (`resolveEffectivePassDecisionInTx`).
   - The Demoed record, its proof subject, its canonical contract version or its matching values fail (`assertCandidateDemoedInTx`).
   - A pinned input metric contract version is refused unless it is active and Demoed and its proof pin names the subject in hand (`assertPinnedInputsProvenActiveInTx`).
   - A canonical contract version it pins, directly or through others, is a correction that is not yet active (`assertPinnedCorrectionsActiveInTx`, RL-108 (RUL-698341)). Added 2026-12-28 with the code that adds it (PRG-10 M2.3). The correction and the version activate as one set.
   - The certificate actor or the authorizing role is refused (`insertCert`).
   - The version is not intrinsic-decision-ready (`bindAdmitEvidenceAndAssertInTx`).
   - For `readmitCorrectedMetric`, the version is not in an open accepted reintake batch.
   - For `readmitCorrectedMetric`, not exactly one earlier live admit certificate exists.
   - For `readmitCorrectedMetric`, the effective decision equals the one already admitted.
4. **Certified state.** The owner ruled (from RL-45, merged into RL-44, 2026-11-30) that a Metric Directory member shows as certified only while the chain status of its metric contract version is not blocked.
5. **The rule that follows.** A check that this record does not list blocks no metric contract version and refuses no activation once this record is decided. A new check enters the list in the same change that adds it.
6. **What this record supersedes and amends.** This record supersedes DEC-a7f3d2. It amends DEC-542722: PE-MC-11 is one check of this list, not the sole chain coupling. It amends DEC-ca8943 D3: certification reads the chain status of the metric contract version, as Decision 4 states. RL-44 cites this record.
7. **What becomes of DEC-a7f3d2.** The business concept uniqueness check of observation contracts holds its INV-O1 in changed form (bc-core `assertUniqueConcepts`, keyed on the business concept since D431). RL-146 and RL-147 restate its INV-O3 and INV-X3 (grant 907, part D). Its other invariants name retired tables.

Decided on the bc-exchange desk under grant 907, grant id `2026-12-10T12-23-07-109Z-e79e7450`, text sha256 `e79e7450` (part B, items 1 and 6). The two open points below stay open. Deciding this record does not decide them.

## Open points for the owner

- Database triggers can also refuse an activation, at write or at commit. They sit on `mcf.metric_contract_version`, `mcf.certification_record` and `metric_audit.transition_evidence`. This record does not yet list them.

- RL-19 (agreed) states that certification refuses a metric contract version that pins a canonical contract version that is neither active nor approved. Whether the code refuses so is not verified here, and the record does not list it as a present check.
- The recast of `bindings_resolve` and `grain_cc_active` on pinned canonical contract versions (Decision 1) changes their wording when it lands.

## Foundation gate (DEC-79b62f)

1. **Why this location.** B, contract semantics: which checks may refuse or block.
2. **Why not an upper layer.** Foundation does not list chain checks; the diagnostic is a read-model verdict (F).
3. **Why not a lower layer.** A code comment cannot say which checks the platform allows. The list is a declaration.
4. **Design act or execution act (DEC-c48b0f).** Design act.

## Provenance

The additions dated 2026-12-24 were decided under grant 1123, grant id `2026-12-24T14-52-37-135Z-bae5a6fe`, text sha256 `bae5a6fec03bca7aee52cc364f9f2c67f2949d480003907b46be3544d2e09a2f` (owner decision 32, item 2).

The words on the proof pin, added 2026-12-29, were decided under grant `2026-12-29T01-50-03-390Z-889c8fd4`, text sha256 `889c8fd455bd75065962f92ef4bfd53d6f5ad4834bdea300d09a291dfb74abae`.

The owner approved, in chat to the Chief on 2026-12-02 at about 03:56Z (date -u), the recommendation of one new short proposed ADR that lists the checks and the certified-while-not-blocked ruling. The Chief relayed that approval. The owner then decided the record under grant 907 (see Decisions 6 and 7). It authorizes no code, database or rule change.

*Status reconciled 2026-12-24 (DEC-623f8f Amendment 1): in_progress. The checks are built in bc-core mcv-chain-status.service.ts, which also records a correction_proven check. RL-44 reads not yet enforced. Read at bc-core f754bf41 and bc-db 337f5de8, with the migration ledger and the rulebook read on 2026-12-24.*
