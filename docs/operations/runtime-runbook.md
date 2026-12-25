---
title: "Runtime Runbook"
description: "Operator procedures for the runtime spine: services, nightly cycle, campaigns, chain status, value audit, tickets, webhooks, SDG datasets, backup and recovery."
authority: authoritative
domain: operations
status: active
date: 2026-12-25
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

The served bc-core is not the main clone. Its block in `~/bc-stack/process-compose.yaml` names a clean detached worktree under `~/MyProjects/_wt/` as `working_dir`. The launcher `~/bc-stack/serve-core-ref-v2.sh` starts it at one pinned commit and dist manifest. Read the yaml for the tree and commit served now. They change at every serve move. A pull in `~/MyProjects/bc-core` does not change them. Moving the serve is a live act. Follow [Serve Moves and Live Windows](serve-moves-and-live-windows.md).

A developer can run a separate bc-core from their own checkout with `npm run start:dev:aws`. It loads the `dev` secrets from AWS Secrets Manager. It needs `BC_DEV_SECRETS_PROFILE` in the shell environment. The fallback is `npm run start:dev` with a plain `.env`. Port 3100 belongs to the served build while it runs.

The former `sap-ecc` simulator row is gone. The bc-sdg repository is archived, and the demo-world Foundry lives in bc-demo.

## 2. Nightly cycle (scheduler)

Off by default. Enable with env `BC_SCHEDULER_ENABLED=1` on bc-core; runs at 02:00 (`@Cron('0 2 * * *')`): run reconcile → scheduled admissions (`BC_SCHEDULE_ADMISSION_READERS` = comma-separated `readerId:flavorId` pairs) → nightly campaign → chain-status refresh → value audit. Scheduled admission is watermark-gated: each fetch starts after the per-entity `progression.reader_watermark` mark, so re-runs fetch only deltas.

> **As-built / source-axis pending (DEC-01bd6b, register C8).** `BC_SCHEDULE_ADMISSION_READERS` is a **reader-keyed** initiation surface. Under the accepted two-axis orchestration, admission scheduling is a **source-axis** cycle keyed on source-cycle / run identity, not on `readerId:flavorId`, and it commands a governed admission (the schedule is not itself the authority — reads/schedules never trigger evaluation). The move to source-cycle identity lands with the source-axis doctrine (register C8); until then this env var is the operative surface.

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

- Current dataset: `GET http://localhost:6100/admin/dataset` (datasetId = `sap-ecc-s{seed}-m{months}-v{version}`, per-table coverage + posting-date ranges). History: `/admin/datasets`.
- Regenerate (explicit act): `POST http://localhost:6100/admin/regenerate {"seed":42,"months":12}`.
- **Regenerating a sim that live readers point at changes source reality.** Admitted history is immutable (fine), but subsequent delta fetches will diverge. For load/what-if datasets, start a second instance: `--port 6198 --months 48` — never regen the instance bound to pilot1 mid-cycle.

## 9. Backup and recovery (`dev`)

Backup both DBs (run from bc-core, uses `.env` creds):
```
docker exec -t $(docker ps -qf name=postgres) pg_dump -U barecount -d bc_platform_dev -Fc > backup/bc_platform_dev_$(date +%Y%m%d).dump
docker exec -t $(docker ps -qf name=postgres) pg_dump -U barecount -d tbc_pilot1_dev -Fc > backup/tbc_pilot1_dev_$(date +%Y%m%d).dump
```
Restore with `pg_restore -d <db> <dump>`. Backup and recovery for a platform hosted in the cloud (`stg`, `prod`; neither is built), with RDS snapshots and PITR, is an R8 operator item — see the decision list in the program report.

## 9b. Admission load test (harness + evidence pointer)

Admission load-test measurements, including the retired per-row path and the DEC-4472ca batch-write path, are preserved in [Runtime Retirement Register Evidence](../evidence/ledgers/operations/runtime-retirement-register.md). Rerun recipe: use the isolated load-test tenant and load-test reader, regenerate datasets via the simulator volume knobs, compare typed payloads against the simulator source, and record fresh measurements in the evidence ledger.

Crash recovery (sessions): `devhub_session_boot` surfaces orphans → read plan + checkpoints → resume or close. Runtime recovery: stale `running` rows are finalized `abandoned` by the run reconciler (nightly step 1) **only on the run surfaces that carry the heartbeat/reaper lifecycle substrate**. **Admission runs are excluded:** `runtime.admission_run` has no heartbeat, reaper, or auto-expiry — a stale `running` admission run requires a **dedicated, actor-attributed cancel/reconcile operation** (reason ≥ 40 chars, append-only disposition), never automatic abandonment. Campaigns are resumable by relaunching with the same scope/periods (idempotent per metric×period).

## 10. Known limitations (v1)

- Dry-run refuses composites and filter/grouping metrics (`unsupported`) — real campaigns evaluate them.
- Cross-entity runtime read (CB-008 credit-limit family) still deferred.
- The legacy metric-readiness funnel (DataReadinessPage) is frozen-broken pending TSK-937981.
- Rate limiting is not implemented in bc-core — a platform hosted in the cloud (`prod`) must have an ingress in front of it (ALB/WAF or an approved throttler dependency).
