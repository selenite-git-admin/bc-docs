---
title: "SAP data admission stance (December 2026 revalidation)"
description: "Proposed successor to the superseded DEC-d2cdb9 pointer: governs sanctioned SAP read paths, preserves DEC-0a614d dormant OData executors, and states the reader rule banning LLM- or agent-driven direct SAP API calls."
status: proposed
date: 2026-12-19
project: bc-docs
domain: sources
subdomain: sap
focus: governance
---

# SAP data admission stance (December 2026 revalidation)

> **Draft status (`proposed`) — awaiting owner decision.** No DevHub decision UID has been minted yet (`devhub_decision_record` has not been run). This draft replaces the superseded pointer to `DEC-d2cdb9` (superseded by `DEC-b390ef` on 2026-08-23) while keeping `DEC-0a614d`'s dormant real-SAP OData executors unchanged.

## Context

In April 2026, `DEC-d2cdb9` (D384) recorded BareCount's initial SAP admission stance under SAP API Policy v.4/2026 and SAP Note 3255746. On 2026-08-23, `DEC-b390ef` formally superseded `DEC-d2cdb9` as part of retiring SAP as a live source and expunging synthetic SAP catalogs (`DEC-ea9bdc` / D564). On 2026-09-06, `DEC-0a614d` explicitly retained `SapOdataV4Executor` and `SapOdataV2Executor` in a dormant state in `bc-core` for future real SAP tenants under `D524` (`DEC-58b56c`). That left `sap-licensing-reference.md`, `sap-s4hana.md`, and `sap-ecc/index.md` pointing to a superseded ADR with no active governance record.

A December 2026 revalidation (2026-12-19) against public SAP sources established five material updates:

1. **Technical enforcement of the ODP-RFC ban:** SAP Note 3255746 (`https://me.sap.com/notes/3255746`, read 2026-12-19) moved from policy restriction to technical enforcement via June 2026 Security Patch Day note SAP Note 3748819 (`https://me.sap.com/notes/3748819`, read 2026-12-19) addressing `CVE-2026-44754` (`https://nvd.nist.gov/vuln/detail/CVE-2026-44754`, read 2026-12-19), which adds caller identification checks blocking non-SAP ODP-RFC calls. SAP Note 3731818 (`https://me.sap.com/notes/3731818`, read 2026-12-19) provides a temporary opt-out report (`RODPS_REPL_SECUREACCESS_OPTOUT`); its exact expiry date of 2026-12-31 is **unconfirmed** against primary SAP Note text.
2. **ODP-over-OData (`ODP-OData`) is a permitted alternative:** SAP Note 3255746 prohibits third-party ODP-RFC, not ODP-over-OData. On SAP ECC, S/4HANA On-Premise, and S/4HANA Private Cloud with SAP Gateway, ODP-over-OData is a compliant, delta-capable read path (`https://me.sap.com/notes/3255746`, read 2026-12-19).
3. **`SAP_COM_0531` is deprecated:** On S/4HANA Cloud Public Edition, Communication Scenario `SAP_COM_0531` (*SAP Datasphere - ABAP CDS Extraction - OData Integration*) is marked deprecated (`https://help.sap.com/docs/SAP_S4HANA_CLOUD`, read 2026-12-19). BareCount must not design around it.
4. **Autonomous and generative AI API restriction:** SAP API Policy v.4/2026 (`https://help.sap.com/doc/sap-api-policy/latest/en-US/API_Policy_latest.pdf`, read 2026-12-19; exact section numbering `§2.2.2` **unconfirmed** against direct PDF text) restricts using SAP APIs for (semi-)autonomous or generative AI systems that plan, select, or execute sequences of API calls outside SAP-endorsed frameworks.
5. **Documented Use, OData limits, and BDC consolidation:** SAP API Policy v.4/2026 restricts Published APIs to Documented Use and prohibits systematic or large-scale extraction outside SAP-endorsed architectures. SAP KBA 3658248 (`https://me.sap.com/notes/3658248`, read 2026-12-19) documents S/4HANA Cloud OData limits of 5,000 records per fetch, 8,000-character URLs, and 500 MB payloads. Standalone SAP Datasphere and SAP Analytics Cloud ended for new CPEA/BTPEA/PAYG agreements effective 2026-01-01 in favor of SAP Business Data Cloud (BDC) Capacity Units (`https://www.sap.com/products/data-cloud/business-data-cloud.html`, read 2026-12-19); exact BDC Connect supplement clauses on onward distribution, IP assertion, and telemetry disclosure remain **unconfirmed** pending direct review of the SAP BDC Cloud Service Supplement.

