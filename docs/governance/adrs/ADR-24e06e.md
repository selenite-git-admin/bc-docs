---
uid: DEC-24e06e
title: "The platform rulebook holds rules and terms: ADRs cite RUL uids, the Glossary is the entry point for status words, chain status reads ready, out of date, blocked or not checked"
description: "The owner's rulings of 2026-11-30: platform rules are held in the platform rulebook schema and ADRs cite them by RUL uid, checked against a published export (amends DEC-53dc2d items 1, 2, 5 and 6, its rules R1 and R6, and DEC-623f8f's Rules-section line); rules are drafted in DevHub and locked in the platform by one governed act; the Glossary, locked in the rulebook, is the entry point for status words (amends DEC-c897cd); chain status reads ready, out of date, blocked or not checked, never a colour (amends the ADRs that name green, amber or red as a chain-status verdict); Foundation counts and states are generated, not typed (RL-61). Proposed."
status: in_progress
date: 2026-11-30T16:05:00.000Z
project: bc-docs
domain: governance
subdomain: governance/rule-register
focus: rulebook citations, glossary entry point, chain-status words
amends: DEC-53dc2d, DEC-623f8f, DEC-c897cd, DEC-1e55d3, DEC-6e951e, DEC-92f709, DEC-b01ed4, DEC-e1241a
related_adrs: [DEC-69bde7, DEC-b7d985, DEC-cb9d4f, DEC-5b760c, DEC-f4a6b9, DEC-542722, DEC-9d27a9, DEC-a4e550, DEC-79b62f]
---

# The platform rulebook holds rules and terms: ADRs cite RUL uids, the Glossary is the entry point for status words, chain status reads ready, out of date, blocked or not checked

*Recorded in DevHub as D714. Part of the rulebook ADR package of 2026-11-30 (with DEC-3d5070, DEC-fea2a6, DEC-07fcff, DEC-e9b646, DEC-56d140 and DEC-3d8726, and FND-ERR-016). The owner's rulings are in barecount-devhub `artifacts/operator-review/DECISIONS-workflow-review.md` (branch `claude/operator-review-content`), entries "Rules live in the database, not in ADR text", "Platform database yes: migration 0102, the rulebook schema", "Rule life cycle: draft in DevHub, lock in the platform", "Glossary: a locked vocabulary, with the same life cycle as rules", "Style pass re-agreed; RL-10 (RUL-f79cea), RL-13 (RUL-40d601); status vocabulary" and "Shortlist inspection continued" ("Accept those terms"). The design is `artifacts/chief/rulebook-database-proposal-2026-11-30.md` on that branch, section 6. RL-61's text is frozen at barecount-devhub commit `7d936a08` (`artifacts/chief/rulebook-auditor-review-2026-11-30/batch-C.json`).*

## Context

**Rules in ADR text drift.** DEC-53dc2d (decided) puts each rule's sentence in its ADR's `## Rules` section and its machine fields in a `RULES-<6hex>.json` file beside it. The owner, the same day: "ADRs are easily and frequently modified. So, a rule written in ADR and DB going to drift for sure. We should do it other way round. ADR decides --> DB writes --> ADR refers to DB. When change needed, DB change has protocol which is governed." He then gave the platform database yes for bc-db migration 0102: schema `rulebook`, with insert-only tables for rule acts, rules, rule versions, their layers, their deciding records and their enforcement, and for terms and their usage. bc-core PR 1127 (`POST /api/rulebook/acts`) is the one writer; it resolves each cited DEC- uid and requires status decided or implemented.

**Draft and lock.** The owner ruled: "we will discuss and finalize platform rule in devhub UI only and then they can be locked/implemented in platform DB". DevHub now holds rule drafts and term drafts. DEC-53dc2d item 5 and R6 say DevHub never authors a rule.

**Status words.** DEC-c897cd (decided) makes `docs/reference/vocabulary.md` the only authority for status words. The owner ruled that the Glossary is a locked vocabulary with the same life cycle as rules, and that the status words join it. The working rules RL-118 to RL-121 cite DEC-c897cd; RL-121 says a new status word enters the Glossary first.

**Chain status in colours.** The owner: "Chain health statuses are colors, they should be meaningful terms", then "Accept those terms". The Glossary term "chain verdict" (TRM-b9e7be) defines four values: ready, out of date, blocked and not checked. `mcf.mcv_chain_status.verdict_code` still stores green, amber and red until a bc-db migration replaces them (TSK-5d616e).

**Typed counts.** Foundation states lifecycle states, contract kinds and object counts as typed text. FND-ERR-001 onwards records how such text falls behind the live state machine and schema (for example, a "five contract kinds" text when there are six). bc-docs CI has one workflow, `adr-hygiene.yml`, and no generated section.

## Decision

