---
id: incident-and-change-management
order: 36
title: "Incident and Change Management"
status: drafting
authority: authoritative
depends_on: [the-authority-model, audit-and-activity-logging, observability-and-telemetry, deployment-topology, upgrade-and-migration]
governing_sources:
  - The Authority Model
  - Audit and Activity Logging
  - Observability and Telemetry
governing_adrs:
  - DEC-3395bc (bc-docs SSOT cutover: the documentation layout, chapter list, voice discipline and editorial gates)
  - DEC-1918d0 (Deployment and database architecture; ten normalization rules)
  - DEC-bebaec (Superseded by DEC-b390ef, contract.chain_status retired, replaced by mcf.mcv_chain_status)
  - DEC-633b2a (D-code monotonic allocator; concurrent-session safety)
  - DEC-324d9e (Stripe billing integration; subscription and payment management from day 1)
  - DEC-ebf0b4 (Session Discipline and Data Integrity Rules; D268 self-audit at session close)
errata_referenced: []
v2_sources: []
diagrams: []
---

# Incident and Change Management

## Scope

This chapter records the operational view of platform change governance and incident response. It states the DevHub change-record substrate (`devhub_change_record_save`) that pairs a plan with a report per session, the ISO 27001 plan-and-report discipline that every governed change honors, the session UID as the linkage between the change record and the audit substrate, the D268 self-audit discipline at session close, the L-node semantic verdict gate (the session-close gate that surfaces verifiable chain regression and may block close), the followup-task pattern that persists work across sessions, the manual incident triage path that the platform supports in the readiness baseline, and the queued surfaces (no PagerDuty, no formal incident severity model, no runbook library) that incident management at scale will demand. It records the boundary between Incident and Change Management and the audit substrate that holds the records (Audit and Activity Logging in Implementation). It records the as-built drift between the procedure and the platform's readiness-baseline incident-and-change posture.

This chapter does not redefine the audit substrate (Audit and Activity Logging), the chain completeness SSOT (Chain Completeness and Verdict), or the per-migration discipline (Upgrade and Migration).

**Governing source.** DEC-3395bc; Audit and Activity Logging.

## Change Records: The DevHub Substrate

Every governed platform change runs through DevHub's change-record surface. The pattern has two sides:

| Side | When | Form |
|---|---|---|
| Plan side | At session open or task transition to `wip` | `devhub_change_record_save` with `plan_json` (objective, approach, files_affected, risks, rollback) |
| Report side | At session close or task transition to `completed` | `devhub_change_record_save` with `report_json` (summary, files_changed, commits, verification, decisions_made, risks_identified, followup_tasks, incidents, rollback_path) |

The two sides share a `ref_uid` (the session UID `SES-xxxxxx` or task UID `TSK-xxxxxx`) and produce a single `CHG-xxxxxx` record. The record is the platform's ISO 27001 plan-and-report pair (per CLAUDE.md).

The `devhub_session_save_plan` MCP tool writes the plan-side automatically; the `devhub_session_close` MCP tool prompts for the report-side fields. A session that closes without a report-side change record is a discipline violation recorded by the next session's audit.

**Governing source.** CLAUDE.md (Session Protocol section); Audit and Activity Logging.

## Session UID as Linkage

DevHub sessions are the platform's unit of work. Each session carries a UID (`SES-xxxxxx`, six hex characters) that links to:

| Linked artifact | Form |
|---|---|
| The session row | `devhub_session_open` creates the row with project, branch, actor, started timestamp |
| The plan row | `devhub_session_save_plan` writes the plan markdown plus optional structured `plan_json` |
| Per-session checkpoints | `devhub_session_checkpoint` rows recording mid-session progress |
| The change record | `CHG-xxxxxx` paired with the `ref_uid: SES-xxxxxx` |
| Per-session activity log entries | One row per governed action (decision recording, task creation, document scan, etc.) |
| The session close summary | The `devhub_session_close` summary text plus the D268 self-audit |

The UID is the trail. An auditor reconstructing a session reads the activity log filtered by `SES-xxxxxx`, then reads the plan, the checkpoints, the change record, and the close summary.

**Governing source.** CLAUDE.md (Session Protocol section).

## D268 Self-Audit at Session Close

CLAUDE.md establishes D268 (Session Discipline) with ten rules. The discipline is enforced at session close via the `self_audit_json` parameter on `devhub_session_close`:

| Field | Form |
|---|---|
| `rules_relevant` | The D268 rules that applied this session |
| `rules_tested` | The rules where a shortcut tempted and was held; the session records the temptation |
| `near_misses` | Honest prose about close calls |
| `rules_obeyed` | True only if no rule was violated |