## Decision

1. **Replace the superseded `DEC-d2cdb9` pointer.** Once decided by the owner, this record serves as BareCount's active SAP data admission stance, replacing the superseded `DEC-d2cdb9` reference across `sap-licensing-reference.md`, `sap-s4hana.md`, and `sap-ecc/index.md`.
2. **Preserve `DEC-0a614d` unchanged.** `SapOdataV4Executor` and `SapOdataV2Executor` remain dormant in `bc-core` until a real SAP tenant grants access under `D524` (`DEC-58b56c`). No live SAP source catalog or synthetic SAP path is reinstated.
3. **Permitted read-only SAP admission paths (subject to per-tenant clearance):**
   - `sap-s4-cloud-odata`: Published OData V4/V2 APIs listed on SAP Business Accelerator Hub (`https://api.sap.com/`, read 2026-12-19) via customer-configured Communication Arrangements (`SAP_COM_xxxx`), scoped strictly to contracted metric fields and incremental date filters, respecting S/4HANA Cloud OData limits (5,000 records per fetch, HTTP 429 backoff). Never `SAP_COM_0531`.
   - `sap-s4-onprem-cds`: Released CDS OData Published APIs or **ODP-over-OData (`ODP-OData`)** via SAP Gateway on S/4HANA On-Premise and S/4HANA Private Cloud.
   - `sap-ecc-odata-v2` / `sap-ecc-odp-odata` / Customer ABAP Transport (Indirect Static Read): Gateway-published OData V2, ODP-over-OData (where `SAP_GWFND` is present), or customer-initiated one-way ABAP export run under a customer-licensed SAP user with zero write-back.
   - Customer-owned **SAP Integration Suite** delivery (where the customer already holds a BTP subscription).
   - `sap-bdc-connect`: Remains **parked** until a flagship BDC tenant requests it and a separate SAP partnership and supplement review completes.
4. **Prohibited paths:** ODP-RFC modules (blocked by SAP Note 3255746 and SAP Note 3748819 / `CVE-2026-44754`), undocumented or internal OData/RFC endpoints, direct database reads, screen scraping, and write-back document creation without explicit customer Digital Access licensing.
5. **Reader Rule — No LLM- or agent-driven direct SAP API calls:** Every SAP reader in BareCount MUST execute only pre-declared, deterministic Admission Contract queries with fixed endpoints, fixed projections (`$select`), and bounded filters. No large language model, autonomous agent, or generative AI component may plan, select, compose, or execute direct API calls against any customer SAP system. Any AI capability in BareCount may read only already-admitted, governed BareCount records. This is a hard rule of the reader boundary, not advisory guidance.
6. **Narrow observation posture:** BareCount operates strictly as a contracted metric observation layer, never as a bulk ERP database extractor. Every admission request pulls only the entities and fields required by active metric contracts.

## Consequences

- Restores a single, auditable SAP admission authority once decided by the owner, closing the governance gap left by `DEC-b390ef`.
- Keeps `SapOdataV4Executor` and `SapOdataV2Executor` dormant and untouched under `DEC-0a614d`.
- Establishes an explicit reader-boundary invariant (no LLM/agent direct SAP API calls) aligned with SAP API Policy v.4/2026.
- Before the first real SAP tenant connects, `SapOdataV4Executor` must close the documented readiness gaps: OAuth 2.0 `client_credentials` verification, X.509 mTLS support, 5,000-record pagination enforcement, and adaptive HTTP 429 backoff.
- If SAP becomes an active go-to-market vertical, BareCount should evaluate **SAP PartnerEdge (Build)** (`https://www.sap.com/partners/partner-program.html`, read 2026-12-19) for legal Test, Demo, and Development (TDD) S/4HANA Cloud environments and **SAP Integration and Certification Center (SAP ICC)** (`https://www.sap.com/partners/partner-program/certification-technical-services.html`, read 2026-12-19) for enterprise certification.

## Alternatives Considered

- **Leave `DEC-d2cdb9` superseded with no successor:** Rejected; leaves active source-system reference pages pointing to a retired ADR.
- **Reinstate SAP as a live source now:** Rejected; contradicts `D524` (`DEC-58b56c`) and `DEC-0a614d`.
- **Adopt `SAP_COM_0531` or BDC Connect as the default S/4HANA Cloud path:** Rejected; `SAP_COM_0531` is deprecated and BDC Connect requires a BDC subscription plus formal SAP partner terms.