1. **Where a platform rule lives** (replaces DEC-53dc2d item 1). A platform rule's text lives in one place: the platform database, schema `rulebook` (bc-db migration 0102). An ADR decides the rule. The rulebook holds its versioned text. The ADR cites the rule by uid.
2. **How an ADR cites a rule.** After the first load, an ADR's `## Rules` section lists uid, title and version, with no sentence. For example: `- RUL-3f9a21: Source references stay below the canonical layer (v1)`. Until a rule is loaded, the deciding ADR states its sentence with its draft code and uid, as this package does. The key `DEC-xxxxxx.Rn` of DEC-53dc2d maps to `RUL-xxxxxx`; the decision part is held in `rulebook.rule_version_decision`.
3. **Changing a rule** (replaces DEC-53dc2d item 2). A new or changed rule is still a decision: a new ADR or an amendment. The change in the rulebook is a new rule version, written by the governed act; no version is edited.
4. **Draft in DevHub, lock in the platform** (replaces DEC-53dc2d item 5).
   - Rules and terms are drafted, discussed and agreed in DevHub. A draft does not bind the platform.
   - An agreed set is locked into the platform rulebook by one governed act through `POST /api/rulebook/acts`. The act cites the deciding ADR of each rule and the owner's recorded grant, which quotes the fingerprint of the set.
   - Before each act, a check independent of the caller confirms the grant on the bc-exchange desk by its grant id and text hash. After each act, the auditor reads the rulebook and compares it with the granted set. The route's checks of the text hash, the manifest quote and the act kind do not prove that the desk recorded the grant. The owner, 2026-11-30, after auditor round 2: "(c+) now, (a) later". Today the auditor makes the independent check, as a procedure. The desk signature, verified by the route, is built before any second person or unattended agent holds the operator role (TSK-ca792b).
   - After a lock, DevHub shows the locked version read-only. A change starts as a new draft based on it.
   - No DevHub screen or tool writes the platform rulebook.
5. **The export and the shared package** (replaces DEC-53dc2d item 6).
   - The rule list for CI is a published export, `docs/governance/rules/rulebook-export.json`: for each current version, the uid, code, version number, version id, status, title, content digest and enforcement rows (location, check target, proving test), plus the platform's manifest of the set.
   - The export is generated read-only from the platform through `bc_rulebook_reader` and committed by a reviewed bc-docs pull request. It is never authored.
   - The shared package `@barecount/rule-register` is generated from the export.
   - A GitHub runner never reads the platform database.
