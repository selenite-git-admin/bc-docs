---
id: decision-and-change-procedure
order: 39
title: "Decision and Change Procedure"
status: drafting
authority: authoritative
depends_on: [the-authority-model, devhub, audit-and-activity-logging, incident-and-change-management]
governing_sources:
  - The Authority Model
  - DevHub
  - Audit and Activity Logging
  - Incident and Change Management
governing_adrs:
  - DEC-a4e550 (ADR-First Decision Workflow; ADR file is SSOT, DevHub holds metadata only, devhub_decision_record auto-generates the ADR file)
  - DEC-633b2a (D-code monotonic allocator; UID canonical, D-code nickname; concurrent-session safety)
  - DEC-623f8f (ADR Hygiene Policy; eight rules for supersession pairs, stuck-proposed audit, implementation verification, monthly audit, D-code guidance, orphan tolerance, authoring gates, quarterly sweep)
  - DEC-ebf0b4 (Session Discipline and Data Integrity Rules; the ten D268 rules)
  - DEC-804874 (L-Node Verification with Semantic Family Classification; the session-close gate per D366)
  - DEC-3395bc (bc-docs SSOT cutover; the v3 layout under docs/; ADR files written into docs/governance/adrs/)
errata_referenced:
  - ADR-ERR-005 (the ADR-hygiene enforcer erratum; cited in a Governing source footer, TSK-ab351b)
v2_sources: []
diagrams: []
---

# Decision and Change Procedure

## Scope

This chapter records the procedure for recording architectural decisions and governing change in the BareCount platform. It states the ADR-first discipline (the ADR file in `bc-docs/docs/governance/adrs/` is the source of truth; DevHub holds metadata pointing at it), the canonical UID and the nickname D-code distinction (per `DEC-633b2a`), the eight ADR hygiene rules (per `DEC-623f8f`), the change-record plan-and-report pair that ISO 27001 conformance reads against, the session-discipline rules that govern engineering session behavior (per `DEC-ebf0b4` rules one through ten), and the L-node semantic gate that runs at session close (per `DEC-804874`).

This chapter does not redefine the DevHub registry tables (DevHub), the audit substrate that holds the records (Audit and Activity Logging), or the operational triage path for incidents (Incident and Change Management).

**Governing source.** DEC-3395bc; The Authority Model.

## Architectural Decisions Are ADR Files

The platform records every architectural decision as an ADR file under `bc-docs/docs/governance/adrs/`. Per `DEC-a4e550`, the ADR file is the source of truth; the DevHub `decisions` table row is metadata that points at the file.

| Property | Form |
|---|---|
| Filename | `ADR-{shortUid}.md` where `shortUid` is the six-hex tail of the canonical `DEC-xxxxxx` UID |
| Authority | The ADR file's frontmatter `authority` field; status transitions encode the lifecycle |
| Frontmatter | `uid`, `title`, `description`, `status`, `date`, `project`, `domain`, optional `subdomain`, optional `focus`, optional `supersedes`, optional `superseded_by` |
| Body | Free-form Markdown; conventional sections are Context, Decision, and Consequences |
| Canonical reference | Body prose and code cite `DEC-xxxxxx` (the canonical UID); D-code nicknames are not used as the load-bearing identifier in a published chapter |
| File write path | The `devhub_decision_record` MCP tool both inserts the registry row and writes the ADR file at the bc-docs path; the file write is non-fatal for the registry insert |

The ADR file is the authoritative record. DevHub's `decision_text` column is deprecated content from the pre-D221 era and is not consulted. To read a decision's full context, the reader opens the ADR file.

**Governing source.** DEC-a4e550 (ADR-First Decision Workflow); CLAUDE.md (Architecture Decision Records section).

## DEC-UIDs and D-Codes

Every ADR carries two parallel identifiers per `DEC-633b2a`: a canonical UID and a monotonic nickname.

| Identifier | Form | Generation | Use |
|---|---|---|---|
| UID | `DEC-xxxxxx` (six hex characters) | Per row, generated atomically by `generateUid('DEC')` | Canonical reference in code, ADR filename, registry primary key, frontmatter `uid` |
| D-code | `D{nnn}` (monotonic decimal) | Allocated atomically by the D-code allocator under `db.transaction()`; concurrent sessions cannot collide | Human-readable nickname in conversation and in v2 SOP shorthand |

