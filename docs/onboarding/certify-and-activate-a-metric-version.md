---
id: certify-and-activate-a-metric-version
order: 53.6
title: "Certify and activate a metric version"
status: drafting
authority: authoritative
depends_on: [the-invariants, the-contract-grammar, the-evaluation-boundaries, the-authority-model, onboarding-overview]
description: "Send an approved, realized metric version to certification and certify it active in two governed steps."
governing_sources:
  - The Contract Grammar
  - The Authority Model
  - The Evaluation Boundaries
governing_adrs:
  - DEC-79b62f (the Foundation gate: the repair locations and the four questions)
errata_referenced: []
v2_sources: []
diagrams: []
---

# Certify and activate a metric version

*DevGuide · task guide · drafted 2026-11-24 · updated for two-step certify · read only: nothing in this guide was run.*

Workflow on the board: PW026 Certify a Metric

## Chapter 1. Overview

This chapter describes the one task of this guide and its place in onboarding a metric. A metric publisher sends an approved, realized version to certification (`audit_pending`). After demo proof, the publisher certifies it in one `admit` act, and the version enters `active`. There is no certified state between `audit_pending` and `active`. The advisory certification panel runs inside `admit`, flags concerns, and never blocks.

### What the guide covers

This section lists the acts of the task in order.

- Request certification (step 1), then prove on the demo world (task guide F, steps 6 to 13).
- Read the chain status and optional certification eligibility (step 2).
- Certify and activate (step 3).
- Read back (step 4).

### Where it sits

This section describes when the task is needed, what must exist before it and what it leaves.

- Step 1 is needed after realize (task guide E) and before the demo world's dry evaluation (task guide F, step 5).
- Steps 2 to 4 are needed after the proof is carried over (task guide F, step 12).
- It leaves an active, current metric contract version in the catalog, with its directory member realized by it.
- To correct a certified version, author a new version and supersede it. Re-auditing an active version is retired.
- To exit an `approved` or `audit_pending` version before certification, use `withdraw-retire`. The rejected-version exit and `audit_blocked` are retired.

> **Note.** Updated for the simplified two-step certify (`request-audit`, demo proof, `admit`). Routes, answers, and refusals follow the built `bc-core` handlers (`mcf-request-audit.controller.ts`, `mcf-admit.controller.ts`, `mcf-publisher-act.ts`, `mcf-cert-writer.service.ts`). `bc-core` paths are under `src/`. Nothing in this guide was run.

**Next:** Chapter 2, Before you begin.

## Chapter 2. Before you begin

This chapter describes the conditions to check once, before the first step.

### Roles

This section states the roles the task needs.

- `mcf_publisher`, held literally, for request certification and certify (`runMcfPublisherAct` checks the literal role in the handler).
- `operator` or `platform_admin` for reading chain status (`mcf_author`, `mcf_publisher`, or `platform_admin` for the optional eligibility read).

### What must exist

This section lists what must exist first.

- An active `mcf` framework policy (both request certification and certify refuse with 409 otherwise).
- A registered advisory certification panel roster so the panel runs inside `admit`. An operator calibrates and registers the roster with `/api/commands/calibrate-certification-roster/…` and `/api/commands/register-certification-roster/…`. If the panel cannot run, `admit` fails open with a `panel_unavailable` flag and never blocks.

**Next:** Chapter 3, Certify and activate a metric version.

## Chapter 3. Certify and activate a metric version

This chapter describes the steps of the task, in order. Every write of this task is a certification act under a desk grant.

> **Important.** Run the rehearsal (`rehearse: true`) of request certification and certify before each real call. Sending `dryRun` is refused with 400. The first real certify is the owner's.

### Steps

#### Step 1. Request certification

Request certification: the version moves from approved to audit pending.

**Actor:** metric publisher (`mcf_publisher`), held literally (`registry/mcf/mcf-request-audit.controller.ts:77`, checked in `mcf-publisher-act.ts:51`). **Grant:** desk grant (live write).

