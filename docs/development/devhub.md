---
id: devhub
order: 38
title: "DevHub"
status: drafting
authority: authoritative
depends_on: [the-authority-model, audit-and-activity-logging, incident-and-change-management]
governing_sources:
  - The Authority Model
  - Audit and Activity Logging
  - Incident and Change Management
governing_adrs:
  - DEC-a4e550 (ADR-First Decision Workflow; ADR file is SSOT, DevHub is metadata registry)
  - DEC-633b2a (D-code monotonic allocator; concurrent-session safety; UID canonical, D-code nickname)
  - DEC-623f8f (ADR Hygiene Policy; supersession pair rule, stuck-proposed audit, eight rules)
  - DEC-ebf0b4 (Session Discipline and Data Integrity Rules; D268 self-audit at session close)
  - DEC-79b62f (The Foundation gate; the override recorded at session close)
  - DEC-3395bc (bc-docs SSOT cutover; ADR files written into bc-docs by devhub_decision_record)
  - DEC-6be41d (credential map and rotation helper; credentials never in DevHub)
  - DEC-f4a6b9 (engineering rule catalogue; the secret-store rule and its bounded exceptions)
errata_referenced: []
v2_sources: []
diagrams: []
---

# DevHub

## Scope

This chapter records DevHub as the platform's engineering-coordination substrate. It states the deployable shape of DevHub: a Node and Express HTTP server backed by a SQLite database. A stdio MCP server exposes DevHub operations to Claude Code sessions. It lists the registry surface: sessions, tasks, plans, decisions, change records and the document, screen, API, MCP tool, risk and QA non-conformity registries. It also covers the MCP tool families that sessions use, and the activity log as the cross-domain trail. It also draws the boundary between DevHub-owned state and the chapters that own the artifacts.

This chapter does not redefine the decision and change procedure (Decision and Change Procedure), the audit and change-record substrate (Audit and Activity Logging), or the QA tool surface (Quality Assurance). Those chapters consume DevHub and own their own claims.

**Governing source.** DEC-3395bc; Audit and Activity Logging.

## What DevHub Is

DevHub is a single Node service plus a single SQLite database plus a stdio MCP server. The combination is the platform's coordination registry for engineering work. Sessions are opened and closed there, and tasks are recorded and tracked. Decisions are recorded as ADR registry rows that point at ADR files in bc-docs. Change records pair plan with report per session. Cross-domain registries hold metadata about documents, screens, API endpoints, MCP tools, risks and QA non-conformities.

| Property | Form |
|---|---|
| Deployable shape | One Node service on port 4000, served from the AWS box (systemd unit `devhub.service`, bound to `127.0.0.1`). One SQLite database file in `data/devhub.db`. One stdio MCP server, started on the Mac by `scripts/mcp-server-launch.zsh` (named in `.mcp.json`), which calls the service over HTTP. The Mac reaches the box through a port forward. Reserved-port detail is owned by Infrastructure |
| Storage substrate | better-sqlite3, WAL journal mode, FK constraints enabled (`src/db.js`) |
| Registry tables | `src/db.js` and the schema modules under `src/lib/` declare the tables. Their domains include sessions, tasks, plans, decisions, change records, documents, screens, MCP tools, risks, QA NCs, programs and rules |
| MCP server | `src/mcp-server.js` defines the `devhub_*` tools. Tools listed in `src/lib/stopped-tools.js` stay defined but are not registered. The server speaks stdio to the Claude Code harness |
| Activity log | Every governed action writes a row in `activity` with `session_id`, `project_id`, `activity_type`, and `message_text`; reads do not log |

DevHub is deliberately a coordination registry, not a runtime. It does not run contract evaluation, does not write tenant-database authoritative state, does not host tenant-facing surfaces. It records what engineering intends, what engineering did, and what governance bodies authored, and it surfaces that record back to the Claude session at session boot.

**Governing source.** `barecount-devhub/src/db.js` (table declarations), `barecount-devhub/src/mcp-server.js` (tool registration), CLAUDE.md (DevHub internals section) and `bc-infra/ops/devhub-box/README.md` (hosting).

