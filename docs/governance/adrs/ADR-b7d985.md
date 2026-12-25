---
uid: DEC-b7d985
title: "An owner ruling binds once it is written into the rulebook"
description: "The owner's Q1 ruling of 2026-11-30: an owner ruling binds builders once it is written into the rulebook (Foundation, a decided ADR, an adopted or closed erratum at bc-docs main); until then the in-force text governs and any departure is recorded as a Foundation-gate override. Adds the precedence row to the authority model."
status: implemented
date: 2026-11-30T05:28:00.000Z
project: bc-docs
domain: governance
subdomain: foundation/authority-model
focus: precedence of owner rulings
related_adrs: [DEC-79b62f, DEC-a4e550, DEC-623f8f, DEC-47c3fb]
---

# An owner ruling binds once it is written into the rulebook

*Recorded in DevHub as D701. Part of the rulebook package of 2026-11-30. The owner's ruling is in barecount-devhub `artifacts/operator-review/DECISIONS-workflow-review.md` (branch `claude/operator-review-content`, commit `770acd24`), entry "The 10 rule decisions, Q1 yes": the package contains "the authority rule 'an owner ruling binds once it is written into the rulebook'. Until it lands, the old text governs and any departure is recorded openly." It settles C-09's precedence row (merged list RL-69; contradictions study R32).*

## Context

Three sources of authority had no precedence among them: the Foundation, ADR and errata ladder (`the-authority-model.md`); recorded desk grants; and owner rulings kept in a DECISIONS file on a branch that is not main. Foundation itself cites one such ruling as its basis (`the-contract-grammar.md`, MCF Metric Contract family, "Demoed"). The authority model had no row for "an owner ruling conflicts with an in-force ADR". On 2026-11-30 the D1 ruling contradicted seven in-force ADRs and DEC-02f5a9 §2, and the B2 proposal departed from decided text without a record (study R22, R32, R33).

## Decision

1. **The rulebook** is Foundation, the decided and implemented ADRs, and the adopted and closed errata, as they stand at bc-docs main.
2. **An owner ruling binds builders once it is written into the rulebook.** Until then, the in-force text governs.
3. **A departure from the in-force text before the ruling lands is recorded** as a Foundation-gate override at close (DEC-79b62f item 5), naming the ruling and the text departed from. It is a recorded violation, not a pass.
4. **A recorded grant authorizes the act it names.** It does not make a ruling into a rule, and it does not change the rulebook.
5. **A ruling is written into the rulebook by the decision procedure:** an ADR or an erratum through `devhub_decision_record` and a bc-docs landing, and its status change under the owner's recorded grant.

## Rules

- **R1.** An owner ruling binds builders only once a decided ADR, an adopted or closed erratum, or Foundation text at bc-docs main states it.
- **R2.** Until a ruling is in the rulebook, the in-force text governs, and a change that departs from it carries a Foundation-gate override naming the ruling and the text.
- **R3.** A recorded grant authorizes only the act it names.

The rules files are not written by this landing (register unit U1, DEC-53dc2d).

## Foundation

`the-authority-model.md`, "Override and conflict handling", gains the row "An owner ruling conflicts with in-force text". No erratum is needed: the chapter gains a row it did not have; no Foundation statement is contradicted.

## Boundary

This record changes no other record's status. Its own status change needs the owner's recorded grant.

*Status reconciled 2026-12-03 (DEC-623f8f Amendment 1): implemented — precedence row in bc-docs foundation/the-authority-model.md line 194.*

## Rule uids

The rules this record names by code, with their uids.

| Code | Uid | State |
|---|---|---|
| RL-69 | RUL-566a0b | withdrawn |
