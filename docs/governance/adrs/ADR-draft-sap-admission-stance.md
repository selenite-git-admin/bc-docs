---
title: "SAP data admission stance (December 2026 revalidation)"
description: "Proposed successor to the superseded DEC-d2cdb9 pointer: BareCount's reading of SAP's published terms (not legal advice) on candidate read paths, DEC-0a614d dormant OData executors preserved, and a reader rule banning LLM- or agent-driven direct SAP API calls."
status: proposed
date: 2026-12-19
project: bc-docs
domain: sources
subdomain: sap
focus: governance
---

# SAP data admission stance (December 2026 revalidation)

> **Draft status (`proposed`) — awaiting owner decision.** No DevHub decision UID has been minted yet (`devhub_decision_record` has not been run). This draft replaces the superseded pointer to `DEC-d2cdb9` (superseded by `DEC-b390ef` on 2026-08-23) while keeping `DEC-0a614d`'s dormant real-SAP OData executors unchanged.
>
> **What this record is and is not.** Statements that BareCount "may connect" by a path are **BareCount's reading of SAP's published terms, not legal advice**. A customer's own SAP contract, and the customer's counsel, confirm that reading before a customer connects BareCount. **No live SAP connection exists today**: the real-SAP OData executors are dormant (`DEC-0a614d`) and no SAP source is live. Facts below were rechecked against public SAP pages on 2026-12-21; anything that rests only on a login-gated SAP note (me.sap.com) or on third-party commentary is marked **unconfirmed**.

## Context

In April 2026, `DEC-d2cdb9` (D384) recorded BareCount's initial SAP admission stance under the SAP API Policy and SAP Note 3255746. On 2026-08-23, `DEC-b390ef` formally superseded `DEC-d2cdb9` as part of retiring SAP as a live source and expunging synthetic SAP catalogs (`DEC-ea9bdc` / D564). On 2026-09-06, `DEC-0a614d` explicitly retained `SapOdataV4Executor` and `SapOdataV2Executor` in a dormant state in `bc-core` for future real SAP tenants under `D524` (`DEC-58b56c`). That left `sap-licensing-reference.md`, `sap-s4hana.md`, and `sap-ecc/index.md` pointing to a superseded ADR with no active governance record.

A December 2026 revalidation (2026-12-19, rechecked claim by claim on 2026-12-21) against public SAP sources established five material updates:

