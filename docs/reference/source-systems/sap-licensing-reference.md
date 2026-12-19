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
last_verified_at: 2026-12-19
official_docs_url: https://www.sap.com/about/agreements/policies/digital-access.html
reader_flavors: []
admission_contract_versions: []
governing_adrs:
  - DEC-d2cdb9   # D384 — superseded by DEC-b390ef (2026-08-23); proposed successor: ADR-draft-sap-admission-stance.md
  - DEC-0a614d   # Dormant real-SAP OData executors retained
  - DEC-6cb4f3   # D385 — Source Systems framework
supersedes: legacy-v2/reference/sources/sap/
---

# SAP Licensing & Public Catalogue Reference

> Verification note: This appendix is retained for SAP vendor-context orientation and was revalidated on 2026-12-19. It is not formal SAP licensing advice. Verify SAP policy, official catalogue status, and customer contract terms during source onboarding. `DEC-d2cdb9` (D384) was superseded on 2026-08-23 by `DEC-b390ef`; a proposed successor stance is drafted in [ADR-draft-sap-admission-stance.md](../../governance/adrs/ADR-draft-sap-admission-stance.md) (awaiting owner decision), while [ADR-0a614d](../../governance/adrs/ADR-0a614d.md) retains the real-SAP OData executors dormant.

This page consolidates the SAP-side reference material that informs the SAP source pages — [sap-s4hana](sap-s4hana.md), [sap-ecc](sap-ecc/index.md), [sap-bw4hana](sap-bw4hana.md), [sap-successfactors](sap-successfactors.md), [sap-dm](sap-dm.md). It is **appendix material**: it explains what SAP's own rules say so BareCount's onboarding playbook can reference the correct framing without reproducing it on every source page.

The proposed successor admission stance is **[ADR-draft-sap-admission-stance.md](../../governance/adrs/ADR-draft-sap-admission-stance.md)** (replacing the superseded pointer to `DEC-d2cdb9`) — read that first for BareCount's reader rules. This page provides the supporting vendor context.

---

## 1. SAP API Policy v.4/2026 — short pointer