The discipline for which identifier appears where:

| Surface | Identifier |
|---|---|
| ADR filename | UID (`ADR-xxxxxx.md`) |
| ADR frontmatter `uid` | UID |
| Code, configuration, schema comments, frontmatter `governing_adrs` | UID |
| Frontmatter `governing_adrs` parenthetical (optional) | UID with optional `(D{nnn} description)` for human readability |
| Body prose in chapters | UID only (no parenthetical D-code) |
| Conversation between operators and the founder | D-code nickname |
| v2 SOP shorthand citations | D-code nickname (records reference v2 era) |

The historical registry contains twenty-four D-code duplicates from before the allocator existed (D210 four times, D232 four times, and others). Per `DEC-623f8f` rule five, those duplicates are not retroactively renumbered; the canonical UID is the load-bearing identifier and the D-code remains a nickname with known historical collisions.

`devhub_decision_record` does not accept a caller-supplied `decision_code`; the allocator runs unconditionally so concurrent sessions cannot collide on the same nickname. A caller-supplied value is silently ignored and may be rejected in a future release.

**Governing source.** DEC-633b2a (D-code monotonic allocator); `barecount-devhub/src/lib/decision-code-reconcile.js`.

## The Eight ADR Hygiene Rules

`DEC-623f8f` records eight rules for ADR lifecycle. The four enforced at commit time are the load-bearing rules; the remaining four are background discipline.

| Rule | Form |
|---|---|
| Supersession pair | When a new ADR has `supersedes: DEC-xxx` in frontmatter, the target ADR's status flips to `superseded` in the same commit; `superseded_by: DEC-yyy` is added to the target. The audit script flags any unflipped pair as a `supersessionIssues` row |
| Stuck-proposed | An ADR in `proposed` status for more than thirty days is reported by the auditor as advisory; the auto-spawned `adr-stuck-proposed` task of DEC-623f8f rule two is not built (ADR-ERR-005) |
| Implementation verification | Status transitions follow draft → proposed → decided → implemented; the `closes: DEC-xxxxxx` commit token signals implementation completion; a future post-merge hook will auto-flip the status |
| Monthly audit | Decided, not built: the auditor `scripts/docs-control/audit_adrs.py` runs on every push and pull request; the monthly comparison and `docs/governance/adr-audit-history.md` do not exist (ADR-ERR-005) |
| D-code guidance | UIDs are canonical; D-codes are nicknames. New content uses UIDs; D-codes remain readable in conversation |
| Orphan tolerance | Zero incoming references does not auto-mark stale; the orphan count is informational; no closure pressure |
| Authoring gates | Existing gates are kept; the supersession pair check is added as a new gate; if `supersedes:` is present in frontmatter, the target ADR must exist and the status flip must be staged in the same commit |
| Quarterly sweep | A quarterly review reruns the audit, reads the top twenty orphan ADRs, and reviews retired SOPs for ADR coverage |

The audit script is `bc-docs/scripts/docs-control/audit_adrs.py` (`npm run docs:audit:adrs`). It writes its report to `docs-control/reports/adr-hygiene.md` and exits non-zero on a supersession issue; `.github/workflows/adr-hygiene.yml` runs it on every push to main and every pull request. The monthly run of DEC-623f8f rule four is not built (ADR-ERR-005). The registry `docs/governance/adrs/README.md` is regenerated from frontmatter by `scripts/docs-control/generate_adr_registry.py` (`npm run docs:generate:adr-registry`).

**Governing source.** DEC-623f8f (ADR Hygiene Policy); ADR-ERR-005; `bc-docs/scripts/docs-control/audit_adrs.py`.

## ADR Authoring with Subdomain and Focus

Per `DEC-623f8f` rule five, new ADRs carry classification axes alongside the existing `domain` field. The `devhub_decision_record` MCP tool accepts `subdomain_text` and `focus_text` arguments.

