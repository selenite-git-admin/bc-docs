---
uid: DEC-83fda0
title: "Route B — As-of/Stock/Balance metrics via open-item canonical (postings−clearings netting) + unified temporal-gate grammar"
description: "Enable as-of/stock/balance finance metrics via a postings−clearings netting model on open-item canonical surfaces + a single unified temporal-gate grammar; AR-first, phased ADR→declaration→runtime."
status: implemented
date: 2026-06-29T04:40:41.878Z
project: bc-core
domain: contracts
subdomain: as-of-balance
focus: open-item-canonical-netting
supersedes:
  - DEC-c012c0
  - DEC-1db1c7
---

# Route B — As-of/Stock/Balance metrics via open-item canonical (postings−clearings netting) + unified temporal-gate grammar

> **Amendment (decided 2026-12-07).** DEC-e48fde amends this record at these points. Mechanism: balance as of P is the sum of postings less clearings up to P: Where a starting position stands, the sum starts from the starting position. Earlier postings count only through the starting position. DEC-e48fde was decided on 2026-12-07 (desk request 858) and its amendment applies; the Foundation text was updated in the same landing (FND-ERR-019, closed). The amending record governs the parts it amends; the rest of this ADR's text stands.

## Context

Route B (as-of/stock/balance) is the high-impact finance unlock (CB-007: ~30 metrics — AR balance, aging, DSO/DPO/DIO, cash). Foundation anticipates as-of as the Invariant-IV "governed selection artifact" (declared, versioned rule; selected COs recorded in Lineage). The prior sketches D400 (grammar) + D401 (open-item canonical) were proposed-unbuilt and carried a correctness gap: D401's "open-item CC WHERE posting_date ≤ anchor" is currently-open, which is wrong for a historical as-of-P and cannot represent partial payments. The postings−clearings netting closes it Foundation-cleanly (two cumulative sums over immutable COs with a state-cutoff on a monotonic fact — no mutation, correct for any P, partials handled). One unified grammar (the live MCF temporal_gate_shape) avoids carrying three overlapping grammars. AR-first + phased (declaration ahead of the Bar-2-gated runtime) follows one-then-many (D268). Operator-approved 2026-06-29.

## Decision

MECHANISM (open-item canonical via netting): two immutable, neutral canonical surfaces per balance domain — POSTINGS (cc__receivable_posting) + CLEARINGS (cc__receivable_clearing) — at item grain, carrying amount + date (postings also: due_date, status). "Open as-of P" is COMPUTED by netting, never stored: balance-as-of-P = Σ(postings with date ≤ P) − Σ(clearings with date ≤ P). Corrects D401's open-item snapshot (currently-open; wrong for historical P + partials). No mutation (Inv III), no supersession chain. Aging = item-grain netting + bucket_assign by (P − due_date). DSO = secondary-metric DAG (AR-balance ÷ trailing-window credit-sales × days).

GRAMMAR (one authority): the live MCF temporal_gate_shape is the single authority. Add `cumulative_to_date` — the Σ(≤period) netting operand — with a closed-enum `scope` ∈ {all_time, fiscal_year} (all_time = the balance/as-of cumulation; fiscal_year = YTD). `fiscal_quarter` (QTD) is deferred pending a calendar-authoritative quarter stamp — see the Scope-narrowing note below. The cumulation END is the metric's stamped `fiscal_period` grain; the engine compares stamped (fiscal_year, period_number) ordinals and NEVER consults the calendar at metric-eval. Implement PE-MC-6 coherence (+ wire MC_DEFECT_TEMPORAL_GATE_INCOHERENT); fix the dead time_anchor role_kind / C-FX-8 branch. Fold D400 input_selection into it; keep D386 temporality_kind axis + Inspector. Master-Shape change via the governed meta-schema surface.

> **Foundation correction (2026-06-29, SES-8f76ae).** An earlier draft of this ADR proposed `as_of(reference_kind ∈ {posting_date, period_end, evaluation_at, custom_field})` resolving an anchor *date* via `FiscalCalendarService.resolveByLabel` at metric-eval (inherited from the superseded D400). That is **Foundation-incompatible** per `operating-model/fiscal-time-and-temporal-gates.md`: the metric engine MUST NOT consult the calendar stack at evaluation, fiscal period is a stamped `business_field`, and `evaluation_period` is not a fiscal-period source (DEC-1efa47). The corrected, implemented model runs the as-of/cumulative selection entirely on **stamped** `(fiscal_year, period_number)` ordinals against the `fiscal_period` grain — no eval-time resolution. Slice-2 obligation: the postings/clearings CCs declare a `posting_date` field (DEC-a8e8fc) and stamp `fiscal_year` + `period_number` at canonical eval so the ordinal cumulation works.

