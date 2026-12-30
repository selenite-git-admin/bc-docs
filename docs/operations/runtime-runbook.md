---
title: "Runtime Runbook"
description: "Operator procedures for the runtime spine: services, timers, campaigns, chain status, value audit, tickets, webhooks, SDG datasets, backup and recovery."
authority: authoritative
domain: operations
status: active
date: 2026-12-30
refs:
  - type: decision
    label: "DEC-9c0da7 (D481) — Runtime Doctrine (authority)"
  - type: doc
    label: "runtime-operations.md — operating doctrine + Retirement Register"
---

# Runtime Runbook

Operator procedures for the runtime spine built under DEC-9c0da7 (D481), gates R0–R8. Doctrine (what the pieces mean) lives in `runtime-operations.md`; this chapter is *how to run it*.

All `/api/t/*` calls need `Authorization: Bearer <admin JWT>` + `x-tenant-id: <slug>`. Platform calls need only the JWT. Get a token via the DevHub MCP tool `devhub_get_cognito_token` (app: admin).

Environment names: the list is `dev`, `stg`, `prod`, and `dev` is the only one that exists ([The Definition of Operations](../development/platform-refactor-program/definition-operations.md), section 1; ruling G13). The `environment` and `environmentCode` fields in the requests below carry one of those names; the engine still gives some of them a different default or accepts other spellings, which ruling B17 (phase 5) is to settle. `NODE_ENV` is a Node.js convention that bc-core reads at run time (`src/main.ts` line 75), and a Vite mode is a setting of bc-admin's build tool (`src/config/env.ts` lines 25-27); neither is an environment name.

## 1. Services

Postgres, Redis, bc-core, bc-admin and bc-portal run on the Mac Mini, handled through `~/bc-stack/`. The script `up.sh` starts Postgres and Redis (Docker on Colima). The script `servers.sh up|ps|start X|stop X|restart X` handles the app servers. `process-compose` runs them from `~/bc-stack/process-compose.yaml`. DevHub runs on the AWS box, not under `process-compose` ([Developer Workstation and Mac Mini](../development/dev-workstation-mac-mini.md)).

| Service | Start | Port | Notes |
|---|---|---|---|
| DevHub (MCP backbone) | on the AWS box, reached through the launch agent `com.barecount.devhub-box-forward` | 4000 | Needed first. Never start a second DevHub on the Mac. |
| Postgres | `~/bc-stack/up.sh` | 5435 | Platform and tenant databases. Bound to 127.0.0.1 only. |
| Redis | `~/bc-stack/up.sh` | 6379 | Bound to 127.0.0.1 only. |
| bc-core (served) | `~/bc-stack/servers.sh start bc-core` | 3100 | A pinned build of one commit, see below. |
| bc-admin | `~/bc-stack/servers.sh start bc-admin` | 3010 | Vite dev server |
| bc-portal | `~/bc-stack/servers.sh start bc-portal` | 3000 | Vite dev server |

The served bc-core is not the main clone. Its block in `~/bc-stack/process-compose.yaml` names a clean detached worktree under `~/MyProjects/_wt/` as `working_dir`. The launcher `~/bc-stack/serve-core-ref-v2.sh` starts it at one pinned commit and dist manifest. Read the yaml for the tree and commit served now. They change at every serve move. A pull in `~/MyProjects/bc-core` does not change them. Moving the serve is a live act. Follow [Live Operations](serve-moves-and-live-windows.md).

A developer can run a separate bc-core from their own checkout with `npm run start:dev:aws`. It loads the `dev` secrets from AWS Secrets Manager. It needs `BC_DEV_SECRETS_PROFILE` in the shell environment. The fallback is `npm run start:dev` with a plain `.env`. Port 3100 belongs to the served build while it runs.

The former `sap-ecc` simulator row is gone. The bc-sdg repository is archived, and the demo-world Foundry lives in bc-demo.

## 2. Timers (no scheduled mode)

The trigger mode `scheduled` is retired (DEC-9c0da7, Amendment of 2026-12-30). By that decision no timer starts a Source Reading, an evaluation campaign or the value audit. The bc-core merge `25e84bc7` (pull request 1615) removed the nightly cycle and its `BC_SCHEDULE_*` variables. Two searches return 0 lines each: `git grep -n RuntimeSchedulerService 25e84bc7 -- src` and `git grep -n BC_SCHEDULE_ 25e84bc7 -- src ':!*.spec.ts'`. A served build without that merge still holds the old cycle. Read the served commit at `GET /api/health`.

Start each act by hand:

- a Source Reading (section 3)
- an evaluation campaign (section 4)
- the value audit (section 6)