| Axis | Examples | Form |
|---|---|---|
| Domain | `architecture`, `governance`, `metric-runtime`, `source-catalog` | The platform-level domain the decision lives in |
| Subdomain | `cognito-pool`, `metric-runtime`, `source-catalog` | A free-form refinement of domain; cluster-and-normalize after a corpus accumulates |
| Focus | `infrastructure`, `lifecycle`, `schema`, `governance`, `totp` | The aspect within the subdomain the decision addresses |

The axes are free-form strings at authoring time and converge to a normalized vocabulary as the registry accumulates. Existing ADRs are backfilled during deep-triage sweeps.

**Governing source.** DEC-623f8f (ADR Hygiene Policy, classification axis section); `barecount-devhub/src/routes/decisions.js`.

## The Change-Record Plan-and-Report Pair

Every governed change runs through a change-record pair that joins planning intent with execution outcome. The pair is the ISO 27001 conformance trail.

| Side | When written | Tool | Fields |
|---|---|---|---|
| Plan side | At session open or task transition to `wip` | `devhub_session_save_plan` (auto-writes the plan) or `devhub_change_record_save` with `plan_json` | `objective`, `approach`, `files_affected`, `risks`, `rollback` |
| Report side | At session close or task transition to `completed` | `devhub_session_close` (prompts for the report) or `devhub_change_record_save` with `report_json` | `summary`, `files_changed`, `commits`, `verification`, `decisions_made`, `risks_identified`, `followup_tasks`, `incidents`, `rollback_path` |

The two sides share a `ref_uid` (a session UID `SES-xxxxxx` or task UID `TSK-xxxxxx`) and produce a single `CHG-xxxxxx` row in the `change_records` table. The shared UID is the linkage; the plan and the report are two halves of the same record.

A session that closes without the report-side change record is a discipline violation. The next session's audit at `devhub_session_boot` surfaces the gap.

**Governing source.** DEC-ebf0b4 (Session Discipline rule seven, change record at session close); `barecount-devhub/src/routes/change-records.js`.

## D268 Session Discipline Rules

`DEC-ebf0b4` records ten rules that govern engineering session behavior. The rules are platform-binding; the discipline is enforced at session close via the `self_audit_json` parameter.

| Rule | Theme |
|---|---|
| 1 | No bulk contract chain generation; chain artifacts are produced through the governed authoring sequences |
| 2 | No cosmetic status changes; status transitions reflect verified state, not desired state |
| 3 | No metadata mutation without verified source; the source of truth governs the metadata |
| 4 | One-then-many; prove the procedure on a single instance before scaling to N |
| 5 | Plan granularity matches risk; plans for risky changes record per-step intent |
| 6 | Checkpoint after every governed mutation so that crash-recovery can resume from the last verified state |
| 7 | Self-audit at session close; the discipline is recorded in the change record, not just claimed |
| 8 | Independent verification; script output is not proof, the side-effect is |
| 9 | Script output is not verification; an inspector or a re-read of the persisted state is |
| 10 | If a shortcut tempts, stop and flag it; record the temptation rather than yielding |

The self-audit at session close carries four fields: `rules_relevant` (the rules that applied), `rules_tested` (the rules where a shortcut tempted and was held), `near_misses` (close calls), and `rules_obeyed` (true only if no rule was violated). Omission of `self_audit_json` is treated as honest absence; fabrication of a clean report is the discipline violation that surfaces in subsequent audits.

**Governing source.** DEC-ebf0b4 (Session Discipline and Data Integrity Rules); CLAUDE.md (Session Discipline section).

## The L-Node Semantic Gate

`DEC-804874` records the L-node semantic verdict mechanism. The gate runs at session close per CLAUDE.md (Session Protocol step six).

