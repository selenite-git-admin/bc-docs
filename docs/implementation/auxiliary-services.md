---
id: auxiliary-services
order: 19
title: "Auxiliary Services"
status: drafting
authority: authoritative
depends_on: [foundation-overview, the-object-model, the-authority-model, operating-model-overview, architecture, backend-services]
governing_sources:
  - Foundation
  - The Object Model
  - The Authority Model
  - Operating Model
  - Architecture
  - Backend Services
governing_adrs:
  - DEC-3395bc (bc-docs SSOT cutover: the documentation layout, chapter list, voice discipline and editorial gates)
  - DEC-e50b83 (Master port reservation)
  - DEC-9b23a7 (pm2 removed; independent service startup)
  - DEC-c06f41 (Spine expansion to eight sections plus home)
errata_referenced: []
v2_sources: []
diagrams: []
---

# Auxiliary Services

## Scope

This chapter records auxiliary deployables outside the tenant-data execution path. `bc-core-dashboard` is retired under DEC-fbe2c2, and `bc-sdg` is archived under DEC-76aea4. Per the Documentation System chapter thesis, treatment is lighter than Backend Services: each service's section records purpose, runtime, port, role, deployment shape, and a short list of constraints and failure modes. The chapter does not enumerate per-page UI detail, per-simulator data shape, or per-route API surface.

This chapter sits adjacent to Backend Services. Backend Services records the deployable backend services that participate in the contract-execution spine (bc-core, DevHub, bc-pg-mcp). Auxiliary Services records deployables that are independent of the spine: none of them produces authoritative tenant state, none of them is on the request path that traverses the four boundary acts, and none of them holds tenant data.

This chapter does not redefine Foundation invariants, the Object Model, the Authority Model, or the Architecture chapter's commitments. It does not enumerate the synthetic-data methodology that bc-sdg supports (deferred to Synthetic Data and Testing), the bc-admin operational dashboards (deferred to Frontend Experience), the platform observability schema (deferred to Observability and Telemetry in the Operations section), or the marketing content of bc-website (out of platform scope).

**Governing source.** Architecture; Backend Services; DEC-3395bc.

## Service Inventory

The platform composes from three auxiliary deployables. Each is independently startable, has a narrow role, and is outside the tenant-data execution path.

| Service | Runtime | Default port | Role |
|---|---|---|---|
| `bc-core-dashboard` | Retired under DEC-fbe2c2 | 4100 (retired) | Superseded by bc-admin |
| `bc-sdg` | Archived under DEC-76aea4 | 4200 (retired) | Synthetic-simulator architecture is retired |
| bc-website | Astro with React and Tailwind | 4200 (dev only) | Static marketing site. Production build emits static files for CDN hosting. |

Ports 4100, 4200 for `bc-sdg`, and 4300 are retired. `bc-core-dashboard` is retired under DEC-fbe2c2, and `bc-sdg` is archived under DEC-76aea4.

**Governing source.** Architecture; Backend Services; DEC-e50b83.

## bc-core-dashboard

### Purpose

`bc-core-dashboard` is retired under DEC-fbe2c2 and superseded by bc-admin.

### At a glance

| Property | Value |
|---|---|
| Status | Retired under DEC-fbe2c2 (superseded by bc-admin) |
| Port | 4100 (retired) |
| Source repository | `bc-core-dashboard` (archived, Windows laptop path retired) |

### Behavior

This service is retired under DEC-fbe2c2. Administrative and observability surfaces live in bc-admin.

### Constraints

- `bc-core-dashboard` is retired under DEC-fbe2c2 and is no longer run locally.

### Failure modes

| Cause | System response |
|---|---|
| bc-core unreachable | Dashboard renders with empty registry and empty stats; no error page is surfaced to the user; configured per-request timeouts prevent the dashboard from hanging |
| bc-core returns HTTP error | The dashboard surfaces the error in the API tester; the dashboard rendering paths render empty for failed reads |
| Public network exposure | Per the constraint above, exposes bc-core read paths and the unrestricted proxy to unauthenticated callers |

**Governing source.** Backend Services; Architecture.

## bc-sdg

> **Residual risk (audit GAP-011).** The `bc-sdg` repository was not readable in the platform code/docs gap audit. All claims in this section about bc-sdg's runtime, port, database, OData shape, simulator coverage, and CLI behavior rest on prior grounding, not on this-pass verification. Treat as unverified until a dedicated readable bc-sdg pass confirms the synthetic-data methodology and per-simulator interfaces. Source: `bc-docs/reports/platform-code-doc-gap-report.md` GAP-011.

### Purpose

bc-sdg is a synthetic data generator with per-system-type simulators. It generates and serves realistic master and transactional data across three SAP landscapes (S/4HANA Public Cloud via OData V4, S/4HANA On-Premise via OData V4, SAP ECC EHP8 via OData V2) plus optional Salesforce Sales Cloud and MES per-profile generators. bc-core's Reader Flavors connect to bc-sdg's OData endpoints to read source data during admission, the same way they would connect to a real source system.

