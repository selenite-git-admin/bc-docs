---
uid: DEC-5b01b8
title: "The Business Concept Registry is a dictionary for authoring only; no evaluation reads it"
description: "The owner's core ruling of 2026-11-30: the registry serves authoring only; every fact a run uses is copied into the pinned observation, canonical or metric contract at authoring and versioned with it; no evaluation, scheduled run or proof reads concept_registry. Settles C-01 (Q2)."
status: implemented
date: 2026-11-30T05:28:00.000Z
project: bc-docs
domain: contracts
subdomain: foundation/contract-grammar
focus: registry authoring-only; contracts carry run facts
amends: DEC-02f5a9, DEC-c7762c, DEC-a57eb8
related_adrs: [DEC-47c3fb, DEC-afedb9, DEC-b01ed4, DEC-9d27a9, DEC-1002c9]
---

# The Business Concept Registry is a dictionary for authoring only; no evaluation reads it

> **Amendment (decided 2026-11-30).** DEC-cb9d4f renames the "source mapping" the Source-Canonical Contract Map; this text uses the new name, and no rule changes. Rule R1 is the rule register's RL-104 (RUL-40cb96), "The concept registry is never read at run time". DEC-b53011 restates R3's split: the observation contract declares the code translation, and the Source-Canonical Contract Map names those observation contract versions.

> **Amendment (decided 2026-12-02).** DEC-485cd0 amends Decision 2 (third bullet), Decision 4 and R4: a metric contract version names its inputs by pinned canonical contract version and field and carries the typing copied from each pinned field; realization checks the concept versions against the Directory definition (RL-18 (RUL-f581a9) version 2). DEC-485cd0 was decided on 2026-12-02 (desk request 772) and its amendment applies; the Foundation text was updated in the same landing (FND-ERR-017, closed).

> **Amendment (decided 2026-12-07).** DEC-e48fde amends this record at these points. (a) Decision 2; R2: The legal-entity key form leaves the canonical contract version. (b) Decision 5; R5: The allowed-value check moves from canonical evaluation to the activation. The check still reads pinned versions, never the registry. Each observation contract version also pins the exact master value set that it may produce. DEC-e48fde was decided on 2026-12-07 (desk request 858) and its amendment applies; the Foundation text was updated in the same landing (FND-ERR-019, closed). The amending record governs the parts it amends; the rest of this ADR's text stands.

*Recorded in DevHub as D699. Part of the rulebook package of 2026-11-30. The owner's ruling is in barecount-devhub `artifacts/operator-review/DECISIONS-workflow-review.md` (branch `claude/operator-review-content`, commit `770acd24`), entry "CORE: the Business Concept Registry is a dictionary only, never runtime", and entry "The 10 rule decisions, Q1 yes" (Q2 settled by this rule). The evidence is `artifacts/chief/registry-runtime-reads-sweep-2026-11-30.md` on that branch.*

## Context

The owner, 2026-11-30: "Yes, registry is a dictionary only, never runtime. And, that is a core understanding. I never thought it would be breached by us."

A read-only sweep of bc-core (served `99fd52cf`, origin/main `3dcca0de`) found nine evaluation-path reads of `concept_registry` (sweep items E1 to E9): the canonical resolver derives the grain entity and the identity-bearing concepts from current registry rows (E1, E2), looks up the Legal Entity entity by name (E3); the metric evaluation's canonical contract selection, governed values and filter typing read the registry (E4 to E7); the Demoed evidence bridge (E8) and two scheduled diagnostics (E9) read current registry state. The Foundation text adopted on 2026-11-29 (DEC-c7762c addition 3) checks codes against registry values at evaluation, and the B2 proposal planned to read signs from registry value rows.

A run that reads the registry at its head gives a metric a meaning that no reviewed canonical or metric contract version holds: the registry can move under a proven metric. This is the contradiction the rules study names C-01 (R01, R16): references above the canonical boundary pin concept versions, while the canonical contract and the observation contracts name concept identities and resolve at the head.

## Decision

1. **The registry is a dictionary for authoring.** People and the AI panel read it to author and review contracts. It is not an input of any evaluation, scheduled run or proof.

2. **Every fact a run uses is copied into the pinned observation, canonical or metric contract at authoring and versioned with it.**
   - The **canonical contract version** carries its entity and entity version, its identifying key (the identity-bearing concepts with their kind, reference role and target entity, and the concept versions), the concept versions it selects with their fields, the allowed values of its code concepts and their signs, and the legal-entity key form.
   - The **observation contract version** carries the source-code translation (its `code_lookup` value map onto the governed values). The observation contract, which belongs to one source, declares the code translation; the Source-Canonical Contract Map names those observation contract versions.
   - The **metric contract version** names its inputs by pinned concept and entity versions, and carries the governed values and the typing (representation term, data type, unit) of the concept versions its bindings and filters pin.