## The MCP Tool Surface

The DevHub MCP server exposes its registered tools to a Claude Code session; tools stopped on 2026-11-14 (ruling G3) are no longer registered and are not listed. The tool families are a stable surface; tool counts inside a family change as registries evolve.

| Family | Representative tools |
|---|---|
| Session | `devhub_session_boot`, `devhub_session_open`, `devhub_session_save_plan`, `devhub_session_checkpoint`, `devhub_session_close`, `devhub_session_get_context` |
| Task | `devhub_task_add`, `devhub_task_batch`, `devhub_task_list`, `devhub_task_update`, `devhub_task_quick_complete` |
| Decision | `devhub_decision_record`, `devhub_decision_list`, `devhub_decision_update` |
| Plan | `devhub_plan_read`, `devhub_plan_save`, `devhub_plan_update`, `devhub_plan_submit_for_review`, `devhub_plan_approve` |
| Change record | `devhub_change_record_save`, `devhub_change_record_list` |
| Document | `devhub_doc_scan`, `devhub_doc_list`, `devhub_doc_get`, `devhub_doc_update`, `devhub_doc_link_ref`, `devhub_doc_validate` |
| Screen | `devhub_screen_list`, `devhub_screen_get`, `devhub_screen_update`, `devhub_screen_stats`, `devhub_screen_children_list` |
| API | `devhub_api_list`, `devhub_api_blast`, `devhub_api_scan` |
| MCP tool | `devhub_mcp_get`, `devhub_mcp_scan` |
| Risk | `devhub_risk_add`, `devhub_risk_list`, `devhub_risk_update` |
| QA NC | `devhub_qa_nc_list`, `devhub_qa_nc_raise`, `devhub_qa_nc_update`, `devhub_qa_nc_stats` |
| Chain status | `devhub_chain_status` |
| ADR audit | `devhub_adr_audit_history`, `devhub_adr_audit_save` |
| Activity log | `devhub_activity_log` |
| Auth | `devhub_get_cognito_token` |
| Project | `devhub_project_list`, `devhub_project_register` |

The table is not the whole list. It does not show, for example, the message, program, metric, rule and term tools. The full list is the tool list the MCP server registers.

A session that needs to coordinate engineering work consumes the MCP family that owns the artifact. The chapter that owns the artifact (Decision and Change Procedure for decisions and change records; Documentation System for the document registry; Quality Assurance for the QA NC register; Audit and Activity Logging for the activity log; Operating Model for chain-status reads) names the runtime act; this chapter names the deployable surface.

**Governing source.** `barecount-devhub/src/mcp-server.js`.

## The Session Substrate

Sessions are the unit of governed engineering work. Each session opens against a project, carries a plan, records checkpoints, and closes with a summary plus a self-audit. The `sessions` table records the row; the `session_checkpoints` table records the per-session progress entries; the `change_records` table records the paired plan-and-report side per session UID; the `activity` table records the lifecycle events.

| Lifecycle act | Tool | Write path |
|---|---|---|
| Open | `devhub_session_open` | Inserts a row into `sessions` with `uid` (`SES-xxxxxx`), `project_id` (FK to `projects.id`), `branch_name`, `actor_name`, and `started_ts`; logs `session_start` |
| Plan | `devhub_session_save_plan` | Updates `sessions.plan_text`; auto-writes the plan side of `change_records` for the session UID; logs `session_plan` |
| Checkpoint | `devhub_session_checkpoint` | Inserts a row into `session_checkpoints` with `session_id` FK, auto-numbered `checkpoint_number`, `checkpoint_status`, `summary_text`, `remaining_text`; logs `session_checkpoint` |
| Close | `devhub_session_close` | Runs the close gates. If they pass, it writes the report side of `change_records` and sets `sessions.ended_ts`, `summary_text`, `state_at_end_text` and `next_steps_text`, all in one transaction. It logs `session_end` and then computes a discipline report. If a gate fails, nothing is written and every failure is named |

