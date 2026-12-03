---
uid: DEC-07fcff
title: "Governed writes: state rules in the database, locked read-then-write, read-only dry runs, idempotent acts, known tenant keys"
description: "The owner-agreed rules of 2026-11-30 on governed writes: the unit, data type and representation term of a business concept never change in place (RL-28); platform routes refuse unknown tenant keys (RL-50); state rules on governed tables are enforced in the database (RL-54); a read-then-write runs in one locked transaction (RL-55); dry runs are read-only and governed writes are idempotent (RL-56); panels refuse an unchanged candidate after a semantic park (RL-60). Proposed."
status: in_progress
date: 2026-11-30T16:05:00.000Z
project: bc-docs
domain: database
subdomain: database/governed-writes
focus: write integrity and refusal mechanics
related_adrs: [DEC-02f5a9, DEC-46ff0a, DEC-26b6e2, DEC-1918d0, DEC-f0e78e, DEC-5ea578, DEC-afedb9, DEC-ffee4e, DEC-09f86b, DEC-79b62f]
---

# Governed writes: state rules in the database, locked read-then-write, read-only dry runs, idempotent acts, known tenant keys

*Recorded in DevHub as D710. Part of the rulebook ADR package of 2026-11-30 (with DEC-3d5070, DEC-fea2a6, DEC-e9b646, DEC-56d140, DEC-3d8726 and DEC-24e06e, and FND-ERR-016). The owner's rulings are in barecount-devhub `artifacts/operator-review/DECISIONS-workflow-review.md` (branch `claude/operator-review-content`), entries "Decision batches approved" (priorities, RL-60 to P3), "Batch C approved" (RL-28) and "All remaining drafts agreed". The rule texts are frozen at barecount-devhub commit `7d936a08` (`artifacts/chief/rulebook-auditor-review-2026-11-30/batch-C.json`).*

## Context

Six agreed rules state how a governed write is made safe. Each has a partial precedent and no decided ADR line.

- **RL-28.** The trigger `trg_business_concept_meaning_immutable` refuses an UPDATE of `unit`, `data_type` and `representation_term` on `concept_registry.business_concept`, with the message that a meaning change mints a new `concept_id`. It cites DEC-02f5a9 §3. DEC-02f5a9 itself leaves "the precise versioning unit" undecided. The owner ruled (batch C): a change of unit, data type or representation term makes a new business concept, not a new concept version.
- **RL-50.** `POST /support/tickets` (`src/support/support.controller.ts`, `@PlatformOnly`) stores a tenant key with no lookup (`support.service.ts:30`, served bc-core `99fd52cf`; NC-5c20fc). DEC-f0e78e separates platform and tenant authority. It does not require a lookup of the key.
- **RL-54.** ADR-ERR-001 Amendment 1 records a route that wrote `mcf.metric_contract_version.governance_state_code` without the transition guard. A guard held only in a service can be missed by the next route.
- **RL-55.** bc-db restore proofs carry two-session vectors for several migrations (platform-0047, platform-0080, platform-0099). The coverage of every read-then-write in bc-core is not known.
- **RL-56.** A dry run whose callee opened its own transaction wrote rows (SES-1a6130). DEC-5ea578 makes the metric evaluation act idempotent within a run; no ADR states the rule for every governed write.
- **RL-60.** The metric authoring panel refuses a re-run of the same intake after a semantic park (`src/registry/mcf/panel-retry-eligibility.ts`). It compares intakes, not candidate bytes. No re-run refusal was found for the Business Concept Registry panel.

## Decision

