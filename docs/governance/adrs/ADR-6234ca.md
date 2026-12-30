---
uid: DEC-6234ca
title: "Metric states and certification in `mcf`: Active is the platform end state, certification is one act, and the `metric_audit` schema is retired"
description: "Retires the `metric_audit` schema (39 tables, 1 view, 61 functions) in `bc-db` migration `0270` and sets six states for a metric contract version (`draft`, `review`, `approved`, `active`, `superseded`, `withdrawn`). One certification act moves a version from `approved` to `active`; the request is a recorded event, and the AI panel flags and never blocks. Supersedes `DEC-793e13` and `DEC-9f7c18`, and amends `DEC-c48b0f`, `DEC-346ae7`, `DEC-05815d`, `DEC-414ba2`, `DEC-dd11e3`, and `DEC-b049f6`."
status: decided
date: 2026-12-27
project: platform
domain: metrics
subdomain: metrics/certification
focus: lifecycle
supersedes:
  - DEC-793e13
  - DEC-9f7c18
---

# Metric states and certification in `mcf`: Active is the platform end state, certification is one act, and the `metric_audit` schema is retired

## Context

**Decided.** The owner accepted this record. The owner's grant is the desk grant that names bc-docs pull request 425 and its head. Section 9 states what is built.

**Changed on 2026-12-29, while proposed.** The owner decided the metric states. The desk grant is `2026-12-29T11-26-51-264Z-70789f37`, text sha256 `70789f375ed7657fa6ccf9bf3ddbf163ace68ad357d4876478950fe545fbca27` (request 1287). That grant decides the design.

Under `DEC-346ae7` (Amendment 1, 2026-12-17), an active metric version makes one claim resting on three parts. Meaning comes from the realized Metric Directory member version, and the formula expresses that meaning. Deterministic checks plus Demoed proof prove the calculation, while the AI panel acts as an advisory flagger that never blocks.

The `metric_audit` schema holds 39 tables, 1 view, and 61 functions. That schema and its `bc-core` code served the earlier multi-step external-audit exchange, checker-import lane, and audit-run/decision ceremony (`DEC-793e13`, `DEC-9f7c18`). In live state before the RL-165 window, the platform held 0 MCVs, 0 `mcf.certification_record` rows, 0 `metric_audit.decision` rows, and 0 `metric_audit.audit_run` rows. `metric_audit.decision` only echoed `judgeCandidate`, `fn_c6_run_cascade` had 0 `bc-core` callers, and `mcf.mcv_closure_dependency` had 0 rows and 0 writers. The 46 rows across 7 preserved feed and signer archive tables had zero active referents. That followed `bc-db` migration `0079`, which copied and cleared the pre-launch corpus.

Keeping dead `metric_audit` tables would require splitting them to satisfy the 20-column cap of RL-165 (RUL-7ab1c2). That would add four child tables and over 1,000 lines of migration SQL to preserve retired machinery. Retiring the schema in one replacement migration (`0270`) inside the third RL-165 window (`0269` and `0270`) removes unused schema debt. It avoids rewriting two `metric_audit` functions in `0269` and cuts W6-P `bc_platform_runtime` EXECUTE pins from 32 to 23. It also aligns the database and server directly with `DEC-346ae7` Amendment 1 while preserving every emitted-evidence invariant in `mcf`.

## Decision

### 1. The states, and certification in `mcf`

A metric contract version has six states. Every move goes forward, and `superseded` and `withdrawn` are final.

| State | Meaning | Moves to |
|---|---|---|
| `draft` | Authoring in progress | `review`, `withdrawn` |
| `review` | Under review | `approved`, `withdrawn` |
| `approved` | Reviewed and frozen. Certification may be requested | `active`, `withdrawn` |
| `active` | The positive end state. Runtime uses the version, and every tenant can have the metric | `superseded`, `withdrawn` |
| `superseded` | Replaced by the successor's active version. Kept, readable and out of use | none |
| `withdrawn` | Out of use for a recorded reason: `abandoned`, `found_wrong` or `retired`. Kept and readable | none |

A fix is always a new version. "Certified" is not a state: certification is the act, and the certification record is its evidence. No version waits in a state of its own. A version waits for certification when it is `approved` and an open certification request exists.

A version in `review` never goes back to `draft`. The reviewer's changes are made while the version is in `review`:

- The formula is locked from `review` on (`bc-db` migration `0120`, kept in `0270`).
- The bindings, filters and pins may still be edited in `review`. They freeze at `approved`.
- A wrong formula means that the version is withdrawn with the reason `abandoned`, and a new version is written. The reason `found_wrong` is for a version that was `active`.
- Not yet built: an act that edits these parts of a version in `review`. Section 9 gives the search.

The owner decided this in chat on 2026-12-29. It replaces the move from `review` back to `draft` in the study behind request 1287.

Metric certification moves from the run-and-decision sequence to one request and one certification act, separated by demo proof:

- **Step 1 — Request certification (`POST /api/mcf/metric-contract-versions/:mcvUid/request-certification`):**
  - Checks literal `mcf_publisher`, `@ServedBuildAct`, active `mcf` `framework_policy`, and that the MCV is in `approved` and not corrected or withdrawn.
  - Also checks the declaration-level lifecycle gate (`G1`/`G2`/currency), operative Metric Directory realization, and v3-computable closure.
  - Writes the certification request record (`request_certification`) with its own evidence, and `mcf.certification_authority` for operator actors. The MCV stays `approved`.
  - Precondition refusals return HTTP 422 with no lifecycle row written (closing G32).
  - `rehearse: true` runs inside a rolled-back transaction (`dryRun` is refused with 400).
- **Demo proof (unchanged):**
  - Runs against the frozen `approved` MCV and records `mcf.demoed_evidence_bridge`, `mcf.metric_version_demoed_result`, and `mcf.demoed_bridge_proof_attestation` (plus `mcf.exactness_reproof_evidence` when the snapshot is not `EXACT`).
- **Step 2 — Certify (`POST /api/mcf/metric-contract-versions/:mcvUid/certify`):**
  - *Before the commit transaction (real calls only):* runs the advisory certification panel (`AuditPanelExportService.runForMember`) over the frozen package. It may reuse an existing `mcf.audit_contextual_panel_run` for the same `package_signature_hash`. On vendor or configuration failure, `certify` fails open with a `panel_unavailable` flag. If `final_decision !== 'PANEL_VERIFIED'`, `certify` returns advisory `flags` (`record_with: 'devhub_task'`). Rehearsals never call vendors or write rows.
  - *Inside the commit transaction — authority and locks:* checks literal `mcf_publisher`, `@ServedBuildAct`, active `mcf` `framework_policy`, and the idempotency claim. Locks the MCV `FOR UPDATE` in `approved`, requires an open certification request, and checks the epoch closure lock and stored pins (RL-03 / RUL-133ad6).
  - *Inside the commit transaction — gates and evidence:* checks the lifecycle gate and current Demoed proof (`c16`, `c17`, `c18`). Checks pinned inputs proven active (RL-33 / RUL-3f51aa) and fresh `mcf.mcv_chain_status` verdict `'ready'` (`c15`). Checks exactness or reproducibility eligibility (`c9`: `EXACT_SNAPSHOT`, `EXACT_REPROOF`, or `REPRODUCIBLE`).
  - *Inside the commit transaction — writes and triggers:* emits `mcf.certification_record` (`certify`), `mcf.certification_authority` (for operator actors), and `mcf.certification_transition_evidence`. Asserts `mcf.fn_mcv_certify_ready(mcvUid)` (`c1`, `c2`, `c5`, `c9`, `c14`, `c15`, `c16`, `c17`, `c18`, `c19`) and moves the MCV from `approved` to `active` (`is_current = TRUE`). The `c19` check is that certification was requested. Database triggers enforce this, including deferred `trg_mcf_require_certify_evidence`, `trg_cau_required_by_commit`, and `trg_audit_cert_finalize`.
  - *Refusal:* a failed check leaves the MCV `approved` and leaves a recorded refusal.

### 2. Minimum emitted evidence (Invariant VI)

Every certification act emits durable evidence rather than inferring it:

- The certification request record (`request_certification`). Waiting for certification is read from this record, never inferred from a missing decision.
- `mcf.certification_record` (`certify` certificates).
- `mcf.certification_authority` (append-only verified sign-in role proof for operator certificates).
- `mcf.mcv_chain_status` (in-transaction `'ready'` verdict, dependency fingerprint, timestamp).
- `mcf.certification_transition_evidence`: a new 14-column append-only table in `mcf` replacing 16-column `metric_audit.transition_evidence`.
  - Binds `transition_evidence_uid`, `certification_record_id`, `metric_contract_version_uid`, `action_code`, `from_state_code`, `to_state_code`, `chain_verdict_code`, `chain_dependency_fingerprint_hash`, and `chain_recomputed_at`.
  - Also binds `demoed_evidence_bridge_uid`, `served_numeric_profile_code`, `exactness_basis_code`, nullable `panel_run_uid` referencing `mcf.audit_contextual_panel_run`, and `recorded_at`.
  - Drops `request_uid`, `decision_uid`, `block_reason_kind`, and `invalidation_uid`. Adds `exactness_basis_code` and `panel_run_uid`, and names the time column `recorded_at` in place of `created_at`.