**Inputs:** The version approved (task guide D) and realized (task guide E).

- **CLI (planned):** `bc version request-certification --version <mcv-uid> [--cohort <code>] [--trial]`. Trial: yes, through the body field `rehearse`.
- **API (today):** `POST /api/mcf/metric-contract-versions/:mcvUid/request-audit` (`mcf-request-audit.controller.ts:75`, HTTP 200). Optional body fields: `cohortCode`, `rationaleText`, `idempotencyKey`, and `rehearse` (boolean, `true` for a rehearsal).
- **Answer:** `metricContractVersionUid`, `newStateCode` (`audit_pending`), `certificationRecordId`, `transitionEvidenceUid`, `closureRoot`, `packageSnapshotDigest`, and `committed` (`false` on a rehearsal).
- **Writes:** `mcf.certification_record` (`audit_migrate`), `mcf.certification_authority` (for an operator actor), `mcf.certification_transition_evidence` (`audit_migrate`), and the version's state. Refusals write no lifecycle row.
- **Failure modes:** 400 when `rehearse` is not a boolean or `dryRun` is sent. 403 `"mcf_publisher role required for requestAudit"`. 409 when no active `mcf` framework policy exists, the version is corrected, or a race leaves the state no longer `approved`. 422 on precondition refusals: `refused_not_v3_computable`, `refused_no_operative_realization`, `version_retired`, `closure_not_directory_originated`, or the declaration-level lifecycle gate.
- **Note:** Request certification before the demo world's dry evaluation and proof. Both read only an audit-pending version (task guide F, step 5).
- **Next:** Task guide F, step 6 (then step 2 here)

#### Step 2. Read the chain status

Read the version's chain status. Certify judges the chain again inside its own transaction.

**Actor:** operator or platform administrator (`registry/mcf/mcv-chain-status.controller.ts:52`). **Grant:** free (read).

**Inputs:** Step 1 (audit pending).

- **CLI (planned):** `bc chain status --version <mcv-uid>`. Trial: the read is the check.
- **API (today):** `GET /api/registry/mcf/chain-status/candidate/:mcvUid` (any state, including `audit_pending`, read-only, answers `basis: 'fresh_judge_candidate'` and `persisted: false`). Totals: `GET /api/registry/mcf/chain-status/summary`.
- **Writes:** nothing (read only)
- **Failure modes:** 400 when the id is not a uuid. 404 `"judgeCandidate: MCV … not found"`.
- **Note:** `POST /api/registry/mcf/chain-status/refresh` re-judges active versions only, not an audit-pending one (gap G30). Certify re-judges the chain inside its transaction and refuses unless `ready`.
- **Optional eligibility check:** `GET /api/mcf/metric-contract-versions/:mcvUid/certification-eligibility` (`mcf_author`, `mcf_publisher`, or `platform_admin`) reads whether exactness or reproducibility is proven (`EXACT`, `REPRODUCIBLE`, or `NONE`). If `NONE`, record the exactness or reproducibility reproof before step 3.
- **Next:** step 3

#### Step 3. Certify and activate

Certify and activate: the version moves from audit pending to active. Certified and active are one act.

