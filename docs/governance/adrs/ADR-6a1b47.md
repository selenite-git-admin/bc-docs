---
uid: DEC-6a1b47
title: "Add OER flavor as second exchange rate source to prove CO convergence"
description: "Open Exchange Rates added as second exchange rate flavor. Different SO structure must produce identical CO — proves canonical convergence."
status: superseded
subdomain: reader-flavors
focus: exchange-rate-convergence-proof
date: 2026-02-28
project: bc-core
domain: database
authority: authoritative
migrated_from: legacy v2 archive
superseded_by: DEC-23d95a
---


# Add OER flavor as second exchange rate source to prove CO convergence

## Context

A single source (ECB) doesn't adequately test the canonical evaluation boundary. Two sources with different SO shapes converging to one CO shape demonstrates the architectural purpose of canonical evaluation.

## Decision

Add Open Exchange Rates (OER) as second flavor for the exchange rate reader. ECB SO and CO are near-identical (field renaming only). OER has different source payload structure but must produce identical CO schema. This proves canonical evaluation adds real value — multi-source convergence to single canonical form.

## Options Considered

N/A

## Consequences

N/A

*Status reconciled 2026-12-24 (DEC-623f8f Amendment 1): superseded by DEC-23d95a. BareCount supplies no public reference data. bc-core 9701c6ad removed the reader. Read at bc-core f754bf41 and bc-db 337f5de8, with the migration ledger and the rulebook read on 2026-12-24.*
