---
uid: SRC-saplic1
slug: sap-licensing-reference
title: "SAP Licensing & Public Catalogue Reference"
description: "SAP source-admission appendix. Vendor legal and catalogue facts must be verified during source onboarding."
type: source-systems
status: verification_required
domain: enterprise-erp
subdomain: sap
focus: governance
proof_status: designed
last_verified_at: 2026-12-21
official_docs_url: https://help.sap.com/doc/sap-api-policy/latest/en-US/API_Policy_latest.pdf
reader_flavors: []
admission_contract_versions: []
governing_adrs:
  - DEC-d2cdb9   # D384 — superseded by DEC-b390ef (2026-08-23); proposed successor: ADR-draft-sap-admission-stance.md
  - DEC-0a614d   # Dormant real-SAP OData executors retained
  - DEC-6cb4f3   # D385 — Source Systems framework
supersedes: legacy-v2/reference/sources/sap/
---

# SAP Licensing & Public Catalogue Reference

> Verification note: This appendix is BareCount's **reading of SAP's published terms**, revalidated against public SAP sources on 2026-12-21 (first pass 2026-12-19). It is **not legal advice and not formal SAP licensing advice**. Where this page says BareCount "may connect" by a given path, that is BareCount's own reading; **a customer's own SAP contract, and the customer's counsel, must confirm it before a customer connects BareCount**, and SAP policy and catalogue status are re-verified during source onboarding. **No live SAP connection exists today:** the real-SAP OData executors are dormant ([ADR-0a614d](../../governance/adrs/ADR-0a614d.md), `DEC-0a614d`), so everything below describes planned and candidate paths. Statements that rest only on a login-gated SAP page (me.sap.com notes) or on third-party commentary are marked **unconfirmed**. `DEC-d2cdb9` (D384) was superseded on 2026-08-23 by `DEC-b390ef`; a proposed successor stance is drafted in [ADR-draft-sap-admission-stance.md](../../governance/adrs/ADR-draft-sap-admission-stance.md) (awaiting owner decision).

This page consolidates the SAP-side reference material that informs the SAP source pages — [sap-s4hana](sap-s4hana.md), [sap-ecc](sap-ecc/index.md), [sap-bw4hana](sap-bw4hana.md), [sap-successfactors](sap-successfactors.md), [sap-dm](sap-dm.md). It is **appendix material**: it explains what SAP's own rules say so BareCount's onboarding playbook can reference the correct framing without reproducing it on every source page.

The proposed successor admission stance is **[ADR-draft-sap-admission-stance.md](../../governance/adrs/ADR-draft-sap-admission-stance.md)** (replacing the superseded pointer to `DEC-d2cdb9`) — read that first for BareCount's reader rules. This page provides the supporting vendor context.

---

## 1. SAP API Policy v.4.2026a — short pointer