### At a glance

| Property | Value |
|---|---|
| Runtime | TypeScript on Node.js 20+ with Fastify and Drizzle ORM |
| Port | 4200 (configurable) |
| Modes | Hybrid: an HTTP service (`sdg serve`) that exposes OData V4 and V2 endpoints; a CLI (`sdg`) for interactive generation, reset, and migration |
| Database | Its own PostgreSQL database `bc_sdg` (not Platform DB; not Tenant DB); generated data lives entirely inside bc-sdg's database |
| Generation library | `@faker-js/faker` for realistic synthetic values |
| Per-system simulators | S/4HANA Public Cloud, S/4HANA On-Premise, SAP ECC EHP8; optional Salesforce Sales Cloud and MES |
| Industry profiles | Six built-in (manufacturing, pharma, automotive parts, chemicals, FMCG, real estate); each declares company structure, transaction volumes, and optional cross-system integrations |
| Source repository | `bc-sdg` (archived under DEC-76aea4, Windows laptop path retired) |

### Behavior

`bc-sdg` is archived under DEC-76aea4. The synthetic-simulator architecture is retired.

### Constraints

- `bc-sdg` is archived under DEC-76aea4, and its ports 4200 and 6100 are retired.

### Failure modes

| Cause | System response |
|---|---|
| Service retired | `bc-sdg` is archived under DEC-76aea4 and no longer runs. |

**Governing source.** Architecture; Backend Services.

## bc-website

### Purpose

bc-website is the BareCount marketing website. It is a static site that presents the platform's positioning to visitors. It is not part of the platform execution surface, holds no tenant data, and depends on no backend.

### At a glance

| Property | Value |
|---|---|
| Runtime | Astro 5 with React and Tailwind; MDX support for content pages |
| Output | Static HTML and assets (`output: "static"` in `astro.config.mjs`); production is a directory of static files |
| Dev port | 4200 (configured in `.claude/launch.json`) |
| Production hosting | CDN or static-file hosting; specific target is configured outside the repository |
| Backend dependency | None |
| Source repository | `bc-website` (Windows laptop path retired) |

### Behavior

The site is an Astro project with React components and Tailwind styling. Pages are authored under `src/pages/` (landing page and design-system reference in the readiness baseline). The build emits static HTML and bundled assets into `dist/` for delivery from a CDN. Content updates are deploy-once-and-cache; there is no runtime authentication, no API surface, and no per-visitor server-side rendering.

### Constraints

- bc-website holds no tenant data. It does not authenticate users, does not call bc-core, and does not connect to any platform database.
- bc-website's dev port (4200) collides with bc-sdg's default. The collision matters only when both run concurrently on the same host; production deployment of bc-website does not bind a runtime port.

### Failure modes

| Cause | System response |
|---|---|
| Build fails | The previous static deployment continues to serve until a successful build is published |
| CDN misconfiguration | Visitors receive static-host errors; the platform runtime is unaffected |

**Governing source.** Architecture.

## Cross-Service Posture

The three auxiliary services share a common posture relative to the platform execution spine:

| Property | `bc-core-dashboard` | `bc-sdg` | bc-website |
|---|---|---|---|
| Status | Retired under DEC-fbe2c2 (superseded by bc-admin) | Archived under DEC-76aea4 | Static marketing site |
| In tenant-data execution path | No | No | No |
| Holds tenant data | No | No | No |
| Production deployment posture | Retired | Retired | CDN-hosted static site |
| Port | 4100 (retired) | 4200 (retired) | 4200 (dev only) |

None of the three has a dependency that the bc-core execution spine consumes at runtime. The execution spine continues to produce authoritative state regardless of whether any auxiliary service is up, deployed, or even built.

**Governing source.** Architecture; Backend Services; The Authority Model.

## Governing Decisions

| Decision | Title | Auxiliary-service impact |
|---|---|---|
| DEC-e50b83 | Master port reservation | Port 4100 (`bc-core-dashboard`, DEC-fbe2c2) and port 4200 for `bc-sdg` (DEC-76aea4) are retired. |
| DEC-9b23a7 | pm2 removed; independent service startup | Each auxiliary service starts independently in its own repository under its own watch; no central supervisor coordinates them |
| DEC-c06f41 | Spine expansion to eight sections plus home | The Auxiliary Services chapter exists in the reshaped Implementation section per DEC-c06f41 |

**Governing source.** The Authority Model.

## References

- Foundation: Scope and Non-Negotiability
- The Object Model
- The Authority Model
- Operating Model: Overview
- Architecture
- Backend Services
- DEC-e50b83: Master port reservation
- DEC-9b23a7: pm2 removed; independent service startup
- DEC-c06f41: Spine expansion to eight sections plus home
- DEC-3395bc: Implementation
- Decisions: ADR Registry
