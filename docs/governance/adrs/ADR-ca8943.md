---
uid: DEC-ca8943
title: "The metric directory is refactored in place and every member version passes a deterministic definitional entry gate (G1–G5) before it can be realized or certified"
description: "Refactor the metric directory in place (no rebuild; append-only history preserved). A deterministic, definitional entry gate (declarations resolve; structured declarations agree with the contract, and generated text matches the generator exactly; concepts closed; definitional bindability to the canonical layer; structured completeness; prose judgement stays with the panel) runs at member-version creation and again at intake, realization and certification. Corrections are successor member versions; the generator names only declared bases. Plane-clean: the platform defines/certifies/releases and never needs a produced value. Template-derived certification is a separate later ADR."
status: in_progress
date: 2026-10-03T14:30:22.219Z
project: bc-core
domain: metrics
subdomain: metric-directory/entry-gate
focus: governance
---

# The metric directory is refactored in place and every member version passes a deterministic definitional entry gate (G1–G5) before it can be realized or certified

> **Amendment (decided 2026-12-10).** DEC-e8c6ed amends D3, second bullet: a Metric Directory member is certified only while the chain status of its metric contract version is not blocked. DEC-e8c6ed was decided under grant 907, grant id `2026-12-10T12-23-07-109Z-e79e7450`, text sha256 `e79e7450` (part B, items 1 and 6).

## Summary

The directory model is sound and append-only. What fails is content (a generator template naming undeclared date bases) and the absence of any deterministic check that a definition's structured declarations match its contract and can bind. Moving that structured check to the declaration boundary (location A/B) stops mechanically detectable defects before certification. Judging whether written prose faithfully and unambiguously expresses those declarations remains the certification panel's job (D2). Invariants I, III, IV and VI.

## Status and authority

- **Decided** on the operator's recorded grant `2026-10-03T14-45-43-956Z-46989791` (desk request 202), text sha256 `46989791cd1a1976b52eec9dc5bd0d13727ab107fb168c028a87f345da4fac78`. It approves this ADR as written at commit `856322bb1a654ab69e3d06d041d227dc9ebdd39c` (ADR sha256 `ed7e8a92d9736eaec4b367cdd2bf65d4aca7322dc08761d19bad9a49b6fb1747`), which Codex accepted with a boundary on gen-f0755f-02. The grant also authorizes rewording the Summary and the Invariant I sentence to the same narrower claim as D2 in this commit, as Codex asked. Those are the only changes besides this status and authority text.
- **Build contract, from Codex's boundary, for the implementation unit:** the structured `unfiltered`, date-basis and currency declarations each get a defined field and a validator, and the gate fails closed when one is missing or malformed. It never infers them from empty prose or an empty filter list. The `anchor_field` projection (TSK-694aba) lands before G2's shared statement or any anchored package is relied on.
- **The proposal:** barecount-devhub PR 245, `artifacts/architect/clean-directory-2026-10-03/PROPOSAL-clean-prechecked-directory.md` @083ebf78. Measurements: Metric's barecount-devhub `artifacts/metric-audit/calibration-reframe/SEED-UNIVERSE-BKM-MEASUREMENT-2026-10-03.md` @62ae8e38 and `TSK-41ee58-DATE-BASIS-FIDELITY-ENUMERATION-2026-10-03.md` @1df2bb28.
- **Relation to other ADRs.** It extends DEC-b5c7ff (D506, the directory model) without superseding it. It builds on DEC-fa9424 (realization), DEC-85fd8d (rejection), DEC-4c8bee (the definition-completeness criterion), DEC-26f75a (the period_aggregate anchor_field) and DEC-a6cdae (contract-layer readiness).
- **Authors:** Architect, with Metric (directory meaning) and DB (schema). Tasks TSK-c940ca and TSK-7082ae.

## Context

Read at bc-core `origin/main`, bc-db `origin/main` and the live platform database, read-only, on 2026-10-03.

- **The directory model is append-only and versioned.** `fn_reject_mutation` covers member_version and realization_event; head guards require successors to cite their head (bc-db baseline `:2983-3258`, `:14186-14292`).
- **A definition is versioned per member version** (`member_version.definition_text`), and realization is an audited event (DEC-fa9424 D4).
- **No act creates a successor member version.** `POST members/:uid/version` authors only a missing v1, although the schema and the head guard support successors.
- **Nothing can record a pre-check result.**
- **The directory's definition generator writes `period_aggregate by ${taTerm}`** (the member's date-anchor concept) while emitting an anchorless `fiscal_period` gate (`metric-directory.service.ts:332-337`).
  - Of 67 generated definitions naming a date basis, 45 name a basis their contract does not declare. Eleven of those are on active metrics.
  - Four of the eleven are supplier-invoice counts whose wording is the only defect.
  - Seven sit on grains with no canonical contract. They are **unbindable definitions** that were certified without a bindability check.
