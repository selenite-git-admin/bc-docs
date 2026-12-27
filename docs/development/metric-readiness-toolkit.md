---
id: metric-readiness-toolkit
order: 41
title: "Metric Readiness Toolkit"
status: drafting
authority: authoritative
depends_on: [devhub, decision-and-change-procedure]
governing_sources:
  - Tenancy and Binding (operating-model)
  - Metric Catalog (operating-model)
  - Quality Gates and Chain Integrity (operating-model)
governing_adrs:
  - DEC-b049f6 (MCF-native readiness projection replaces the legacy metric funnel, dials, and Landscape source; supersedes DEC-a8b33e, DEC-28b176, DEC-4ca5a5; Amendment 1 deletes the retired 410 routes)
  - DEC-a8b33e (Superseded by DEC-b049f6)
  - DEC-4ca5a5 (Superseded by DEC-b049f6)
  - DEC-28b176 (Superseded by DEC-b049f6)
  - DEC-bebaec (D305 — Chain Completeness SSOT) — **SUPERSEDED for this chapter (Runtime Spine R3, D481).**
    `contract.chain_status` was never populated and has been DROPPED; the toolkit's lifecycle counts come
    from the D397 ladder (`MetricFunnelService.getLadder()`), and MCF-governed metrics are evidenced by the
    Metric Activation certificate (DEC-7ab22b), not by chain_status. Per-MCV chain diagnostics now live in
    `mcf.mcv_chain_status` (see DEC-1e55d3 for the SSOT split, and DEC-a6cdae for the chain-readiness
    vs data-readiness program boundary that this chapter's dials sit inside). The prior line — "the readiness toolkit reads chain_status, never recomputes" —
    described a table that no longer exists.
  - DEC-ebf0b4 (D268 — Session Discipline; bind operations require explicit approval per DB Change Protocol)
errata_referenced: []
v2_sources: []
diagrams: []
---

# Metric Readiness Toolkit

The set of bc-core endpoints, bc-admin surfaces, and DevHub MCP tools that answer the operator's daily questions about the metric catalog and a tenant's pilot:

- *How many MCs in the catalog are end-to-end shippable?*
- *How many are bound to this tenant?*
- *How many are producing?*
- *Why isn't this MC producing — chain bug, mapping bug, or missing source data?*
- *Which unbound MCs would produce immediately if bound?*
- *Which authoring-shape bugs (type-mismatch / no-mapping) does the catalog still carry?*

Every endpoint is read-only except the binding endpoint, which requires explicit approval per the [DB Change Protocol](../foundation/the-contract-grammar.md).

## Five pillars, one verb each

The toolkit lives across five non-overlapping pillars. Each owns one operational question:

| Pillar | Owns | Surface |
|---|---|---|
| **Readiness** | Replaced by `GET /api/registry/mcf/readiness-projection` | `/api/admin/readiness/*` deleted under DEC-b049f6 Amendment 1 |
| **Tenant Metrics** | Retired | `/api/admin/tenant-metrics/*` deleted under DEC-b049f6 Amendment 1 |
| **Test Bench** | Legacy test-bench routes retired | The two legacy test-bench routes were deleted under DEC-b049f6 Amendment 1 |
| **Inspector** | "Read-only chain provenance per MC" | `/api/admin/inspection/*` |
| **Schema Provisioner** | "Chain-walk-driven onboarding + reconcile" | `/api/schema-provisioner/*` |

The Readiness pillar (the subject of this chapter) is the daily diagnostic. Tenant Metrics is the per-MC drill that the dials link into. Test Bench is the explicit invocation primitive when an operator wants to actually run the chain or evaluate one metric. Inspector is the per-MC chain-provenance view (read-only). Schema Provisioner is the automated onboarding path; the Readiness `bind` endpoint is its curated counterpart.

## Canonical 7-stage funnel — the truth source these dials project from

`MetricFunnelService.getLadder()` and `GET /api/admin/registry/funnel-ladder` are retired and deleted under DEC-b049f6 (Amendment 1). The platform readiness view is `GET /api/registry/mcf/readiness-projection`.

The seven stages, each a strict subset of the previous:

| # | Stage | Predicate (summary) |
|---|---|---|
| 1 | Seed Metrics | non-deprecated `metric.metric_definition` |
| 2 | Contracted Metrics | `contract.metric_contract` is retired under DEC-80eade (replaced by `mcf.*`). |
| 3 | Active Metrics | Stage 2 ∩ ≥1 `metric_contract_version.governance_state_code='active'` |
| 4 | Platform Ready Metrics | Stage 3 ∩ chain complete ∩ formula uses supported primitives ∩ audit not failed ∩ MLS-14 passes |
| 5 | Tenant Ready Metrics | Stage 4 ∩ active `tenant.contract_binding` for current version |
| 6 | Tenant Evaluated Metrics | Stage 5 ∩ gate-read `progression.metric_evaluation` accepted |
| 7 | Live Metrics | Stage 6 ∩ fresh fact rows linked through `metric_snapshot_index` |

Stages 1-4 are platform-wide; stages 5-7 are tenant-scoped. Side buckets capture every stage drop plus one off-funnel concern (`orphan_contracts`).

How the dials below project onto the ladder:

| Dial field | Canonical stage | Source expression |
|---|---|---|
| `Catalog Readiness.totalMcs` | Stage 3 (Active) | `ladder.stages.active` |
| `Catalog Readiness.chainComplete` | Stage 3 minus `chainIncomplete` side bucket | `ladder.stages.active - ladder.sideBuckets.chainIncomplete` |
| `Catalog Readiness.formulaSupported` | Stage 3 minus `formulaUnsupported` side bucket | `ladder.stages.active - ladder.sideBuckets.formulaUnsupported` |
| `Catalog Readiness.ready` | Stage 4 (Platform Ready) | `ladder.stages.platformReady` |
| `Tenant Readiness.bound` | Stage 5 (Tenant Ready) | `ladder.stages.tenantReady` |
| `Tenant Readiness.producing` | Stage 7 (Live) | `ladder.stages.live` |
| `Tenant Readiness.activeBindingsRaw` | Stage 5 + `staleBindings` side bucket | `ladder.stages.tenantReady + ladder.sideBuckets.staleBindings` |
| `Tenant Readiness.staleBindings` | Stage 4→5 drop | `ladder.sideBuckets.staleBindings` |
| `Tenant Readiness.wouldProduceIfBound` | Off-funnel formula-token diagnostic | per-token audit walk (not part of the ladder) |
| `tenant-metrics/snapshot.rows[].stage` | Per-row Stage 5/6/7 classification | `FunnelMembership` from `getLadder({ includeMembership: true })` |

DEC-b049f6 superseded DEC-4ca5a5 (the `/catalog/metrics/landscape` funnel page). Platform readiness reads from `GET /api/registry/mcf/readiness-projection`.

## The three dials (Readiness pillar)

DEC-b049f6 superseded DEC-28b176 and retired the three-dial endpoints.

### Dial 1 — Catalog Readiness

`GET /api/admin/readiness/catalog` was deleted under DEC-b049f6 Amendment 1. Use `GET /api/registry/mcf/readiness-projection`.

### Dial 2 — Tenant Pilot Scope

`GET /api/admin/readiness/tenant` was deleted under DEC-b049f6 Amendment 1.

### Dial 3 — Pilot Health

This dial is retired under DEC-b049f6.

## Per-formula-token audit (strict diagnostic)

`GET /api/admin/readiness/tenant/:slug/formula-token-audit` was deleted under DEC-b049f6 Amendment 1.

## Curated binding (Readiness pillar's only writer)

`GET /api/admin/readiness/tenant/:slug/binding-candidates` and `POST /api/admin/readiness/tenant/:slug/bind` were deleted under DEC-b049f6 Amendment 1.

The complementary path is Schema Provisioner's `POST /api/schema-provisioner/onboard-connector`, which walks the chain forward from a connector and binds everything reachable. It's the right shape for tenant onboarding when the tenant should activate the full chain.

After binding, a separate reconcile call provisions `fact.ms_*_v*` tables: `POST /api/schema-provisioner/nightly-reconcile` (idempotent; affects all tenants that need provisioning).

## When to use which

| Question | Endpoint |
|---|---|
| "What is the platform readiness view?" | `GET /api/registry/mcf/readiness-projection` (DEC-b049f6) |
| "Show me the chain status detail" | `GET /api/registry/mcf/chain-status` (DEC-b049f6) |
| "Show me the chain provenance for this MC" | `GET /admin/inspection/header/...` (and other Inspector views) |
| "Onboard this connector to this tenant" | `POST /schema-provisioner/onboard-connector` |

## DevHub MCP wrappers

| Tool | Wraps |
|---|---|
| `devhub_readiness_dial` | `GET /api/registry/mcf/readiness-projection` (DEC-b049f6) |
| `devhub_formula_token_audit` | Retired (underlying route deleted under DEC-b049f6 Amendment 1) |
| `devhub_tenant_bind_metrics` | Retired (underlying route deleted under DEC-b049f6 Amendment 1) |

## Deprecations

`GET /api/admin/test-bench/survey-mcs` (introduced SES-61f2f6) was a per-subfunction 8-layer audit. It is subsumed by the Readiness pillar:

- The 8-layer breakdown is redundant with the four-gate audit (no_mapping / type_mismatch / null_in_tenant / structural)
- The per-MC operational view is `/admin/tenant-metrics/snapshot`
- The binding-candidates view is `/admin/readiness/tenant/<slug>/binding-candidates`

The route is removed in commit `<filled at deprecation time>`; the `ArSurveyService` source file is also dropped.

## Operating cadence

- **Per session (Claude or operator)**: open session → call `devhub_readiness_dial` for the relevant tenant → if a number is wrong, call `devhub_formula_token_audit` to see why → fix or bind → re-call dial to verify movement → close session.
- **Weekly**: re-run `devhub_formula_token_audit` for each tenant; watch the `null_in_tenant / type_mismatch / no_mapping` breakdown for drift; file follow-ups when reason categories change unexpectedly.
- **Per change**: when an MC, CC, or BF is added or modified, the audit is the verification. Don't trust the engine's "evaluation accepted" alone — check the audit too, because the engine accepts numerically-coerced strings (e.g. `Number("2025") = 2025`) which the audit correctly flags as `type_mismatch`.

## Cross-references

- ADR: [DEC-28b176 (D394)](../governance/adrs/ADR-28b176.md) — full design rationale and the predicate-tightening journey
- Operating model: [Tenancy and Binding](../operating-model/tenancy-and-binding.md) — what `tenant.contract_binding` is and how it relates to the chain
- Operating model: [Metric Catalog](../operating-model/metric-catalog.md) — the catalog primitives the toolkit reads from
- Demo plan: [CFO Pack Demo Plan](../evidence/work-records/operating-model/demo-plan-cfo-pack.md) — the toolkit's role in delivering the CFO Pack demo
