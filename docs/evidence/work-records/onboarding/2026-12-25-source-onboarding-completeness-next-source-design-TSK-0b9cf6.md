---
uid: source-onboarding-completeness-next-source-design
title: Source-onboarding completeness for the next source (design)
description: "Design note for TSK-0b9cf6 on DEC-bacbf5 (D624) decision D4: what complete means when the next source is onboarded, the checklist, what exists today and what is missing. Nothing is built; the owner reviews it before any build."
status: drafting
authority: evidentiary
date: 2026-12-25
project: bc-docs
domain: tenant
subdomain: onboarding/source-identity
focus: design
governing_adr: DEC-bacbf5
---

# Source-onboarding completeness for the next source

*Design note, 2026-12-25. Nothing in it is built. **The owner reviews it before any build.** Code was read at bc-core `160bed87` and bc-db `778cbf9`; no live database and no running system was read.*

## What "complete" means

A source is not "onboarded" by a stored flag. It is complete for one run over one date window, when all eight steps of DEC-bacbf5 decision D4 pass on the latest evidence. Each step answers `pass`, `fail` or `unknown` with a reason, and `unknown` is not a pass. Later decisions amend this: the legal entity is fixed at admission, as of the business date (DEC-e48fde, DEC-e98827, DEC-3b5831).

## Checklist and what exists today

| # | Step (D4) | Found today | Missing |
|---|---|---|---|
| 1 | The connection has an owning tenant | Write-once act `POST /connections/:connectionId/owning-tenant`; bc-db migration `0021_connection_owning_tenant` | Nothing found |
| 2 | Connectivity check is a pass and fresh | A connection status in bc-core (`src/registry/connections/`) | The freshness bound, and failing a stale or older check |
| 3 | The reader that will run is fixed and paired with the active contracts | The procedure that creates a reader (chapter Reader Creation) | A recorded configuration hash for the completeness decision |
| 4 | The company key is captured | The reader takes its fetch list from the observation contract (Odoo executor) | The sample read before admission (the probe), and the keyed and refused counts per run |
| 5 | Fact tables are provisioned | `POST /schema-provisioner/onboard-connector` (DEC-95687d) | Its place in one combined answer |
| 6 | Every company key value maps to a legal entity, with a coverage witness | Key domains, declarations and bindings: `/t/source-identity/...` | The coverage witness: none found in bc-core or bc-db |
| 7 | Every mapped legal entity has a fiscal calendar over the whole window | Legal entity writers in bc-core (`src/registry/legal-entity/`) | The check over the window |
| 8 | A historic start is declared | The reader keeps a watermark of where it has reached | A declared historic start |

"Found" means the code is there. It does not mean it was run or proven for a second source.

Also required where the source carries GL accounts: the classification review (Source Registration, step 4; DEC-c46354).

The onboarding chapters today cover the catalog (Source Registration) and the reader (Reader Creation). No chapter in `docs/onboarding/` gives the eight steps as one procedure.

## Missing across all steps

- **The completeness report** (D7, phase 1): one read that answers all eight steps. None was found.
- **The gate** (D7, phase 2): refusing a run before admission when a step is not a pass. None was found.
- **The screen** (D7, phase 3) in bc-admin.

## Proposed order for the next source

1. Before any build, name the source and answer: does it have a company key, is it a record field or a request scope, and does it offer its own company list?
2. Record steps 1 and 6 through the existing writers.
3. Build the coverage witness and the read-only report, and run the report on Kaveri first.
4. Build the gate after the report is true on Kaveri, then use both for the next source.

A second source of a different shape must onboard with no engine change (DEC-bacbf5, Foundation gate).

## Questions for the owner

1. Which source is next?
2. May a next source be admitted while the report exists but the gate does not?
