---
uid: DEC-b049f6
title: "MCF-native readiness projection replaces the legacy metric funnel, dials, and Landscape source — F-021/F-023 disposition"
description: "One thin read-model projection over existing SSOTs (seed ledger, MCV governance states, certification records, mcv_chain_status overlay) replaces MetricFunnelService.getLadder() and every surface that made it canonical; legacy funnel/dial endpoints retire 410-Gone; residue shown as a mandatory labelled sub-line; nightly seed-ledger reconcile added. Supersedes DEC-a8b33e (D397), DEC-28b176, DEC-4ca5a5."
status: implemented
date: 2026-08-03T00:31:26.816Z
project: bc-core
domain: metrics
subdomain: metric-lifecycle/readiness
focus: read-model
supersedes:
  - DEC-a8b33e
  - DEC-28b176
  - DEC-4ca5a5
---

# MCF-native readiness projection replaces the legacy metric funnel, dials, and Landscape source — F-021/F-023 disposition

> **Amendment (decided 2026-12-10, desk request 914, grant `2026-12-10T13-39-31-310Z-adc62c98`, text SHA-256 `adc62c989d2a855aa9c5aa238d33d07b4765713d2ff0284a092e851c9feb88b1`).** DEC-b049f6 amends itself at Amendment 1, below: the routes that point 2 left answering 410 Gone are deleted, so they answer "not found". The projection (point 1), the supersessions (point 3) and the seed-ledger reconcile (point 4) stand as decided.

## Context

The funnel preserved a vocabulary that no longer matches the substrate; a crash-only fix would satisfy availability while leaving the authority defect intact (Codex). A projection over SSOTs cannot drift the way the funnel did — every number is a GROUP BY, and substrate changes break it loudly at review time rather than silently at verdict time. Closing F-021 and F-023 together is the both-or-neither condition of the ratification.

## Decision

F-021/F-023 DISPOSITION (ratified fast-lane; design memo DESIGN-MEMO-dial-repair-F021-F023.md at devhub e86c3ef, sha256 fb3c9adc…; Codex disposition ACCEPTED WITH BOUNDARY for Option A, 2026-08-03).

1. THE PROJECTION. A new read-model service (McfReadinessProjectionService) computes the platform readiness view as GROUP BYs over existing SSOTs and NOTHING else: reservoir stages from `mcf.seed_metric.status_code`; authoring stages from `mcf.metric_contract_version.governance_state_code` (draft / review / approved / audit_pending-"awaiting certification" / active); the certified-active split from certification records — **"certified-active" = active MCV + live certification-era `audit_admit` cert; `metric_transition`-only historical actives are a SEPARATE, MANDATORY labelled sub-line** (Codex point 2: never silently merged) until their standing resolves (TSK-fa743d); a chain-health overlay from `mcf.mcv_chain_status` verdict counts — **display-only, never a hidden gate** (Codex boundary; DEC-1e55d3 two-surfaces rule). Tenant runtime-producing counts are NOT platform lifecycle authority and stay off this projection (DEC-57c6d9); they arrive later as a tenant/runtime overlay.