| Aspect | Form |
|---|---|
| Purpose | Detect regression in chain semantic state during a session window before accepting the close |
| Substrate | The bc-core `contract.l_node_semantic_verdict` *(RETIRED — dropped D481 R3, never populated)* table holds per-MC L1 through L8 verdicts plus an `overall_verdict` and a `computed_at` timestamp |
| Regression definition | An overall verdict transition from `complete` or `partial` to `broken` or `unlinked` during the session window (`computed_at > session.started_ts`) |
| Block behavior | If a regression is detected and no `self_audit_json.l_node_override` is supplied, close is blocked and the MCP tool returns an error naming the regressed MCs |
| Override behavior | An override of at least forty characters of rationale is required; on override, close proceeds, a followup task tagged `l-node-regression` is auto-spawned with the regression list and break reasons, and the rationale is preserved in the change record |
| Fail-open behavior | If the gate cannot reach bc-core, Cognito, or the audit endpoint, the gate fails open with a non-blocking warning so that infrastructure outages do not block governed close |

The legitimate override cases per CLAUDE.md are emergency fix, known-broken tenant (such as the `demo-selenite` tenant during its reset cycle), and migration in progress. Casual override is a discipline violation; the override rationale is preserved in the change record and visible to subsequent audits.

The gate consumes the L-node verdict; it does not author the verdict. The verdict is authored by the bc-core L-node re-evaluation path; the per-MC inspector is `devhub_l_node_verify`, the bulk audit is `devhub_l_node_audit`, and the per-MC re-evaluation trigger is `devhub_l_node_refresh`.

**Governing source.** DEC-804874 (L-Node Verification with Semantic Family Classification); CLAUDE.md (Session Protocol step six).

## Review Steps

Three reviews hold rules that no tool checks alone. Each review leaves a review record. The reviewer refuses a text, a change or a rule that fails a step and records the refusal.

### Rule review

1. Read the last sentence of the platform rule.
2. Confirm that it has the form: When breached: consequence, at where, leaving record.
3. Confirm that the consequence is act refused, run refused, change refused, flagged, reported or reviewer refuses.
4. Refuse to move a platform rule to agreed without that sentence.

**Governing source.** RUL-c15b89 (every platform rule states its breach consequence).

### Landing review

1. Check that the session added exact paths to the commit, by name.
2. Refuse a landing that used `git add -A`, `git add .` or `git add --all`.
3. Check that the session read the added set with `git diff --cached --stat` before the commit.
4. Check that the session read the commit with `git show --stat` after it.
5. Check that code, data, ADRs, CI checks and evidence cite each rule by its uid, RUL-xxxxxx.
6. Accept a version id in place of the uid when the exact text matters.
7. Refuse a citation that uses the rule code RL-nn as a key. The rule code is a label for people and screens.
8. Trace each GET route and read-model service that the change adds or touches.
9. Follow its imports through helpers, other services and indirect imports.
10. Refuse the change when any path reaches the canonical resolver or a metric evaluation service.

Reading a progression object, a Source-Canonical Contract Map, a canonical contract or a metric contract never starts an evaluation. The bc-core architecture check holds the direct one-hop import. Steps 8 to 10 hold the indirect paths (owner ruling of 2026-12-02).

**Governing source.** RUL-a30144 (exact paths); RUL-68dadb (cite by uid); RUL-a8301e (a read never starts an evaluation).

### Register review

1. List each rule on a metric onboarding act: authoring, certifying, admitting, binding or evaluating a metric contract, or the source reads it needs.
2. Read the enforcement location of each row of the rule.
3. Confirm that the location is `database` or `runtime`.
4. Refuse a row at the location `auditor`.

Metric onboarding acts never go to the auditor (operator grant ead781aa).

**Governing source.** RUL-78ff6c (metric onboarding acts never go to the auditor).

### Plan review

A behaviour-changing repair answers the Foundation-gate questions in the saved plan before any code.

1. Read the saved plan of the repair before the code is reviewed.
2. Confirm that the plan states why the repair belongs at its location, A to F.
3. Confirm that the plan states why the repair does not belong at an upper layer.
4. Confirm that the plan states why the repair does not belong at a lower layer.
5. Confirm that the plan says whether the repair is a design act or an execution act.
6. For a repair at location B, C or E, confirm that the plan also answers one more question.
7. Read that question as follows: which source-bound objects does the repair reference from above the canonical boundary?
8. Refuse a plan that lets a declaration above the canonical boundary reference a source-bound object, except a listed evidence row.
9. Stop the repair and present the violation when the plan would violate Foundation.
10. Leave the refusal in the saved plan.

