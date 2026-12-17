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

## Amendment 2 (proposed 2026-12-17, pending the owner's recorded approval): the checks stay, and the act's own row records them

The text above stays as decided and is not rewritten. This amendment replaces D4a and D5, and the last sentence of D4.

**What changes.** The platform keeps no separate precheck result per member version. Instead, the row that an act writes names the version of the check set that the act applied: one value on `metric_directory.member_version` and one on `metric_directory.realization_event`. The act itself writes it, and no new table is made.

**The two go together.** The tables `metric_directory.member_precheck_result`, `member_precheck_check`, `member_precheck_finding` and `member_precheck_input` are removed only in the same database change that adds the two values. There is no moment without either record. Until that change is applied, the four tables stay. They hold no row today, and no act writes or reads them. Their input table names a canonical contract version, which a Metric Directory record may not do (RL-02).

**Rows that exist already.** Read on live on 2026-12-17 after release 2: 3 rows in `member_version`, 0 in `realization_event`, 0 in each of the four precheck tables. The 3 member versions keep an empty value, which means "no check set was recorded for this version". The database change does not fill it in: an old row must not claim a check that nobody recorded. Every member version and every asserted realization written after the change must carry the value. A revoke makes no check and carries none. The counts are read again when the change is applied.

**What holds instead.** Each check is made inside the act it belongs to, on the exact versions that act names. A failed check refuses the act, by name. No earlier pass is ever relied on.

| Check | Judged at |
|---|---|
| G1 Declarations resolve; G3 Concepts closed; G5 Declarations complete | The creation of the member version |
| G2, generated text equals the generator's output | The creation of the member version |
| G2, date basis and currency agree with the contract; G4 Bindability | The metric contract version, through the canonical contract versions it pins (RL-03, RL-04), at its certification and activation |
| Grain and grounded parts match | Metric Realization (RL-18, RL-139) |

ADR-ERR-009 still says how G2 and G4 are read per member class and gate shape.

**Not yet enforced (TSK-3dbc28).** Two required checks are made nowhere today. Generated text is not compared with the generator's output. A member version without a filter does not have to declare that it is unfiltered. The date basis is only shown to the certification panel and refuses nothing. Removing the record relaxes none of this: the checks stay required, and the gap stays open until an act refuses.

**What remains as proof when an act succeeds (Invariant VI).**
- *Metric contract version:* proof remains. The eligibility results are stored per check, and the transition evidence names the chain status and the digest of its inputs.
- *Refused realization:* proof remains, once the refusal record of RL-18 is in force.
- *Member version and successful realization:* proof remains from the database change on. The row says who, when, which versions, and which version of the check set was applied. "The row exists, so the checks passed" is not proof: it is inference, which Invariant VI forbids.
- *The value claims only what ran.* A version of the check set lists exactly the checks that the act makes. The two checks above that are made nowhere are not in it until an act makes them. When a check is added or changed, the check set gets a new version.

**Foundation gate.** The repair location stays A/B. Invariant IV: each act names the versions it judged. Invariant V: no stored pass is replayed onto changed content. Invariant VI: the act that makes the checks records them, on its own row. Invariant III: no existing row is rewritten.