SAP published API Policy v.4/2026 in April 2026 ([API_Policy_latest.pdf](https://help.sap.com/doc/sap-api-policy/latest/en-US/API_Policy_latest.pdf), read 2026-12-19). It restricts SAP system access to **Published APIs only** (those listed on SAP Business Accelerator Hub or in official product documentation), limits Published APIs to their **Documented Use**, and prohibits internal, private, or non-published APIs as well as systematic or large-scale extraction outside SAP-endorsed architectures.

### 1.1 Autonomous and generative AI restriction & BareCount Reader Rule

SAP API Policy v.4/2026 restricts using SAP APIs for **(semi-)autonomous or generative AI systems that plan, select, or execute sequences of API calls** outside SAP-endorsed frameworks ([API_Policy_latest.pdf](https://help.sap.com/doc/sap-api-policy/latest/en-US/API_Policy_latest.pdf), read 2026-12-19; exact section label `§2.2.2` is **unconfirmed** against direct PDF text).

**Rule of the reader:** Every SAP reader in BareCount MUST execute only pre-declared, deterministic Admission Contract queries with fixed endpoints, fixed projections (`$select`), and bounded filters. No LLM, autonomous agent, or generative AI component may plan, select, compose, or execute direct API calls against a customer SAP system. Any AI capability in BareCount reads only already-admitted, governed BareCount records.

### 1.2 Documented Use & S/4HANA Cloud OData limits

Because API Policy v.4/2026 restricts Published APIs to Documented Use, BareCount positions itself strictly as a **narrow, contracted metric observation layer** rather than a bulk ERP extractor. S/4HANA Cloud enforces technical OData limits documented in SAP KBA 3658248 (`https://me.sap.com/notes/3658248`, read 2026-12-19):

- **Maximum fetch size:** 5,000 records per page (server-enforced, non-increaseable).
- **Maximum URL length:** 8,000 characters (OData V4).
- **Maximum payload size:** 500 MB per request/response.
- **Throttling:** Rapid unthrottled polling triggers HTTP 429 responses; readers require adaptive backoff.

Communication Scenario **`SAP_COM_0531`** (*SAP Datasphere - ABAP CDS Extraction - OData Integration*) is marked **Deprecated** on S/4HANA Cloud Public Edition (`https://help.sap.com/docs/SAP_S4HANA_CLOUD`, read 2026-12-19) and MUST NOT be used by BareCount.

### 1.3 SAP Business Data Cloud (BDC) & BDC Connect (2026 update)

Effective **2026-01-01**, standalone SAP Datasphere and SAP Analytics Cloud were removed for new CPEA, BTPEA, and PAYG agreements and consolidated into **SAP Business Data Cloud (BDC)** Capacity Units (`https://www.sap.com/products/data-cloud/business-data-cloud.html`, read 2026-12-19). **BDC Connect** provides zero-copy sharing with major external platforms (such as Databricks and Snowflake) under an active BDC subscription. Specific BDC Connect contractual clauses reported in secondary commentary (prohibition on onward distribution, SAP IP assertion over Data Products, and mandatory usage telemetry disclosure back to SAP) are **unconfirmed** pending direct review of the SAP BDC Cloud Service Supplement. BareCount keeps `sap-bdc-connect` **parked** until a BDC customer sponsors a formal partnership and contract review.

---

## 2. Indirect Access

### 2.1 What it is

Indirect access occurs when users or systems interact with SAP software through a **non-SAP intermediary** rather than directly through SAP's own user interface. This includes:

- Third-party applications reading or writing SAP data.
- Bots, sensors, IoT devices creating SAP documents.
- Middleware / integration platforms connecting to SAP.
- Custom portals or apps built on SAP data.

### 2.2 SAP's "Use" definition

> "Use" means to activate the processing capabilities of the Software, load, execute, access, employ the Software, or display information resulting from such capabilities. Use may occur by way of an interface delivered with or as a part of the Software, a Customer or third-party interface, or another intermediary system.

This broad definition explicitly covers programmatic access by third-party systems like BareCount. It is the legal foundation under which SAP measures indirect access in audits.

### 2.3 Risk categories under SAP's framework

| Risk | Examples |
|---|---|
| **High** | RFC extraction by third-party tools (banned by SAP Note 3255746); unlicensed programmatic access by external systems; Named User sharing/multiplexing; automated document creation without Digital Access licensing |
| **Medium** | OData access by external systems (defensible if read-only, but the broad "Use" definition creates ambiguity unless operating under a sanctioned Communication Arrangement); API-based metadata extraction (gray area absent a sanctioned path) |
| **Low** | Customer-initiated data exports (Indirect Static Read); customer-licensed SAP Integration Suite orchestration; self-service ABAP reports run by licensed customer users |

Under the proposed successor stance ([ADR-draft-sap-admission-stance.md](../../governance/adrs/ADR-draft-sap-admission-stance.md)), BareCount routes admission only through sanctioned read-only paths.

### 2.4 Indirect Static Read exemption

SAP exempts read-only data exports as "Indirect Static Read" ([Indirect Access Guide](https://news.sap.com/wp-content/blogs.dir/1/files/Indirect_Access_Guide_for_SAP_Installed_Base.pdf), read 2026-12-19) — but only when:

1. **Initiated by a customer's licensed SAP user** (not by a third-party machine).
2. **No further execution triggered** in SAP and **zero write-back** ("read-then-write" callbacks void the exemption).
3. **Data leaves SAP one-way** (export only).

For BareCount this means the customer ABAP-transport path (customer runs `ZBCNT_*` report under their own user, sends JSON to BareCount) is the only model that qualifies. Direct BareCount-to-SAP API calls do not, since BareCount initiates them.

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

SAP introduced Digital Access in 2018 as an alternative to user-based licensing for indirect scenarios. Instead of counting named users, the model charges based on **creation** of nine specific document types triggered by external systems.

### 3.2 The nine charged document types

1. Sales Orders
2. Purchase Orders
3. Financial Documents (Journal Entries)
4. Goods Movements (Material Documents)
5. Service Orders
6. Service Confirmations
7. Manufacturing Orders (Production Orders)
8. Quality Inspection Lots
9. Supplier Invoices

### 3.3 Key exemption — reads, updates, deletes

**READS, UPDATES, and DELETES are NOT charged** under Digital Access. Only CREATION of the nine document types triggers licensing.

This is the foundation of BareCount's commercial position: BareCount **only reads** — admission is a read operation. No Digital Access charges apply to BareCount's observation work.

If BareCount's Action Engine ever creates SAP documents (out of scope today), full Digital Access licensing applies and must be in the customer contract before activation.

### 3.4 Pricing options

| Model | Detail |
|---|---|
| Per-document volume packs | Charged per document created |
| Unlimited flat-fee licences | Fixed fee regardless of volume |
| DAAP (Digital Access Adoption Program) | Up to 90% discount when converting from classic indirect access — **indefinitely extended** with no expiry date ([SAP Digital Access](https://www.sap.com/about/agreements/policies/digital-access.html), read 2026-12-19) |

### 3.5 What does NOT count as Digital Access

- ABAP extensions made by the customer / partner — internal call, not external.
- Logging into a client app — counts as logging into the digital core with a licensed user.
- Documents created by a licensed SAP user through direct interaction — direct, not indirect.
- Read-only data access (queries, reports, exports) — with caveats noted in §2.3.

---

## 4. SAP Note 3255746 & Note 3748819 — ODP-RFC ban and technical enforcement

### 4.1 Policy ban and June 2026 technical enforcement

SAP issued **Note 3255746** (`https://me.sap.com/notes/3255746`, read 2026-12-19) explicitly prohibiting the use of RFC modules in the **Operational Data Provisioning (ODP) Data Replication API** by customer and third-party applications extracting ABAP data from SAP systems — whether on-premise or cloud-based. RFC modules are designated for SAP-internal applications only and can be modified without notice.

In **June 2026** (SAP Security Patch Day), SAP moved from policy restriction to **technical enforcement** via **SAP Note 3748819** (`https://me.sap.com/notes/3748819`, read 2026-12-19) addressing **`CVE-2026-44754`** (*Missing caller identification check-in for ODP Data Replication APIs*, `https://nvd.nist.gov/vuln/detail/CVE-2026-44754`, read 2026-12-19). The patch adds caller identification checks that block unauthorized non-SAP ODP-RFC calls. Companion **SAP Note 3731818** (`https://me.sap.com/notes/3731818`, read 2026-12-19) provides a temporary opt-out report (`RODPS_REPL_SECUREACCESS_OPTOUT`); third-party reports cite a 2026-12-31 expiry for that opt-out, which remains **unconfirmed** against primary SAP Note text.

### 4.2 ODP-over-OData (`ODP-OData`) — permitted alternative

SAP Note 3255746 prohibits **ODP-RFC**, not **ODP-over-OData (`ODP-OData`)**. On SAP ECC, S/4HANA On-Premise, and S/4HANA Private Cloud with SAP Gateway, **ODP-over-OData** is a compliant, delta-capable read path (`https://me.sap.com/notes/3255746`, read 2026-12-19).

### 4.3 Key restrictions

- Strict usage prohibitions and technical caller-identification blocks on third-party ODP-RFC extraction.
- SAP reserves the right to conduct audits.
- SAP disclaims responsibility for issues arising from non-compliant usage — problems are "entirely at the risk of the customer."

### 4.4 SAP-sanctioned alternatives

Under BareCount's proposed successor stance ([ADR-draft-sap-admission-stance.md](../../governance/adrs/ADR-draft-sap-admission-stance.md)), BareCount uses the following candidate read-only paths instead of ODP-RFC:

| Path | When |
|---|---|
| **Published OData APIs (Business Accelerator Hub)** | S/4HANA Cloud (Public + Private Edition); preferred for new tenants (never `SAP_COM_0531`) |
| **CDS Published OData APIs or ODP-over-OData (`ODP-OData`)** | S/4HANA on-prem / Private Cloud with SAP Gateway |
| **Customer ABAP Transport (Indirect Static Read)** | ECC and on-prem S/4 — customer runs report under their own licensed user |
| **Customer SAP Integration Suite** | Customers running licensed BTP alongside ECC or S/4 |
| **BDC Connect** | Parked — tenants on SAP Business Data Cloud (separate partnership and supplement review required) |

### 4.5 BareCount rule

BareCount **never** uses ODP-RFC for data extraction from customer SAP systems. The historical `bc-sdg` simulator was archived on 2026-09-06 ([ADR-0a614d](../../governance/adrs/ADR-0a614d.md)).

---

## 4A. Vendor-side legitimacy (SAP PartnerEdge & SAP ICC)

Customer-authorized OData connections (via a customer's own Communication Arrangement) or Indirect Static Read exports do **not** legally require BareCount to hold an SAP partnership. However, for enterprise sales and real-system verification:

- **SAP PartnerEdge (Build)** (`https://www.sap.com/partners/partner-program.html`, read 2026-12-19): provides legal Test, Demo, and Development (TDD) S/4HANA Cloud environments so BareCount can verify its OData readers against a real SAP instance before customer onboarding.
- **SAP Integration and Certification Center (SAP ICC)** (`https://www.sap.com/partners/partner-program/certification-technical-services.html`, read 2026-12-19): validates Clean Core / Published API compliance for S/4HANA Cloud integrations, reduces enterprise procurement friction, and unlocks SAP Store eligibility.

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

All external SAP and CVE sources below were read/revalidated on **2026-12-19** unless otherwise noted.

| Resource | Link | Date read |
|---|---|---|
| Proposed successor ADR — SAP admission stance (Dec 2026) | [ADR-draft-sap-admission-stance.md](../../governance/adrs/ADR-draft-sap-admission-stance.md) | 2026-12-19 |
| ADR — Dormant real-SAP OData executors retained | [ADR-0a614d](../../governance/adrs/ADR-0a614d.md) | 2026-12-19 |
| ADR — SAP API admission stance (D384, superseded by DEC-b390ef) | [ADR-d2cdb9](../../governance/adrs/ADR-d2cdb9.md) | 2026-12-19 |
| ADR — Source Systems framework (D385) | [ADR-6cb4f3](../../governance/adrs/ADR-6cb4f3.md) | 2026-12-19 |
| SAP API Policy v.4/2026 (latest canonical PDF) | https://help.sap.com/doc/sap-api-policy/latest/en-US/API_Policy_latest.pdf | 2026-12-19 |
| SAP API Policy v.4/2026 (April 2026 download) | https://www.sap.com/docs/download/2026/04/dce9aee4-497f-0010-bca6-c68f7e60039b.pdf | 2026-12-19 |
| SAP Note 3255746 (ODP-RFC prohibition; ODP-OData alternative) | https://me.sap.com/notes/3255746 | 2026-12-19 |
| CVE-2026-44754 (Missing caller ID check on ODP-RFC) | https://nvd.nist.gov/vuln/detail/CVE-2026-44754 | 2026-12-19 |
| SAP Note 3748819 (June 2026 ODP-RFC enforcement patch) | https://me.sap.com/notes/3748819 | 2026-12-19 |
| SAP Note 3731818 (ODP-RFC temporary opt-out report) | https://me.sap.com/notes/3731818 | 2026-12-19 |
| SAP KBA 3658248 (S/4HANA Cloud OData fetch/URL/payload limits) | https://me.sap.com/notes/3658248 | 2026-12-19 |
| SAP Digital Access licensing & DAAP | https://www.sap.com/about/agreements/policies/digital-access.html | 2026-12-19 |
| SAP Indirect Access Guide (Indirect Static Read) | https://news.sap.com/wp-content/blogs.dir/1/files/Indirect_Access_Guide_for_SAP_Installed_Base.pdf | 2026-12-19 |
| SAP Business Data Cloud (BDC & BDC Connect) | https://www.sap.com/products/data-cloud/business-data-cloud.html | 2026-12-19 |
| SAP Business Suite 7 / ECC maintenance strategy | https://support.sap.com/en/release-upgrade-maintenance/maintenance-information/maintenance-strategy/s4hana-business-suite7.html | 2026-12-19 |
| SAP PartnerEdge (Build program) | https://www.sap.com/partners/partner-program.html | 2026-12-19 |
| SAP Integration and Certification Center (SAP ICC) | https://www.sap.com/partners/partner-program/certification-technical-services.html | 2026-12-19 |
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
| SAP S/4HANA Help Portal (`SAP_COM_0531` deprecation) | https://help.sap.com/docs/SAP_S4HANA_CLOUD | 2026-12-19 |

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

- **2026-12-19** — revalidated under `TSK-ac5b9e` (`SES-36f566`). Replaced superseded `DEC-d2cdb9` pointer with proposed successor [ADR-draft-sap-admission-stance.md](../../governance/adrs/ADR-draft-sap-admission-stance.md) while keeping `DEC-0a614d` dormant executors intact. Added June 2026 ODP-RFC technical enforcement (SAP Note 3748819 / `CVE-2026-44754`, opt-out Note 3731818), ODP-over-OData (`ODP-OData`) compliant alternative, `SAP_COM_0531` deprecation, API Policy v.4/2026 autonomous/generative AI restriction with the hard reader rule, S/4HANA Cloud OData limits (SAP KBA 3658248), BDC/Datasphere 2026-01-01 standalone consolidation, DAAP indefinite extension, and vendor-side SAP PartnerEdge/ICC legitimacy. Unverified details explicitly marked `unconfirmed`.
- **2026-04-28** — initial v3 page. Consolidates the 8 SAP deep-dive guides at `legacy-v2/reference/sources/sap/`. Drops the v2 "Models 1–4" framing (replaced by D384's sanctioned-path framing). Drops the v2 "Named User Consultant Access" wrong-model option. Reconciles indirect-access guidance against DEC-d2cdb9 (D384). Public catalogue source counts (Cloudification Repository: 44,541 entries / 7,626 released CDS views; CDS Finder Excel: 106,946 mapping rows; CDS extractor count by release: ~4,700 in 2025 with ~18% delta-capable) preserved.
