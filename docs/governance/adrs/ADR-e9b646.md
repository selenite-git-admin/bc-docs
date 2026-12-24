---
uid: DEC-e9b646
title: "Read runs are defined by the Reader and the Connection; one observation coupling; business value lists come from master lists"
description: "The owner's rulings of 2026-11-30: the definition of a read run comes only from the Reader (defaults) and the Connection (tenant values), never from a contract, a code constant, a setting or an environment variable (RL-123, with RL-106 merged); an observation contract is coupled to a Reader only through runtime.reader_observation_binding (RL-46); a list of business values comes only from its governed master, while internal mechanism codes may stay CHECK lists (RL-124). Records RL-43 under DEC-28741f and amends the source contract scope lines of DEC-36d78f, DEC-90faff and DEC-0e3c64. Amends DEC-cafc1b, DEC-136a23, DEC-1edaaa and DEC-f0c0f7. Proposed."
status: in_progress
date: 2026-11-30T16:05:00.000Z
project: bc-docs
domain: readers
subdomain: readers/run-definition
focus: run definition, observation coupling, master lists
amends: DEC-cafc1b, DEC-136a23, DEC-1edaaa, DEC-f0c0f7, DEC-36d78f, DEC-90faff, DEC-0e3c64
related_adrs: [DEC-28741f, DEC-17112b, DEC-5fd322, DEC-b53011, DEC-3d5070, DEC-1918d0, DEC-388129, DEC-ee6018, DEC-79b62f]
---

# Read runs are defined by the Reader and the Connection; one observation coupling; business value lists come from master lists

*Recorded in DevHub as D711. Part of the rulebook ADR package of 2026-11-30 (with DEC-3d5070, DEC-fea2a6, DEC-07fcff, DEC-56d140, DEC-3d8726 and DEC-24e06e, and FND-ERR-016). The owner's rulings are in barecount-devhub `artifacts/operator-review/DECISIONS-workflow-review.md` (branch `claude/operator-review-content`), entries "Run definitions: RL-123 agreed", "Batch C approved" (RL-43 and RL-46), "Shortlist inspection continued" and "Shortlist inspection completed" (RL-124, "Yes, that split"). The rule texts are frozen at barecount-devhub commit `7d936a08` (`artifacts/chief/rulebook-auditor-review-2026-11-30/batch-A.json` and `batch-C.json`).*

## Context

**Read runs.** DEC-cafc1b (implemented) puts the schedule, retry policy, backfill and failure policy on the Reader, in one JSONB column, and puts the circuit breaker on the flavor. The served code does not follow it (Chief read, bc-core `99fd52cf`, 2026-11-30):
- the schedule is hard-coded (`src/boundary/runtime-scheduler.service.ts:60` `@Cron('0 2 * * *')`, `:81` `@Cron('0 3 * * 0')`);
- the tenant, Readers and legal entities come from environment variables (`BC_SCHEDULE_TENANT`, `BC_SCHEDULE_READER_ID`, `BC_SCHEDULE_ADMISSION_READERS`, `BC_SCHEDULE_READER_BY_SUBFUNCTION`, `BC_SCHEDULE_LEGAL_ENTITY`, `BC_SCHEDULER_ENABLED`);
- no scheduling code reads `runtime.reader.operational_config_json` or `runtime.connection.operational_config_json`, and all 8 non-archived Readers hold an empty value;
- 25 canonical contract versions carry a cron in their temporal gate, which the grammar's disallowed list already excludes ("schedule-specific parameters"; DEC-b53011 Decision 6 left the home open).

The design chapters place the run definition on the Reader (`reader-creation.md:61`) and the allowed time windows and rate limits on the Connection (`connectors-and-readers.md:203`, `:218`).

**Observation coupling.** Two coupling places exist live: `contract.observation_contract.reader_id` and `runtime.reader_observation_binding` (reader, flavor, source entity). Only the second is used: `reader_id` is null in all 17 observation contracts, and the binding table holds 21 rows (2026-11-30). DEC-136a23 (decided) says the observation contract "remains coupled to reader (reader_id FK)". DEC-17112b (decided) introduced the per-entity binding table. DEC-1edaaa (implemented) says one observation contract per system per Reader.

**Source contract scope (RL-43).** DEC-28741f (implemented) puts the full source schema in the source contract and the field selection per flavor in the observation contract. Foundation agrees: a Source Contract declares the field inventory, and Observation Contracts reference it "for field selection" (`the-contract-grammar.md`, Source Contract). Three implemented records still say the opposite: DEC-36d78f §5 ("Source Contract scope narrowed" to projected fields), DEC-90faff (step 5, "Create Source Contract (Business-Scoped Projection)") and DEC-0e3c64 ("Source Contract — expected schema of projected fields").

**Lists.** DEC-f0c0f7 (implemented) requires frontend dropdowns to read master data, with the escape comment `qa-approved: static-enum`. Its checker lived in the archived bc-qa repository, and the shared ESLint config has no such rule. The rule covers frontends only. Business-value lists also exist as backend switches and database CHECK lists, for example `mcf.mcv_chain_status.verdict_code`.

## Decision

1. **A read run is defined by its Reader and its Connection only.**
   - The Reader declares the default definition: the schedule (time and frequency), the retry policy, the circuit breaker, rejection and error handling, and alerts.
   - The Connection may change any of these values for its tenant. The Connection also declares what only a tenant has, such as allowed time windows (off-peak hours) and rate limits. A run outside an allowed window is held.
   - No contract, code constant, setting or environment variable supplies any of these values. No contract of the six kinds carries a schedule, a cron or a run time zone (RL-106, merged). A canonical contract declares only the concept that places a record in time and when a period is ready to evaluate.
   - The period a run evaluates is not part of the run definition. It is a declared run parameter (DEC-3d5070 Decision 2).
