---
uid: DEC-d2583f
decision_code: D679
title: "Dev-phase green slate: clear stale dev tenant bindings to activate CC successors; the provisioning fanout gates future tenants"
description: "Green-slate dev phase: stale dev tenant source-bindings are cleared (reversible), not provisioned, to activate CC successors pre-first-tenant; the provisioning fanout gates future tenants. E3-A/kaveri precedent."
status: decided
date: 2026-10-29
domain: tenants
subdomain: tenants/dev-phase
focus: green-slate activation-provisioning
---

# Dev-phase green slate: clear stale dev tenant bindings to activate CC successors; the provisioning fanout gates future tenants

*Restored on 2026-12-27 from the DevHub record. The record's text is quoted as written.*

## Decision

> During the pre-first-real-tenant DEV phase (green slate), a stale DEV tenant source-binding that gates a canonical-contract successor activation is CLEARED via the governed, reversible unbind (POST /api/tenant-bindings/deactivate, effective_to=now) — it is NOT provisioned. Precedent (E3-A, 2026-10-29): activating cc-das36 v4.0.0 (canonical_id_v1, per-LE) to global active reverse-walked its source contract 019fe42b and gated on an active dev "kaveri" tenant binding (pending_provisioning). The operator ruled kaveri a stale dev binding and authorized clearing it. Because the unbind is SOURCE-keyed (tenant x source x version x env), not CC-keyed, clearing kaveri<->019fe42b also detached kaveri from the other two shared customer-invoice-family canonicals on that source (cc-7174p, cc-dh5d9) — the operator accepted this wider scope as green-slate-consistent and reversible. v4.0.0 is now active; v3.0.0 superseded.</decision_text>
> <parameter name="rationale_text">Zero production tenants exist in the dev phase, so no live tenant-wide evaluation depends on these grains; flipping cc-das36 to v4.0.0 per-LE is the intended DEC-ffbc24 realization with no live regression. Clearing a reversible dev binding is proportionate to a green slate and avoids tenant-schema provisioning that would contradict the dev-phase, no-tenant stance. SAFETY NET (structural, already proved itself here): the governed activation/provisioning fanout GATES any CC-version activation on provisioning every bound ACTIVE tenant — so a future real tenant bound to these sources cannot silently break; it must be provisioned on the v4.0.0 per-LE shape first (TSK-24eb5a: document in the tenant-onboarding SOP; re-binding kaveri is POST /api/tenant-bindings, reversible). FOLLOW-UP (the real fix): a demo/platform-plane proof should not require a GLOBAL CC activation that reaches into tenant source-bindings — plane-scoped CC-version resolution is the design fix (TSK-66ef36, Architect). References DEC-c220e4 (entitlement before first tenant), DEC-89db41 (Demoed plane), DEC-470a41 (RuntimePlane), DEC-ffbc24 (opaque per-LE id).