The timers of bc-core were searched for at `25e84bc7` on 2026-12-30.

- The command: `git grep -nE '@(Cron|Interval|Timeout)\(|addCronJob\(|addInterval\(|setInterval\(' 25e84bc7 -- src ':!*.spec.ts' ':!*__fixtures__*'`.
- The full result: 6 lines. Three are the timers in the table. Two belong to platform monitoring (`src/mls/mls-state-recorder.service.ts` and `src/mls/mls-trigger-binding-resolver.service.ts`). One watches a database session during provisioning (`src/schema-provisioner/owner/provisioning-execution-lock.service.ts`).
- What was read: the file of each timer and the service method that it calls. None of the six starts a Source Reading, an evaluation, a campaign or the value audit.

`BC_SCHEDULER_ENABLED=1` on bc-core turns on the timers in the table. They are off by default: each of the three files returns at once unless the value is `1`.

| Timer | When | What it does |
|---|---|---|
| `canonical-hand-over-sweep.ts` | every 5 minutes | Ends the hand-over of a canonical contract version when it is due |
| `provisioning-readiness.scheduler.ts` | every 5 minutes | Moves a version from `pending_provisioning` to `active` when its tenants are provisioned |
| `chain-status-nightly.service.ts` | 04:00 | Writes the chain status again (section 5) |

## 3. Admission (manual)

```
POST /api/t/readers/{readerId}/execute
{ "flavorId": "...", "environment": "dev", "tenantId": "<slug>", "dryRun": false }
```
- 422 "No active admission contract binding … in environment 'production'" → pass `environment: 'dev'`. When `environment` is omitted this endpoint's engine code uses `production`, which is not on the list of names (`src/boundary/reader-runtime/dto/execute-reader.dto.ts` line 20; `src/boundary/reader-runtime/reader-runtime.service.ts` line 283).
- A completed run emits `admission_run_completed` to the outbox; watermarks advance only on success.

> **As-built (reader-keyed).** Manual admission is invoked reader-keyed at `/readers/{readerId}/execute`; the executor is the **Runner** executing that Reader definition for the given `(flavor, environment)` (DEC-0d5b39 — the Reader is the definition, the Runner is the machine). Under the source-axis doctrine this becomes a source-cycle-scoped command (register C8); the endpoint name is retained as the current operative surface.
- Watermark state: `GET /api/t/runtime-console/watermarks` or the bc-admin Events & Webhooks page.

## 4. Evaluation campaigns

Launch (bc-admin Runtime Console page, or API):
```
POST /api/t/metric-evaluation-campaigns
{ "scopeKind": "all" | "metrics" | "subfunction", "metricContractUids": [...], "subfunctionCode": "accounts_payable",
  "periodStartDate": "2026-05-01", "periodEndDate": "2026-05-31", "legalEntityCode": "*",
  "defaultReaderId": "<uuid>", "readerIdBySubfunction": { "accounts_payable": "<uuid>" },
  "triggerModeCode": "manual" | "test", "environmentCode": "dev" }
```
- `mode:test` is a metric-only dry-run: computes and reports, producing **no authoritative boundary output or state** — it suppresses metric runs, Metric Snapshots, Evidence, runtime events, and watermark movement. It **does** persist diagnostic `progression.evaluation_campaign` + `evaluation_campaign_run` rows (those rows are the report). Composites and filter/grouping metrics honest-refuse as `unsupported` in test mode (v1 limitation) — they evaluate normally in `manual` mode.
- DAG-ordered (base before composite), deferred inputs retried in-campaign (attempt 2), idempotent per (campaign, metric, period), resumable.
- Status: `GET /api/t/metric-evaluation-campaigns/{campaignId}` (campaign + per-run outcomes) or `GET /api/t/runtime-console/campaigns`.
- Re-evaluation never rewrites history: newer accepted evaluations supersede **on read**.

Measured runtime envelopes are preserved in [Runtime Retirement Register Evidence](../evidence/ledgers/operations/runtime-retirement-register.md). This runbook carries the invocation and recovery procedure; fresh measurements belong in the evidence ledger, not in the runbook body.

## 5. Chain status

- Summary: `GET /api/registry/mcf/chain-status/summary` → verdict counts (green/amber/red).
- Detail: `GET /api/registry/mcf/chain-status?verdict=red` → per-MCV checks (bindings_resolve, grain_cc_active, pe_current, self_verification).
- Recompute (explicit act): `POST /api/registry/mcf/chain-status/refresh`.
- UI: bc-admin → Metric Readiness. DevHub: `devhub_chain_status` (refresh: true to recompute).
- `amber: pe_current` = publication-eligibility drift vs the current evaluator — diagnostic only; publication history is never re-adjudicated. **Red blocks DevHub session close** (override requires ≥40-char rationale and spawns a follow-up task).