- `mcf.audit_contextual_panel_run` and `mcf.audit_panel_roster_registration`, already in `mcf`, carrying raw seat outputs, scores, calibrated roster, and `PANEL_VERIFIED`/`PANEL_REJECTED` ruling.
- Panel flags are written to no platform database table. They are returned as advisory `flags` for a DevHub `panel-flag` task and re-derived from `mcf.certification_transition_evidence` and `mcf.audit_contextual_panel_run`.

### 3. Advisory panel never blocks

The certification panel runs on every real certification as an advisory flagger only. Neither `PANEL_REJECTED` nor a vendor outage blocks certification.

### 4. Removed states and paths

Two states and three paths are removed in both database and server code:

- **The waiting state:** `audit_pending` is removed. The certification request record does its work.
- **Re-audit of an active version (C7 reintake):** `active -> audit_pending`, `reintake_batch*`, `trg_c7_require_reintake_evidence`, and `POST .../:mcvUid/readmit-corrected` are removed. Corrections author a new version and supersede the active version.
- **The `audit_blocked` cascade (C6):** The `audit_blocked` state and its transitions, `metric_audit.invalidation`, `fn_c6_run_cascade`, and `mcf.mcv_closure_dependency` are removed.
- **The rejected exit:** `mcf.rejected_version_retirement` and `POST .../:mcvUid/retire-rejected` are removed. One withdrawal act replaces every exit from `draft`, `review`, `approved` or `active`. It ends at `withdrawn`.

The withdrawal record merges `mcf.withdrawn_version_retirement` and `mcf.rejected_version_retirement`. It carries a reason code: `abandoned`, `found_wrong` or `retired`.

A metric contract is archived only once every version of it is superseded or withdrawn. The owner approved this with the migration files in grant `2026-12-29T13-16-51-332Z-8af2ebc1` (request 1296). The database function `mcf.fn_rre_archive_guard` refuses an archive before that.

### 5. Database and code retirement (`bc-db` migration `0270`, inside the third RL-165 (RUL-7ab1c2) window, `0269` and `0270`)