1. **Technical enforcement of the ODP-RFC ban:** SAP's ODP FAQ (`https://d.dam.sap.com/x/mtLbmjf/SAP_Operational_Data_Provisioning__ODP_.pdf`, read 2026-12-21) lists SAP Note 3255746 as the informative note "Unpermitted usage of ODP Data Replication APIs", and SAP Security Note 3748819 (CVE-2026-44754, "Missing caller identification check-in for ODP Data Replication APIs", released 9 June 2026; `https://support.sap.com/en/my-support/knowledge-base/security-notes-news/june-2026.html`, read 2026-12-21) makes SAP check every ODP-RFC call and reject unauthorised ones. SAP Note 3731818 provides a time-limited option to revert to unrestricted ODP-RFC calls, which the FAQ says expires on **31 December 2027** (an earlier draft said 2026-12-31; wrong). The opt-out report name `RODPS_REPL_SECUREACCESS_OPTOUT` appears only in third-party documentation: **unconfirmed**. The note texts themselves are login-gated and were not read.
2. **ODP-over-OData (`ODP-OData`) is listed by SAP as an alternative:** SAP's ODP FAQ (question 8 and 15, `https://d.dam.sap.com/x/mtLbmjf/SAP_Operational_Data_Provisioning__ODP_.pdf`, read 2026-12-21) names ODP via OData API as a way to move data from **on-premise** SAP systems to third-party destinations, with full and delta loads, and says it is not affected by the ODP-RFC patch. BareCount's reading is that this gives a candidate delta-capable read path on SAP ECC and S/4HANA On-Premise with SAP Gateway. Applicability to S/4HANA Private Cloud is **unconfirmed**.
3. **`SAP_COM_0531` is not used:** Communication Scenario `SAP_COM_0531` (*SAP Datasphere - ABAP CDS Extraction - OData Integration*) is a Datasphere extraction scenario. An earlier draft called it deprecated on S/4HANA Cloud Public Edition; **no SAP page found says so**, and SAP's Datasphere connectivity guide (v2026.24, 2026-12-08, `https://help.sap.com/doc/5395a89391ff4332b7eedd5d6a2fc7d3/cloud/en-US/4e1c1e1d5d1947f5875e93e7597c4f4c.pdf`, read 2026-12-21) still lists it as a current prerequisite. BareCount does not design around it, as a BareCount choice: it is a bulk extraction scenario, and Published OData APIs fit the Documented Use framing better.
4. **Autonomous and generative AI API restriction:** SAP API Policy v.4.2026a **§2.2.2** (`https://help.sap.com/doc/sap-api-policy/latest/en-US/API_Policy_latest.pdf`, read 2026-12-21; section number confirmed from the policy text; SAP's user-group overview dates the policy 27 April 2026) prohibits API use for interaction or integration with (semi-)autonomous or generative AI systems that plan, select, or execute sequences of API calls, and for scraping, harvesting, or systematic and/or large-scale data extraction or replication, except through SAP-endorsed architectures.
5. **Documented Use, one confirmed OData limit, BDC:** the API Policy (§1.1, §1.2) restricts Published APIs to Documented Use. SAP KBA 3658248 (`https://userapps.support.sap.com/sap/support/knowledge/en/3658248`, read 2026-12-21; S/4HANA Cloud Public Edition) states a custom OData service is limited to 5,000 records per fetch; earlier-listed limits (8,000-character URLs, 500 MB payloads, HTTP 429 throttling) are **unconfirmed**. SAP's Business Data Cloud FAQ (`https://d.dam.sap.com/x/M5w5v8n/External_-_SAP_Business_Data_Cloud_FAQ_v2.pdf`, read 2026-12-21) says Datasphere and SAP Analytics Cloud are offered as BDC components and existing customers continue; the claim that standalone sales ended for new CPEA/BTPEA/PAYG agreements on 2026-01-01 is **unconfirmed**, as are the BDC Connect supplement clauses on onward distribution, IP assertion and telemetry.

## Decision

1. **Replace the superseded `DEC-d2cdb9` pointer.** Once decided by the owner, this record serves as BareCount's active SAP data admission stance, replacing the superseded `DEC-d2cdb9` reference across `sap-licensing-reference.md`, `sap-s4hana.md`, and `sap-ecc/index.md`.
2. **Preserve `DEC-0a614d` unchanged.** `SapOdataV4Executor` and `SapOdataV2Executor` remain dormant in `bc-core` until a real SAP tenant grants access under `D524` (`DEC-58b56c`). No live SAP source catalog or synthetic SAP path is reinstated.
3. **Candidate read-only SAP admission paths (BareCount's reading; subject to per-tenant clearance against the customer's contract and counsel):**
   - `sap-s4-cloud-odata`: Published OData V4/V2 APIs listed on SAP Business Accelerator Hub (`https://api.sap.com/`) via customer-configured Communication Arrangements (`SAP_COM_xxxx`), scoped strictly to contracted metric fields and incremental date filters, in bounded pages (5,000 records per fetch for custom OData services, SAP KBA 3658248) with adaptive backoff as engineering practice. Not `SAP_COM_0531`.
   - `sap-s4-onprem-cds`: Released CDS OData Published APIs or **ODP-over-OData (`ODP-OData`)** via SAP Gateway on S/4HANA On-Premise (Private Cloud: ODP-OData unconfirmed).
   - `sap-ecc-odata-v2` / `sap-ecc-odp-odata` / Customer ABAP Transport (Indirect Static Read): Gateway-published OData V2, ODP-over-OData (where `SAP_GWFND` is present), or customer-initiated one-way ABAP export run under a customer-licensed SAP user with zero write-back.
   - Customer-owned **SAP Integration Suite** delivery (where the customer already holds a BTP subscription).
   - `sap-bdc-connect`: Remains **parked** until a flagship BDC tenant requests it and a separate SAP partnership and supplement review completes.
4. **Prohibited paths:** ODP-RFC modules (SAP rejects unauthorised calls since Note 3748819 / `CVE-2026-44754`), undocumented or internal OData/RFC endpoints, direct database reads, screen scraping, and write-back document creation without explicit customer Digital Access licensing.
5. **Reader Rule — No LLM- or agent-driven direct SAP API calls:** Every SAP reader in BareCount MUST execute only pre-declared, deterministic Admission Contract queries with fixed endpoints, fixed projections (`$select`), and bounded filters. No large language model, autonomous agent, or generative AI component may plan, select, compose, or execute direct API calls against any customer SAP system. Any AI capability in BareCount may read only already-admitted, governed BareCount records. This is a hard rule of the reader boundary, not advisory guidance.
6. **Narrow observation posture:** BareCount operates strictly as a contracted metric observation layer, never as a bulk ERP database extractor. Every admission request pulls only the entities and fields required by active metric contracts.

## Consequences

- Restores a single, auditable SAP admission authority once decided by the owner, closing the governance gap left by `DEC-b390ef`.
- Keeps `SapOdataV4Executor` and `SapOdataV2Executor` dormant and untouched under `DEC-0a614d`.
- Establishes an explicit reader-boundary invariant (no LLM/agent direct SAP API calls) consistent with BareCount's reading of API Policy §2.2.2.
- Before the first real SAP tenant connects, `SapOdataV4Executor` must close the documented readiness gaps: OAuth 2.0 `client_credentials` verification, X.509 mTLS support, 5,000-record pagination enforcement, and adaptive HTTP 429 backoff.
- If SAP becomes an active go-to-market vertical, BareCount should evaluate SAP PartnerEdge and the SAP Integration and Certification Center (SAP ICC) for test environments and certification. What those programmes provide is **unconfirmed**: the sap.com programme pages refused automated access on 2026-12-21.
- Before any customer connects, that customer's own SAP contract and counsel confirm BareCount's reading (including whether the read volume stays within Documented Use and §2.2.2(b)). Until then no SAP connection is live.

## Alternatives Considered

- **Leave `DEC-d2cdb9` superseded with no successor:** Rejected; leaves active source-system reference pages pointing to a retired ADR.
- **Reinstate SAP as a live source now:** Rejected; contradicts `D524` (`DEC-58b56c`) and `DEC-0a614d`.
- **Adopt `SAP_COM_0531` or BDC Connect as the default S/4HANA Cloud path:** Rejected; `SAP_COM_0531` is a Datasphere bulk-extraction scenario and BDC Connect requires a BDC subscription plus formal SAP partner terms.
