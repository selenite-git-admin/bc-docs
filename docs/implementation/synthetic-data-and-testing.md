---
id: synthetic-data-and-testing
order: 26
title: "Synthetic Data and Testing"
status: drafting
authority: authoritative
depends_on: [foundation-overview, the-authority-model, operating-model-overview, evidence-and-lineage, architecture, backend-services, internal-modules, infrastructure, api-surface, audit-and-activity-logging]
governing_sources:
  - Foundation
  - The Authority Model
  - Operating Model
  - Evidence and Lineage
  - Architecture
  - Backend Services
  - Internal Modules
  - Infrastructure
  - API Surface
  - Audit and Activity Logging
governing_adrs:
  - DEC-3395bc (bc-docs SSOT cutover: the documentation layout, chapter list, voice discipline and editorial gates)
  - DEC-c06f41 (Spine expansion to eight sections plus home; this chapter exists in the reshaped Implementation section)
  - DEC-e50b83 (Master port reservation; bc-sdg's main and SAP ECC simulator ports are out-of-band against this reservation)
  - DEC-1918d0 (Deployment and database architecture; ten normalization rules)
  - DEC-771baf (Tenant database topology; platform-tenant one-way dependency; qa-bench would be a separate tenant database)
  - DEC-ee6018 (bc-qa standalone repo; QA tooling enforces lint and code guards but does not run application tests)
  - DEC-bebaec (Superseded by DEC-b390ef, contract.chain_status retired, replaced by mcf.mcv_chain_status)
errata_referenced: []
v2_sources: []
diagrams: []
---

# Synthetic Data and Testing

## Scope

This chapter records the platform's synthetic data and testing surface in its as-built state at the time of writing: the synthetic data generator (bc-sdg), the in-platform test bench (bc-core's TestBenchModule), the dedicated test tenant (qa-bench, currently aspirational), and the unit and integration test suites across the platform repositories. The chapter is rationale; per-test-case inventory and per-flavor synthetic-fixture inventory are deferred per pattern 74. `bc-sdg` is archived under DEC-76aea4, and the synthetic-simulator architecture is retired.

This chapter sits between Audit and Activity Logging and the Implementation section's overview. Audit and Activity Logging records the operational governance trail (who did what when); this chapter records the substrate that lets the platform exercise its contract chain against generated data before real source observation. The relation between this chapter and Operating Model: Evidence and Lineage is the central scoping line and requires a careful clarification recorded in the next section: TestBenchModule does emit real Evidence and Lineage rows when it runs the chain, so the discipline that protects production tenants is tenant isolation, not invariant suppression.

This chapter does not redefine Foundation invariants, the Authority Model, or the Architecture chapter's commitments. It does not enumerate the runtime proof emission acts (deferred to Evidence and Lineage), the per-flavor synthetic field-by-field schema (deferred to bc-sdg's own profile files and the future Contract Schemas reference), the QA audit emissions and non-conformance records (covered in Audit and Activity Logging), the AI gate verdict trust model (deferred to AI Trust and Verification when drafted in the AI section), the per-environment deployment posture for bc-sdg (deferred to Infrastructure and Operations), or the security operations procedure for the test tenant lifecycle (deferred to Security Operations when drafted).

**Governing source.** Architecture; Backend Services; Audit and Activity Logging; DEC-3395bc.

## Test Bench Emits Real Runtime Proof

A clarification anchored at the front of this chapter to prevent a common misreading: TestBenchModule does emit real Evidence and Lineage when it runs the contract chain. There is no synthetic-mode flag in bc-core that suppresses Evidence under test execution. The `OrchestratorService` chaining tail is retired and removed from `bc-core`. Its observation and admission body remains.

The discipline that prevents test runs from contaminating a production tenant's runtime evidence is therefore not invariant suppression. It is tenant isolation: TestBenchModule writes to the addressed tenant database (resolved through the standard `TenantMiddleware` plus continuation-local storage chain), and the design intent is to address a dedicated test tenant (qa-bench) so that production tenants stay clean. The current state has only one provisioned tenant (`sandbox1`); the qa-bench tenant exists in a SQL comment as design intent but is not seeded. Pointing TestBenchModule at any provisioned tenant produces real runtime Evidence in that tenant's database, a current-state risk recorded in the drift inventory below.

