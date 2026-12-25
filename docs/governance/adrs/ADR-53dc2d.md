---
uid: DEC-53dc2d
title: "The rule register: rule sentences in ADR Rules sections, machine fields beside them, one shared package adopted per repository"
description: "The owner's Q9 ruling of 2026-11-30 (register design unit U0): a rule's sentence lives in its ADR's Rules section, its machine fields in one RULES file beside the ADR; six enforcement locations; state derived from a refusal test, never authored; DevHub displays and never authors; one shared package adopted per repository at its own pace. Amends DEC-5b760c, DEC-f4a6b9 and DEC-623f8f."
status: implemented
date: 2026-11-30T05:28:00.000Z
project: bc-docs
domain: governance
subdomain: governance/rule-register
focus: rule record form and enforcement ladder
amends: DEC-5b760c, DEC-f4a6b9, DEC-623f8f
related_adrs: [DEC-b7d74b, DEC-a7f3d2, DEC-e0a8ca, DEC-69bde7, DEC-b7d985]
---

# The rule register: rule sentences in ADR Rules sections, machine fields beside them, one shared package adopted per repository

> **Amendment (decided 2026-12-01).** DEC-24e06e amends this ADR: Items 1, 2, 5 and 6 are replaced by Decisions 1 to 5. R1 reads as this record's R1. R6 reads: no DevHub route or tool writes the platform rulebook, a rung or a baseline. What stays: Items 3, 4, 7, 8 and 9; R2 to R5. The amending record governs the parts it amends; the rest of this ADR's text stands.

*Recorded in DevHub as D702. Part of the rulebook package of 2026-11-30. The owner's ruling is in barecount-devhub `artifacts/operator-review/DECISIONS-workflow-review.md` (branch `claude/operator-review-content`, commit `770acd24`), entry "The 10 rule decisions, Q9 agreed: the register's form", with D3 in "Rules study, D2 to D5 ruled as recommended". The design is `artifacts/chief/rule-register-design-2026-11-30.md` on that branch (unit U0, sections 3 to 6); it settles C-12, C-13 and C-14 of `rules-merged-list-2026-11-30.md`.*

## Context

The ADR rule extraction of 2026-11-30 found many rule-bearing ADRs with no working check. DEC-a7f3d2 defines 14 machine-checkable invariants (its own description) and its checker is in the archived bc-qa repository. bc-qa failed because it ran outside the push path, applied one central configuration, and had a check that could not fail (DEC-5b760c). The owner ruled D3 ("make rules enforceable through ADRs") and then Q9, the register's form.

## Decision

1. **Where a rule lives.** A rule's sentence lives in its ADR, in a section `## Rules`, one line per rule: `- **Rn.** <one testable sentence, present tense>`. Its machine fields live in one file beside the ADR: bc-docs `docs/governance/rules/RULES-<6hex>.json`, keyed by `rule_id` `DEC-xxxxxx.Rn`. Not in frontmatter. A rule number is never reused; a withdrawn rule keeps its number.
2. **Changing a rule.** A new or changed sentence is a decision: a new ADR or an amendment. A changed target, test id or rung is a reviewed change to the rules file. Restating an existing decided rule in a `## Rules` section during the import is allowed; a restatement that changes meaning is a new decision.
3. **Six enforcement locations:** `database`, `runtime`, `ci`, `restore_proof`, `auditor`, `procedure`, each with an exact target. `runtime` names a guard in any repository (`<repo>:<path>#<symbol>`), including versioned host hooks and bc-exchange (DEC-69bde7).
4. **State is derived, never authored.** A rule is `enforced` only when a `database`, `runtime` or `ci` location has a refusal test that ran green in the owning repository's CI at its latest main run. `restore_proof` and `auditor` strengthen a rule but never make it enforced alone. A rule with only `procedure` is `procedure_only` and needs a reason of at least 40 characters. Otherwise it is `missing`, with its reason, an owner and an open task.
5. **DevHub assembles and displays the register; it never authors it.** It reads the register at bc-docs main and each repository's CI results. No DevHub screen or tool changes a rule, a rung or a baseline.
6. **One shared rule package,** generated from the ADRs and the rules files. It carries the rule list, targets, test ids, the rung per location and the baseline ceilings. Check code and counted baseline entries stay in each repository.
7. **Each repository adopts at its own pace.** Rungs are report, advisory, baseline (shrink-only), gate. A repository raises a rung by its own reviewed change that moves its exact pin of the package; its own CI applies it. A rung raise cites the owner's recorded approval. No rule starts as a gate, except the checker's own integrity (zero files scanned, an unparsable rules file, a test id naming a file that does not exist), which fails at once.
8. **Contradicted rules are not loaded** until their contradiction is settled.
9. **Publishing** the package through the existing CodeArtifact mirror is the Chief's call. A new cloud role for publishing needs the owner's grant. Adding the package to each repository is a new npm dependency and needs the owner's yes.

## Rules

- **R1.** Every rule of an in-force ADR appears once in its `## Rules` section and once in its rules file, and the audit refuses a rule present on only one side.
- **R2.** Every rule names at least one enforcement location with a target that exists at the owning repository's main, or a procedure step with a reason of at least 40 characters.
- **R3.** A rule's state is derived from refusal tests that ran green in CI, and no repository stores an authored state.
- **R4.** Every enforcer has at least one red vector that CI runs and requires to fail, and a checker that scans zero files fails.
- **R5.** A rung is raised only by the owning repository's reviewed change, citing the owner's recorded approval.
- **R6.** DevHub has no route or tool that writes a rule, a rung or a baseline.

## What changes in each ADR this record amends

| ADR | What changes | What stays |
|---|---|---|
| DEC-5b760c | Disposition (1): severity per rule and location (the rung) is carried by the shared package, not by each repository's own configuration alone; each repository applies it only at the pin its own reviewed change sets. | Per-repository CI is the enforcement home; DevHub is the NC authority; no central runner. |
| DEC-f4a6b9 | The ladder's names become report, advisory, baseline, gate (its mirror and ratchet); the rung is per (rule, location); the checker-integrity class fails from day one. | Nothing starts as a gate; raises are on the owner's approval with sampled precision. |
| DEC-623f8f | ADRs that state rules carry a `## Rules` section, and the audit checks it against the rules files. | The eight hygiene rules. |

## What this landing does and does not do

- It writes `## Rules` sections into the ADRs of this package.
- It writes no `RULES-*.json` file, schema, assembler or audit check. Those are unit U1. The design's U0 is this ADR only; it makes the form binding when decided.
- The missing-rule ceiling is recounted at wave 0 from the assembled register, not fixed at 64 (merged list K-12).

## Foundation gate (DEC-79b62f)

Governance procedure, not platform semantics: no Foundation statement changes.

## Boundary

This record authorizes no code, CI change, package publish, cloud change or npm dependency. Its status change needs the owner's recorded grant.

*Status reconciled 2026-12-03 (DEC-623f8f Amendment 1): in_progress — rule register: bc-db 0102, rulebook export (67 rules); devhub check:rule-block. Left: items 1,2,5,6 replaced by DEC-24e06e; adoption in every repo.*

*Status reconciled 2026-12-24 (DEC-623f8f Amendment 1): implemented. The rule register is built, and DEC-24e06e replaced items 1, 2, 5 and 6, as the status line of 2026-12-03 records. The owner dropped the unbuilt part on 2026-12-24.*