The plan side is mandatory before any work begins. CLAUDE.md (Session Protocol step 4) states this explicitly: a session that starts coding without a saved plan has no crash-recovery substrate and no plan-side change record.

The session UID is the linkage that joins the `activity` rows, the `session_checkpoints` rows, the `change_records` row, and the close summary. An auditor reconstructs a session by querying each table with `ref_uid = SES-xxxxxx` or `session_id = N`.

**Governing source.** `barecount-devhub/src/routes/projects.js` (session lifecycle endpoints); CLAUDE.md (Session Protocol section); Audit and Activity Logging.

## The Gated Close

A session closes only through the one gated close. DevHub first gathers the session's commits, its deliverables, its open `gen-` threads, the memory map and the chain status. It then runs every gate and reports all failures together. The gates include the report fields and commits, deliverables, required checks, open threads and the self-audit. They also include the chapters consulted, chain status and unattributed memory changes.

The chain-status gate reads the persisted MCF chain status (`mcf.mcv_chain_status`) from bc-core. It looks for `blocked` verdicts computed after the session started. It never asks bc-core to evaluate chain status again.

| Outcome | Behavior |
|---|---|
| No new blocked verdict | The gate passes |
| New blocked verdicts, no override supplied | Close is refused |
| New blocked verdicts, override supplied | `self_audit_json.chain_status_override` carries a rationale of at least forty characters. The close proceeds and creates one task tagged `chain-status-regression`. The change record keeps the rationale |
| bc-core or Cognito cannot be reached | Gate fails open with a warning. A DevHub host that sets `DEVHUB_CHAIN_UNREACHABLE=refuse` instead refuses the close without the override |
| bc-core refuses the query (HTTP 400) or answers with something other than a list | Close is refused without the override |

A second override, `self_audit_json.foundation_gate_override`, records a Foundation-gate violation under `DEC-79b62f`. It needs at least forty characters and creates one `foundation-gate-override` task. An override is a record, not an authorization. CLAUDE.md ("Don't" section) forbids faking one.

The earlier L-node gate is retired. Its ADR, `DEC-804874`, is superseded by `DEC-b390ef`, and the L-node tables and tools are gone.

**Governing source.** `barecount-devhub/src/lib/session-close.js`, `src/lib/close-gates.js` and `src/lib/close-gather.js`, with `DEC-79b62f`, `DEC-e8c6ed` (the chain-status checks) and CLAUDE.md (Session Protocol section).

## Sign-in Identities and Credentials

DevHub signs in to bc-core with one of two Cognito identities. Every call names which one it uses; there is no default.

| Identity | Used for | Why |
|---|---|---|
| Service account (`BC_SERVICE_EMAIL`, role `platform_admin`) | Reads: the session-close gate, chain status and its diagnostic refresh, the readiness dial, vendor costs, BCF reads, substrate resolve | An operator password reset cannot break these reads or the close gate |
| Operator (`TEST_EMAIL`) | Governed writes (metric drive, register source stack, publish chain), metric preflight (validate-envelope refuses the service account), and `devhub_get_cognito_token` | The author identity a governed write records is evidence; a raw bearer token is not limited to reads, so the exported tool never hands out a service token |

A test fails if a call names no identity, or if a governed write or the exported token tool uses the service account.

**Credentials are never in DevHub** (`DEC-6be41d`). The values the code and the development setup read live only in AWS Secrets Manager. No part of DevHub stores, shows, logs or returns a credential value: not the web server, the MCP server, the database, the logs, the pages or the backups. It keeps names, locations, timestamps and fixed outcome categories. The only exceptions are the named usage-read billing keys inside the daily billing job (`DEC-f4a6b9`), and the separate probe and rotation helper described below, which hold a value only for the moment of one check or one rotation.