6. **The ADR audit checks citations** (amends DEC-623f8f's Rules-section line, as DEC-53dc2d set it). `scripts/docs-control/audit_adrs.py` gains a citation check. It fails when an ADR cites a uid that is not in the export, cites a withdrawn version as in force, or shows a title that differs from the export. It fails at once on an empty or unparsable export (DEC-53dc2d item 7). `RULES-<6hex>.json` files are not written.
   - A second check, the enforcer-target check, fails when an enforcement row of the export names a target absent at origin/main of its repository (RL-64). A none-yet entry whose task is closed is flagged by DevHub's rule gaps check, because a GitHub runner reads neither the platform database nor DevHub.
7. **What stays of DEC-53dc2d.** Items 3 (six enforcement locations), 4 (state derived from refusal tests, never authored), 7 (each repository adopts at its own pace), 8 (contradicted rules are not loaded) and 9 (publishing) stand. Rules R2 to R5 stand.
8. **The platform never consults the rulebook to decide.** The platform cites rule uids in its Evidence. No evaluation, run, proof or governed act reads the rulebook to choose what to do. In the bc-core platform runtime, only the rulebook write route reads the rulebook tables. The read-only DevHub mirror and the published export (Decision 5) may read them through `bc_rulebook_reader`; they decide nothing.
9. **The Glossary is the entry point for status words** (amends DEC-c897cd).
   - The Glossary, locked in the platform rulebook (`rulebook.term`, `rulebook.term_version`, `rulebook.term_version_usage`), is the entry point for status words. A new status word enters the Glossary first.
   - `docs/reference/vocabulary.md` stays the authority for each status word until that word is locked in the Glossary. After that, the page is a reference that points to the Glossary.
   - The Glossary's prohibited forms are scanned by RL-103; context-dependent forms are flagged for a reviewer.
10. **Chain status reads ready, out of date, blocked or not checked.**
    - **Ready:** every check passes; the metric contract version runs and can be certified.
    - **Out of date:** a newer concept or input metric version exists; the version still runs on its pins, and no new certification uses it (RL-19 (RUL-95dc6b), RL-33 (RUL-3f51aa)).
    - **Blocked:** a binding does not resolve or a concept is withdrawn; the version is not certified.
    - **Not checked:** no current verdict exists; it is treated as not ready.

    Text, rules and stored values use these words. A screen may show a colour. In the ADRs this record amends, "green", "amber" and "red" as a chain-status verdict read "ready", "out of date" and "blocked". The stored codes change by a bc-db migration (TSK-5d616e).
11. **Foundation counts and states are generated, not typed.** Foundation states the lifecycle states, the six contract kinds and the object counts in sections generated from the live state machine and schema. bc-docs CI fails when a generated section differs from its source.

## Rules

- **R1 (RL-128, RUL-1aad88).** Each platform rule has exactly one authoritative copy of its text, in the platform rulebook. An ADR cites a rule by its uid, and the ADR audit refuses a citation that the published rulebook export does not hold.
- **R2 (RL-129, RUL-5135a8).** The platform cites rule uids in its evidence and never reads the rulebook to decide what to do. In the bc-core platform runtime, only the rulebook write route reads the rulebook tables. The read-only DevHub mirror and the published rulebook export may read them through `bc_rulebook_reader`.
- **R3 (RL-130, RUL-138d4e).** A platform rule or Glossary term is locked only by the governed rulebook act. The act cites its deciding ADR and the owner's grant, recorded on the bc-exchange desk. No DevHub screen or tool writes the platform rulebook. Before each act, a check independent of the caller confirms the grant on the desk by its grant id and text hash. After each act, the auditor reads the rulebook and compares it with the granted set. The route's checks of the text hash, the manifest quote and the act kind do not prove that the desk recorded the grant.
- **R4 (RL-131, RUL-3123e8).** Chain status reads ready, out of date, blocked or not checked. A colour is never the stored or written verdict, and not checked is never read as ready.
- **R5 (RL-61, RUL-6a041f).** Foundation states the lifecycle states, the six contract kinds and the object counts in sections generated from the live state machine and schema. bc-docs CI fails when a generated section differs from its source.

R1 to R4 are drafted in DevHub as RL-128 to RL-131 (the owner's ruling on the ADR package questions, item 4, 2026-11-30) and cited here in their round-3 text (barecount-devhub `artifacts/chief/rulebook-auditor-review-2026-11-30/round3-rules.json`). If this record is decided before the first load, they join the first load (proposal section 6, point 3).

## What changes in each ADR this record amends

| ADR | Status | What changes | What stays |
|---|---|---|---|
| DEC-53dc2d | decided | Items 1, 2, 5 and 6 are replaced by Decisions 1 to 5. R1 reads as this record's R1. R6 reads: no DevHub route or tool writes the platform rulebook, a rung or a baseline. | Items 3, 4, 7, 8 and 9; R2 to R5. |
| DEC-623f8f | decided | The line DEC-53dc2d added ("ADRs that state rules carry a `## Rules` section, and the audit checks it against the rules files") reads: the audit checks each cited rule uid against the published rulebook export. | The eight hygiene rules. |
| DEC-c897cd | decided | Decision 1: the Glossary, locked in the platform rulebook, is the entry point for status words; `vocabulary.md` governs a word only until that word is locked. | The first slice's words and the operator's answers on that page. |
| DEC-1e55d3 | decided | "per-active-MCV green/amber/red" reads ready, out of date, blocked. | The audit design. |
| DEC-6e951e | decided | Each chain-status verdict named green, amber or red reads ready, out of date or blocked. | The currency semantics and the fail-closed gate. |
| DEC-92f709 | decided | "`mcv_chain_status` is green" reads "chain status is ready". | The deterministic-gate-primary regime. |
| DEC-b01ed4 | decided | "Green" and "red" as a chain-status verdict read "ready" and "blocked", in the title and the text. | The shared evaluability decision. |
| DEC-e1241a | implemented | "241 green chain statuses go red" reads "241 ready chain statuses go blocked". | Every decision. |

Each amended ADR carries a short notice under its title pointing here. Historical text is not rewritten; the notice states how to read it. This record is decided (grant 721, 2026-12-01) and governs the parts it amends.

## Foundation

No Foundation statement changes in this landing. R5 makes the counts in Foundation generated sections; the first generated section and its CI check are their own landing.

## Foundation gate (DEC-79b62f)

Governance procedure and vocabulary, not platform semantics: no Foundation statement changes. R2 keeps the rulebook out of every evaluation, so Invariants I and V are untouched.

## Boundary

This record authorizes no code change, CI change, schema change, migration, live apply, package publish or npm dependency. It does not load any rule. This record's status change needs the owner's recorded grant.

*Status reconciled 2026-12-03 (DEC-623f8f Amendment 1): in_progress — bc-db 0102 rulebook applied; export in bc-docs; vocabulary cites chain-status words. Left: ADR citation by RUL uid across all ADRs; glossary entry point.*

## Rule uids

The rules this record names by code, with their uids.

| Code | Uid | State |
|---|---|---|
| RL-64 | RUL-43b1ee | listed |
| RL-103 | RUL-824c8b | listed |
| RL-118 | RUL-650b74 | withdrawn |
| RL-119 | RUL-570652 | withdrawn |
| RL-120 | RUL-3d0d67 | withdrawn |
| RL-121 | RUL-27abe7 | withdrawn |