The chapter therefore frames its work in two layers. The first layer is the substrates that produce or consume synthetic data (bc-sdg) or that exercise the contract chain against generated inputs (TestBenchModule). The second layer is the discipline that keeps these substrates from polluting production governance state. The two layers are separable and they are at different maturity levels.

**Governing source.** `bc-core/src/test-bench/`; `bc-core/src/boundary/orchestrator.service.ts`; Evidence and Lineage.

## bc-sdg: The Synthetic Data Generator

`bc-sdg` is archived under DEC-76aea4. The synthetic-simulator architecture and its OData simulator servers are retired.

### Scenario Flags (opt-in realism)

These `bc-sdg` simulator flags are retired with the archive of the repository under DEC-76aea4.

**Governing source.** DEC-76aea4.

## Cross-Service Wiring

Cross-service OData wiring to `bc-sdg` is retired under DEC-76aea4.

**Governing source.** DEC-76aea4.

## bc-core TestBenchModule

TestBenchModule is the in-platform test bench. It exposes two NestJS controllers and one service plus a report collector. The module imports `BoundaryModule` and `ContractModule` and uses the same orchestration path that production admission uses; the test-bench surface differs from production by entry-point only, not by execution semantics.

| Controller | Path | Scope | Endpoints |
|---|---|---|---|
| `TestBenchController` | `/test-bench` | `@PlatformOnly()` | Scenario CRUD; run lifecycle (`POST /runs`, `GET /runs`); per-MC preflight (`GET preflight/:metricContractId`, `POST preflight`) |
| `TestBenchExecutionController` | `/t/test-bench` | `@AnyScope()` (tenant-context path) | `POST /t/test-bench/resolve-canonical` and legacy evaluation paths are retired (DEC-acce2b, DEC-483f1e, DEC-5ea578). |

`ChainStatusService` and `contract.chain_status` are retired under DEC-b390ef and replaced by `mcf.mcv_chain_status`.

The `OrchestratorService` chaining tail and legacy evaluation paths are retired (DEC-acce2b, DEC-483f1e, DEC-5ea578).

Test-bench scenarios are stored in the platform database under the `test_bench` schema (per `bc-core/docker/redesign/02-platform-tables/12-test-bench.sql`). A `test_bench.run` row is created when a scenario is explicitly run through the run-lifecycle endpoint (`POST /test-bench/runs`). Per-step records (`test_bench.run_step`) carry a `run_id` foreign-key that must point at an existing `test_bench.run`. The `execute-chain` endpoint does not auto-create a parent `test_bench.run`: it uses the admission run identifier returned by `ReaderRuntimeService` and then calls `benchRepo.createRunStep()` with that identifier. If the caller has not first created a parent test-bench run with the same identifier, the step persistence fails the foreign-key check and is logged as a warning rather than raised. The chain execution itself still emits real runtime proof to the addressed tenant database in either case; the platform-side scenario ledger is durable only when the lifecycle endpoint is used to create the parent run before `execute-chain` is invoked.

The fact rows produced by a test-bench chain execution live in whatever tenant database the request addresses; the platform-side scenario row references the run by tenant slug (`scenario.tenantSlug` text column) but does not constrain the slug to a specific test-only tenant.

**Governing source.** `bc-core/src/test-bench/test-bench.module.ts`; `bc-core/src/test-bench/test-bench.controller.ts`; `bc-core/src/test-bench/test-bench-execution.controller.ts`; `bc-core/src/boundary/orchestrator.service.ts`; `bc-core/docker/redesign/02-platform-tables/12-test-bench.sql`.

## qa-bench Tenant

qa-bench is a tenant identifier that appears in the test-bench DDL comment as the design-intent test tenant ("Tenant (qa-bench) runs the chain; report collector publishes here"), but the tenant is not provisioned at the time of writing. The active dev environment carries one tenant: `sandbox1`. No `tenant.tenants` row for `qa-bench` exists; no `tbc_qa_bench_dev` database is created; no seed script provisions it.

The implication for test-bench discipline is direct. If a test-bench scenario is created with `tenantSlug = 'sandbox1'` (the only currently-provisioned slug) and execute-chain runs against it, the resulting Source Object, Canonical Object, Metric Snapshot, Evidence, and Lineage rows land in `tbc_sandbox1_dev`. Those rows are indistinguishable from production runtime rows in `sandbox1`'s scope. The chapter records this as an Open drift item: the qa-bench tenant must be provisioned before the test bench can be used safely against any tenant other than a deliberately-disposable one.