1. **Concept meaning never changes in place.** The unit, data type and representation term of a business concept are never edited in place. A change to any of them is recorded as a new business concept. The earlier record stays unchanged. This settles the versioning unit that DEC-02f5a9 left open, for these three properties.
2. **Platform routes refuse unknown tenant keys.** Every platform route that takes a tenant key looks the key up in `tenant.tenants` and refuses an unknown key. A stored tenant key carries a foreign key to `tenant.tenants`.
3. **State rules live in the database.** A state rule on a governed table is enforced in the database: a trigger or a CHECK in a bc-db migration. Where the rule can live only in bc-core, a CI gate lists every route that writes the table, and the gate fails when a writer lacks the guard.
4. **A read-then-write runs in one locked transaction.** A governed write that depends on a read checks and writes in one transaction, under a row lock or a database constraint. Each such write has a two-session race test.
5. **Dry runs are read-only; governed writes are idempotent.** Every dry run runs with no write capability: its whole call graph shares one read-only transaction or uses a credential that cannot write. Every governed write is idempotent on an act id bound to its action and its request. A retry returns only a committed final receipt. A retry after a refusal that was not final checks the changed data again (RL-56, as revised after auditor round 1 on gen-7a32b2).
6. **Panels refuse an unchanged candidate after a semantic park.** The Business Concept Registry panel and the metric authoring panel refuse to run a candidate again after a semantic park, unless the bytes of the candidate changed. The check compares a content hash of the candidate with the last parked run.

## Rules

- **R1 (RL-28, RUL-988b4a).** The unit, data type and representation term of a business concept are never edited in place. A change to any of them is recorded as a new business concept, with a new concept id, and the earlier business concept stays unchanged.
- **R2 (RL-50, RUL-598ce4).** Every platform route that takes a tenant key looks the key up in tenant.tenants and refuses an unknown key.
- **R3 (RL-54, RUL-2a0a41).** A state rule on a governed table is enforced in the database. Where the rule can live only in bc-core, a CI gate lists every route that writes the table. The gate fails when a writer lacks the guard.
- **R4 (RL-55, RUL-397cbb).** A governed write that depends on a read checks and writes in one transaction, under a row lock or a database constraint. Each such write has a two-session race test.
- **R5 (RL-56, RUL-78c5f2).** Every dry run runs with no write capability: its whole call graph shares one read-only transaction or uses a credential that cannot write. Every governed write is idempotent on an act id bound to its action and its request. A retry returns only a committed final receipt. A retry after a refusal that was not final checks the changed data again.
- **R6 (RL-60, RUL-c0d132).** The Business Concept Registry panel and the metric authoring panel refuse to run a candidate again after a semantic park, unless the candidate's bytes changed.

## Consequences

- R1 is enforced live by the trigger. Its register entry cites this record instead of DEC-02f5a9 §3.
- R2 adds a foreign key where a tenant key is stored; that is a bc-db migration under the owner's database yes. After tenant removal, a platform with no tenants refuses every tenant key (DEC-afedb9 R15).
- R3, R4 and R5 start with a shrink-only baseline of known breaches. The route-to-table writer gate builds on bc-core `routes.snapshot.json`.
- R6 changes the metric panel's comparison from intakes to candidate bytes, and adds the refusal to the Business Concept Registry panel.

## Foundation

No Foundation statement changes. R1 applies Invariant I and Invariant III to concept meaning. R3, R4 and R5 apply Invariant III and Invariant VI: state is never rewritten, and an act records its own result once. R2 applies Invariant IV: a tenant reference names a record that exists.

## Foundation gate (DEC-79b62f)

1. **Location.** E (storage: triggers, constraints, locks and act ids), with A for R2 (the route is the admission point of the key).
2. **Not upper.** No contract declares a write mechanism; the rule is about how a governed write is made, not what it means.
3. **Not lower.** A detector after the write (F) is a net, not a fix.
4. **Execution act.** The declarations exist; these rules make every write honour them.

## Boundary

This record authorizes no code change, schema change, migration or live apply. Each database change named here needs the owner's database yes. This record's status change needs the owner's recorded grant.

*Status reconciled 2026-12-03 (DEC-623f8f Amendment 1): in_progress — bc-db 0127 state legality, 0105 override refused applied; 5 rules loaded. Left: locked read-then-write, unknown tenant keys refusal.*
