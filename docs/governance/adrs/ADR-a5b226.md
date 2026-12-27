---
uid: DEC-a5b226
decision_code: D663
title: "GL-account classification is a mandatory, shape-triggered source-onboarding step (DERIVE-vs-DECLARE); account code/prefix is not a valid derive"
status: proposed
date: 2026-10-14
project: bc-core
---
# GL-account classification is a mandatory, shape-triggered source-onboarding step (DERIVE-vs-DECLARE); account code/prefix is not a valid derive

*Restored on 2026-12-27 from the DevHub record. The record's text is quoted as written.*

## Decision

> D1 — SHAPE-TRIGGERED, CONDITIONAL. The GL-account-classification step is MANDATORY iff the source's admission shape declares a GL-account-bearing concept (a journal-entry-line grain carrying account_type_code / ledger_account_identifier). A source without that concept (CRM, HR, support) never triggers it and is skipped cleanly. The trigger is the PRESENCE of the declared concept, not a manual source-kind flag — it cannot be forgotten and the requirement is derived from the declared shape (Invariant IV), self-consistent with the fail-closed rule (classified metrics only bind to GL-account concepts).
>
> D2 — DERIVE-vs-DECLARE, per source and per classification facet. DERIVE where the source carries the distinction in ONE governed native field expressible as a code_lookup value_map (declare the value_map from that field to the canonical classification; no human declaration, no binding rows). DECLARE where the source does not (the classify_by_binding binding, seeded from defaults and confirmed at source-onboarding via the FSV review). Every facet the source's shape requires must resolve as DERIVE (value_map declared) or DECLARE (binding rows present), or the source fails closed and cannot reach classified-metric evaluation.
>
> D3 — Account CODE / PREFIX is NOT a valid DERIVE classifier. Mapping accounts to a classification by their account code or code-prefix is the raw-account-id path (the T2 prohibition — no lower-layer compensation on a raw identifier) and is source-convention-dependent (a syntactic accident of a chart's numbering, not source-independent meaning, Invariant I). A DERIVE value_map is valid only over a GOVERNED native CLASSIFIER field (e.g. a native account-type / account-nature selection). Where only the code/prefix distinguishes, the path is DECLARE (the governed per-account binding), never a code-prefix value_map.
>
> D4 — The step, and its enforcement. DOCS: add the step to source-registration.md and source-and-admission-contract-creation.md (and tenant-onboarding.md where tenant FSV overrides apply). PLATFORM: wire the fail-closed gate so a GL-bearing source cannot reach classified-metric evaluation until classification is resolved per-facet (DEC-c46354 D4b posture).
>
> D5 — Relationships. Extends DEC-c46354/D515 (the classify_by_binding mechanism and its facets) and the generalization anticipated by its D6. Governs the realization of DEC-2a6176 (the receivable_subtype facet, being extended to payable_subtype for the 7-metric family) and realizes DEC-fa7c63 D-1 (the receivable trade-scope). Does not supersede them. Status proposed; Chief co-signs the design act; apply of any DECLARE DB substrate and any decided-status flip remain operator-gated.