A future provisioning of qa-bench would follow the standard tenant onboarding path per `seed-tenant-dbs.ts` (tenant identity row in `tenant.tenants`; per-tenant `tbc_qa_bench_dev` database; seven schemas applied from `docker/redesign/03-tenant-db.sql`; dynamic fact tables created per activated contract by `SchemaProvisionerModule`). The Tenant Onboarding chapter (queued in the Onboarding section) owns the operational procedure; this chapter records only the structural design intent and the current absence.

**Governing source.** `bc-core/docker/redesign/02-platform-tables/12-test-bench.sql`; `bc-core/src/registry/seed/seed-tenant-dbs.ts`; Infrastructure.

## Unit and Integration Tests

The platform's automated test surface is concentrated in bc-core; other repositories range from minimal coverage to none. The chapter records the substrates and the discipline; per-test inventory belongs to the future Test Inventory reference (queued; not yet built).

| Repository | Framework | Files | Shape |
|---|---|---|---|
| bc-core | Vitest | 62 unit (`*.spec.ts`) plus 17 integration (`*.integration.spec.ts`); 79 specs total | Unit specs use mocks for fast isolation; integration specs hit real PostgreSQL via `postgres-js`; gated by `BCCORE_INTEGRATION_DB=1` env so unit runs stay fast |
| bc-ai | pytest 8.0+ with pytest-asyncio | 4 files (`test_prompt_loader.py`, `test_pipeline.py`, `test_budget.py` plus `__init__.py`) | Filesystem fixtures via `tmp_path`; `monkeypatch` for env; `unittest.mock.MagicMock` and `patch` decorators; no real DB hits |
| bc-portal | Vitest reportedly configured | 0 files reported | Prior grounding reports test-scaffolding present and zero specs authored; bc-portal repository not readable for independent verification in this drafting pass (see grounding caveat below) |
| bc-admin | None | 0 files | No test framework in `package.json`; no testing-library dependencies |
| barecount-devhub | None for application code; Playwright in devDeps | 0 application specs; Playwright unused | Pre-commit hook validates MCP tool registry shape (`scripts/check-mcp-tools.mjs`) but is not a test runner |
| bc-qa | None (config and audit only) | n/a | Hosts `@barecount/eslint-config` plus the pre-commit hook installation script; runs lint and code guards, not tests |

bc-core's testing discipline keeps mocks restricted to unit specs and requires real PostgreSQL connections for integration specs. The integration suite is gated by an environment variable (`BCCORE_INTEGRATION_DB=1`) so that the default unit run stays fast and the integration suite only runs when explicitly requested. A representative integration spec (`typed-fact-writer.integration.spec.ts`) creates a real `postgres-js` pool, runs DDL generation against a real database, performs INSERT and DELETE, and cleans up; no mocked repository sits between the test and the database.

**Governing source.** `bc-core/vitest.config.ts`; `bc-core/vitest.config.e2e.ts`; `bc-core/src/**/*.integration.spec.ts`; `bc-ai/pyproject.toml`; `bc-ai/tests/`.

## CI Test Execution

The platform does not at the time of writing run automated tests in continuous integration. The repositories independently verified in this drafting pass (bc-core, `bc-ai`, bc-admin, DevHub, `bc-qa`) carry no `.github/workflows/` directory with a test-execution CI definition. `bc-sdg` is archived under DEC-76aea4. `bc-portal` was not directly readable in this pass. Its no-CI claim is inherited from prior grounding and carries residual risk until re-verified. `bc-qa` and its hook installer are archived under DEC-5b760c. Per-repo CI is the only QA enforcement home. The DevHub repository's pre-commit hook validates the MCP tool registry but does not run tests.

The current model relies on local test execution before the developer commits or pushes. This is an Open drift item; an automated CI test execution surface is anticipated but not yet implemented.

**Grounding caveat.** Per pattern 75, the bc-portal row in the testing table above and the bc-portal-and-bc-sdg portion of the no-CI claim rest on prior grounding inherited from earlier drafting cycles; `C:\MyProjects\bc-portal` and `C:\MyProjects\bc-sdg` were not directly readable in this drafting pass. The other repositories' claims are independently verified.

