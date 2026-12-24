---
uid: DEC-47eff5
title: "A metric contract version becomes active only when its demo evidence shows two different matching values"
description: "The owner's answers L.1 to L.4 of 2026-12-08 and 2026-12-09: Demoed records agreement with the locked reference; activation also requires eligible demo evidence with at least two different values that agree with the locked reference, and no 'not tested by the demo data' mark. The same holds for a derived metric. Later demo evidence for the same version may supply the second value. Amends DEC-afedb9, DEC-fea2a6 and DEC-025bfc. With FND-ERR-021."
status: implemented
date: 2026-12-09
project: bc-docs
domain: metrics
subdomain: foundation
focus: two matching demo values before activation
amends:
  - DEC-afedb9
  - DEC-fea2a6
  - DEC-025bfc
related_adrs: [DEC-e99811, DEC-e48fde, DEC-79b62f, DEC-c48b0f]
---

# A metric contract version becomes active only when its demo evidence shows two different matching values

*Proposed by the PRG-10 controller (unit SES-6f9a4d, TSK-1e431b), 2026-12-09. Recorded in DevHub as DEC-47eff5 (D720) on 2026-12-09. Draft wording: barecount-devhub branch claude/rules-missing-ten, `artifacts/chief/rules-missing-ten-2026-12-08/FOUNDATION-AMENDMENTS-L-M.md` at `d2df882e` (amendment L unchanged since `e64c3dcf`), and the owner's answers in `DECISIONS.md` of the same folder.*

**Decided.** The owner decided this record, as written below, on the bc-exchange desk: desk request 872, grant id `2026-12-09T07-40-03-416Z-629810f1`, text sha256 `629810f1db596e2e93518468061e16deec026249d939fb4d6eedc532416e0464`. The same grant approves the corrections of Foundation text in FND-ERR-021 and the changes that FND-ERR-021 lists. The auditor accepted the wording at bc-docs `f71095f750ed4230327197774bb0748bcfebe2ce` on thread gen-0724f7, reply 01.

## Context

Today a metric contract version reaches `active` when it is Demoed: its value, evaluated on the demo plane, agrees with the expected value of its locked reference. One matching value does not show that the formula is right.

At Mira Foods, all 60 orders arrive on time in every month of the demo data, and the metric shows 100%. A broken formula that counts every order as on time also shows 100%. At 59 of 60, the correct result is 98.33%, and the broken formula still shows 100%.

The owner answered:
1. **L.1** (2026-12-08, "A: not yet"): customers get such a metric only once the demo data shows a second value. A metric contract version with the mark "not tested by the demo data" does not become active.
2. **L.2** (2026-12-08, "A: unless kept"): a second value ends the mark, however small the difference, unless a reviewer keeps the mark with a written reason.
3. **L.3** (2026-12-09, "Yes, same version"): later demo evidence for the same metric contract version can show the second value.
4. **L.4** (2026-12-09, "Yes, agree L"): the wording of amendment L, with three additions. The mark starts with the first demo proof and is derived from the proof and review records, not typed. A month with no value is not a second value. Amounts in different currencies are not compared: INR 400 and USD 5 are not two different values.

## Decision

1. **Demoed records agreement only.** Demoed records that the value evaluated on the demo plane agrees with the expected value of its locked reference. A later change of the demo world does not undo Demoed. A proof that is no longer current blocks a new activation.
2. **Activation needs two different matching values.** A metric contract version reaches `active` only when three conditions hold together. It is Demoed. Eligible demo evidence shows at least two different values that agree with its locked reference. No "not tested by the demo data" mark remains.
3. **A derived metric meets the same conditions.** A derived metric contract version becomes `active` only when every input it pins is proven and `active` on those exact versions. Its own value must match its locked reference from the same source, and it must meet the conditions of decision 2.
4. **Eligible demo evidence.** Eligible demo evidence is preserved proof evidence of that exact metric contract version, evaluated on the demo plane, whose values agree with the locked reference. A month with no value supplies no value. Amounts in different currencies are not compared with each other, and so never count as two different values.
5. **The mark.** The mark "not tested by the demo data" starts with the first demo proof of a version. It is derived from the proof and review records, never typed. It clears when eligible demo evidence shows two different values that agree with the locked reference, however small the difference. A reviewer may keep the mark, only with a written reason, and the version then cannot become active.
6. **Later evidence for the same version.** Later demo evidence for the same metric contract version may supply the second value. No new version is needed for it.

## Rules

- **R1.** An activation of a metric contract version, derived or not, is refused unless the version is Demoed, its proof is current, eligible demo evidence shows at least two different values that agree with its locked reference, and no mark remains.
- **R2.** A reviewer's decision to keep the mark names its written reason.

The rule text that will enter the rulebook is a separate act. Its draft is Part 4 of amendment L in FOUNDATION-AMENDMENTS-L-M.md.

## What changes in each earlier record

| ADR | Exact point | Change |
|---|---|---|
| DEC-afedb9 | Q8 point 21 ("A derived metric becomes active when every input it pins is proven and active on those exact versions, and its own value matches the locked reference from the same source.") and R19 | The derived metric must also meet the conditions of decision 2. |
| DEC-fea2a6 | Decision 6, third bullet ("It is activated only when every input version it pins is proven and active, and its own value matches the locked reference."), and R4 | The same conditions apply at activation. |
| DEC-025bfc | Amendment 1, the replacement of T1 ("it is the condition a version meets before it reaches active") | Demoed stays a condition that a version meets before it reaches `active`, and it is no longer the only one: decision 2 adds the matching-values and mark conditions. The current-proof check stands, and Demoed stays a record of agreement that a later demo world does not undo. |

**Read, no change:**
- DEC-e99811, Consequences: a placed version whose locked reference is later corrected cannot be placed again, and a new metric contract version is placed instead. Decision 6 concerns evidence for an unchanged version and does not relax this.
- DEC-fea2a6, R2 and Decision 4: the Demoed proof evaluates from Canonical Objects, with the pinned-input snapshot exception for a derived metric.

## Foundation gate (DEC-79b62f)

1. **Why this location.** B, contract semantics: the condition for `active` is part of the metric contract lifecycle in The Contract Grammar.
2. **Why not an upper layer.** Nothing above the lifecycle declares when a version may serve. The demo world supplies no expected values (DEC-e99811).
3. **Why not a lower layer.** A check at a read model or a report would let an untested version serve and only show it afterwards.
4. **Design act or execution act (DEC-c48b0f).** Design act: it corrects the declaration of when a version may become `active`.

## What this record does not decide

- Adding demo cases that show a second value. It needs the owner's own yes (L.1).
- The database change for evidence of the same version. Today bc-db migration 0076 lets a version be declared Demoed only once (`uq_metric_version_demoed_declaration_mcv`). The change is a separate bc-db migration with its own review and the owner's grant.
- Which active versions today have only one matching value. A read-only check comes before the rule is locked.
- The reviewer's procedure and screens. They belong in the product specification.
- Any rule text, Glossary entry, schema, code or live run.

FND-ERR-021 shows the Foundation and Vocabulary texts before and after. This record adds no invariant.

*Status reconciled 2026-12-24 (DEC-623f8f Amendment 1): implemented. bc-db 0153 is applied. RL-141 (RUL-ba5b81) reads enforced. Read at bc-core f754bf41 and bc-db 337f5de8, with the migration ledger and the rulebook read on 2026-12-24.*