- **The PE-MC evaluator has no reference to the definition text,** and the read-only survey found no other deterministic check comparing a definition to its contract. The certification panel is the only place this is judged today.
- **The ~900 entrants are mostly compositions** (about 770, built through the existing derived template), about 200 base measures, about 118–123 novel authorings, and about 9–10 concept gaps (Metric's measurement).

## Decision

**D1. Refactor in place; never discard.** The directory model stays. Every existing member, member version and realization is preserved (Invariants III and VI).
- A corrected definition is a **new member version** that cites its head, through a successor-version act to be built. The schema and head guard already support it.
- A definition that will not be built is rejected under DEC-85fd8d once migration 0035 is applied.
- A realization to a defective metric version is never rewritten. The corrected path supersedes it through MCF and asserts a new realization.

**D2. The entry gate: definitional, source-agnostic, and only what is mechanically decidable** (revised in Codex round 1). One pure evaluator decides five checks from **structured declarations** and the canonical layer alone. It does **not** judge free prose. Whether hand-written definition text faithfully and unambiguously expresses its declarations is a judgement, and it stays with the certification panel (DEC-c48b0f item 4; DEC-4c8bee point 3). The gate may attach **advisory** text flags (for example, a named date term matching no declared basis), but an advisory flag never refuses entry.

| Check | Refuses |
|---|---|
| **G1 Declarations resolve** | An unknown or inactive grain entity version, measure concept, anchor concept or gate shape |
| **G2 Declarations agree with the contract** | **Generated member:** definition text ≠ the fixed generator's output for its declarations (an exact, deterministic comparison). **Any member:** a **structured** declared date basis (the member's temporal intent) that is neither the gate's declared `anchor_field` (DEC-26f75a) nor, when no anchor is declared, the grain canonical contract's `posting_date_field` concept; or a structured currency declaration that needs conversion (DEC-7bccf6, DEC-f4b2b0). The statements come from the same derivation as the panel's `declared_semantics` exhibit. Prose is not parsed for a verdict, only for advisory flags. |
| **G3 Concepts closed** | Any referenced concept missing or inactive in the concept registry |
| **G4 Definitional bindability** | A grain with no active canonical contract in the platform canonical layer; an anchor, filter or required currency field not declared in that contract's resolved schema (DEC-a6cdae contract-layer readiness) |
| **G5 Declarations complete** | A member version missing a **structured** declaration of the measure (concept), the population (grain), the boundaries (declared filters, or an explicit unfiltered declaration) or the temporal basis (gate shape and basis). This is the structured part of DEC-4c8bee point 3's criterion. **Whether the prose is ambiguous is judged by the panel, not by the gate.** |

**D3. Plane boundary.** The platform defines, certifies and releases, and never produces a value. Tenants produce and report.
- No gate check uses a tenant evaluation outcome, data readiness or chain-status colour.
- Certification never requires a produced value.
- Validation against a source is evaluation-plane evidence, after release.

**D4. Where the gate runs.** At member-version creation, and again at intake, at materialization, at realization (beside `fn_realization_event_guard`) and before certification. Realization and bindability are separate properties: the seven unbindable definitions show that a member can be realized to an unbindable metric version. A member version that fails is recorded as **not entry-ready**, with reasons, and is never silently fixed.

**D4a. A result is bound to exactly what was checked** (revised in Codex round 1). Each gate result records the member version's content hash, the evaluator version, the canonical contract version, and, where applicable, the metric version and its package digest checked at that D4 point. A PASS is valid only for those exact inputs. Any change to them requires a new evaluation, so an old PASS can never be replayed onto changed content (Invariants IV and V).

**D5. The record.** An append-only result per member version and evaluator version, with per-check rows (check code, outcome, reason). These are rows, not JSON (DEC-1918d0). They are a bc-db migration, presented with its DBCP for the operator's database yes before any build writes.

**D6. The generator** names only a declared basis: the gate's `anchor_field` when the intended anchor is a field of the grain canonical contract (DEC-26f75a); otherwise the contract's posting-date concept, or "per fiscal period". It never authors a fiscal-period aggregate on a grain without an active canonical contract; it flags it as blocked on that contract instead.

**D7. Migration.**
1. A read-only census of every current member version through the gate.
2. The generator fix.
3. Successor member versions for definitions that fail.
4. Audit-pending metric versions corrected before any certification.
5. Active failures superseded and re-certified when certification resumes.
6. Unbindable definitions: a canonical contract added for the grain, or the definition withdrawn. Not producing values for a tenant is not, by itself, grounds.