2. RETIREMENTS (the same defect surface travels together — Codex boundary). `MetricFunnelService.getLadder()` and its "sole owner of the ladder's truth" authority; the legacy funnel + readiness-dial endpoints (410 Gone, M17/D547 pattern — strictly better than today's crash); the `mls-14-predicate`; ALL direct `contract.chain_status` reads in the readiness family (incl. metric-readiness.service and the metric-catalog-reader joins), not just getLadder() callers; the tenant-metrics and mls-backfill dependencies on the ladder. bc-admin Landscape repoints to the projection in a follow-up PR (today it consumes a surface that throws; 410 is an improvement in the interim).

3. SUPERSESSIONS. This decision supersedes DEC-a8b33e (D397 canonical 7-stage ladder + single-service ownership), DEC-28b176 (three-dial readiness model), and DEC-4ca5a5 (Metric Landscape reading getLadder as truth) — all three flipped to superseded in the same bc-docs commit (D370 rule 1). Legacy MLS/funnel IMPLEMENTATION claims directly conflicting with the projection are marked historical where touched; the broad MLS ADR-family settlement is DEFERRED to Phase 3's authority ranking (Codex point 4).

4. SEED-LEDGER RECONCILE (Codex point 3). `SeedMetricLedgerService.reconcile()` (forward-only, already built) joins the nightly scheduler step alongside chain-status refresh — the stale `published=6` vs 85 actives was a governance-visible omission. Reconcile remains an explicit act; the scheduler invocation is its cadence, not a new authority.

5. WHAT THIS IS NOT. Not a new lifecycle authority (a projection may never verdict); not a Phase 2/3 expansion; no production data mutation; counts in the memo (271/85/55) are memo-provided pending implementation-review evidence (Codex evidence basis).

Build flow: this ADR → scoped bc-core branch/PR (Codex review) → operator merge → bc-admin follow-up PR → ledger E-9 closes F-021/F-023.

## Amendment 1 (2026-12-10): retired routes are deleted, not kept as 410 refusals

The original text above stays as decided and is not rewritten.

**What the operator decided.** In chat on 2026-12-10, the operator said: "Yes, delete the 410 routes and amend DEC-b049f6." Grant `2026-12-10T13-39-31-310Z-adc62c98` (text SHA-256 `adc62c989d2a855aa9c5aa238d33d07b4765713d2ff0284a092e851c9feb88b1`), on desk request 914, covers this amendment and the auditor's merge of the pull request that amends it.

**What changes.** Point 2 kept the legacy funnel, readiness-dial and tenant-metrics endpoints as explicit 410 Gone refusals (the M17 and D547 pattern) because "today it consumes a surface that throws; 410 is an improvement in the interim". The interim is over. No caller in bc-admin or bc-portal uses these routes (the search is under "Evidence" below), and a route that only answers 410 is code that every change must still carry and check. Those routes are deleted and a caller now gets "not found". Rule 2 of the original text no longer calls for 410 refusals; it calls for deletion.

**Routes deleted by this amendment** (the engine change, bc-core unit R12 of PRG-63): `GET /admin/readiness/catalog`, `GET /admin/readiness/tenant`, `GET /admin/readiness/tenant/:slug/binding-candidates`, `POST /admin/readiness/tenant/:slug/bind`, `GET /admin/readiness/tenant/:slug/formula-token-audit`, `GET /admin/tenant-metrics/tenants`, `GET /admin/tenant-metrics/snapshot` and `GET /admin/registry/funnel-ladder`, with the other stubs of the same kind that answer 410 for the retired metric corpus (the metric display-name rename, member knowledge, the three retired MLS gate routes and the two legacy test-bench routes).

**What stays for now.** `GET /registry/metric-readiness/resolve-definition/:mcId` and `GET /registry/metric-readiness/chain-detail/:mcId` still answer 410 because bc-admin calls both (`ContractRedirect.tsx` and `formula-audit.ts`). They are deleted in the pull request that moves those two bc-admin calls to `GET /api/registry/mcf/chain-status`.

**What this is not.** It changes no stored value and no contract. Replacements are as in the original text: the platform view is `GET /api/registry/mcf/readiness-projection`, and chain detail is `GET /api/registry/mcf/chain-status`.

**Evidence for "no caller".** The route set it covers is the one listed under "Routes deleted by this amendment" and nothing else: the five `/admin/readiness` routes, the two `/admin/tenant-metrics` routes, `/admin/registry/funnel-ladder`, the display-name rename, the member knowledge route, the three retired MLS gate and backfill routes and the two legacy test-bench routes. The command, run in each repository's `src` folder at the pinned commit:

`git grep -n -E "mls/gate|signature-hash-backfill|admin/readiness|admin/tenant-metrics|admin/test-bench|funnel-ladder|metric-contracts/[^ ]*/display-name|members/[^ ]*/knowledge|dispatch-ready-for-tenant|evaluate-mc-for-tenant" <commit> -- src`

| Repository | Commit | Matches |
|---|---|---|
| bc-admin | `aa092783deb4c0f10686693f250c0f75d15d5e8b` | 0 |
| bc-portal | `1400f9ac80643f7d39fb11101831bef5f76bfd93` | 0 |

The two `metric-readiness` routes are not in that set because bc-admin calls them; they are named under "What stays for now".