- Drops schema `metric_audit`, including all 39 tables, view `v_audit_run`, and all 61 `metric_audit` functions. Those 39 tables include the 9 preserved feed and signer archive tables. Those 9 tables held 46 orphaned pre-launch rows across 7 populated tables, snapshotted in the pre-window backup. Three setup tables (`checker_registration`, `intrinsic_authority_pin`, `intrinsic_authority_pin_event`) held 4 more rows, so 50 rows go in all. `fn_demoed_record_activatable` is relocated to `mcf.fn_demoed_record_activatable`.
- Drops collateral dependent objects: `mcf.rejected_version_retirement`, `mcf.mcv_closure_dependency`, `metric_directory.off_pool_exception_event`, `metric_directory.off_pool_operative`, `mcf.fn_rre_record_insert_guard`, and `metric_directory.fn_off_pool_guard` / `fn_off_pool_operative_maint` / `fn_effective_off_pool`.
- Drops two more triggers with their functions. They are `trg_cert_legacy_tuple_freeze` (`mcf.fn_cert_legacy_tuple_freeze`) and `trg_wvr_record_archived_by_commit` (`mcf.fn_wvr_retirement_archived_by_commit`).
- Rewrites the state CHECK of `mcf.metric_contract_version` to the six states of section 1. `audit_pending` and `audit_blocked` leave the list, and `withdrawn` joins it.
- Rewrites the two CHECKs on the action and its states of `mcf.certification_record` to six acts. The first two are create (to `draft`) and approve (`review` to `approved`). The third is request certification, recorded at `approved` without a change of state. The others are certify (`approved` to `active`), supersede (`active` to `superseded`) and withdraw (to `withdrawn`).
- Adds the certification request record. It is the `mcf.certification_record` row with the action `request_certification`.
- Replaces the indexes `uq_cert_audit_admit_live` and `uq_cert_audit_reintake_live` with `uq_cert_certify_live` and `uq_cert_request_certification_live`.
- Rewrites the reason CHECK of `mcf.withdrawn_version_retirement` to the three reasons of section 4. Rewrites the act CHECK of `mcf.metric_activation_refusal` to the one act `certify`.
- Rewrites every remaining `mcf` and `demo` function that names `audit_pending` or `audit_blocked`, and the guards that list the frozen states. Drops `'published'` from view `metric_directory.v_family_coverage`.
- Creates `mcf.certification_transition_evidence` and five slim `mcf` functions (`mcf.fn_demoed_record_activatable`, `mcf.fn_mcv_certify_refusal`, `mcf.fn_mcv_certify_ready`, `mcf.fn_transition_evidence_guard`, `mcf.fn_require_certify_evidence`).
- Drops `mcf.fn_audit_panel_run_valid(metric_audit.decision)` and `mcf.fn_rre_refuse_change`. Rewrites 20 existing functions, 18 in `mcf` and 2 in `demo`. Seven of the `mcf` functions depended on the retired objects (`fn_customer_current_gate_refusal`, `fn_mcv_state_transition_check`, `fn_mcvc_insert_guard`, `fn_place_world_metric_version`, `fn_rre_archive_guard`, `fn_wvr_record_insert_guard`, `fn_wvr_terminal_cert_guard`).
- Repoints `trg_audit_panel_run_immutable` and `trg_audit_panel_roster_immutable` to `infrastructure.fn_reject_mutation()`, drops `trg_c7_require_reintake_evidence`, and replaces `trg_c8_require_admit_evidence` with `trg_mcf_require_certify_evidence`.
- Reduces W6-P `bc_platform_runtime` EXECUTE grant pins from 32 to 23 (`-11` dropped `metric_audit` pinned functions, `+2` new `mcf.fn_mcv_certify_ready(uuid)` and `mcf.fn_mcv_certify_refusal(uuid)`).
- Deletes the retired `bc-core` modules: `src/registry/metric-audit/` (48 files) and `src/registry/mcf/directory-audit/` (9 files). Also deletes the retired `certification-runs`, `panel-decision`, `admission-evidence`, and `retire-rejected` endpoints and services.

### 6. Self-certification label stands (carried from `DEC-793e13`)

Platform certification is self-certification, never external or independent audit. No document, ADR, or product surface may describe a state `bc-core` reaches on its own as externally or independently audited. The compliance-chapter scope note for ISO 27001 / SOC 2 auditors is untouched.

### 7. Supersessions and amendments

- **Supersedes:** `DEC-793e13` and `DEC-9f7c18`. Their status is `superseded` from the landing that accepts this record.
- **Amends in place:**

| ADR | What changes | What stays |
|---|---|---|
| `DEC-c48b0f` | Item 3 no longer says that "certified" replaces "audited-active": the state is said as metric active, and "certified" is not a status. Certification runs in `mcf` as a recorded request and one act (`request-certification`, `certify`) without `metric_audit.audit_run`, `decision`, or `transition_evidence`. Emits `mcf.certification_transition_evidence` and runs the advisory panel pre-transaction inside `certify` with fail-open `flags`. | Metric certification is an MCF lifecycle act (item 1). The panel reviews the frozen package and `PANEL_REJECTED` flags without blocking (Amendment 1). Certification gates `active` and requires Demoed (item 3). Rules before judgement (item 4), plane discipline (item 5), and reconciliation criterion (item 6) stand. |
| `DEC-346ae7` | Records the substrate retirement implementing Amendment 1: `metric_audit` is dropped in `bc-db` `0270`, and deterministic checks run directly inside `certify` (`mcf.fn_mcv_certify_ready`). The one claim of Amendment 1 is said as active, not certified. Panel runs bind to `mcf.certification_transition_evidence` with non-blocking DevHub flags. | Amendment 1's single claim stands: Meaning is the realized Metric Directory member version definition (asserted, not cited). Formula expresses it, and Calculation is proven by mechanical checks and Demoed. The panel runs at every certification, flags, and never blocks. `DEC-92f709` and `DEC-f21388` reconciliations stand. |
| `DEC-05815d` | Decision 3's report contextual block, `c8` gate check, and external checker report/wire verification are retired with `metric_audit.decision`, `audit_run`, and the checker lane. Panel runs bind directly via `mcf.certification_transition_evidence.panel_run_uid`. | Decision 3(a)–(b) and Amendment 3 stand. The multi-model panel runs inside `bc-core` over the frozen package under a calibrated cross-family roster (Anthropic excluded). It emits raw seat outputs, scores, and ruling in `mcf.audit_contextual_panel_run`. `PANEL_REJECTED` flags and never blocks, and meaning comes from the Directory member version. |
| `DEC-414ba2` | Audit-run intake and `metric_audit.decision` are retired. Exactness and reproducibility eligibility (`c9`) are checked directly inside `certify`, and the basis label (`EXACT_SNAPSHOT`, `EXACT_REPROOF`, `REPRODUCIBLE`) is recorded on `mcf.certification_transition_evidence.exactness_basis_code`. | All three binding conditions stand. (1) Distinct label, never substitution. (2) Error bound / operation count `k` travels in `mcf.exactness_reproof_evidence`. (3) Exactness still wins where mathematically available. |
| `DEC-dd11e3` | A withdrawn certification ends the version at `withdrawn` with the reason `found_wrong`. The version never returns to a waiting state. | Certification can be withdrawn when later evidence proves the version wrong. Nothing is deleted, and defect classes that a machine can check stay structural gates. |
| `DEC-b049f6` | The projection no longer splits active versions into certified and not certified. It returns the six states. | The projection reads only the sources of truth, and the supersessions and the seed-ledger reconcile stand. |