The basis of the added question is DEC-47c3fb R5: above the canonical boundary, no declaration references a source-bound object by foreign key, column, routine body or JSON value. Only listed evidence rows may. The other questions are decided in DEC-79b62f.

**Governing source.** RUL-93d941 (the Foundation-gate questions in the saved plan).

## Constraints

| Constraint | Form |
|---|---|
| ADR file is canonical | The DevHub `decisions.decision_text` column is deprecated; the ADR file under `bc-docs/docs/governance/adrs/` is the authority |
| UID canonical, D-code nickname | Body prose, code, schema comments cite the UID; D-codes appear in conversation and in optional frontmatter parentheticals only |
| Caller-supplied D-code rejected | `devhub_decision_record` ignores any caller-supplied `decision_code`; the allocator runs unconditionally |
| Supersession pair commit | A new ADR with `supersedes: DEC-xxx` and the target's status flip to `superseded` land in the same commit |
| Plan before work | The plan-side change record is mandatory before any session work begins |
| Report at close | The report-side change record is mandatory at session close |
| Self-audit at close | The D268 self-audit is recorded at session close; honest absence is acceptable; fabrication is the violation |
| L-node override is rationale-bearing | An override carries at least forty characters of rationale; the rationale is preserved |

**Governing source.** DEC-a4e550; DEC-633b2a; DEC-623f8f; DEC-ebf0b4; DEC-804874; CLAUDE.md.

## Failure Modes

| Failure | Behavior |
|---|---|
| ADR file write fails after registry row insert | Registry row is created; file is missing; next `devhub_doc_scan` flags the registry row as having no corresponding file; operator writes the file by hand or reruns `devhub_decision_record` |
| Concurrent decision-record calls allocate the same D-code | Cannot occur: the allocator runs under `db.transaction()` and serializes |
| Supersession-pair commit lands without target status flip | The auditor `audit_adrs.py` fails the push or pull request; the author amends the target ADR's frontmatter and recommits |
| ADR proposed for more than thirty days | The auditor reports it as advisory (the auto-spawned task is not built, ADR-ERR-005); the owning controller advances the ADR to decided or closes it as reversed or superseded |
| Session close blocked by L-node regression | Operator inspects the regression via `devhub_l_node_verify`; either fixes the regression and reruns close, or supplies an `l_node_override` rationale per CLAUDE.md |
| L-node gate cannot reach bc-core | Gate fails open with a warning; close proceeds; regression detection runs again on the next session boot |
| Session closes without `self_audit_json` | Honest absence is recorded; the absence is visible in subsequent audits |
| Session closes with fabricated clean self-audit | Fabrication is the violation; subsequent audits read the change record against the actual session activity log and surface the contradiction |
| Plan-side change record absent at session start | The next session's boot output flags the gap; the operator writes the plan-side change record retroactively or accepts the discipline violation in the audit trail |

**Governing source.** DEC-623f8f (audit script); DEC-804874 (L-node gate); DEC-ebf0b4 (session discipline).

## Drift Inventory

| Drift item | Status |
|---|---|
| Twenty-four historical D-code duplicates | Recorded; not retroactively renumbered per `DEC-623f8f` rule five |
| Implementation-verification commit token (`closes: DEC-xxxxxx`) lacks an auto-flip post-merge hook | Recorded; the historical backfill script `bc-docs/scripts/adr-backfill-implemented.js` reads commit messages to propose flips; the post-merge hook is queued |
| Subdomain and focus axes are free-form | Recorded; cluster-and-normalize after a corpus accumulates |
| Existing ADRs are being backfilled with subdomain and focus | Recorded; the deep-triage sweep is a long-running governance task |
| `change_records.report_json` upsert is not transaction-wrapped | Independent statements; the operator reruns the close to resolve a partial-write window |
| `change_records.ref_uid` does not have an explicit FK to `sessions.uid` or `tasks.uid` | Soft-link by UID convention; orphans surface in `devhub_change_record_list` review |
| Monthly ADR audit cron is not yet wired | Recorded; the audit script runs ad hoc; the cron schedule is a future surface owned by Operations |