| Page | What it shows |
|---|---|
| Systems > Access, Credentials tab | Every credential and access-setting name the code reads, where each is read, and where it is supplied on the DevHub server. Flags mark a name supplied in several places, a fallback value in code, or a name supplied nowhere. The scanner reads only masked code (comments, strings, templates and regex literals blanked), so no value can surface as a name. **Run checks** starts a separate probe program. It reports which of those names are in the dev secret, with other keys only as a count, and whether Cognito sign-in works for each account. Results are held in memory. Runs are operator-triggered, at most one a minute |
| Systems > Tools | Development-only Terminal tools, run by the operator, with hidden input: reset a dev user's password and the matching dev-secret key in one run; update one dev-secret key; check DevHub's sign-ins. Also the read-only user list of the dev pool. The page itself never takes or shows a value |

The probe also checks GitHub tokens. Still to come (`TSK-84783a`): probe checks for database connections, and the MFA-bound rotation helper under the boundaries recorded in `DEC-6be41d`.

**Governing source.** `barecount-devhub/src/mcp-server.js` (`getCognitoToken` and its call sites), `src/lib/credential-map.js`, `src/lib/code-mask.js`, `src/lib/credential-probe.js`, `scripts/credential-probe.js`, `src/lib/dev-tools.js`; `DEC-6be41d` (credentials never in DevHub); `DEC-f4a6b9` (secret-store rule).

## The D-Code Allocator

Decision UIDs (`DEC-xxxxxx`) and decision codes (`Dxxx`) are two parallel identifiers per `DEC-633b2a`. The UID is canonical and structurally unique. The D-code is a monotonic nickname allocated by an atomic transaction in DevHub.

| Identifier | Form | Allocation | Use |
|---|---|---|---|
| UID | `DEC-xxxxxx` (six hex chars from `crypto.randomBytes(3)`) | Per row, generated at insert time | Canonical reference in code, ADR filename, registry primary key |
| D-code | `D{nnn}` (monotonic decimal) | Atomic transaction against the `decision_code_counter` singleton row, serialized so concurrent sessions cannot collide | Human-readable nickname in conversation and in v2 SOP shorthand |

The allocator is `src/lib/decision-code-reconcile.js`. Concurrent decision-record calls are serialized at the SQLite transaction layer; two parallel calls cannot allocate the same `Dxxx` value. The historical registry contains twenty-four duplicate D-codes from before the allocator existed; per `DEC-623f8f` rule 5, those duplicates are not renumbered, the canonical UID is used as the load-bearing identifier in published content, and the D-code remains as a nickname.

**Governing source.** `barecount-devhub/src/lib/decision-code-reconcile.js`; DEC-633b2a (the D-code vs DEC-UID ADR); DEC-623f8f (the ADR Hygiene Policy).

## The Document, Screen, API, and MCP-Tool Registries

DevHub holds derived registries built from repositories. The document and MCP tool scans run when the DevHub server starts and on demand. The API code scan runs on demand and again when a repository's main moves. `devhub_session_boot` runs no scan.

| Registry | Scanner tool | Source | Written rows |
|---|---|---|---|
| Document | `devhub_doc_scan` | `bc-docs` at `origin/main`, read by frontmatter (env override `BC_DOCS_PATH`) | `documents` rows with `id`, `type`, `domain`, `authority`, `status`, `governing_adrs` derived from path and frontmatter |
| Screen | No scanner tool. `devhub_screen_update` and the screen registry routes write the rows | Screen metadata for bc-portal and bc-admin | `screen_registry`, `screen_children`, `screen_api_map`, `screen_data_needs`, `screen_dependencies`, `screen_tests` |
| API | `devhub_api_scan` | bc-core, bc-admin, bc-portal source, read by the code scan (TypeScript parser) | The saved code scan, with no endpoint tables. `api_cross_cutting` holds declared dependencies |
| MCP tool | `devhub_mcp_scan` | DevHub's own `src/mcp-server.js` | `mcp_tool_registry` |

Per pattern 81: the registries are derived. They are an index for navigation, not the authority for the artifacts they index. Authority is the file (the chapter under `bc-docs/docs/`, the route handler under `bc-core/src/`, the screen component under `bc-admin/src/`, the MCP tool registration under `barecount-devhub/src/mcp-server.js`). When a registry row contradicts the file, the file wins and the registry is rescanned.