> **Scope narrowing (Slice 2, 2026-06-29, SES-8f76ae).** The `cumulative_to_date` scope enum ships as `{all_time, fiscal_year}` only; `fiscal_quarter` (QTD) is **deferred**. The calendar substrate carries no quarter — `master.dim_fiscal_period` holds `fiscal_year` + `period_number` but no quarter, and quarter is undefined for the 13- and 52-period variants (`dim_fiscal_calendar.period_count ∈ {4,12,13,52}`). Admitting QTD before a calendar-authoritative quarter stamp exists would let a metric pass authoring/PE-MC and then mis-bucket or fail at runtime — a governance gap rather than max-coverage-without-gaps. QTD is re-admitted by a dedicated step: add `period_quarter` to `dim_fiscal_period` (the D364 seeder computes it per variant, NULL where undefined), stamp it at canonical resolution alongside `period_number`, then restore `fiscal_quarter` to the scope enum and gate the engine fail-closed where the stamp is NULL. The implemented Step-0 enrichment that stamps `period_number` (the prerequisite for `all_time`/`fiscal_year`) is `canonical-resolution.service.ts` `enrichFiscalPeriod`, documented in `operating-model/fiscal-time-and-temporal-gates.md`.

SCOPE + SEQUENCING (AR-first, phased; one-then-many): Slice 0 = this ADR. B-decl = Slice 1 grammar; Slice 2 author postings/clearings surfaces + BUILD the governed single-CC/source-chain tenant-binding path + admit open-item data into pilot1 (the only tenant, phase-1-ar-pilot, currently 0 admitted); Slice 3 author + PE-MC the AR-balance MC. B-runtime = Slice 4 the as-of/netting runtime projector (route-B-scoped Bar-2 crossing). Slice 5 aging; Slice 6+ generalize AP/inventory/cash (status-as-of phase 2).

MAX COVERAGE: the postings−clearings−netting pattern is domain-agnostic (AR→AP→inventory→cash→headcount); coverage scales by instantiation, not redesign.

FOUNDATION: as-of is the Invariant-IV governed selection artifact; balance is a metric boundary act, never a read-time query; Mechanism C (bitemporal in-place mutation) rejected on Invariant III. Consolidates + supersedes D400 (DEC-c012c0) + D401 (DEC-1db1c7); keeps D386 (DEC-952faa). Full design + the 11 governance-gap closures: the route-B comprehensive design doc.

> **Approach clarification + governed-selection gating (2026-06-29 cont., SES-8f76ae).** A deep operator-led problem-framing pass clarified the model and surfaced a Foundation gate that revises the SCOPE + SEQUENCING above.
>
> **Model.** A balance/bucket is a P-parameterized **governed selection over immutable dated facts** — not a stored balance, status, or bucket. The receivable document carries its immutable dates (posting/recognition, clearing, due); "outstanding at P" is *derived* as `clearing-date > P (or null)`, **never** read from a stored status flag — a stored status is as-of-*now* (knowledge time), not as-of-P (effective time), so using it silently misclassifies any historical P (Invariant V). Aging buckets are **date arithmetic** (`P − anchor` in days); fiscal as-of is **period-ordinal** comparison (the `cumulative_to_date` work above); both are governed selections over the same dates, differing only in predicate.
>
> **Base case reuses `arpi` — no new surfaces.** For full clearing (one clearing date; binary open/cleared) `cc__customer_invoice_arpi_slice` already carries posting date, clearing date, and amount. The base-case balance/aging is a governed selection over `arpi`'s existing dated Canonical Objects. The line-entity surfaces authored earlier this session (`oc__receivable_posting_bsad`, `oc__receivable_clearing_bsad`, `cc__receivable_posting`, plus the line-entity `posting date`/`clearing date` BCs) were a **C1 dodge** (a second CC cannot grain on Customer Invoice while `arpi` holds that grain entity) and are **superseded for the base case** — cleanup pending; the line `posting date` BC is semantically a header concept and a withdraw candidate.
>
> **Netting = the partials generalization, deferred.** The postings−clearings netting is not a different model — it is this same selection when clearing is *many* dated+amounted events (partial settlement) instead of one. Deferred until partial settlement is in scope.
>
> **GATING Foundation finding.** The as-of selection is a governed selection artifact in the Invariant-IV sense, and `foundation/the-invariants.md §IV` **reserves** such an artifact as "future definition … does not assume such an artifact exists in the current runtime," while explicitly **disallowing** the read-time alternatives ("latest semantics that resolve at read time," "time-based inference without a declared governed rule," "query-driven selection not represented by a governed artifact" — exactly the stored-status-flag shortcut). Therefore the next build step is **not** an ad-hoc as-of metric/query; it is to **define the governed selection artifact** in Foundation (its versioned shape; the resolved selected-set recorded in Lineage per Invariants IV + VI), then implement it, then express the first aging bucket (`outstanding in last 30 days`, over `arpi`) as its first instance. Whether as-of fact-selection IS that exact reserved artifact or a sibling is itself part of the definition to lock. This revises SCOPE + SEQUENCING above: "author postings/clearings surfaces" (Slice 2) is not the base-case path; define-the-selection-artifact → arpi-aging-proof is.

## Text recorded in DevHub (kept 2026-12-27)

Contradicts the text above: Partially. The file above is the authority.

The quotes are the DevHub record as written. A line marked [from rationale_text] comes from the record's rationale.

> Restore as_of.reference_kind ∈ {posting_date, period_end, evaluation_at, custom_field}; add cumulative_to_date + period_end; add the trailing_window end-anchor; implement PE-MC-6 coherence (+ wire MC_DEFECT_TEMPORAL_GATE_INCOHERENT); fix the dead time_anchor role_kind / C-FX-8 branch.
