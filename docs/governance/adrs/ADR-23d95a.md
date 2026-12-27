---
uid: DEC-23d95a
title: "BareCount supplies no public reference data: observe only the tenant's own source systems (drop ECB, FRED and Open Exchange Rates)"
description: "No platform-supplied public data; FX reference rates come only from the tenant's own ERP. When decided, supersedes DEC-5dfee7 and closes DEC-7bccf6's open item (a)."
status: implemented
date: 2026-12-11T16:33:24.000Z
project: bc-core
domain: contracts
subdomain: sources
focus: public-reference-data
supersedes: DEC-5dfee7
---

# BareCount supplies no public reference data: observe only the tenant's own source systems (drop ECB, FRED and Open Exchange Rates)

> **Decided 2026-12-15.** The owner approved this decision in chat on 2026-12-15, recorded as desk grant 2026-12-15T02-43-21-603Z-a0521521 (text sha256 a05215213862b213fdca272dbc3cea77c2fa13055a02d383bcca703b5a6cee2f). It follows the owner's chat decision of 2026-12-11 to drop public FX. The code removal landed in bc-core pull request 1256 (merge 9701c6adcc29048a5057d6dabac652029b09d7f2). This record supersedes DEC-5dfee7.

## Context

BareCount observes a tenant's own source systems and evaluates metrics on what those systems record. Two earlier decisions brought public data into the platform:

- DEC-5dfee7 (2026-02-27) lets public data sources (ECB, World Bank, FRED and others) connect without credentials, each with a legal and licensing file.
- DEC-7bccf6 (2026-07-30) retired platform-computed FX conversion: the source's own booked conversion is authoritative. It left item (a) open: ECB or RBI reference rates as non-authoritative data for deviation checks, disclosure and cross-checks.

bc-core carries three public-data readers for this: ecb-sdmx, fred-api and oer-api (Open Exchange Rates), in `src/boundary/reader-runtime/executors/`. A live read on 2026-12-11 found no data that references them. On 2026-12-15 the reader flavors (`runtime.reader_flavor`) had 0 rows for ecb, fred, oer, sdmx or fx, and the connector protocols (`runtime.connector_protocol`) held only odata-v2 and odoo-jsonrpc.

## Decision

BareCount supplies no public reference data. It observes only the tenant's own source systems.

1. No public-data reader is part of the platform. The ecb-sdmx, fred-api and oer-api readers, their registry keys and their credential entries are removed from bc-core.
2. An FX reference rate that a metric or a diagnostic needs comes only from the tenant's own ERP, as the rate that system records, and through its own source contract, admission contract and observation contract, like every other source fact.
3. A deviation check against a reference rate (DEC-7bccf6 item (a)) is possible only where the tenant's own system records that reference rate. BareCount does not fetch one.

The owner decided this on 2026-12-11 ("yes drop FX").

## Consequences

- When this decision moves to decided, DEC-5dfee7 is marked superseded in the same commit, and DEC-7bccf6 item (a) is recorded as closed by this decision.
- The ECB and FRED exact-decimal fix (E2 under TSK-26cd1a) is withdrawn: the readers it would have fixed are removed.
- The removal in bc-core is TSK-8ed0a3 (PRG-63 M2.4).
- A tenant that wants a reference-rate comparison onboards the rate table of its own ERP as a source.

## Options Considered

- Keep the public readers as optional, non-authoritative reference data (DEC-7bccf6 item (a)). Rejected: it puts platform-supplied data beside the tenant's records and keeps three readers, their licensing files and their credentials in service for data no tenant uses.
- Keep only ECB. Rejected for the same reasons.

*Status reconciled 2026-12-24 (DEC-623f8f Amendment 1): implemented. bc-core 9701c6ad removed the public readers. The file of DEC-5dfee7 reads superseded. Read at bc-core f754bf41 and bc-db 337f5de8, with the migration ledger and the rulebook read on 2026-12-24.*

## Text recorded in DevHub (kept 2026-12-27)

Contradicts the text above: No. The file above is the authority.

The quotes are the DevHub record as written. A line marked [from rationale_text] comes from the record's rationale.

> 1. BareCount is an observer, not a system of record. It observes only source systems the tenant runs. It does not supply public reference data (central-bank or market FX rates, World Bank, FRED or similar) as a source.
> The approved exact-decimal fix for the ECB and FRED readers (owner, 2026-12-11) is withdrawn, and its engine exception is not requested.
> [from rationale_text] Owner, chat 2026-12-11: "Providing FX source system through platform was very initial idea. Later we realized that tenant's ERP systems have them if they need it. We are observer not system of records." Then: "yes drop FX".
> [from rationale_text] Live read the same day: no source system, reader flavor, admission run, rate table, or observation, canonical or metric contract version refers to ECB, FRED or OER. Only the code remains.