**D8. Out of scope.** Template-derived certification (certify a template's meaning once, then emit a per-instance record by a deterministic generation check) is a separate, later ADR. Inheriting a certification is not Foundation-viable (Invariant VI).

## Foundation gate

- **Repair location: A/B, the declaration boundary.** Definitions are checked against their declared contract when they enter. Correcting them in the panel or a read model (D–F) would be compensation. This is a design act (DEC-c48b0f item 5): the missing declaration is the entry standard itself.
- **Invariant I.** Each definition's structured declarations are checked once per exact input set, at the boundary, by a deterministic evaluator (D4a). The meaning of its written prose is judged by the certification panel, not by the gate.
- **Invariant III.** Corrections are successors; nothing is edited or deleted.
- **Invariant IV.** G2 and G4 make each definition's date basis, concepts and canonical contract explicit and resolvable.
- **Invariant VI.** Each gate result is an emitted, append-only record.

## Consequences and order

1. Census (read-only) and the B/K/M measurement. The measurement is done.
2. The generator fix (TSK-41ee58) and the `declared_semantics` derivation (move 1), which G2 reuses.
3. The gate evaluator, plus the DBCP for its result tables (the operator's database yes).
4. The successor-version act, then migration.
5. ~900 intake through the gate.

This runs in parallel with the certification-reliability track. Certification stays paused under DEC-b5978c.

## Review

- **Codex round 1** (gen-f0755f-01): CHANGES REQUIRED.
  - **Blocking:** the gate claimed to decide prose fidelity and completeness deterministically. It is narrowed to **structured declarations**; prose fidelity and ambiguity stay with the panel (DEC-c48b0f item 4, DEC-4c8bee point 3); prose yields advisory flags only. G2 and G5 are reworded accordingly.
  - **Added D4a:** each result is bound to the exact inputs it checked, so a PASS cannot be replayed.
  - **Implementation dependency noted:** the package projection must carry `anchor_field` (TSK-694aba) before G2's shared statement or any anchored package is relied on.

## Amendment 1 (2026-11-22, pending the operator's recorded approval): the metric life cycle in the Foundation

The original text above stays as decided and is not rewritten.

Approval: pending. A final commit replaces "2026-11-22, pending the operator's recorded approval" in this section's heading with the date of the operator's recorded grant, and this line with its AUTHORITY line (grant id, text sha256, method totp); it changes nothing else.

D3 is replaced: the platform defines and certifies; it never produces a value for a tenant; it evaluates on the demo plane, where a version is Demoed before it is certified; tenants produce and report. "Certification never requires a produced value" and "Validation against a source is evaluation-plane evidence, after release" no longer govern: a tenant checking its values against its own source is outside the platform's life cycle. In G5 and under Invariant I, "judged by the panel" and "judged by the certification panel" read "flagged by the certification panel".

*Status reconciled 2026-12-03 (DEC-623f8f Amendment 1): in_progress — entry gate in place: bc-db 0036 applied, metric_directory.member_precheck_* tables live. Left: D1 successor-version act and G1-G5 coverage not confirmed; directory reset to 1 member by 0079.*

## Amendment 2 (proposed 2026-12-17, pending the owner's recorded approval): the act that makes the checks records their results

The text above stays as decided and is not rewritten. The table below says which of its requirements this amendment replaces; every requirement it does not name stays.

**What changes.** The four precheck tables (`metric_directory.member_precheck_result`, `member_precheck_check`, `member_precheck_finding`, `member_precheck_input`) are removed. One smaller, append-only table takes their place, `metric_directory.member_check_result`: one row per check that an act made. The two go together, in one database change; there is no moment without either. The four tables hold no row and no act writes or reads them. Their input table names a canonical contract version, which a Metric Directory record may not do (RL-02, RUL-35fbb7); the new table names none: a creation row names the member version, a realization row the member version and the metric contract version, and nothing below them.

| Column of `member_check_result` | Says |
|---|---|
| `member_check_result_id` | The row |
| `member_version_uid`, `member_version_content_hash` | The exact member version judged: both together reference `member_version` |
| `realization_event_uid`, `metric_contract_version_uid` | Both empty for a check made when the member version was created. Otherwise the Metric Realization the check was made for and the exact metric contract version judged. Together with the member version they reference one event, so the row and the event can not disagree |
| `check_set_version_code` | The version of the check set, defined below |
| `check_code` | The check |
| `outcome_code` | `passed` or `not_applicable` |
| `checked_at` | When |

There is one row per act and check. No column is added to `member_version`, which already has more columns than DEC-1918d0 allows.

**Who can write it.** Only the two database functions that make the checks: the function that completes a member version when its transaction commits, and the function that records a Metric Realization (RL-18, RUL-f581a9). Each makes a check and writes its row from its own finding, in the same transaction as the record it judged. No login may insert into the table, and neither function takes a result, a check code or a check set version from its caller. A check that only application code makes gets no row. A row can not be changed or deleted.

**What an outcome means.** `passed`: the function made the check on those exact versions and found nothing to refuse. `not_applicable`: the check has no subject for this class of member version. There is no `failed` row, because a failed check refuses the act and nothing it would have judged comes to exist. A refused Metric Realization leaves its own refusal record, with the refusal named (RL-18, RUL-f581a9). The two tables stay two because a refusal belongs to the act and not to one check: some refusals are no check of the set (a member that is archived, a second operative realization), and a refusal must itself carry the actor and the authority, which a `passed` row finds on the record it judged. They never overlap: one act leaves either its record with `passed` rows, or a refusal. A refused creation is returned to the caller by name; no member version exists about which anything could be claimed.

**Check set `member-check-set-v1`.** This is its definition. It does not change; a check that is added or changed makes a new version, defined in this ADR by a further amendment.

| Act | `check_code` | Passed means |
|---|---|---|
| Creation | `declarations_resolve` (G1) | The grain entity and every entity input name the version of that entity that is active |
| Creation | `concepts_closed` (G3) | Every business concept that an input or a filter names is active, is not archived, and is named in its active version. `not_applicable` when the version names none |
| Creation | `declarations_complete` (G5) | A base member version has at least one direct input and no input metric, a derived one the reverse; role codes are unique; class and grain are those of its group version; the interpretation is declared; a declared population agrees with the declared filters |
| Realization | `contract_version_realizable` | The metric contract version is approved or active, is not corrected by a later version, and its metric contract is not archived |
| Realization | `placement_matches` | Both sides name the same function and subfunction |
| Realization | `grain_matches` | Both sides name the same grain entity |
| Realization | `grounded_parts_match` (RL-139, RUL-da80e1) | Every grounded part of the group version is filled by a pin of the metric contract version that names the same version of the entity or concept, and each filter carries the operator and the value that the member version declares |

**No result is claimed for rows that exist already.** Read on live on 2026-12-17: 3 rows in `member_version`, 0 in `realization_event`, 0 in each of the four precheck tables. The 3 member versions get no row. "No row" means "no check is recorded"; it never means "passed", and no reader may show it as passed. The database change reads the counts again and stops if a precheck table holds a row.

**What it replaces, requirement by requirement.**

| Requirement above | From this amendment on |
|---|---|
| D2, "one pure evaluator decides five checks" | Replaced. Each check is decided by the act that holds its subject: G1, G3 and G5 by the creation of the member version; the structured part of G2 and G4 by the certification and activation of the metric contract version, because both need its pinned canonical contract version (RL-03, RUL-133ad6; RL-04, RUL-3a3522). What each check refuses, and that prose is not judged by a check, stays |
| D4, the gate at member-version creation | Stays. Evidence: the three creation rows |
| D4, again at intake | Replaced. Intake creates the member version, so it is the same act and the same three rows |
| D4, again at materialization | Replaced. Materialization makes a draft metric contract version and changes no member version. Its own checks and their evidence are those of the metric contract. Nothing about the member version is claimed there |
| D4, again at realization | Replaced by the comparison of the two exact versions. Evidence: the four realization rows, or the refusal record |
| D4, again before certification | Replaced. Certification and activation judge the metric contract version through its pins; a blocked chain status refuses them (DEC-e8c6ed). Evidence: the stored eligibility result per check and the transition evidence. They make no statement about the member version |
| D4, last sentence ("recorded as not entry-ready") | Replaced. A member version that fails is refused and does not come to exist. It is never silently fixed |
| D4a, a result is bound to exactly what was checked | Stays, with the inputs that the new table names. No act reads an earlier `passed` as its own check |
| D5, the record | Replaced by the one table above, as rows and not JSON |
| "Foundation gate", Invariant VI: each gate result is an emitted, append-only record | Stays, met by the new table and the evidence named above |
| "Consequences and order", item 3 | Replaced: no separate evaluator and no set of result tables; one table, written by the two functions |

ADR-ERR-009 still says how G2 and G4 are read per member class and gate shape.

**Required, and not yet enforced (TSK-3dbc28).** Three required checks refuse nothing today: the comparison of a generated definition text with the generator's output (G2); the explicit declaration that a member version is unfiltered (G5); and the agreement of the declared date basis with the contract (G2), which is only shown to the certification panel. None of them is in `member-check-set-v1`, so no row claims them, and `declarations_complete` does not cover the second. This amendment relaxes none of them. Each enters a later version of the check set when an act refuses on it.

**Foundation gate for this amendment.** The repair location stays A/B. Invariant III: rows are only added. Invariant IV: each row names the exact versions judged. Invariant V: no stored result is replayed onto changed content. Invariant VI: the act that made the check emitted the result; it is not inferred from the existence of the record.