**Governing source.** `bc-qa/hooks/install-hooks.sh`; `bc-qa/hooks/pre-commit`; `barecount-devhub/scripts/hooks/pre-commit`.

## End-to-End and Cross-Service Coverage

The platform has no end-to-end or cross-service integration tests at the time of writing. No Playwright or Cypress specs exist. No vitest spec in any repository starts multiple platform services and asserts an end-to-end execution. bc-core's integration specs are confined to the bc-core boundary; they do not call bc-ai, bc-portal, bc-admin, or DevHub. bc-ai's pytest suite is unit-only. bc-portal and bc-admin have no test files.

The implication is that the platform's full cross-service execution (a tenant-scoped request from bc-portal hitting bc-core, traversing the boundary acts, calling bc-ai for an AI gate decision, recording to DevHub, and producing a metric snapshot) is not exercised by automated tests. The sequence is exercised manually and through ad-hoc scripts; the durable verification substrate is the unit and integration suite within each individual service plus the test-bench's in-platform chain execution.

**Governing source.** Architecture; `bc-core/src/`; `bc-ai/tests/`.

## Failure Modes

| Cause | System response |
|---|---|
| TestBenchModule executes against the only provisioned tenant (`sandbox1`) | Real Evidence, Lineage, SO, CO, MS rows land in `tbc_sandbox1_dev`; indistinguishable from production runtime rows in that tenant's scope. The current discipline relies on the developer naming the right `tenantSlug`; no platform-side guard prevents the contamination |
| `bc-sdg` retired | `bc-sdg` is archived under DEC-76aea4 and no longer runs. |
| TestBench preflight via `IntegrityService` reports a chain gap for the target metric contract | The execute-chain request returns early with the preflight verdict; no admission is attempted; the run record captures the gap |
| `execute-chain` invoked without a prior `POST /test-bench/runs` (no parent `test_bench.run`) | Per-step persistence fails the foreign-key check on `test_bench.run_step.run_id`; failure is logged as a warning, not raised; chain execution still emits real runtime proof to the addressed tenant database; the platform-side scenario ledger is missing the per-step trail |
| Pre-commit hook blocks a commit on a lint or guard violation | The commit exits non-zero; the developer fixes the violation and re-commits; no test execution occurs because no test execution is part of the hook |
| Unit test mocks drift away from the real interface they mock | A unit-only run still passes; an integration run (`BCCORE_INTEGRATION_DB=1`) catches the drift if the integration spec exercises the same interface; integration suite must be run explicitly to detect this class of drift |
| qa-bench tenant is referenced in a scenario but does not exist | The execute-chain request fails at `TenantMiddleware` resolution because no `tenant.tenants` row matches; the failure is loud, not silent |

**Governing source.** `bc-core/src/`; `bc-sdg/src/`; CLAUDE.md.

## Drift Inventory

Per pattern 69, gaps between the design intent recorded above and the current state are surfaced explicitly.

| Gap | Severity | Detail |
|---|---|---|
| qa-bench tenant is not provisioned | Open | Test-bench DDL comment documents qa-bench as the dedicated test tenant; no seed script creates it; pointing test-bench at sandbox1 contaminates sandbox1's runtime evidence |
| Chain status preflight | Closed | `ChainStatusService` and `contract.chain_status` are retired under DEC-b390ef and replaced by `mcf.mcv_chain_status`. |
| `bc-sdg` and simulator ports (4200, 6100) | Closed | `bc-sdg` is archived under DEC-76aea4, and ports 4200 and 6100 are retired. |
| No CI workflows run automated tests | Open | No `.github/workflows/` test-execution file in any repository; pre-commit hook is lint-only |
| bc-portal has 0 test files (testing-library installed but unused) | Open | The frontend testing scaffolding is present but no specs are authored |
| bc-admin has no test framework | Open | No vitest or testing-library dependency; no specs exist |
| DevHub has no application test suite | Open | Playwright is in devDeps but unused; no vitest or other test runner is configured |
| bc-ai pytest suite is mock-only (4 files) | Low | No real-DB integration spec; the maker-checker-gate triplets are exercised via mocks; cross-family verification has no automated regression test |
| End-to-end and cross-service tests are absent | Open | The full bc-portal -> bc-core -> bc-ai -> DevHub -> tenant DB chain is not exercised by automated tests; manual exercise is the current substrate |
| TestBench scenarios accept any `tenantSlug` text | Low | The scenario's tenantSlug is a free text column; no platform-side allowlist constrains it to test-only tenant slugs. A future hardening would constrain it once qa-bench (and any other test-only tenants) are provisioned |
| Synthetic data and runtime data share the same fact tables in the addressed tenant | Open | A consequence of the no-synthetic-mode design. If the test bench writes to a tenant that also receives production runtime, the two streams cannot be distinguished without an external marker (tag column, scenario reference, or per-row provenance). No such marker exists today |