SAP's API Policy (document label **v.4.2026a**; SAP's user-group overview states it was published on 27 April 2026, [overview deck](https://assets.dm.ux.sap.com/sap-user-groups/pdfs/260530_sap_api_policy_overview.pdf), read 2026-12-21) is at [API_Policy_latest.pdf](https://help.sap.com/doc/sap-api-policy/latest/en-US/API_Policy_latest.pdf) (read 2026-12-21). Under §1.1 and §1.2 it makes **Published APIs** (those on SAP Business Accelerator Hub or identified in product documentation) available for their **Documented Use**, and forbids customer and third-party applications from invoking APIs that are not Published APIs (internal, private, or reserved-client interfaces) unless the documentation or SAP authorises it. §2.2.2 additionally prohibits scraping, harvesting, or systematic and/or large-scale data extraction or replication, except through SAP-endorsed architectures (see 1.1). §2.1 says SAP documents rate limits, quotas and bulk-extraction preconditions per API in the product documentation.

### 1.1 Autonomous and generative AI restriction & BareCount Reader Rule

SAP API Policy **§2.2.2** (read 2026-12-21, [PDF text](https://help.sap.com/doc/sap-api-policy/latest/en-US/API_Policy_latest.pdf)) prohibits API use for interaction or integration with **(semi-)autonomous or generative AI systems that plan, select, or execute sequences of API calls**, and (separately) for scraping, harvesting, or systematic and/or large-scale data extraction or replication — in both cases **except through and within the limits of SAP-endorsed architectures, data services, or service-specific pathways** expressly identified for those purposes. The section number is confirmed against the policy text.

**Rule of the reader:** Every SAP reader in BareCount MUST execute only pre-declared, deterministic Admission Contract queries with fixed endpoints, fixed projections (`$select`), and bounded filters. No LLM, autonomous agent, or generative AI component may plan, select, compose, or execute direct API calls against a customer SAP system. Any AI capability in BareCount reads only already-admitted, governed BareCount records.

### 1.2 Documented Use & S/4HANA Cloud OData limits

Because the API Policy ties Published APIs to Documented Use, and §2.2.2(b) restricts systematic and/or large-scale extraction outside SAP-endorsed pathways, BareCount's **reading** is that it should operate strictly as a **narrow, contracted metric observation layer** (fixed fields, bounded filters) rather than a bulk ERP extractor. Whether a given customer's read volume stays within Documented Use is a point for that customer's contract and counsel; this page does not decide it. The one OData limit we could confirm from a public SAP page is **KBA 3658248** ([page](https://userapps.support.sap.com/sap/support/knowledge/en/3658248), read 2026-12-21; product: S/4HANA Cloud Public Edition): a *custom OData service* is limited to **5,000 records per fetch**. Other limits that earlier drafts listed — 8,000-character OData V4 URLs, 500 MB payloads, HTTP 429 throttling, and that the 5,000 cap cannot be raised — are **unconfirmed**: the public KBA text does not state them and the notes that might are behind SAP login. Adaptive backoff and bounded pages remain BareCount engineering practice, not an SAP-stated requirement.


Communication Scenario **`SAP_COM_0531`** (*SAP Datasphere - ABAP CDS Extraction - OData Integration*) is a Datasphere-oriented extraction scenario; SAP's Datasphere connectivity guide (document version 2026.24, 2026-12-08, [PDF](https://help.sap.com/doc/5395a89391ff4332b7eedd5d6a2fc7d3/cloud/en-US/4e1c1e1d5d1947f5875e93e7597c4f4c.pdf), read 2026-12-21) still lists it as a current prerequisite, and we found **no SAP page marking it deprecated** (an earlier draft said "Deprecated": **unconfirmed**, withdrawn). BareCount does not use `SAP_COM_0531`: it is a bulk CDS-extraction scenario for Datasphere, and BareCount's reading is that Published OData APIs read through a customer's own Communication Arrangement fit the Documented Use framing better.

### 1.3 SAP Business Data Cloud (BDC) & BDC Connect (2026 update)

SAP's Business Data Cloud FAQ (last updated 13 July 2026, [PDF](https://d.dam.sap.com/x/M5w5v8n/External_-_SAP_Business_Data_Cloud_FAQ_v2.pdf), read 2026-12-21) says SAP Datasphere and SAP Analytics Cloud are now offered as key components of **SAP Business Data Cloud (BDC)**, and that existing customers continue without interruption. The claim that standalone Datasphere and SAC were **removed for new CPEA, BTPEA and PAYG agreements effective 2026-01-01** comes from third-party commentary only and is **unconfirmed**. **BDC Connect** provides bidirectional, zero-copy sharing of data products with partner platforms; the same SAP FAQ names Databricks and Snowflake among them, which is **confirmed**. Specific BDC Connect contractual clauses reported in secondary commentary (prohibition on onward distribution, SAP IP assertion over Data Products, mandatory usage telemetry) are **unconfirmed** pending direct review of the SAP BDC Cloud Service Supplement. BareCount keeps `sap-bdc-connect` **parked** until a BDC customer sponsors a formal partnership and contract review.

---

## 2. Indirect Access

### 2.1 What it is

Indirect access occurs when users or systems interact with SAP software through a **non-SAP intermediary** rather than directly through SAP's own user interface. This includes:

- Third-party applications reading or writing SAP data.
- Bots, sensors, IoT devices creating SAP documents.
- Middleware / integration platforms connecting to SAP.
- Custom portals or apps built on SAP data.

### 2.2 SAP's "Use" definition

> SAP's April 2018 Indirect Access Guide (footnote 2, "SAP's On Premise Contractual Definition of Use"; [PDF](https://news.sap.com/wp-content/blogs.dir/1/files/Indirect_Access_Guide_for_SAP_Installed_Base.pdf), read 2026-12-21) defines "Use" to include accessing the software or displaying information resulting from it, whether through an interface delivered with the software, a licensee or third-party interface, or another intermediary system.

Read broadly, this covers programmatic access by third-party systems like BareCount; it is the contractual frame under which SAP measures indirect access. Note that the guide is dated April 2018 and its examples use the *legacy pricing model*, so it may not match a customer's current contract.

### 2.3 Risk categories under SAP's framework

| BareCount's risk reading | Examples |
|---|---|
| **High** | RFC extraction by third-party tools (banned by SAP Note 3255746); unlicensed programmatic access by external systems; Named User sharing/multiplexing; automated document creation without Digital Access licensing |
| **Medium** | OData access by external systems (defensible if read-only, but the broad "Use" definition creates ambiguity unless operating under a sanctioned Communication Arrangement); API-based metadata extraction (gray area absent a sanctioned path) |
| **Low** | Customer-initiated data exports (Indirect Static Read); customer-licensed SAP Integration Suite orchestration; self-service ABAP reports run by licensed customer users |

Under the proposed successor stance ([ADR-draft-sap-admission-stance.md](../../governance/adrs/ADR-draft-sap-admission-stance.md)), BareCount routes admission only through sanctioned read-only paths.

### 2.4 Indirect Static Read exemption

SAP's Indirect Access Guide (footnote 3, [PDF](https://news.sap.com/wp-content/blogs.dir/1/files/Indirect_Access_Guide_for_SAP_Installed_Base.pdf), read 2026-12-21) describes **Indirect Static Read**: information exported from an SAP system (excluding SAP Business Warehouse or a third-party runtime database) to a non-SAP system under a predefined query, which SAP's policy says need not be licensed **as long as all** of these criteria hold:

1. **The query was created by an individual licensed to use the SAP ERP system** from which the information is exported.
2. **It runs automatically on a scheduled basis.**
3. **The use of the exported information by the non-SAP system or its users does not result in updates to, or trigger processing capabilities of, the SAP ERP system.**

BareCount's **reading**: the customer ABAP-transport path (a customer-built `ZBCNT_*` report, created and scheduled by the customer under a licensed user, exporting JSON one way to BareCount) is the closest fit to these criteria. Direct BareCount-to-SAP API calls are a different scenario that this guide does not address; whether they are covered depends on the customer's contract and the API Policy, not on this exemption. The guide describes Indirect Static Read as SAP policy; it is not a contract term, so the customer's own SAP contract governs.

### 2.5 How SAP measures indirect access

The SAP audit process:

1. SAP requests tables from the customer's SAP system.
2. Creates a register of all interfaces connecting to/from the SAP core.
3. Analyzes extracted data + interviews system owners.
4. Identifies whether feeds originate from SAP or non-SAP systems.
5. Determines presence of users not covered by Professional / Limited / equivalent named-user licences.

**SAP Passport Tool** is SAP's official measurement tool — covers SAP ABAP, NetWeaver Java, SAP Cloud Platform (Neo), UI5, HANA. It differentiates SAP-created documents from external documents. Note that SAP Passport serves SAP's interests; independent measurement is recommended for customers preparing for an audit.

---

## 3. Digital Access (document-based licensing)

### 3.1 What it is

SAP introduced Digital Access (new ERP pricing, 10 April 2018 per the Indirect Access Guide) as an alternative to user-based licensing for indirect scenarios. Instead of counting named users, the model charges on **creation** of documents of nine document types, counted at line-item level and weighted by a multiplier (SAP User Groups deck of 14 Oct 2020, [PDF](https://assets.dm.ux.sap.com/webinars/sap-user-groups-k4u/pdfs/20201014_digital_access.pdf), read 2026-12-21; the current SAP Digital Access policy page refused automated access and was **not read**).

### 3.2 The nine charged document types

1. Sales Document (sales order, contract, quote line items; scheduling agreement releases)
2. Purchase Document (purchase order and requisition line items; scheduling agreement releases)
3. Invoice Document (billing document, billing document request, supplier invoice line items)
4. Manufacturing Document (production order, process order, repetitive manufacturing confirmation)
5. Material Document (material document line items)
6. Quality Management Document (defect, quality notification, inspection results)
7. Service & Maintenance Document (maintenance, service orders, notifications, confirmations, warranty claim)
8. Financial Document (financial document item)
9. Time Management Document (time sheet and time management records)

An earlier draft of this page listed a different nine (for example "Quality Inspection Lots", "Goods Movements"); that list did not match SAP's published table and is replaced by the list above. SAP's current policy may differ; check the customer's contract.

### 3.3 Key exemption — reads, updates, deletes

SAP's deck states that license calculation is based on weighted numbers of initially created Documents and that **Read, Update, or Delete Documents are not counted**; only creation triggers licensing.

BareCount's **reading** is that its observation work only reads, so Digital Access creation charges should not arise; the customer's own contract confirms this.

If BareCount's Action Engine ever creates SAP documents (out of scope today), Digital Access licensing would have to be settled in the customer contract before activation.

### 3.4 Pricing options

| Model | Detail |
|---|---|
| Per-document volume packs | Charged per document created |
| Unlimited flat-fee licences | Fixed fee regardless of volume |
| DAAP (Digital Access Adoption Program) | 90% discount in SAP's 2020 deck when licensing at least 100% of estimated document use; SAP's deck says DAAP was extended through 31 Dec 2021 and is **not applicable to S/4HANA Cloud**; ASUG reported a further extension through 2022. A claim that DAAP is "indefinitely extended" is **unconfirmed** — no public SAP source found. Current availability: ask SAP or the customer's account team. |

### 3.5 What does NOT count as Digital Access

- ABAP extensions made by the customer / partner — internal call, not external.
- Logging into a client app — counts as logging into the digital core with a licensed user.
- Documents created by a licensed SAP user through direct interaction — direct, not indirect.
- Read-only data access (queries, reports, exports) — with caveats noted in §2.3 and the Indirect Static Read criteria in §2.4.

---

## 4. SAP Note 3255746 & Note 3748819 — ODP-RFC ban and technical enforcement

### 4.1 Policy ban and June 2026 technical enforcement

SAP's ODP FAQ (November 2026, v2.00 April 2026; [PDF](https://d.dam.sap.com/x/mtLbmjf/SAP_Operational_Data_Provisioning__ODP_.pdf), read 2026-12-21) states that the RFC modules of the ODP Data Replication API (**ODP-RFC**) were designed exclusively for data transfer between SAP applications, lack strict caller identification of permitted SAP-internal applications, and were misused by customer and third-party applications. **SAP Note 3255746** is listed there as the informative note "Unpermitted usage of ODP Data Replication APIs"; the note text itself is login-gated (me.sap.com) and was not read.

SAP moved to **technical enforcement** with **SAP Security Note 3748819** (CVE-2026-44754, "Missing caller identification check-in for ODP Data Replication APIs"; released 9 June 2026, Medium, CVSS 6.6; [SAP Security Patch Day June 2026](https://support.sap.com/en/my-support/knowledge-base/security-notes-news/june-2026.html), read 2026-12-21). The patch checks every ODP-RFC call against patterns of authorised subscriber types and rejects unauthorised calls; code corrections are in Note 3635619. **SAP Note 3731818** provides a time-limited option to revert to unrestricted ODP-RFC calls, which SAP's FAQ says expires on **31 December 2027**, at the customer's own risk. (An earlier draft said 2026-12-31; that was wrong.) The name of the opt-out report (`RODPS_REPL_SECUREACCESS_OPTOUT`) appears only in third-party documentation and is **unconfirmed**. Note 3439624 provides SAP's self-assessment report for identifying unpermitted ODP-RFC calls.


### 4.2 ODP-over-OData (`ODP-OData`) — permitted alternative

SAP's ODP FAQ (question 8) lists **ODP via OData API (`ODP-OData`)** as a supported alternative: direct data egress from **on-premise SAP systems** to third-party destinations, with full and delta loads, and states that ODP-OData is not affected by the ODP-RFC patch (question 15; [PDF](https://d.dam.sap.com/x/mtLbmjf/SAP_Operational_Data_Provisioning__ODP_.pdf), read 2026-12-21). BareCount's reading is that this makes ODP-over-OData a candidate delta-capable read path on SAP ECC and S/4HANA On-Premise with SAP Gateway. That it also applies to **S/4HANA Private Cloud** is **unconfirmed** (SAP's FAQ says "on-premise").

### 4.3 Key restrictions

- Strict usage prohibitions and technical caller-identification blocks on third-party ODP-RFC extraction.
- SAP reserves the right to conduct audits (the API Policy §3 also allows SAP to monitor API usage and throttle, suspend or terminate access).
- SAP states that reverting to unrestricted ODP-RFC calls is "at the customer's risk" (FAQ question 16).

### 4.4 SAP-sanctioned alternatives

Under BareCount's proposed successor stance ([ADR-draft-sap-admission-stance.md](../../governance/adrs/ADR-draft-sap-admission-stance.md)), BareCount uses the following candidate read-only paths instead of ODP-RFC:

| Path | When |
|---|---|
| **Published OData APIs (Business Accelerator Hub)** | S/4HANA Cloud (Public + Private Edition); preferred for new tenants (BareCount does not use `SAP_COM_0531`) |
| **CDS Published OData APIs or ODP-over-OData (`ODP-OData`)** | S/4HANA on-prem with SAP Gateway (Private Cloud: ODP-OData **unconfirmed**) |
| **Customer ABAP Transport (Indirect Static Read)** | ECC and on-prem S/4 — customer runs report under their own licensed user |
| **Customer SAP Integration Suite** | Customers running licensed BTP alongside ECC or S/4 |
| **BDC Connect** | Parked — tenants on SAP Business Data Cloud (separate partnership and supplement review required) |

### 4.5 BareCount rule

BareCount **never** uses ODP-RFC for data extraction from customer SAP systems. The historical `bc-sdg` simulator was archived on 2026-09-06 ([ADR-0a614d](../../governance/adrs/ADR-0a614d.md)).

---

## 4A. Vendor-side legitimacy (SAP PartnerEdge & SAP ICC)

BareCount's **reading** is that customer-authorized OData connections (via a customer's own Communication Arrangement) or Indirect Static Read exports are not published by SAP as requiring BareCount to hold an SAP partnership; the customer's own contract confirms this. For enterprise sales and real-system verification, two SAP programmes are relevant:

- **SAP PartnerEdge (Build)**: SAP's partner support portal has a "Test, Demo & Development" tab for partners' Cloud test, demo and development licences ([page](https://support.sap.com/content/s4m/help/pship/tdd.html), read 2026-12-21). That these include legal S/4HANA Cloud TDD environments for BareCount's use is **unconfirmed** (the sap.com programme page refused automated access); BareCount has not joined PartnerEdge.
- **SAP Integration and Certification Center (SAP ICC)** ([SAP certification page](https://www.sap.com/partners/partner-program/certify-my-solution), refused automated access, **not read**): per search-result summaries of that page, ICC certification of S/4HANA Cloud Public Edition integrations concerns use of released SAP APIs. Claims that it reduces procurement friction or unlocks SAP Store eligibility are **unconfirmed**. BareCount holds no SAP certification.

---

## 5. SAP user types

### 5.1 The five user types

| Type | Logon access | Password expiration | Password change | SSO support |
|---|---|---|---|---|
| Dialog | GUI/RFC | Yes | Yes | Yes |
| System | RFC only | No | No | No |
| Service | GUI/RFC | No | No | No |
| Communications | RFC | Yes | Yes | Yes |
| Reference | None | N/A | N/A | N/A |

### 5.2 Key distinctions

- **System** is appropriate for automated machine connections (background jobs, system-to-system) — no GUI, no password expiration. Common for service accounts under sanctioned API paths.
- **Communications** is for an end user (with password change capability) who also connects by RFC. Activating password-expiration policies can break RFC connections unexpectedly.
- **Service** users can work in the GUI without password flow; suitable for emergency admin access. Does not generate SSO logon tickets.
- **Reference** users enable role inheritance via the user profile's Roles tab; can complicate authorisation traceability.
- **Dialog** is for human interactive use; not appropriate for BareCount machine access.

### 5.3 BareCount-side guidance

For customer-granted SAP access under sanctioned paths:

- **Communication User** (the modern S/4HANA Cloud equivalent of "System" or "Communications" — created in the Communication Arrangement onboarding flow) is the right service identity. See [sap-s4hana §7](sap-s4hana.md) for the onboarding sequence.
- **System** user type is the on-prem equivalent for ECC + S/4 on-prem.
- **Never use Dialog or Service** — these are for human interactive use.

Misclassification (e.g. running BareCount admission under a customer's Named User credential) is a customer-side licensing violation. BareCount onboarding must surface this.

---

## 6. Public catalogue sources for SAP metadata

BareCount seeds its SAP source catalogue from **public sources** — no customer system contact required. This is essential for pre-population: a prospect's first interaction with BareCount can show what BareCount knows about S/4HANA before they grant any system access.

### 6.1 SAP ABAP ATC Cloudification Repository (GitHub)

Open-source repository maintained by SAP that lists released and classic APIs for SAP Cloud ERP. Apache 2.0 licence. Updated regularly via GitHub Actions.

| Aspect | Detail |
|---|---|
| Repository | `https://github.com/SAP/abap-atc-cr-cv-s4hc` |
| Files | `objectReleaseInfoLatest.json` (Cloud public), `objectReleaseInfo_PCELatest.json` (Cloud Private), `objectClassifications_SAP.json` (ATC check 3565942) |
| Coverage | 44,541 total entries; 7,927 DDLS (CDS view definitions); 7,626 released CDS views; 6,801 I_ interface views; 242 C_ consumption views |
| Module distribution (I_ views) | FI 1,094; SD 645; MM 629; PP 493; LO 434; PM 293; QM 206 |
| Format | JSON (per-entry: `tadirObject`, `tadirObjName`, `objectType`, `softwareComponent`, `applicationComponent`, `state`, `successorClassification`) |

**Limitation: names + metadata only — NO field definitions.** Must be combined with CDS Finder Excel or `se80.co.uk` for field-level data.

Direct download URLs:
- Public Cloud Latest: `https://raw.githubusercontent.com/SAP/abap-atc-cr-cv-s4hc/main/src/objectReleaseInfoLatest.json`
- Private Cloud Latest: `https://raw.githubusercontent.com/SAP/abap-atc-cr-cv-s4hc/main/src/objectReleaseInfo_PCELatest.json`

### 6.2 CDS Finder Excel

SAP-published Excel sheet that maps **classic SAP tables to released CDS views** at field level.

| Aspect | Detail |
|---|---|
| Source | SAP community blog post (linked in §7) |
| Password | `CDSFinder@2025` |
| Source system | SAP S/4HANA 2023 FPS01 |
| Row count | **106,946 field-level mapping rows** |
| Scope | C1-released CDS views only |
| Coverage | ~2,000 tables, varying mapping quality |
| Default filter | Tables with no release state → only C1-released CDS views |

Mapping methodology: uses class `cl_dd_ddl_field_tracker` to derive base-table relationships for every field of every CDS view. Result is a custom table of all relations between classic tables/fields and existing CDS views.

**Important disclaimer (SAP's):** The mapping is a **starting point, not a guarantee of succession**. CDS views may have fixed WHERE conditions limiting scope, missing columns vs the base table, or specialisation (e.g. customer-only filters). Verify per use case.

Example mapping:

| CDS Entity | CDS Field | Base Table | Base Table Field |
|---|---|---|---|
| `I_STORAGELOCATION` | `DIVISION` | `T001L` | `SPART` |

For T001L, `I_StorageLocation` maps 9 fields and is released for ABAP Cloud usage.

### 6.3 CDS extractor discovery (per-customer)

For customer-side onboarding (not catalogue seed) — discover which CDS extractors are available in the customer's S/4HANA system:

| Step | Action |
|---|---|
| 1 | CDS view `I_DataExtractionEnabledView` (DDIC name `IXTRCTNENBLDVW`) in SE16. Filter for released vs unreleased; CDC-enabled vs full-load only. **Warning:** column 1 (extractor name) is case-sensitive; SE16 may upper-case search patterns and miss valid results. |
| 2 | Find DDIC name — design-time CDS name ≠ runtime DDIC name. Mapping in `RSODPABAPCDSVIEW`. Example: `C_PurchaseOrderItemDEX` → `CMMPOITMDX`. |
| 3 | Analyze in ABAP Dictionary (SE11). Annotation tables: `DDHEADANNO` (header), `DDCDS_ELMNT_ANNO` (element/field). |
| 4 | Fiori View Browser (`/n/UI2/FLP`, role `SAP_BR_Analytics_Specialist`). Filter for extraction-enabled views; download to Excel. |
| 5 | ADT Dependency Analyzer (Eclipse) — disassembles the data model and shows which source SAP tables the extractor reads. |

**CDS extractor growth (per release):**

| Release | Count | Delta-capable |
|---|---|---|
| 2019 | ~500 | ~10% |
| 2020 | ~1,100 | ~10% |
| 2021 | ~1,800 | ~15% |
| 2022 | ~2,400 | ~18% |
| 2023 | ~2,800 | ~20% |
| 2025 | ~4,700 | ~18% |

Only ~18–20% of extractors support CDC (Change Data Capture). Important for incremental data admission planning.

Authorisations: SAP Note 2930269 (CDS extraction authorisations); SAP Note 2855052 (additional CDS extraction authorisations); SAP Note 2433354 (missing Business Content DataSources with ODP framework).

### 6.4 Other public sources

- **`leanx.eu`** — comprehensive SAP table catalogue with field definitions; covers ECC + S/4HANA classic tables.
- **`se80.co.uk`** — SAP table and CDS view definitions with full field details. Cloudflare-protected; may need Playwright for scraping.
- **SAP Business Accelerator Hub** — `https://api.sap.com/` — the canonical catalogue of Published APIs, including OData services per S/4HANA module.

---

## 7. References

All external SAP sources below were read on **2026-12-21** unless the date column says otherwise; rows marked "not read" were login-gated or refused automated access and support no claim on this page.

| Resource | Link | Date read |
|---|---|---|
| Proposed successor ADR — SAP admission stance (Dec 2026) | [ADR-draft-sap-admission-stance.md](../../governance/adrs/ADR-draft-sap-admission-stance.md) | 2026-12-19 |
| ADR — Dormant real-SAP OData executors retained | [ADR-0a614d](../../governance/adrs/ADR-0a614d.md) | 2026-12-19 |
| ADR — SAP API admission stance (D384, superseded by DEC-b390ef) | [ADR-d2cdb9](../../governance/adrs/ADR-d2cdb9.md) | 2026-12-19 |
| ADR — Source Systems framework (D385) | [ADR-6cb4f3](../../governance/adrs/ADR-6cb4f3.md) | 2026-12-19 |
| SAP API Policy v.4.2026a (latest canonical PDF; §1.1, §1.2, §2.2.2) | https://help.sap.com/doc/sap-api-policy/latest/en-US/API_Policy_latest.pdf | 2026-12-21 |
| SAP API Policy overview for user groups (publication date 27 April 2026) | https://assets.dm.ux.sap.com/sap-user-groups/pdfs/260530_sap_api_policy_overview.pdf | 2026-12-21 |
| SAP ODP FAQ (Notes 3255746, 3748819, 3635619, 3731818, 3439624; ODP-RFC and ODP-OData) | https://d.dam.sap.com/x/mtLbmjf/SAP_Operational_Data_Provisioning__ODP_.pdf | 2026-12-21 |
| SAP Security Patch Day June 2026 (Note 3748819, CVE-2026-44754) | https://support.sap.com/en/my-support/knowledge-base/security-notes-news/june-2026.html | 2026-12-21 |
| NVD entry CVE-2026-44754 (page did not render for our reader; not relied on) | https://nvd.nist.gov/vuln/detail/CVE-2026-44754 | not read |
| SAP Notes 3255746 / 3731818 on me.sap.com (login-gated; not read) | https://me.sap.com/notes/3731818 | not read |
| SAP KBA 3658248 (custom OData service: 5,000 records per fetch) | https://userapps.support.sap.com/sap/support/knowledge/en/3658248 | 2026-12-21 |
| SAP Digital Access and DAAP (SAP User Groups deck, 14 Oct 2020; the sap.com policy page refused automated access) | https://assets.dm.ux.sap.com/webinars/sap-user-groups-k4u/pdfs/20201014_digital_access.pdf | 2026-12-21 |
| SAP Indirect Access Guide, April 2018 (Indirect Static Read, definition of "Use") | https://news.sap.com/wp-content/blogs.dir/1/files/Indirect_Access_Guide_for_SAP_Installed_Base.pdf | 2026-12-21 |
| SAP Business Data Cloud FAQ (13 July 2026) | https://d.dam.sap.com/x/M5w5v8n/External_-_SAP_Business_Data_Cloud_FAQ_v2.pdf | 2026-12-21 |
| SAP Business Suite 7 / ECC maintenance strategy ("mainstream maintenance until end of 2027"; optional extended maintenance until end of 2030) | https://support.sap.com/en/release-upgrade-maintenance/maintenance-information/maintenance-strategy/s4hana-business-suite7.html | 2026-12-21 |
| SAP partner support portal, Test, Demo & Development tab | https://support.sap.com/content/s4m/help/pship/tdd.html | 2026-12-21 |
| SAP certification page (ICC; refused automated access) | https://www.sap.com/partners/partner-program/certify-my-solution | not read |
| SAP Note 2930269 — CDS extraction authorisations | https://launchpad.support.sap.com/#/notes/2930269 | 2026-04-28 |
| SAP Note 2855052 — additional CDS extraction authorisations | https://launchpad.support.sap.com/#/notes/2855052 | 2026-04-28 |
| SAP Note 2433354 — missing Business Content DataSources with ODP | https://launchpad.support.sap.com/#/notes/2433354 | 2026-04-28 |
| SAP Cloudification Repository | https://github.com/SAP/abap-atc-cr-cv-s4hc | 2026-04-28 |
| SAP Business Accelerator Hub | https://api.sap.com/ | 2026-12-19 |
| Finding the right CDS extractor (SAP community) | https://community.sap.com/t5/technology-blog-posts-by-sap/finding-the-right-cds-extractor-in-sap-s-4hana/ba-p/13521296 | 2026-04-28 |
| CDS Finder Excel cheat sheet (SAP community) | https://community.sap.com/t5/technology-blog-posts-by-sap/how-to-find-a-cds-view-for-a-classic-table-in-abap-cheat-sheet/ba-p/13901500 | 2026-04-28 |
| `leanx.eu` SAP table reference | https://leanx.eu/en/sap/table/ | 2026-04-28 |
| `se80.co.uk` SAP tables | https://www.se80.co.uk/saptables/ | 2026-04-28 |
| SAP ERP Help Portal | https://help.sap.com/docs/SAP_ERP | 2026-12-19 |
| SAP Datasphere connectivity guide (lists `SAP_COM_0531` as current, v2026.24) | https://help.sap.com/doc/5395a89391ff4332b7eedd5d6a2fc7d3/cloud/en-US/4e1c1e1d5d1947f5875e93e7597c4f4c.pdf | 2026-12-21 |

### Predecessor v2 guides (now consolidated here)

| v2 path |
|---|
| `legacy-v2/reference/sources/sap/sap-cds-extractors-guide.md` |
| `legacy-v2/reference/sources/sap/sap-cds-finder-excel.md` |
| `legacy-v2/reference/sources/sap/sap-cloudification-repository.md` |
| `legacy-v2/reference/sources/sap/sap-digital-access-guide.md` |
| `legacy-v2/reference/sources/sap/sap-indirect-access-measurement-2025.md` |
| `legacy-v2/reference/sources/sap/sap-indirect-access-rules.md` |
| `legacy-v2/reference/sources/sap/sap-rfc-extraction-ban.md` |
| `legacy-v2/reference/sources/sap/sap-user-types.md` |

---

## 8. Changelog

- **2026-12-21** — claim-by-claim recheck under `TSK-ac5b9e` (`SES-4a8cad`) against public SAP pages. Corrected: API Policy label (`v.4.2026a`, §2.2.2 now confirmed from the policy text); Note 3731818 opt-out expiry (31 Dec 2027 per SAP's ODP FAQ, not 2026-12-31); the nine Digital Access document types (SAP's published list); Indirect Static Read criteria (licensed user creates the query, scheduled run, no updates or processing triggered; April 2018 guide, legacy pricing); DAAP "indefinitely extended" (unconfirmed); `SAP_COM_0531` "deprecated" (not found; SAP Datasphere guide still lists it as current); OData limits other than 5,000 records per fetch (unconfirmed); BDC 2026-01-01 consolidation (unconfirmed); PartnerEdge and ICC benefits (unconfirmed). Added the reading-not-legal-advice statement and the no-live-connection statement. Login-gated sources are no longer cited as proof.
- **2026-12-19** — revalidated under `TSK-ac5b9e` (`SES-36f566`). Replaced superseded `DEC-d2cdb9` pointer with proposed successor [ADR-draft-sap-admission-stance.md](../../governance/adrs/ADR-draft-sap-admission-stance.md) while keeping `DEC-0a614d` dormant executors intact. Added June 2026 ODP-RFC technical enforcement (SAP Note 3748819 / `CVE-2026-44754`, opt-out Note 3731818), ODP-over-OData (`ODP-OData`) compliant alternative, `SAP_COM_0531` deprecation, API Policy v.4/2026 autonomous/generative AI restriction with the hard reader rule, S/4HANA Cloud OData limits (SAP KBA 3658248), BDC/Datasphere 2026-01-01 standalone consolidation, DAAP indefinite extension, and vendor-side SAP PartnerEdge/ICC legitimacy. Unverified details explicitly marked `unconfirmed`.
- **2026-04-28** — initial v3 page. Consolidates the 8 SAP deep-dive guides at `legacy-v2/reference/sources/sap/`. Drops the v2 "Models 1–4" framing (replaced by D384's sanctioned-path framing). Drops the v2 "Named User Consultant Access" wrong-model option. Reconciles indirect-access guidance against DEC-d2cdb9 (D384). Public catalogue source counts (Cloudification Repository: 44,541 entries / 7,626 released CDS views; CDS Finder Excel: 106,946 mapping rows; CDS extractor count by release: ~4,700 in 2025 with ~18% delta-capable) preserved.