The close requires `self_audit_json` from a controller session. Fabricating a clean report is the discipline violation. [Sessions, Hooks and MCP Tooling](../development/sessions-hooks-and-mcp.md) records the close gates.

**Governing source.** CLAUDE.md (Session Discipline section); DEC-ebf0b4 (the D268 ADR titled "Session Discipline & Data Integrity Rules (NOT-TO-DO)").

## Session Close Gates

The L-node gate is retired. [Sessions, Hooks and MCP Tooling](../development/sessions-hooks-and-mcp.md) records the gates that now run at session close, including chain status.

**Governing source.** CLAUDE.md (Session Protocol step 6); D366 (referenced in CLAUDE.md; `ADR-804874`, which documents the L-node verification with semantic-family classification).

## Followup-Task Pattern

When a session surfaces a real concern that cannot be addressed in the session itself, the platform admits the concern as a followup task via `devhub_task_add` with status `parked` or `planned`. The task row carries:

| Field | Form |
|---|---|
| Task UID | `TSK-xxxxxx` (six hex characters) |
| Project slug | The project the task belongs to |
| Status | `parked` (no schedule) or `planned` (next session candidate) |
| Tag | A free-form tag identifying the concern (e.g., `sop-gap`, `l-node-regression`, `chain-integrity`, `ddl-hygiene`) |
| Description | Prose explaining the concern and the suggested action |
| Optional `plan_uid` | Linkage to a parent plan if the followup belongs to one |

Followup tasks persist across sessions. The next session that opens against the same project sees the parked tasks at boot via `devhub_session_boot`. The discipline keeps real concerns from disappearing into session-end summaries.

**Governing source.** CLAUDE.md (Work Model section).

## Manual Incident Triage

The platform's incident triage in the readiness baseline is operator-judgment. There is no PagerDuty integration, no formal incident severity model, no on-call rotation, and no runbook library. An incident surfaces in one of three ways:

| Surface | Triage path |
|---|---|
| The chain status SSOT shows a regression | Operator reviews the SSOT (`devhub_chain_status` or the Metric Readiness UI); identifies the affected MC; routes to MC Chain Integrity diagnostic |
| A bc-core AI panel run records a review or rejection verdict | `bc-ai` is retired under DEC-ffee4e. The operator reviews the panel record in bc-core (see AI Architecture). |
| A bc-core log line surfaces an unexpected error | Operator reads the local stdout (current local-dev posture) or the CloudWatch log group (queued for AWS deployment); identifies the request that failed |

Once triaged, the operator opens a session, runs the appropriate remediation (MC Chain Integrity walk, contract migration, schema repair, etc.), and the session's change record carries the incident-response trail.

**Governing source.** Audit and Activity Logging; Observability and Telemetry; MC Chain Integrity.

## D-Code Allocation Discipline

DEC-633b2a establishes the D-code monotonic allocator: when an ADR is recorded via `devhub_decision_record`, the allocator assigns the next D-number atomically so concurrent sessions cannot collide on the same nickname. Per CLAUDE.md, the actor never specifies `decision_code` when recording a decision; the allocator runs.

The historical record contains 24 known D-code duplicates (D210 four times, D232 four times, etc.) per CLAUDE.md. The duplicates predate the allocator. Per CLAUDE.md and per pattern (l) in the voice checklist, the canonical reference is the `DEC-xxxxxx` UID; the D-code is a human-readable nickname.

The change-management consequence: an ADR cited in a change record uses the `DEC-xxxxxx` UID, not the D-code. The D-code may appear in the change record's prose for human readability; the UID is the linkage.

**Governing source.** CLAUDE.md (D-code allocation section); DEC-633b2a.

## Aspirational Surfaces

| Surface | Form |
|---|---|
| Formal incident severity model | No SEV-1/2/3 model defined |
| On-call rotation | No on-call schedule; no PagerDuty or equivalent |
| Runbook library | No structured runbook set; per-incident actions are ad-hoc |
| Post-incident review | No formal post-incident review template; the change record's `incidents` field captures unexpected events but no separate retrospective surface |
| Status page | No public or tenant-facing status page; tenant-side incident communication is direct |
| Customer notification on incident | No automated tenant notification; Subscription notifications per DEC-324d9e (queued) would carry incident-class messages when wired |
| Change Advisory Board | No CAB; the platform's change discipline is the DevHub plan-and-report pair plus the founder approval gate per CLAUDE.md (no DB change without explicit approval) |

**Governing source.** Audit and Activity Logging; Tenant Lifecycle and Subscription.

## Failure Modes