**Governing source.** Architecture; Backend Services; Infrastructure; Audit and Activity Logging.

## Boundaries with Adjacent Chapters

Several adjacent chapters have surfaces that resemble synthetic data or testing but are not part of this chapter's scope.

| Adjacent surface | Where it lives | Why it is not this chapter |
|---|---|---|
| Evidence and Lineage | Operating Model | Owns the runtime proof chain at the four governed boundary acts. This chapter records that test-bench writes through the same proof-emission path; the proof commitment itself is the Operating Model chapter's authority |
| Connectors and Readers | Operating Model | Owns the contract grammar for source connectors and reader execution semantics. `bc-sdg` is archived under DEC-76aea4. |
| Quality Gates and Chain Integrity | Operating Model | Owns chain integrity rules. `contract.chain_status` is retired under DEC-b390ef and replaced by `mcf.mcv_chain_status`. |
| Audit and Activity Logging | Implementation section | Records the operational governance trail for sessions, plans, change records, and audit families. Test-bench runs that produce platform-side scenario and run records are operational governance state; the audit chapter is the substrate authority. This chapter records only the synthetic-data execution semantics |
| AI Gates, AI Trust and Verification | AI section, queued | bc-ai's maker-checker-gate triplets are tested with mocks in bc-ai's pytest suite; the AI trust model and the cross-family verification regression substrate are owned by the AI section |
| Tenant Onboarding | Onboarding section, queued | Owns the provisioning sequence for qa-bench and any other tenant. This chapter records only that qa-bench is design intent, not that it is provisioned |
| `bc-qa` | Archived repository | `bc-qa` is archived under DEC-5b760c. Per-repo CI is the only QA enforcement home. |

**Governing source.** Operating Model; Audit and Activity Logging; DEC-3395bc.

## Governing Decisions

| Decision | Title | Synthetic data and testing impact |
|---|---|---|
| DEC-c06f41 | Spine expansion to eight sections plus home | The Synthetic Data and Testing chapter exists as a first-class platform-feature chapter in the reshaped Implementation section per DEC-c06f41 |
| DEC-e50b83 | Master port reservation | Ports 4200 and 6100 for `bc-sdg` are retired (DEC-76aea4). |
| DEC-1918d0 | Deployment and database architecture; ten normalization rules | Governs platform and tenant database normalization rules (`bc-sdg` is archived under DEC-76aea4). |
| DEC-771baf | Tenant database topology; platform-tenant one-way dependency | Governs that any provisioned tenant (including a future qa-bench) gets its own `tbc_{slug}_dev` database; cross-tenant writes go through governed runtime acts only |
| DEC-ee6018 | Coding rules | `bc-qa` is archived under DEC-5b760c. Per-repo CI is the only QA enforcement home. |
| DEC-bebaec | Superseded by DEC-b390ef | `ChainStatusService` and `contract.chain_status` are retired and replaced by `mcf.mcv_chain_status`. |

**Governing source.** The Authority Model.

## References

- Foundation: Scope and Non-Negotiability
- The Authority Model
- Operating Model: Overview
- Evidence and Lineage
- Architecture
- Backend Services
- Internal Modules
- Infrastructure
- API Surface
- Audit and Activity Logging
- DEC-c06f41: Spine expansion to eight sections plus home
- DEC-e50b83: Master port reservation
- DEC-1918d0: Deployment and database architecture
- DEC-771baf: Tenant database topology
- DEC-ee6018: bc-qa standalone repo
- DEC-bebaec: Chain Status SSOT
- DEC-3395bc: Implementation
- Decisions: ADR Registry