## 6. Value audit

- Declared relations (platform): `GET/POST /api/registry/mcf/audit-relations` (sum_equals, sum_equals_constant, ratio_of; relations reference metric CONTRACTS, so they survive re-mints).
- Run for a period (explicit act): `POST /api/t/metric-value-audit/run?period=FY2026-27%2FP02`.
- Verdicts: `GET /api/t/runtime-console/audit-verdicts?period=...` or the bc-admin Value Audit page.
- A FAIL raises a boundary ticket via the event spine. `insufficient_data` is honest — never coerced; investigate missing snapshots before rerunning.

## 7. Tickets, events, webhooks

- Tickets: bc-admin Tickets page or `GET /api/support/tickets`. Governed-engine failures/deferrals auto-raise tickets (R2 router). Triage: resolve the cause, then PATCH the ticket; do not bulk-close without an archive (see the R5 sweep pattern).
- Event outbox: `GET /api/t/runtime-console/events?eventType=metric_run_completed`. `consumerAcksJson` shows which consumers processed each event.
- Webhook endpoints (platform registry): `GET/POST/DELETE /api/admin/webhook-endpoints` — HMAC-signed via `secretRef` (an ENV VAR NAME, never a raw secret). Deliveries + dead letters: `GET /api/t/runtime-console/webhook-deliveries`. A `dead_letter` row means 3 attempts failed — fix the receiver, then re-emit by re-running the producing act.

## 7b. WORM evidence archive

Every evidence object is also archived to `s3://barecount-evidence-worm-dev/evidence/{tenant}/{type}/{evidenceId}.json` (Object Lock, COMPLIANCE-mode 30-day default retention — objects are undeletable until retention expires, verified by a denied delete). Env-gated on bc-core: `BC_EVIDENCE_S3_BUCKET` (unset = off) + `BC_EVIDENCE_AWS_PROFILE` (pins SDK creds on the development machine, where a machine-level AWS_PROFILE points at another account; unset where instance roles supply them). The RDS rows remain authoritative; the S3 copy carries contentHash/prevContentHash so the chain verifies independently. Archive failures warn-log and never block a boundary act.

## 8. SDG datasets (simulated source)

- `bc-sdg` is archived under DEC-76aea4. Its simulators on port 6100 are retired.

## 9. Backup and recovery (`dev`)

Back up the platform database (run from bc-core, uses `.env` creds). `tbc_pilot1_dev` is retired (recorded in ADR-a57eb8 live state).
```
docker exec -t $(docker ps -qf name=postgres) pg_dump -U barecount -d bc_platform_dev -Fc > backup/bc_platform_dev_$(date +%Y%m%d).dump
```
Restore with `pg_restore -d <db> <dump>`. Backup and recovery for a platform hosted in the cloud (`stg`, `prod`; neither is built), with RDS snapshots and PITR, is an R8 operator item — see the decision list in the program report.

## 9b. Admission load test (harness + evidence pointer)

Admission load-test measurements, including the retired per-row path and the DEC-4472ca batch-write path, are preserved in [Runtime Retirement Register Evidence](../evidence/ledgers/operations/runtime-retirement-register.md). Rerun recipe: use the isolated load-test tenant and load-test reader, regenerate datasets via the simulator volume knobs, compare typed payloads against the simulator source, and record fresh measurements in the evidence ledger.

Crash recovery (sessions): `devhub_session_boot` surfaces orphans → read plan + checkpoints → resume or close. Runtime recovery: the nightly cycle that this section named is removed (bc-core merge `25e84bc7`). None of the six timers that the search in section 2 returns finalizes a stale `running` row. **Admission runs are excluded:** `runtime.admission_run` has no heartbeat, reaper, or auto-expiry — a stale `running` admission run requires a **dedicated, actor-attributed cancel/reconcile operation** (reason ≥ 40 chars, append-only disposition), never automatic abandonment. Campaigns are resumable by relaunching with the same scope/periods (idempotent per metric×period).

## 10. Known limitations (v1)

- Dry-run refuses composites and filter/grouping metrics (`unsupported`) — real campaigns evaluate them.
- Cross-entity runtime read (CB-008 credit-limit family) still deferred.
- The legacy metric-readiness funnel (DataReadinessPage) is frozen-broken pending TSK-937981.
- Rate limiting is not implemented in bc-core — a platform hosted in the cloud (`prod`) must have an ingress in front of it (ALB/WAF or an approved throttler dependency).