**Governing source.** `barecount-devhub/src/lib/doc-scanner.js`, `barecount-devhub/src/lib/code-scan.js`, `barecount-devhub/src/routes/api-registry.js`, `barecount-devhub/src/lib/mcp-tool-scanner.js` and CLAUDE.md (Documentation section).

## Activity Log Coverage

The `activity` table records every governed write across DevHub. Reads are not recorded. The `activity_type` column carries a small enumeration of event names; each governed write writes one row.

| Domain | Event types recorded | What is not recorded |
|---|---|---|
| Session lifecycle | `session_start`, `session_plan`, `session_checkpoint`, `session_end` | Read calls (`devhub_session_boot`, `devhub_session_get_context`) |
| Task | `task_created`, `task_<new status>` (for example `task_completed`), `task_inbox_write`, `task_owner_set`, `task_moved` | List calls (`devhub_task_list`) |
| Decision | `decision` | List calls (`devhub_decision_list`); ADR file write outside DevHub (direct file edit not routed through `devhub_decision_record` is not logged in DevHub) |
| Change record | `change_record_plan_json`, `change_record_report_json` | List calls (`devhub_change_record_list`) |
| Project | `project_created` | None other |
| Scanners | `api_scanned`, `mcp_scanned`, `doc_scanned`, `pr_landing_scanned` | The scanner read paths themselves; file-system traversal events |

Per pattern 79: audit-emission scope names the code paths that emit and the ones that do not. The DevHub activity log is not a per-MCP-tool-invocation log; it is a governed-write log. The Claude harness layer (the MCP transport) does not write to `activity`; only the route handler that performs the write does. Tool-invocation logging is owned by the harness, not by DevHub.

**Governing source.** `barecount-devhub/src/routes/projects.js` (activity log writes); Audit and Activity Logging.

## Constraints

| Constraint | Form |
|---|---|
| Hosted on the AWS box | DevHub runs on one AWS host (since 2026-12-03). The box has no inbound rules, and the Mac reaches it through a port forward. The SQLite file is the single store; no replication, no multi-writer coordination |
| Single SQLite writer | better-sqlite3 with WAL journal mode handles concurrent reads but serializes writes; concurrent decision recording is serialized at the transaction layer |
| Foreign-key enforcement | Foreign keys are switched on and declared in the schema for many links. Other cross-table links rely on UID convention, with no FK enforcement |
| MCP server is stdio | The Claude Code harness starts the MCP server as a stdio child. There is no network MCP transport. It calls DevHub over HTTP |
| Read does not log | Read calls do not write to `activity`; the trail is governed-writes only |
| ADR file is not required for the row | The registry row is created even when the ADR file is not sent. The box records metadata only (`DEVHUB_ADR_SEND=off`). `devhub_decision_record` returns the file text. The session writes the file and opens the bc-docs pull request from the Mac |
| Service supervisor | systemd runs `node src/index.js` on the box without watch mode, so new code serves only after a restart |

**Governing source.** `barecount-devhub/src/db.js` (FK declarations and journal mode), `barecount-devhub/src/mcp-server.js` (stdio transport), `barecount-devhub/src/routes/decisions.js` (ADR file) and `bc-infra/cdk/lib/stacks/devhub-box/user-data.sh` (service unit).

## Failure Modes

| Failure | What happens |
|---|---|
| SQLite database file missing or corrupt | DevHub does not serve, because the box unit does not start without the file. The operator restores from a backup. `npm run seed` builds a clean schema with seed data for a development copy |
| Concurrent decision-record calls allocate the same D-code | Cannot occur: `decision_code_counter` is updated under `db.transaction()` and rows are serialized |
| ADR file not sent while registry row succeeds | The registry row is created. The response says why and carries the file text. The session writes the file and opens the pull request by hand |
| Session close refused by the chain-status gate | The operator reads the verdicts with `devhub_chain_status`. The operator then fixes them and reruns the close, or supplies a `chain_status_override` rationale of forty characters or more. A refused close writes nothing, so it can be rerun |
| Chain-status gate cannot reach bc-core | See The Gated Close: fails open with a warning, or refuses without an override where the host sets `DEVHUB_CHAIN_UNREACHABLE=refuse` |
| Activity log write fails | Where the write and its `activity` row share a transaction (plan, checkpoint, close), both roll back. Elsewhere the write stays and the missing row is a trail gap |
| MCP server crash mid-session | The Claude harness reports the MCP error, and the operator reconnects the MCP server. Each in-flight write transaction has either committed or rolled back, by SQLite atomicity. The session stays open until `devhub_session_close` is called |