2. **The run definition is held in columns.** Under DEC-1918d0 rule 1 (no JSONB for queryable data), the Reader and Connection fields are columns, not `operational_config_json`. That is a database change under the owner's database yes. This amends DEC-cafc1b's single JSONB column and its per-flavor circuit breaker.
3. **One coupling place.** An observation contract is coupled to a Reader in one place only: `runtime.reader_observation_binding`. Each source entity that a Reader flavor reads is bound to one observation contract version by one active row (DEC-17112b). `contract.observation_contract.reader_id` is not a coupling place; it is retired and not written.
4. **The grain of an observation contract.** An observation contract belongs to one source and one Reader flavor. It owns the source tables it reads from that source, the joins between them and the translation of each source field and code into a concept (DEC-b53011 R2). This amends DEC-1edaaa ("one observation contract per system per Reader") to the flavor grain.
5. **Source contract scope (RL-43).** DEC-28741f is the in-force record: the source contract holds the full source schema, and the observation contract selects fields per Reader flavor. The narrower scope lines of DEC-36d78f §5, DEC-90faff step 5 and DEC-0e3c64 are amended to read as DEC-28741f.
6. **A list of business values comes only from its master list.**
   - Code, screens and configuration never carry their own list of business values, such as statuses, types, codes or units.
   - They read the list from its governed master: a master table, or the canonical values of a business concept.
   - At run time they read the copy pinned in the contract (DEC-3d5070 R1).
   - An internal mechanism code that no user and no contract sees, such as an act kind, may stay as a database CHECK list.

   This widens DEC-f0c0f7 from frontend dropdowns to code, screens and configuration in every repository.

## Rules

- **R1 (RL-123, RUL-25d33f).** The definition of a read run comes only from the Reader and the Connection. The Reader declares the default: the schedule (time and frequency), the retry policy, the circuit breaker, rejection and error handling, and alerts. The Connection may change any of these values for its tenant, and declares what only a tenant has, such as allowed time windows (off-peak hours) and rate limits. No contract, code constant, setting or environment variable supplies any of them.
- **R2 (RL-46, RUL-b6430c).** An observation contract is coupled to a Reader only through `runtime.reader_observation_binding`. The column `contract.observation_contract.reader_id` holds no coupling and stays empty. A Reader flavor has at most one active binding per source entity and environment. An observation contract belongs to one source and one Reader flavor.
- **R3 (RL-124, RUL-5ee60a).** Code, screens and configuration never carry their own list of business values, such as statuses, types, codes or units. They read the list from its governed master: a master table, or the canonical values of a business concept. At run time they read the copy pinned in the contract (RL-110 (RUL-b88e53)). An internal mechanism code that no user and no contract sees, such as an act kind, may stay as a database CHECK list.

RL-43 (RUL-585be6) is not restated: its decision is DEC-28741f, and Decision 5 makes DEC-28741f the one in-force record on that point.

## What changes in each ADR this record amends

| ADR | Status | What changes | What stays |
|---|---|---|---|
| DEC-cafc1b | implemented | The Connection may change the Reader's values for its tenant and declares windows and rate limits. The circuit breaker is a Reader default, not per flavor. The fields are columns, not one JSONB column. | The schedule is the Reader's business cadence; extraction config and watermarks stay per flavor. |
| DEC-136a23 | decided | "Observation Contract remains coupled to reader (reader_id FK)" reads: coupled through `runtime.reader_observation_binding` only. | Observation contracts stay Reader-scoped; `field_affinity` stays the soft sharing layer. |
| DEC-1edaaa | implemented | "One observation contract per system per Reader" reads: per source and Reader flavor (Decision 4). | Source entity provenance on the field map. |
| DEC-f0c0f7 | implemented | The rule covers code, screens and configuration in every repository, not frontend dropdowns only; internal mechanism codes may stay CHECK lists. | The master data API as the source of lists; the escape comment for UI-only values. |
| DEC-36d78f | implemented | §5 "Source Contract scope narrowed" is withdrawn; the source contract holds the full source schema (DEC-28741f). | Selective observation and standard field naming in the observation contract. |
| DEC-90faff | implemented | Step 5 "Create Source Contract (Business-Scoped Projection)" reads: reference the platform source contract (DEC-28741f). | The top-down creation order. |
| DEC-0e3c64 | implemented | "Source Contract: expected schema of projected fields" reads: the full source schema (DEC-28741f). | The observation contract as part of the canonical chain. |

Each amended ADR carries a short notice under its title pointing here. This record is decided (grant 721, 2026-12-01) and governs the parts it amends.

## Foundation

No Foundation statement changes. Foundation's Source Contract section already matches Decision 5. The grammar already disallows schedule parameters in a canonical contract body, which Decision 1 restates.

## Foundation gate (DEC-79b62f)

1. **Location.** C (the binding of a Reader to its observation contracts and the Connection's tenant values) and A (the Reader, the admission side).
2. **Not upper.** No contract may carry a schedule; the source cannot declare when it is read.
3. **Not lower.** A code constant or an environment variable (D) is the compensation this record removes.
4. **Design act.** The declarations are named: the Reader's defaults, the Connection's tenant values, the one coupling row and the master list.

## Boundary

This record authorizes no code change, schema change, migration, contract act or live apply. Moving the cron out of the 25 canonical contract versions is a task under its own gates. This record's status change needs the owner's recorded grant.

*Status reconciled 2026-12-24 (DEC-623f8f Amendment 1): in_progress. bc-db 0211 is applied (RL-46). RL-123 and RL-124 read not yet enforced. Read at bc-core f754bf41 and bc-db 337f5de8, with the migration ledger and the rulebook read on 2026-12-24.*