- **Closes by record:** `DEC-21ca17`. On 2026-12-29 `mcf.metric_contract_version` held 0 rows, so its population is 0 and its stopping condition is met.

### 8. The tenant side

Point 4 of the design grant (request 1287) decides the tenant side, in these words:

> On the tenant side, only Available (read from the platform's Active version) and Enabled are built now. Subscribed, Disabled and Visible or Hidden stay listed as not built.

### 9. What is built on 2026-12-30

- **The database.** `bc-db` `0269` and `0270` are applied to the live platform database (ledger events 249 and 250). Two reads of that database on 2026-12-30 at 07:17Z confirm the result. `SELECT pg_get_constraintdef(oid) FROM pg_constraint WHERE conname = 'mcv_governance_state_chk'` returns the six states. `SELECT count(*) FROM pg_namespace WHERE nspname = 'metric_audit'` returns 0.
- **The server.** At 07:34 UTC on 2026-12-30, `GET /api/health` returned commit `25e84bc7` of `bc-core`. That commit holds the six states, the recorded request and the one certification act.

These points of the Decision are not yet built as written. Each is read in `bc-core` at `25e84bc7`. The list holds what was found, and there may be others.

- **Route names.** The server still has the earlier names. The request act is `POST .../:mcvUid/request-audit` (`mcf-request-audit.controller.ts:78`). The certification act is `POST .../:mcvUid/admit` (`mcf-admit.controller.ts:54`).
- **One withdrawal act.** The database has one act, `withdraw`. The server reaches it through four routes: `abandon`, `retire`, `retire-demoted-duplicate` and `withdraw-retire`. The first three also archive the metric contract. The search `git grep -nE 'certWriter\.(abandonDraftOrReviewSuccessor|retireActiveErroneousMetric|retireDemotedDuplicateMetric|withdrawVersion)\(' 25e84bc7 -- src ':!*.spec.ts'` returns 4 lines, one in the controller of each route.
- **Recorded refusals.** In `mcf-cert-writer.service.ts`, a refusal is written to `mcf.metric_activation_refusal` when the Demoed check or the pinned-input check refuses. The search `git grep -nE 'recordActivationRefusal\(' 25e84bc7 -- src/registry/mcf/mcf-cert-writer.service.ts` returns 2 lines (2803 and 2951). Both calls stand behind a test for the error class of those two checks, so in that file another failed check writes no row.
- **Edits in review.** An act that edits the bindings, filters or pins of a version in `review` (section 1) was searched for and not found.
  - The command, in `bc-core`: `git grep -nE '(UPDATE|INSERT INTO|DELETE FROM) mcf\.metric_(variable_binding|filter_clause|computed_dimension_ref|contract_version_pin)|\.(insert|update|delete)\(metric(VariableBinding|FilterClause|ComputedDimensionRef|ContractVersionPin)\)' 25e84bc7 -- src ':!*.spec.ts' ':!*__fixtures__*' ':!*__tests__*' ':!*__integration__*'`.
  - The full result: 8 lines. Five insert the rows of a new draft (`mcf-cert-writer.service.ts` 1672, 1817 and 1845, `metric-pin-writer.ts` 61 and 79). Three are the row locks of the approval act, which set a sort key to its own value (`mcv-package-snapshot-writer.service.ts` 125 to 127).
  - The limit: the search covers statements that name these four tables in the server source. It does not cover functions inside the database.
