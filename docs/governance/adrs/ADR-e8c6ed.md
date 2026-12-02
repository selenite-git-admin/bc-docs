---
uid: DEC-e8c6ed
title: "The chain-status checks: one list of every check that makes chain status read blocked or refuses an activation"
description: "One short list of the checks that make chain status read blocked or refuse an activation, with the owner's ruling that a Directory member is certified only while its chain status is not blocked; a check not on the list blocks nothing."
status: proposed
date: 2026-12-02T03:58:32.991Z
project: bc-docs
domain: metrics
subdomain: chain-status
focus: the one list of chain-status and activation checks (RL-44)
---

# The chain-status checks: one list of every check that makes chain status read blocked or refuses an activation

## Context

The rule needs the list to exist before a reviewer can compare the code with it. The list restates only what the code, DEC-542722, RL-19 and the owner's earlier ruling already say, and leaves unverified couplings as an open point.

## Context

Rule RL-44 (RUL-8dfacf) needs one in-force ADR that lists every check that can make chain status read blocked for a metric contract version or refuse its activation, and that states whether chain status is part of the certified state of a Metric Directory member. No such ADR exists. The facts are spread over several records. This record states what is already decided and listed in the code, and adds no new check.

## Decision

1. **The checks of chain status.** Chain status is a persisted diagnostic over the live substrate, written by an explicit act and never by a read. For each active metric contract version it records four checks (bc-core `src/registry/mcf/mcv-chain-status.service.ts`, read 2026-12-02):
   - `bindings_resolve`: every input binding of the metric contract version resolves.
   - `grain_cc_active`: the grain entity has exactly one active canonical contract.
   - `pe_current`: the latest proof evaluations cover the current evaluator version's check set with a pass.
   - `self_verification`: the latest self-verification passes and its fixture is not stale, or a current covered Demoed bridge head stands in for it.
   `bindings_resolve` and `grain_cc_active` read the declarations of the old shape today. The metric contract version rules of DEC-485cd0 and RL-19 recast them on the pinned canonical contract version and its fields. That recast changes what the two checks read and adds no check.
2. **The verdict.** Chain status reads red when any structural check fails, amber when only the proof evaluator version has drifted, and green otherwise. The rulebook words them as blocked, out of date and ready (RL-131). Out of date does not stop a run (RL-19).
3. **The activation checks.** The chain-declaration proof check PE-MC-11 is the one chain coupling at activation (DEC-542722, decided). Certification refuses a metric contract version that pins a canonical contract version that is neither active nor approved (RL-19).
4. **Certified state.** The owner ruled (from RL-45, merged into RL-44, 2026-11-30) that a Metric Directory member shows as certified only while the chain status of its metric contract version is not blocked.
5. **The rule that follows.** A check that this record does not list blocks no metric contract version and refuses no activation.

## Open point for the owner

The draft of RL-44 names three further couplings: the content fingerprint (`chain-status-fingerprint.ts`), chain green at activation and the evaluability check. This record does not list them, because their present effect is not verified here. Each is verified before this record is decided. A coupling that is found to block or refuse stays on the list, and a coupling that does neither is left off. Without that step, Decision 5 would switch off any such check that does refuse today.

## Foundation gate (DEC-79b62f)

1. **Why this location.** B, contract semantics: which checks may refuse or block.
2. **Why not an upper layer.** Foundation does not list chain checks; the diagnostic is a read-model verdict (F).
3. **Why not a lower layer.** A code comment cannot say which checks the platform allows. The list is a declaration.
4. **Design act or execution act (DEC-c48b0f).** Design act.

## Provenance

The owner approved, in chat to the Chief on 2026-12-02 at about 03:56Z (date -u), the recommendation of one new short proposed ADR that lists the four checks and the certified-while-not-blocked ruling. The approval is relayed by the Chief. No recorded grant exists yet. This record stays `proposed`. It authorizes no code, database or rule change.