**Actor:** metric publisher (`mcf_publisher`), held literally (`registry/mcf/mcf-admit.controller.ts:51`, checked in `mcf-publisher-act.ts:51`). **Grant:** desk grant (certification, the first real call is the owner's).

**Inputs:** A current Demoed record of this exact version (task guide F, step 12), proven exactness or reproducibility, and chain status `ready`.

- **CLI (planned):** `bc version certify --version <mcv-uid> [--trial]`. Trial: yes, through the body field `rehearse`.
- **API (today):** `POST /api/mcf/metric-contract-versions/:mcvUid/admit` (`mcf-admit.controller.ts:50`, HTTP 200). Optional body fields: `idempotencyKey`, `rationaleText`, and `rehearse` (boolean, `true` for a rehearsal). Direct activation answers 410 Gone (`mcf-publication-activation.controller.ts:24-39`).
- **Advisory panel:** On a real call, `admit` runs the advisory panel before the commit transaction, or reuses a run for the same snapshot. The panel flags concerns and never blocks. A non-verified ruling or panel error returns advisory `flags` (`panel_flag` or `panel_unavailable`) for a DevHub task. Rehearsals never call vendors or write rows.
- **Answer:** `metricContractVersionUid`, `newStateCode` (`active`), `certificationRecordId`, `transitionEvidenceUid`, `exactnessBasisCode` (`EXACT_SNAPSHOT`, `EXACT_REPROOF`, or `REPRODUCIBLE`), `panelRunUid` (nullable), `flags`, and `committed` (`false` on a rehearsal).
- **Writes:** `mcf.audit_contextual_panel_run` (before the transaction on a real call when no prior run exists), `mcf.certification_record` (`audit_admit`), and `mcf.certification_authority` (for an operator actor). It also writes `mcf.certification_transition_evidence` (chain check, Demoed bridge, served numeric profile, exactness basis, nullable `panel_run_uid`). It updates `mcf.mcv_chain_status` and sets the version's state to `active`. Demoed or pinned-input refusals on a real call record a row in `mcf.metric_activation_refusal`.
- **Failure modes:** 400 when `rehearse` is not a boolean or `dryRun` is sent. 403 `"mcf_publisher role required for admit"`. 409 when no active `mcf` framework policy exists or a concurrent race leaves the version no longer `audit_pending`. 422 when the version is retired, fails the lifecycle gate, or lacks a current Demoed record (`demoed_absent`, `demoed_not_current`, `c17_unresolved_demoed_failure`, `c18_demoed_arithmetic_not_served`). 422 when a pinned input is not proven and active (`pinned_input_not_proven_active`), exactness or reproducibility is missing (`basis=NONE`), or chain status is not `ready`. 422 when `mcf.fn_mcv_certify_ready` refuses (`"is not certify-ready"`, such as `c5_no_operative_realization` or `c16_not_demoed_or_unbound`).
- **Next:** step 4

#### Step 4. Read back

Read back: the version is active and current, the member is realized by it, and the Demoed record holds.

**Actor:** anyone with the read role of each door. **Grant:** free (read).

**Inputs:** Step 3.

- **CLI (planned):** `bc metric show --member <uid>`. Trial: not needed (read only)
- **API (today):** `GET /api/mcf/metric-contracts/:metricContractUid` (`mcf-publication-eligibility.controller.ts:90`, version history with `governance_state_code` and `is_current`). Also read `GET /api/metric-directory/members/:memberUid/realization-candidates` (`is_operative`) and `GET /api/mcf/metric-contract-versions/:mcvUid/demoed-claim`.
- **Writes:** nothing (read only)
- **Failure modes:** 404 "metric contract … not found".
- **Next:** Back to guide 1, step 11

**Next:** Chapter 4, Troubleshooting, if a step refused.

## Chapter 4. Troubleshooting

This chapter lists the refusals most likely in this task, by code or message, with what to do. Every step lists its full set of failure modes.

| refusal | step | do |
|---|---|---|
| 400 `rehearse` not a boolean or `dryRun` sent | 1, 3 | Send boolean `rehearse` instead of `dryRun`. |
| 422 `refused_no_operative_realization` | 1 | Realize the member (task guide E), then request again. |
| 422 `refused_not_v3_computable` or `closure_not_directory_originated` | 1 | Read the returned reasons. Author a new draft. |
| 422 `version_retired` | 1, 3 | The version was withdrawn. Author a new version. |
| 422 "request_audit: … declaration-level gate" | 1 | Read the listed check. Fix by a new version. |
| 409 lost race (state changed), or version corrected on step 1 | 1, 3 | Read the version's state. Do not retry blindly. |
| 409 "no active mcf framework_policy row" | 1, 3 | The operator's: activate the `mcf` framework policy. |
| 403 "mcf_publisher role required for …" | 1, 3 | The sign-in lacks the literal `mcf_publisher` role (G13). |
| 422 `demoed_absent`, `demoed_not_current`, `c17_*`, or `c18_*` | 3 | Carry a current proof over (task guide F, step 12). |
| 422 `pinned_input_not_proven_active` | 3 | Certify and prove every pinned input version first. |
| 422 `basis=NONE` (not certification-eligible) | 3 | Record the needed exactness or reproducibility reproof first. |
| 422 chain status is not `ready` | 3 | Read step 2's details. Fix by a new version. |
| 422 `c5_no_operative_realization` | 3 | The realization was revoked. Realize again (task guide E). |
| 200 with advisory `flags` (`panel_flag` or `panel_unavailable`) | 3 | The version is certified. Log a DevHub follow-up task. |
| 410 "Direct activation … is retired" | 3 | Certify with `admit`. |

**Next:** Chapter 5, Command reference.

## Chapter 5. Command reference

This chapter lists the command of each step (planned: none exists until the tool is built) and the request it makes today. "none" in the trial column means the engine has no rehearsal for that door.

| step | command | request | who | approval | trial |
|---|---|---|---|---|---|
| 1 | `bc version request-certification --version <mcv-uid> [--cohort <code>] [--trial]` | `POST /api/mcf/metric-contract-versions/:mcvUid/request-audit` | metric publisher (`mcf_publisher`), held literally (`mcf-request-audit.controller.ts:77`, `mcf-publisher-act.ts:51`) | desk grant | yes (`rehearse`) |
| 2 | `bc chain status --version <mcv-uid>` | `GET /api/registry/mcf/chain-status/candidate/:mcvUid` | operator or platform administrator (`registry/mcf/mcv-chain-status.controller.ts:52`) | free | the read is the check |
| 3 | `bc version certify --version <mcv-uid> [--trial]` | `POST /api/mcf/metric-contract-versions/:mcvUid/admit` | metric publisher (`mcf_publisher`), held literally (`mcf-admit.controller.ts:51`, `mcf-publisher-act.ts:51`) | desk grant | yes (`rehearse`) |
| 4 | `bc metric show --member <uid>` | `GET /api/mcf/metric-contracts/:metricContractUid` | anyone with the read role of each door | free | not needed (read only) |

**Next:** Appendix A, Known gaps.

## Appendix A. Known gaps for this task

This appendix lists the gaps found in this task, each with the smallest fix and its kind. Kinds: engine code goes through the auditor, a database change needs the owner's yes, a credential is the owner's, and grants are recorded.

### G32. A refusal of request certification answers 200 (closed)

- **What:** Request certification refusals (`refused_not_v3_computable`, `refused_no_operative_realization`, `version_retired`, `closure_not_directory_originated`, and lifecycle gate refusals) now return HTTP 422 with no lifecycle write.
- **Smallest fix:** None left (record only).
- **Kind:** engine code (done)

### G30. The chain check covers active versions only

- **What:** `POST …/chain-status/refresh` re-judges active versions only. An audit-pending version is read through the candidate door and judged inside certify. The planned `bc chain check` has nothing to check for this task.
- **Smallest fix:** Drop the planned command, or add a check of one candidate. The owner decides.
- **Kind:** owner decision

### G10. No trial on certification (closed)

- **What:** Request certification and certify both accept `rehearse: true` (a rolled-back transaction). The separate certification-run and panel-decision doors are retired.
- **Smallest fix:** None left (record only).
- **Kind:** engine code (done)

### G11. Doors not fully described (part)

- **What:** Request certification, certify, and the chain doors carry OpenAPI descriptions. Certify maps eligibility refusals to 422. Unknown-uuid errors on the optional eligibility read still lack a mapped status.
- **Smallest fix:** Map unknown-uuid errors on the eligibility read to 400 or 404.
- **Kind:** engine code (auditor)