3. **No run reads `concept_registry`.** A registry change reaches a run only through a new, reviewed and proven observation, canonical or metric contract version. Authoring, activation checks, panels, certification and the read API may read the registry.

4. **Which concept version governs a Canonical Object (Q2, C-01).** The concept versions are the ones the canonical contract version carries. A metric contract version binds concept versions; its proof names the canonical contract version it read (DEC-afedb9); a canonical contract version that carries a different concept version than a metric binds is a new canonical contract version that adopts the newer concept version. That is one of the two cases in which a canonical contract gets a new version (DEC-afedb9 rule 4, the owner's widened Q3 wording), and it goes through the correction path: past periods are evaluated again from the kept Source Objects, it goes live only after the metric is proven on it, and the old version serves meanwhile (DEC-afedb9 rules 5 and 9). No evaluation compares against the registry head.

5. **The value check at canonical evaluation reads the canonical contract.** A value is checked against the allowed values the pinned canonical contract version declares, not against the registry (amends DEC-c7762c addition 3; FND-ERR-012).

6. **Enforcement.** A CI rule refuses evaluation-path code that references registry tables. The nine reads of the sweep are removed in the engine change of batch D step 5; until then they are known breaches, recorded, not new exceptions.

## Rules

- **R1.** No evaluation, scheduled run or proof reads a `concept_registry` table or function; it reads only the pinned observation, canonical and metric contract versions.
- **R2.** A canonical contract version carries its entity version, its identifying key, the concept versions it selects, the allowed values of its code concepts with their signs, and its fields.
- **R3.** An observation contract version carries the translation of each source code it maps into a code concept. The observation contract, which belongs to one source, declares the code translation; the Source-Canonical Contract Map names those observation contract versions.
- **R4.** A metric contract version names its inputs by pinned concept and entity versions and carries the governed values and typing of every concept version it pins.
- **R5.** Canonical evaluation checks a value against the allowed values its pinned canonical contract version declares.
- **R6.** Canonical evaluation applies the sign of each amount exactly once. It takes the sign from the canonical values of its pinned canonical contract version. An amount concept version declared `unsigned_magnitude` names, at authoring, the code concept version that gives its sign. The canonical contract version copies that sign source and the signs of its values. An amount declared `signed` names no sign source and keeps the sign the source records. A metric contract version never applies a sign.

The rules files are not written by this landing (register unit U1, DEC-53dc2d).

## What changes in each ADR this record amends

| ADR | What changes | What stays |
|---|---|---|
| DEC-02f5a9 | §1 adds: contracts copy the registry facts they use at authoring; the registry is not read at evaluation. | The vocabulary identity model. |
| DEC-c7762c | Addition 3: "a value that is not a governed value or an active master row" is checked against the allowed values the pinned canonical contract version declares (with a master's rows copied or pinned by version in that contract), not against the registry. | The pre-write refusal of the whole run, and its evidence. |
| DEC-a57eb8 | Decision 1, "Where the declaration lives": the registry declares which concepts are identity-bearing at authoring; the canonical contract version carries that set; the resolver reads the canonical contract version, never `loadIdentity` from the registry. | The identity doctrine. |

## Where it goes in Foundation

In `the-contract-grammar.md`, Vocabulary section, as a named rule, not a seventh invariant. Reason: `the-invariants.md` says the six invariants are the minimal set, and DEC-6187a8 and DEC-c7762c set the precedent of named grammar rules that apply Invariants I and IV without adding an invariant. This rule is such an application: Invariant IV (every reference names a version, no head-version semantics) applied to concept versions, and the boundary rule "a boundary act reads only the declared state of the earlier layer and the governed artifacts permitted for that boundary" (`the-evaluation-boundaries.md`) applied to the registry. A coordinated note is added to `business-concept-registry.md` §1.

## Foundation gate (DEC-79b62f)

1. **Location.** B: what each contract kind must carry. The engine reads (D) follow.
2. **Not upper.** The registry (A for vocabulary) is right as a dictionary; the gap is that contracts do not carry what they need.
3. **Not lower.** A run-time cache of registry rows (D or E) would keep the head read under another name.
4. **Design act.** The missing declarations are named in Decision 2.

## Boundary

This record authorizes no code change, schema change, contract act or live apply. Its status change needs the owner's recorded grant.

*Status reconciled 2026-12-03 (DEC-623f8f Amendment 1): in_progress — rules loaded in rulebook (8, ci/runtime); no concept_registry reads under bc-core boundary/evaluation/metrics. Left: named breach in canonical resolver and full CI refusal to confirm.*

*Status reconciled 2026-12-24 (DEC-623f8f Amendment 1): implemented. bc-db 0129 and 0173 are applied. The RL-104 specs are in bc-core src/__architecture__. Read at bc-core f754bf41 and bc-db 337f5de8, with the migration ledger and the rulebook read on 2026-12-24.*