| Cause | System response |
|---|---|
| A controller session close attempted without `self_audit_json` | The close refuses |
| Session close attempted with fake clean self-audit | Discipline violation; the change-record substrate captures the close summary verbatim; later audit can compare with the session's actual activity log |
| Session close is refused | [Sessions, Hooks and MCP Tooling](../development/sessions-hooks-and-mcp.md) records each gate and its recovery |
| Concurrent ADR recording | The D-code allocator atomically assigns the next D-number; no collision possible |
| Followup task forgotten across sessions | The next `devhub_session_boot` surfaces parked and planned tasks; the operator decides whether to action this session or push to a later session |
| Incident surfaces but no session opened to address it | The chain status SSOT shows the regression; the followup task pattern admits the concern; no automated incident-creation surface in the readiness baseline |

**Governing source.** CLAUDE.md (Session Protocol; D-code allocation; L-Node Semantic Gate sections).

## Drift Inventory

| Drift item | Form |
|---|---|
| No formal incident severity model | Operator judgment classifies incidents in the readiness baseline; SEV labels are informal |
| No on-call rotation | No PagerDuty or equivalent; no after-hours escalation surface |
| No runbook library | Per-incident actions are ad-hoc; the chain integrity SOP and clean-slate procedure are the closest formal procedures |
| Post-incident review absent | The change record's `incidents` field captures the event; no separate retrospective surface |
| Status page absent | No public or tenant-facing status page |
| Tenant notification on incident absent | No automated tenant alert path; tenant-side communication is direct |
| Auto-spawned followup tasks for regressions | A used close override creates one task. Other regression-followup paths (chain status drop, MC count regression, AI evidence anomalies) do not auto-spawn in the readiness baseline |
| Cross-session incident continuity | The followup task pattern admits the concern; the chain status SSOT continues to show the regression; no separate incident-tracking surface aggregates the trail |

**Governing source.** Audit and Activity Logging; Observability and Telemetry.

## Boundary with Other Operations Chapters

| Chapter | Relationship |
|---|---|
| Tenant Lifecycle and Subscription | Owns the Subscription artifact; this chapter records lifecycle-state changes as governed change events |
| Deployment Topology | Owns the deploy-time change events (AuthStack updates, future PlatformInfraStack instantiation); this chapter records the change record for each |
| Security Operations | Owns the security-relevant change events; this chapter records them through the same change-record substrate |
| Upgrade and Migration | Owns the migration change events; this chapter records each migration as a governed change |
| Observability and Telemetry | Provides the substrate this chapter reads to detect incidents |
| Performance and Scale | Owns the performance regression detection; this chapter records the response |
| Support and Escalation | Owns the customer-side response; this chapter records the platform-side change |

**Governing source.** The owning Operations chapters; DEC-3395bc.

## Governing Decisions

| Decision | Scope in this chapter |
|---|---|
| DEC-1918d0 | Establishes the deployment and database architecture; the change-record substrate honors the two-database split (records live in DevHub, not in tenant DBs) |
| DEC-bebaec | Superseded by DEC-b390ef. `contract.chain_status` is retired and replaced by `mcf.mcv_chain_status`. |
| DEC-633b2a | Establishes the D-code monotonic allocator; the discipline applies when this chapter's change records cite new ADRs |

The retired L-node gate (D366, ADR-804874) is history. So are the D268 rules of that time. The corresponding ADR files are present in `docs/governance/adrs/`; the standalone ADR for D268 itself is referenced in CLAUDE.md without a directly verified ADR file in the chapter's review.

**Governing source.** Decisions: ADR Registry.

| DEC-324d9e | Establishes Stripe billing integration and subscription management from day 1; this chapter records that customer-facing notification surfaces tied to Subscription state remain queued, not active |
| DEC-ebf0b4 | Establishes the D268 Session Discipline and Data Integrity Rules; this chapter's session-protocol substrate (plan-and-report change record, self-audit at close, L-node override discipline, followup-task pattern) is the operational form of D268 |

## References

- The Authority Model
- Audit and Activity Logging
- Observability and Telemetry
- Deployment Topology
- Upgrade and Migration
- Tenant Lifecycle and Subscription
- Security Operations
- Performance and Scale
- Support and Escalation
- MC Chain Integrity
- Chain Completeness and Verdict
- DEC-1918d0: Deployment and database architecture
- DEC-bebaec: Superseded by DEC-b390ef
- DEC-633b2a: D-code monotonic allocator
- CLAUDE.md (Session Protocol; D-code allocation; L-Node Semantic Gate; Session Discipline sections)
- DEC-3395bc: Operations