**Governing source.** DEC-623f8f; CLAUDE.md.

## Meta-Schema Change Control (DEC-2d5418 / D573)

`contract.contract_meta_schema` — the DB residence of the contract grammar — is
editable ONLY through the hardened change-request mechanism (bc-core
`MetaSchemaChangeRequestService`, PR #693; substrate = migration 61). Direct
UPDATEs are not a sanctioned path for any actor.

The mechanism, in one pass:

1. **Create** (single or batch): each request captures an immutable baseline —
   the ACTIVE target schema's JSON plus its canonical `schemaDigest` — and the
   AUTHENTICATED author principal. Coupled grammar changes are created as one
   batch (shared `batch_uid`); a batch approves all-or-none.
2. **Approve** (operator act): ONE database transaction across every schema
   write and every terminal transition — FOR-UPDATE locks on requests and
   targets, baseline CAS (a live row that drifted from its captured baseline
   REFUSES; nothing is overwritten), proposed-schema pre-compilation, and
   exactly-one-affected-row proofs. The reviewer is the authenticated
   principal; self-approval refuses; `changeRecordUid` (session/task UID) and
   `auditorResponseRef` (the acceptance exchange commit) are REQUIRED and
   recorded.
3. **The DB guard** (migration 61, `BEFORE INSERT OR UPDATE`): new requests are
   born `pending` carrying their captured facts (a terminal row cannot be
   fabricated by insertion, even with forged evidence); captured facts are
   immutable; terminal rows freeze entirely; terminal transitions require
   their evidence. Digest citation rule: any memo or verification pins the
   service's named `schemaDigest` algorithm — never an ad-hoc canonicalizer.
4. **Cache coherence:** validators are digest-keyed and re-resolved per
   validation — every process observes an applied change on its next
   validation; no invalidation broadcast exists or is needed.

**Author/reviewer separation in practice.** The agent-author identity is the
DevHub service account. It authors requests (DevHub token tool
`user: 'service'`). Its credentials are operator-provisioned in bc-core `.env`
and never assistant-held. The operator approves under their own principal. With a single
identity on both sides, the guard refuses the approval — by design.

First governed use: the 2026-08-15 OC/AC grammar sync (observation/v2
pair + `source_filter`, admission/v1 pair parent; batch `00c48cbf`, auditor
acceptance `ae250de5`).

## Boundaries with Other Chapters

| Chapter | What it owns | What this chapter records |
|---|---|---|
| DevHub | The DevHub deployable shape and the registry tables, including the `decisions`, `change_records`, `decision_code_counter`, and activity tables | The procedure that runs through those tables |
| Audit and Activity Logging | The cross-domain DevHub activity log; the JSONL docs trail; the bc-core operational logging | The activity-type events emitted by decision recording, change-record writes, session lifecycle, L-node re-evaluation, and ADR audit save |
| Incident and Change Management | The operational view of change governance and incident response; the operator-facing triage path; the followup-task pattern | The procedural side of the change-record substrate that the operational view consumes |
| Operating Model: Chain Completeness and Verdict | The chain-status SSOT and the L-node semantic verdict definition | The session-close gate that consumes the verdict at the engineering boundary |
| Quality Assurance | The bc-qa repository and the audit harness | The QA NC records that link to commits and to session UIDs through the change-record trail |

**Governing source.** DEC-3395bc; The Authority Model.

## References

- The Authority Model
- DevHub
- Audit and Activity Logging
- Incident and Change Management
- Operating Model: Chain Completeness and Verdict
- Quality Assurance
- DEC-a4e550 (ADR-First Decision Workflow)
- DEC-633b2a (D-code monotonic allocator)
- DEC-623f8f (ADR Hygiene Policy)
- DEC-ebf0b4 (Session Discipline and Data Integrity Rules)
- DEC-804874 (L-Node Verification with Semantic Family Classification)
- DEC-3395bc (bc-docs SSOT cutover)
- DEC-2d5418 (Hardened meta-schema change control + agent-author identity)
- CLAUDE.md (Session Protocol section, Architecture Decision Records section, Session Discipline section)