**Governing source.** `barecount-devhub/src/db.js`, `barecount-devhub/src/mcp-server.js`, `barecount-devhub/src/routes/projects.js` and CLAUDE.md (Session Protocol section).

## Drift Inventory

These are the gaps between the substrate as documented and the substrate as implemented. Each is a real concern that the operator should know about.

| Drift item | Status |
|---|---|
| Twenty-four historical D-code duplicates | Recorded; not retroactively renumbered per `DEC-623f8f` rule 5 |
| Activity log records governed writes only; tool-invocation log is owned by the harness, not DevHub | Recorded; tool-invocation logging is a future concern owned by the harness layer |
| Read calls do not log | Recorded; per pattern 79 the chapter does not overstate audit coverage |
| `devhub_session_boot` runs no scan | Recorded. Scans run at server start, when a repository's main moves, or on demand |
| No explicit FK between `change_records.ref_uid` and `sessions.uid` or `tasks.uid` | Soft-link by UID convention; orphaned change records can occur and are surfaced by `devhub_change_record_list` review |
| Twelve-hour token TTL on the AWS profile that some MCP tools consume | Recorded; the token-renewal procedure is owned by Build and Release |
| Chain-status gate fails open on bc-core or Cognito outages (unless the host is set to refuse) | Recorded |

**Governing source.** `barecount-devhub/src/db.js` and CLAUDE.md (the `Don't` section and the Session Protocol section).

## Boundaries with Other Chapters

| Chapter | What it owns | What this chapter records |
|---|---|---|
| Decision and Change Procedure | The ADR-first procedure (D221), the eight ADR hygiene rules (D370), the supersession-pair discipline, the change-record plan-and-report pair semantics | The DevHub registry tables and tools that the procedure writes through |
| Audit and Activity Logging | The DevHub activity log as the cross-domain governance trail; the JSONL docs trail; the bc-core operational logging | The activity-log write semantics and the per-domain event-type enumeration as DevHub-side facts |
| Quality Assurance | QA enforcement in each repository's CI (`DEC-5b760c`, with bc-qa archived), the eslint-config package and the commit hooks | The DevHub QA NC tables and tools |
| Documentation System | bc-docs as the documentation SSOT; the bc-admin reader; bc-core JWT-served document endpoints | The DevHub document registry as a derived index, and `devhub_decision_record` returning the ADR file text for `bc-docs/docs/governance/adrs/` |
| Operating Model: "Chain Completeness and Verdict" | The chain-status SSOT in bc-core | The DevHub `devhub_chain_status` MCP tool and the session-close gate, which both read it from bc-core |
| Backend Services | bc-core, DevHub, bc-pg-mcp as deployable services | DevHub specifically as the engineering-coordination service |

**Governing source.** DEC-3395bc; The Authority Model.

## References

- The Authority Model
- Audit and Activity Logging
- Incident and Change Management
- Operating Model: Chain Completeness and Verdict
- Backend Services
- DEC-a4e550 (ADR-First Decision Workflow)
- DEC-633b2a (D-code monotonic allocator)
- DEC-623f8f (ADR Hygiene Policy)
- DEC-ebf0b4 (Session Discipline and Data Integrity Rules)
- DEC-79b62f (The Foundation gate)
- DEC-3395bc (bc-docs SSOT cutover)
- CLAUDE.md (the Session Protocol, DevHub internals and `Don't` sections)
