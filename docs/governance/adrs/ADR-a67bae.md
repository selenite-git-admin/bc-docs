---
uid: DEC-a67bae
title: "Locked lane taxonomy — L1–L10 boundaries, not-a-lane register, retirement list (amends D581)"
description: "Locks the D581 onboarding lanes to strict one-lane-per-surface boundaries, registers what is not-a-lane and what is retired; no audit runway (certification is an L6 capability, not a lane)."
status: implemented
date: 2026-08-24T05:41:42.464Z
project: platform
domain: sources
subdomain: onboarding-runway
focus: scoping
---

# Locked lane taxonomy — L1–L10 boundaries, not-a-lane register, retirement list (amends D581)

## Context

Mid-journey changes had eroded confidence in the D581 onboarding lanes; the operator asked to clean scope BEFORE building any tooling over it — tooling on an unclear taxonomy only automates the confusion. A grounded enumeration (not memory) showed the platform is three macro-domains and the lanes correctly model only onboarding; the "overlapping/unclear small lanes" feeling traced to two knots (the 3-generation metric surface; the 4-way integrity tangle) plus retired debris (`metric_audit.*`) masquerading as a live gap. Verification against ground TWICE overturned confident-but-wrong findings — the proposed "audit runway" (retired substrate) and an L7 "drift" that was really dual-baseline divergence — which is itself the argument for the downstream machine object: it can only earn trust if every probe verifies against a single authoritative source. Hence the dual-DDL-baseline (TSK-237f9d) is the true root-cause blocker and gates the machine-object build (Phase M).

## Decision

Amends DEC-ce4314/D581 (does NOT supersede it — the organizing decision remains valid). From a grounded coverage map (every bc-core @Controller + platform DDL table + devhub tool, diffed against the 10 lane READMEs), the onboarding runway scope is locked:

1. LANE SET = L1–L10, unchanged in count. No 11th lane. Assignment rule = STRICT ONE-LANE-PER-SURFACE (a controller/table belongs to exactly one lane; a surface that appears to serve two lanes is a signal to split responsibility, not to dual-tag).

2. CERTIFICATION IS NOT A LANE. External metric-audit was retired by DEC-c48b0f/D541; its in-process replacement — certification (`mcf.certification_record`; panel-2 certifies the frozen package before activation) — is a CAPABILITY of L6 / the metric-lifecycle, not an onboarding artifact family. There is NO audit runway.

3. NOT-A-LANE REGISTER (out of scope, per D581's own carve-out — these are what lanes depend on / run on / are governed by): runtime & execution (`/t/*` engines, tenant `progression`/`fact`/`evidence`); privacy & retention (`operations.*` nullification/PII/DSAR); platform masters & dims (`master.*`); platform ops & admin (`admin/*`, support, pricing, infrastructure, test_bench, schema-provisioner, telemetry).

4. RETIREMENT LIST (dead code to remove, NOT to lane): (a) legacy pre-MCF `metric.*` schema + ctrls `metric-catalog` / `metric-catalog/definitions` / `metric-definitions` / `metric-reference` (superseded by L6 MCF + L8 directory); (b) retired external-audit `metric_audit.*` schema + `mcf/metric-audit-*` ctrls (D541 — MUST carve out the still-live certification substrate before any drop; controller-by-controller live-vs-dead split, not a blind schema drop); (c) dead SAP source-reference ctrls `onboarding` + `sap-reference/*` (D564 Odoo-only; SAP stays only in the D525 audit lane).

5. Per-lane boundary corrections recorded; 5 candidate doc≠code drift findings adjudicated — 2 real fixes applied to READMEs (L10 envelope→progression per D369; L5 resolve-canonical→`t/ccv2-resolve`), 2 RECLASSIFIED to the dual-DDL-baseline root cause (L7 `runtime.connection`, L9 `contract.chain_status` — not doc errors but baseline divergence), 1 annotation (views cited as tables).

## Authority artifacts

In `barecount-devhub`:
- `artifacts/lanes/LOCKED-LANE-TAXONOMY-2026-08-24.md` — this decision, in full.
- `artifacts/lanes/COVERAGE-MAP-lane-scope-2026-08-24.md` — the grounded evidence.
- `artifacts/lanes/DESIGN-lane-framework-machine-governed-2026-08-24.md` — the machine-object build that will MODEL this taxonomy (Phase M), gated on the DDL-baseline fix TSK-237f9d.

## Related

- DEC-ce4314 / D581 — the organizing decision this amends (10 source-classified lanes).
- DEC-c48b0f / D541 — retired external metric-audit → certification.
- D564 (SAP retirement, Odoo-only) · D525 (SAP audit lane) · D369 (envelope→progression).

## Amendment 1 — L8 lane label (2026-09-19)

**L8 is renamed "Metric Registration / Directory" → "Metric Directory"** (operator-directed). This is a **label-only** refinement: L8's scope (`metric_directory.*`; seed → directory member → realized MCF authority), its strict one-lane-per-surface boundary, and the locked **L1–L10 count are unchanged** — so the taxonomy this ADR locks is not altered. The rename reconciles the lane label with the readiness SSOT (`implementation/platform-readiness-program.md`) and the shipped bc-admin **Metric Directory** UI (bc-admin PR #45: tabbed Family/Group/Member directory + member provenance + governed create doors, incl. the M12 authoring panel). **Rationale for "Directory" over "Registry":** this lane is a *reference* catalog — like Business Concepts, its members are *referenced*, not *registered*; "Registry" wrongly implies registration. The authority artifacts above (`LOCKED-LANE-TAXONOMY-2026-08-24.md`, `COVERAGE-MAP-lane-scope-2026-08-24.md`, the lane READMEs) and DEC-ce4314/D581's lane list are updated to read "Metric Directory". (Supersedes the intermediate "Metric Registry" label used briefly on 2026-09-19.)

## Amendment 2 (2026-12-17): the metric life cycle in the Foundation

The original text above stays as decided and is not rewritten.

AUTHORITY: recorded operator grant `2026-12-17T10-34-10-332Z-a7219021`, text sha256 `a72190213ac9d551ee7b6b91ff65d09c07a03a1c0574defda0b46a80a566dbfd`, method totp.

In item 2, 'panel-2 certifies the frozen package before activation' reads 'the certification panel reviews the frozen package and flags; no version reaches active unless it is Demoed'.

*Status reconciled 2026-12-03 (DEC-623f8f Amendment 1): in_progress — L1-L10 lane set locked; certification-not-a-lane recorded; used as ownership axis in the readiness SSOT. Left: Item 4 retirement list not executed: controllers metric-catalog, metric-catalog/definitions, metric-reference still in bc-core src; legacy metric.metric_definition and metric_audit.* schemas still li….*

*Status reconciled 2026-12-24 (DEC-623f8f Amendment 1): implemented. DEC-80eade carries the retirement of the legacy metric corpus. TSK-b25ca0 carries the old catalog screens. The owner dropped the unbuilt part on 2026-12-24. Read at bc-docs 54498b0 on 2026-12-24.*
