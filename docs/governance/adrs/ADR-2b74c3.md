---
uid: DEC-2b74c3
title: "Retire `metric.metric_definition` and remove its server read paths (amends `DEC-80eade`)"
description: "Retires `metric.metric_definition` with owner approval, drops it in `bc-db` migration `0254` with rollback, removes its server read paths, and amends `DEC-80eade` by replacing only clause (3)."
status: proposed
date: 2026-12-27
project: platform
domain: metrics
subdomain: metrics/catalog
focus: schema
---

# Retire `metric.metric_definition` and remove its server read paths (amends `DEC-80eade`)

## Context

`DEC-80eade` (2026-09-19) established `mcf.*` as the single metric corpus and retired the legacy `contract.metric_contract*` and `metric.*` authoring tables. Clause `(3)` kept `metric.metric_definition` only because it held 2,271 rows in the golden database at that date. It also had 30+ consumers and was extended by ADRs. In dev, the table already held 0 rows after the greenfield wipe (`TSK-20f5e1`).

This follows the live Foundation and Metric Directory model (`DEC-346ae7` Amendment 1, 2026-12-17). Under that model, a metric's meaning is owned by the Metric Directory member version that the MCF metric contract version realizes. `bc-db` migration `0079` cleared the pre-launch metric corpus while preserving a sealed backup. Server read paths are removed and owner approval is recorded. Dropping `metric.metric_definition` in `bc-db` migration `0254` (with rollback) finishes the single-corpus retirement inside the RL-165 (RUL-7ab1c2) window. This avoids leaving a dead legacy registry table in the platform database. Amending `DEC-80eade` in place replaces only clause `(3)` so the rest of `DEC-80eade`'s legacy-retirement rulings remain intact.

## Decision

### 1. `metric.metric_definition` is retired

With owner approval, the legacy table `metric.metric_definition` is retired.

### 2. Database drop with rollback

`bc-db` migration `0254` (inside the RL-165 (RUL-7ab1c2) window `0249`–`0255`) drops `metric.metric_definition`, paired with a rollback migration.

### 3. Server read paths removed

All `bc-core` server read paths that read `metric.metric_definition` are removed.

### 4. Scoped amendment to `DEC-80eade`

This decision **amends `DEC-80eade` in place** and replaces **only** clause `(3)` of `DEC-80eade`'s `Decision` section. Every other clause of `DEC-80eade` stands unchanged.

- **Replaced clause of `DEC-80eade` (verbatim from `docs/governance/adrs/ADR-80eade.md`):**
  > `(3) metric.metric_definition is KEPT (separate populated registry, 2271 rows in golden, 30+ consumers, still extended by ADRs);`

- **Replacement clause `(3)`:** `metric.metric_definition` is retired with owner approval. `bc-db` migration `0254` drops it with a rollback migration, and its server read paths are removed.

- **What stays of `DEC-80eade`:**
  - The platform keeps one metric corpus (`mcf.*`) on an abandon-do-not-translate basis.
  - Clause `(1)` stands: `contract.metric_contract`, `contract.metric_contract_version`, `contract.metric_contract_approval`, and `contract.chain_trace` remain retired.
  - Clause `(2)` stands: legacy `metric.*` authoring tables remain retired.
  - Clause `(4)` stands: MCF adjacent machinery, `readiness_ledger`, `metric_discipline`, and non-metric contract families stay, subject to separate decisions.
  - The `bc-core` / DB-Foundation ownership split stands.
  - The abandonment of the ARPI MCF-to-legacy writer stands.
  - `DEC-80eade`'s supersessions (`DEC-3f093f`, `DEC-61f7c8`, `DEC-7b15c7`, `DEC-7bdd03`, `DEC-b54a43`) all stand.
