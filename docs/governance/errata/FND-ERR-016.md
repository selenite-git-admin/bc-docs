---
id: FND-ERR-016
title: "Foundation sends a plain notice for a change that alters values without a change of meaning, lets a tenant record vary a contract, and returns one row per period"
status: closed
authority: authoritative
affected: The Contract Grammar (Common header, the tenant-variation sentence; Versioning and immutability on publish, the rows "Notice by kind of change" and "One answer per period"; Three-level governance, the Tenant Override row and the tenant-customization sentence); coordinated: docs/reference/vocabulary.md (entry "value-affecting change"), DEC-d5fb43 (amendment of 2026-11-22)
temporary_governance:
  - DEC-56d140 (decided 2026-12-01, grant 721; the owner's ruling of 2026-11-30, RL-125)
  - DEC-3d5070 (decided 2026-12-01, grant 721; the owner's ruling of 2026-11-30, RL-48)
  - DEC-fea2a6 (decided 2026-12-01, grant 721; the auditor's round-1 finding on RL-24, under the owner's Q3 ruling)
target_resolution: applied; the-contract-grammar.md is updated in the same landing as DEC-56d140, DEC-3d5070 and DEC-fea2a6, and this erratum closes when all three are decided
opened: 2026-11-30
---

# FND-ERR-016 — A plain notice for a value change, tenant variation, and one row per period

*Lands with DEC-56d140 (the owner's ruling of 2026-11-30, "critical for every value change"), DEC-3d5070 (the owner's rulings of 2026-11-30 on tenant overrides) and DEC-fea2a6 (the answer per key). FND-ERR-016 is the next free number after FND-ERR-015 (checked against bc-docs main `1831eb74`, the open pull requests and the remote branches, 2026-11-30).*

## Contradiction summary

The line numbers are at bc-docs main `1831eb74`.

| Affected statement | What it says | The correction |
|---|---|---|
| The Contract Grammar, Versioning and immutability on publish, row "Notice by kind of change" (line 385) | A change of meaning sends a critical notice. Any other change that alters values sends a plain notice. A wording-only change sends no notice. | Any change that alters a metric value sends each allowed recipient of each tenant using the metric a critical notice, and the changed metric is marked until each recipient acknowledges it. A change that alters no value sends no notice (DEC-56d140 R1). |
| The Contract Grammar, Common header (line 106) | Tenant-specific variation is expressed through a separate Contract Binding record. | A tenant selects contracts through a separate Contract Binding record, and that record never varies what a contract means (DEC-3d5070 R5). |
| The Contract Grammar, Versioning and immutability on publish, row "One answer per period" (line 396) | Every read returns, per period, the latest row that no later row replaces. | A canonical read returns, per business identity and period, the one row that no other row replaces. A metric read returns, per complete declared snapshot key (the period, the legal entity and every further declared dimension), the one snapshot that no other snapshot replaces (DEC-fea2a6 R5). Many invoices share a period, and two legal entities in one period hold two valid snapshots. |
| The Contract Grammar, Three-level governance, row "Tenant Override" (line 408) | A Contract Binding holds tenant-scoped extensions to a specific contract version. | The row becomes "Tenant selection": a Contract Binding selects which contracts a tenant uses and holds no override. No tenant override exists until an ADR defines an allowed override shape (DEC-3d5070 R5). |
| The Contract Grammar, Three-level governance (line 410) | Tenant customization occurs only at the Contract Binding layer. | A tenant's only choice is its selection at the Contract Binding layer; no tenant record changes what a contract means (DEC-3d5070 R5). |

The row "Tenants move by a recorded act" (line 384) is unchanged: the move happens at the moment of the notice.

The owner's rulings on tenant variation, 2026-11-30: after auditor round 1, "Agree all five as recommended", item 4 (tenant overrides are forbidden for now; the override slot is emptied and writes are refused, until a defined shape is needed); on the ADR package questions, "Yes, as recommended", item 2 (the Foundation sentence is amended to match, in the same erratum).

## Implementation behavior

Nothing is built. Live on 2026-11-30, `infrastructure.notification_log` holds 0 rows, no bc-core code at `99fd52cf` sends a contract-change notice, and no recipient permission exists. No tenant is moved by an automatic act today.

Tenant variation: live on 2026-11-30, `tenant.contract_binding` holds 17 rows, none with a non-empty `override_json`, and no database guard refuses an override. The refusal is a bc-db change under the owner's database yes (RL-48, to build).

One answer per key: served bc-core keeps one table per contract version and reads the newest version (`co-candidate-reader.ts`, line 114); at origin/main `386457fb`, `compositeOutput` (`metric-snapshot-target.ts`, line 68) declares the snapshot key `[period, legal_entity_id]` for a `canonical_id_v1` version. The one-table-per-kind store is the batch D engine change (RL-24).

## Temporary governance

Until DEC-56d140, DEC-3d5070 and DEC-fea2a6 are decided, the grammar text at bc-docs main governs, and a departure from it carries a Foundation-gate override (DEC-b7d985 R2). On landing, those records govern the statements they correct.

## Resolution state

Closed. The same landing replaces the five statements in `the-contract-grammar.md`, and DEC-56d140, DEC-3d5070 and DEC-fea2a6 are decided (grant 721, 2026-12-01).

## References

- DEC-56d140, DEC-3d5070, DEC-fea2a6, DEC-afedb9, DEC-b7d985
- FND-ERR-009 (rejected; the engine moves no tenant and sends no notice)
- Owner rulings: barecount-devhub `artifacts/operator-review/DECISIONS-workflow-review.md` (branch `claude/operator-review-content`), entries "Shortlist inspection completed", "Auditor round 1 on the rulebook" (item 4) and "ADR package questions" (item 2)
