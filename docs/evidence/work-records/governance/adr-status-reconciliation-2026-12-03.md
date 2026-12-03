---
title: "ADR status reconciliation, 2026-12-03"
description: "Record of the one-time move of the decided ADR backlog to the in_progress, implemented, superseded, reversed and cancelled statuses, from a recorded classification."
authority: evidentiary
status: locked
governing_adrs: [DEC-623f8f, DEC-e0a8ca]
date: 2026-12-03
project: bc-docs
---

# ADR status reconciliation, 2026-12-03

Owner agreed 2026-12-03. Source classification: barecount-devhub `artifacts/chief/adr-decided-final-2026-12-03.md` (and its `.jsonl`). Rule: DEC-623f8f Amendment 1.

## Counts

| New status | ADRs |
|---|---|
| implemented | 151 |
| in_progress | 63 |
| superseded | 8 |
| reversed | 3 |
| cancelled | 5 |
| Total moved | 230 |

Left at `decided` (NOT_STARTED or UNCLEAR): 30. Skipped: 8.

## Skipped

- DEC-591eb7 (D597): status not decided on main
- DEC-eea376 (D635): status not decided on main
- DEC-d97635 (D674): OFF_MAIN
- DEC-7dca63 (D675): OFF_MAIN
- DEC-ba46be (D676): OFF_MAIN
- DEC-d2583f (D679): OFF_MAIN
- DEC-0af48a (D684): OFF_MAIN
- DEC-e662a3 (D687): OFF_MAIN

## One line per ADR

Format: uid, D-code, old → new, evidence.

- DEC-9eb783 (D014): decided → in_progress. bc-core package.json: 33 exact pins, no CI check of the rule
- DEC-76a91b (D027): decided → reversed. ADR still marked decided with no superseding ADR, but bc-core uses AWS SDKs directly and the platform is AWS-only per CLAUDE.md; provider-abstraction never built.
- DEC-2b5a82 (D039): decided → cancelled. Portal master_data/integration status screens are archived (bc-portal apps/web/src/_archived/...); old portal readiness rules not live
- DEC-87ab35 (D076): decided → cancelled. Targets bc-synth/bc-sdg data generator, retired (CLAUDE.md); replaced by bc-demo Foundry
- DEC-06cb2c (D080): decided → in_progress. bc-portal has role-gated nav and functions routes; Control Plane word appears only in legacy dataset catalog/migration
- DEC-1ab381 (D083): decided → implemented. support.ticket + support.ticket_comment live; bc-core src/boundary/boundary-ticket.service.ts auto-tickets boundary failures; bc-admin src/api/tickets.ts + Tickets nav
- DEC-a67518 (D086): decided → in_progress. tenant.onboarding_record live; bc-admin src/api/onboarding.ts
- DEC-324d9e (D088): decided → in_progress. pricing.package table live, bc-admin plans/pricing nav, onboarding page; docs reference tiers (bc-docs 3 commits)
- DEC-b39a00 (D150): decided → implemented. Re-verified at origin/main: bc-admin 6e26710 TopBar + contextual sidebar layout restructure; DEC-c19242 flipped superseded by it
- DEC-db1c63 (D151): decided → in_progress. bc-admin src/components/metric/MetricOutputTab.tsx exists
- DEC-efe97f (D164): decided → implemented. Re-verified at origin/main: Live schema still has inline tags text[] on contract.*, runtime.*, mcf.* tables; no tag/entity_tag junction (decision is to retain)
- DEC-6a9777 (D165): decided → implemented. Re-verified at origin/main: Live schema still has inline owner_json on contract.*, runtime.* tables; no owner_assignment table (decision is to retain)
- DEC-136a23 (D207): decided → in_progress. Reader-scoped contract.observation_contract (reader_id) is live, but no field_affinity table exists live or in bc-core src (only the frozen docker/redesign/01-source.sql).
- DEC-69a24a (D213): decided → implemented. Foundation spec clarification; bc-docs commit cites DEC-69a24a (docs/foundation present)
- DEC-c566f3 (D223): decided → cancelled. KPI Catalog AI Assistant built on bc-ai (retired, D483)
- DEC-856d61 (D232): decided → implemented. Domain modules (contract.module.ts, connection/connector.module.ts, execution/execution.module.ts, ...) exist in bc-core src/registry.
- DEC-063b5e (D281): decided → implemented. bc-admin src/lib/formula-parser.ts tokenizer/AST used by MetricBodyCard and MetricDefinitionDetailPage
- DEC-bd5492 (D285): decided → implemented. operations.nullification_request and pii_field_registry live.
- DEC-490520 (D288): decided → in_progress. operations.pii_field_registry + src/nullification/seed/run-pii-seed.ts exist
- DEC-c10d05 (D297): decided → implemented. contract.repository.ts decomposed into contract-*.repository.ts files (723 lines remaining), specs present.
- DEC-9d1f4b (D329): decided → cancelled. Re-verified at origin/main: Rule is about BO-scoped variants of shared dimensions; BF/BO substrate physically gone (D418 Gate 5, per DEC-c3e57f)
- DEC-35b34b (D335): decided → implemented. R1 and R3 stand: MCF formula-execution.engine.ts has count_distinct aggregate; R2 reversed by DEC-49ea38.
- DEC-e44afd (D346): decided → in_progress. bc-core e69c0181 Function Admin Console API; bc-portal Navigation.tsx routes functions/<slug>
- DEC-2cf250 (D362): decided → implemented. Re-verified at origin/main: bc-portal commit cites DEC-2cf250 (light visual language); design rule in portal
- DEC-623f8f (D370): decided → implemented. Re-verified at origin/main: bc-docs 10 commits; supersession pair rule enforced by scripts/adr-audit.js CI; amended by DEC-53dc2d / DEC-24e06e
- DEC-ae331f (D371): decided → in_progress. bc-docs docs/compliance/ section exists (ISO 27001 posture)
- DEC-b97390 (D372): decided → implemented. Re-verified at origin/main: bc-admin embedded reader served by bc-core /api/docs/* (CLAUDE.md); bc-db/bc-core/bc-docs commits cite it
- DEC-3395bc (D373): decided → implemented. Re-verified at origin/main: bc-docs flat docs/ layout, no mkdocs; bc-docs 4 commits, bc-core 2
- DEC-ce6e2b (D374): decided → implemented. docs/operating-model/ exists, no docs/runtime/, and bc-admin docs-manifest SECTION_LABELS has operating-model.
- DEC-376587 (D375): decided → implemented. Re-verified at origin/main: docs/implementation/ folder exists in bc-docs
- DEC-9c58c6 (D376): decided → implemented. Re-verified at origin/main: Section folder docs/operating-model/ and article-free label used in CLAUDE.md
- DEC-3b86ea (D377): decided → implemented. Re-verified at origin/main: docs/onboarding/ and docs/operations/ exist; no Governed Authoring / Platform Operations folders
- DEC-c06f41 (D378): decided → implemented. bc-docs docs/ has ai/ and development/ between implementation and onboarding; eight-section spine in force.
- DEC-8dc51d (D380): decided → implemented. bc-portal auth.adapter.ts getTenantSlugSync with test, and api/client.ts uses getTenantSlugSync() ?? env.tenantId.
- DEC-952faa (D386): decided → in_progress. metric.metric_definition.temporality_kind live + master.master_metric_temporality; bc-docs commit cites it
- DEC-ebb3cd (D387): decided → reversed. DEC-48d222 re-scopes D-1: proof_status retired (d578-proof-status-retired.spec.ts), atomic proof, best-effort only for the S3 WORM archive; D-2 (one Lineage per evaluation) stands.
- DEC-f0e78e (D388): decided → implemented. TenantClaimGuard APP_GUARD, AdminInspection and Attestation modules (D-3/D-6), schema_author role in bc-core.
- DEC-c9e623 (D389): decided → implemented. Re-verified at origin/main: bc-core 91bc6355 substrate; src/mls/ exists; docs renamed OLS to MLS (bc-docs f6898ed)
- DEC-b8b825 (D391): decided → in_progress. metric.intentional_reuse_pattern live; src/mls gate; bc-core 91bc6355
- DEC-e7b7b3 (D392): decided → implemented. Re-verified at origin/main: metric.mls_state and metric.mls_state_event live; bc-core 91bc6355
- DEC-889238 (D405): decided → in_progress. Substrate exists: bc-core src/registry/mc-envelope-governance/ (audit-record, fingerprint, normalize-formula; module wired in app.module.ts) and live contract.mc_envelope_audit_record, so not cancelled; no duplicate-MC gate at MC creation found.
- DEC-af8247 (D406): decided → in_progress. Live master.industry table and bc-core master/tenant-applicability-industry.ts (DEC-af8247 DBCP-1j) exist; no applicable_industries on mcf.metric_contract nor a tenant-binding gate found.
- DEC-6edbe3 (D410): decided → cancelled. Re-verified at origin/main: D409 BF catalog admission factory; BF/BO retired (D418 Gate 5, DEC-6c57e2); BCF replaces
- DEC-149ab2 (D411): decided → implemented. bcf.panel_output_record and bcf.certification_record live; framework-approval service in bc-core.
- DEC-47a4e7 (D412): decided → superseded (by DEC-a19428). operatorAdvance for BF/BO governance_state no longer exists in bc-core src (only a migration comment); FrameworkApprovalService notes BF/BO substrate retired (D417/D418 Gate 5).
- DEC-02f5a9 (D414): decided → implemented. concept_registry.entity/business_concept/characteristic tables live; contract.business_field/object tables gone.
- DEC-26b6e2 (D415): decided → implemented. Re-verified at origin/main: concept_registry.characteristic_supersession with correction_class live; later editorial amendment refines it
- DEC-65dc86 (D416): decided → implemented. Re-verified at origin/main: BF/BO substrate quarantined then gone; BCF path is forward model (bc-admin 2 commits)
- DEC-6c57e2 (D417): decided → implemented. contract.business_field/business_object/alias/field/relation tables no longer exist in live DB (quarantine overtaken by physical removal).
- DEC-f48f99 (D419): decided → implemented. operations.bo_enrichment_log / bo_verification_log retained live; bc-core 5 commits
- DEC-c3e57f (D422): decided → implemented. mcf schema live; 29 bc-core commits; amended but standing
- DEC-7f9597 (D423): decided → implemented. Re-verified at origin/main: bc-core 37 commits cite it; process rule
- DEC-3f093f (D426): decided → superseded (by DEC-80eade). Item 1 (MCF canonical) stands, but legacy-store retention items 2,4,5 are replaced by DEC-80eade (status implemented: legacy corpus retirement/drops).
- DEC-d468e2 (D427): decided → reversed. Re-verified at origin/main: Deferral lifted: 145 kind='reference' business concepts live; reference stamping/grouping built (DEC-7f2e73, DEC-2c2849, reference_dimension CHECK live)
- DEC-61f7c8 (D428): decided → superseded (by DEC-80eade). DEC-80eade (status implemented) retired the legacy corpus; mcf.* is the single corpus, contract.* metric store not the published store.
- DEC-7b15c7 (D429): decided → superseded (by DEC-80eade). Pause gated materialization into contract.metric_contract*, retired by DEC-80eade (status implemented); gate steps 1-4 landed.
- DEC-a6258b (D430): decided → implemented. Re-verified at origin/main: bc-core a3d41ea2 canonical-v2 grammar + resolver + activation gate; one-active-CC-per-grain rule cited in co-candidate-reader.ts (D430-C1)
- DEC-4a17e0 (D431): decided → implemented. contract.service.ts carries business_concept_id O<->C check; observation-v2 meta-schema.
- DEC-7bdd03 (D432): decided → superseded (by DEC-80eade). BCCORE_ALLOW_LEGACY_METRIC_AUTHORING guard no longer in bc-core src; legacy contract.metric_contract* tables dropped and authoring retired by DEC-80eade (implemented).
- DEC-29b518 (D433): decided → implemented. contract.service.ts no longer calls integrityService (injected only); findLatestActiveVersion replaces released lookup in contract-version.repository.ts with createVersion spec.
- DEC-957fb0 (D434): decided → implemented. Editorial-rebind carry-forward in bc-core mcf-cert-writer.service.ts, mcf.module.ts and metric-mcv-rebind.service.spec.ts (D434 block).
- DEC-bd6ceb (D435): decided → implemented. Ruling with no code change required: PE-MC-8 default-pass-pending-m18+ behaviour asserted in metric-publication-eligibility-evaluator.service.spec.ts
- DEC-b54a43 (D437): decided → superseded (by DEC-80eade). Store layer (contract.metric_contract derived projection) overtaken: DEC-80eade (implemented) dropped contract.metric_contract, confirmed absent in live DB; mark-don't-delete cleanup policy reversed.
- DEC-46ff0a (D443): decided → implemented. Live schema: concept_registry.business_concept has no semantic_role; business_concept_version.semantic_role exists; bc-core f0e739eb
- DEC-5cb154 (D444): decided → implemented. bc-core 428cb9e0 D444 Phase 1 (envelope harvest, parser_warnings persisted in metric-authoring-panel.service.ts); the pinned roster itself later overtaken by DEC-3300f3/DEC-e87701
- DEC-1fa08f (D445): decided → in_progress. CAS service/controller built (src/registry/mcf/chain-audit/, b926edfb), pre_m13_audit + regression_audit (DEC-1e55d3) executors exist
- DEC-739e23 (D446): decided → implemented. Re-verified at origin/main: src/registry/mcf/chain-enrichment/ (controller, service) on main, mcf.chain_enrichment_plan live, last touched 2026-08-23 (function-aware readers)
- DEC-e01fcf (D447): decided → implemented. Re-verified at origin/main: Doctrine realized in CEE code (40 src mentions, bc-core 7704c25d/cf34b803)
- DEC-cff0cf (D448): decided → in_progress. src/registry/abc/orchestrator/abc-orchestrator.ts shell + panel (8fc1af73, 76dfbcb8); orchestrator untouched since 2026-06-17
- DEC-54f221 (D449): decided → implemented. Three-layer rename rule operative: forbidden-vocabulary gate in src/__architecture__, Layer 2 rename batch bc-core 1f795eac; supersedes DEC-7a1c98 (flipped)
- DEC-2411e4 (D450): decided → implemented. bc-core f83ac2b7 mcf-verifier-v2 (filter clauses applied) + c63db8ed
- DEC-fb0b12 (D451): decided → implemented. POST /bcf/registry/characteristics/:id/amend-definition in bc-core routes snapshot; live table characteristic_definition_amendment; DB CHECK on correction_class; bc-core bda6462b/b8800a1b.
- DEC-f94895 (D452): decided → in_progress. Authorization recorded; buildout under way (live: 155 entities, 845 business concepts)
- DEC-45c01b (D454): decided → implemented. Fast-lane APPROVE-to-draft in src/registry/bcf/panel/registry-authoring-orchestrator.service.ts; v1.1 calibration ported in-process (bc-ai retired)
- DEC-663a46 (D455): decided → implemented. Panel prompts v1.3 maker.md/checker.md embed the broadened evidence and base-vs-derived gates citing DEC-663a46.
- DEC-1fbaf1 (D456): decided → implemented. POST /bcf/registry/characteristics/:id/withdraw -> withdrawCharacteristic in routes snapshot; registry_withdraw cert action and recommendation validator spec.
- DEC-72d723 (D457): decided → superseded (by DEC-fb0b12). DUPLICATE of DEC-fb0b12 (D451): same title, same E1-E6 editorial-amendment test, same refinement of DEC-26b6e2; fb0b12 is the fuller text (retrospective table, substrate enforcement). Proposed status: superseded by DEC-fb0b12.
- DEC-bc6be2 (D461): decided → implemented. Sequencing stands; mechanism corrected by DEC-7d2f8c (status implemented, 1-hop derived CC fields).
- DEC-c4c742 (D464): decided → implemented. foundation/the-governed-selection.md exists; the-invariants.md row moved to Defined citing DEC-c4c742; src/boundary/select-by-gate.ts.
- DEC-483f1e (D465): decided → implemented. select-by-gate.ts and governed-metric-runtime.ts exist; applyLookbackWindow, mcf-contract-json-synthesizer and MetricEvaluationEngine are gone from src.
- DEC-0f3e57 (D467): decided → implemented. Re-verified at origin/main: bc-core ce92cb3d first secondary metric live; composite-metric-evaluation.service.ts; mcf.mcv_closure_dependency
- DEC-7f2e73 (D468): decided → implemented. Stamped reference fields consumed in src/boundary/governed-metric-runtime.ts (bill_to_customer); commit 986347db reference-stamping (function named differently from the ADR's enrichReferences)
- DEC-2c2849 (D469): decided → implemented. Live CHECK on mcf.metric_computed_dimension_ref includes reference_dimension
- DEC-17112b (D473): decided → implemented. runtime.reader_observation_binding live, reader_flavor.observation_contract_id kept deprecated, reader-authoring service/controller in bc-core src/registry/readers; DEC-0d5b39 retains the four-layer model.
- DEC-a1290e (D478): decided → implemented. src/tenant-views/beyond-metrics.controller.ts, /api/t/beyond routes; bc-portal b9dc4d8; legacy write path 410 (de7defb3)
- DEC-ada203 (D479): decided → implemented. src/boundary/composite-metric-evaluation.service.ts (+spec); bc-core 986347db, a7a3c0ca
- DEC-9c0da7 (D481): decided → implemented. Runtime spine delivered: campaign-evaluation.service/controller, run lifecycle/heartbeat, runtime.admission_run, Runtime Console (bc-admin 1d4ba29), R3/R8 commits
- DEC-dbb511 (D482): decided → in_progress. Intent realized with different roles (bc_platform_runtime, bc_schema_owner; bc-db 0022_platform_served_login); roles barecount_app/barecount_ops absent, legacy 'barecount' role still live
- DEC-53629b (D488): decided → implemented. panel-rosters.json registry_authoring: claude-opus-4-7 / deepseek.v3.2 / zai.glm-5 with authority DEC-53629b.
- DEC-beef5c (D489): decided → implemented. Re-verified at origin/main: concept_registry.business_concept.identity_role live; later amended by DEC-a57eb8
- DEC-3300f3 (D490): decided → in_progress. Multi-vendor roster priced/used in bc-core panel code (deepseek/glm in model-pricing), data-boundary rule stated; but no sub-processor disclosure found in bc-docs compliance/operations docs.
- DEC-e87701 (D491): decided → implemented. panel-rosters.json metric_authoring (claude-sonnet-4-6 / gpt-5.4-mini / deepseek-v4-pro) cites DEC-e87701.
- DEC-291614 (D493): decided → implemented. Re-verified at origin/main: strategic_filter semantic role in business-concept schema; PE-MC-12 canonical_value_set check
- DEC-c9b838 (D497): decided → implemented. mcf.seed_metric.status_code/status_reason/status_updated_at live; SeedMetricLedgerService (c1fd3575)
- DEC-a6cdae (D498): decided → implemented. Re-verified at origin/main: Scope rule enforced: mcf.mcv_chain_status, panel prompts v9 scope statement grounded in DEC-a6cdae (a2a918d2)
- DEC-542722 (D499): decided → implemented. Catalog-first draft authoring with PE-MC-11 as sole chain gate (bc-core mentions; proof in ADR)
- DEC-ddc13e (D500): decided → implemented. concept_registry.concept_source_reference live.
- DEC-bf7842 (D501): decided → in_progress. validate-envelope preflight in bc-core (0e5cd34c, f70db72c)
- DEC-9c430b (D503): decided → in_progress. T1 done: tenant_dim.tax_registration + governed endpoint (f433d28e)
- DEC-103acb (D504): decided → in_progress. Governed legal-entity + fiscal-calendar writers (100b5924, src/registry/legal-entity/)
- DEC-8ba0ea (D505): decided → in_progress. bc-core SeedMetricLedgerService.reconcile derives status; devhub src/lib/onboarding-sync.js exists
- DEC-b5c7ff (D506): decided → implemented. metric_directory family/group/member/member_version/realization_event tables live.
- DEC-0a187d (D508): decided → implemented. ccv2-canonical-resolver.service.ts carries DEC-0a187d secondary-source join_semantics merge.
- DEC-8e5f5a (D509): decided → implemented. ccv2-canonical-resolver.service.ts supports 'classify' derivation function.
- DEC-1e55d3 (D510): decided → in_progress. Weekly regression_audit sweep (chain-audit.service.ts runRegressionSweep via runtime-scheduler), invariant_ref map and BCF target_kinds are in main; but no code auto-spawns the cas-regression task or surfaces FAIL on the readiness dial.
- DEC-67f399 (D521): decided → implemented. member/group class_code CHECK base/derived live; DIR-02 relabel moot since directory reset (1 member).
- DEC-58b56c (D524): decided → in_progress. Hold released by DEC-908548 (D555); Odoo on AWS (v3_lc5) is the live second source
- DEC-8570d4 (D526): decided → in_progress. bc-docs docs/reference/source-systems/ has _template folder + index.md dockets
- DEC-c4619b (D528): decided → implemented. Re-verified at origin/main: scaled-decimal-int-v1 profile in src/registry/mcf/mcf-exactness.ts; bc-core 20bd80fa, 65fbb9d0
- DEC-457ed1 (D529): decided → implemented. mcf-reproducibility.spec.ts admits multiply/plus/minus over REPRODUCIBLE operands per DEC-457ed1 and refuses mod; calendar-context-binding.ts cites it.
- DEC-ec00f2 (D530): decided → superseded (by DEC-793e13). The Codex/AuditHub audit exchange it governs was retired by DEC-793e13 (audit now in-process); cross-vendor seat rule survives as panel-roster seat_vendor_differs checks.
- DEC-dc5d52 (D531): decided → implemented. source-authority-policy.r4.ts and locator-legality.ts enforce platform_internal sole-publisher rule with r4 spec (D531).
- DEC-731c15 (D537): decided → in_progress. Odoo demo world on AWS EC2 (documented in CLAUDE.md, bc-demo ops/aws)
- DEC-7bccf6 (D539): decided → implemented. normalize_currency absent from bc-core src (docs/ADRs only); no FX rate store tables in live DB (only master.dim_currency).
- DEC-793e13 (D540): decided → implemented. bc-core 770d1af7 exchange deprecated (PR #594), 0caba7b8 in-process audit framework DDL applied
- DEC-c48b0f (D541): decided → implemented. Re-verified at origin/main: mcf.certification_record live; DB fn_mcv_state_transition_check gates activation on certification rows (cited in DEC-958d3a); roster CHECK governing_decision_uid='DEC-c48b0f'; old DEC-3d6eeb marked superseded.
- DEC-d3b916 (D543): decided → implemented. Live CHECK on mcf.audit_panel_roster_registration pins governing_decision_uid='DEC-c48b0f'; TS mirror in bc-core commit 1bcf6705.
- DEC-dd11e3 (D545): decided → in_progress. Containment/withdrawal of the five date-as-measure certifications landed (bc-core 4297f21a, D545).
- DEC-d308de (D550): decided → implemented. Scale and OEM-concentrated customer master applied in bc-demo pilots/master_gen.py (DEC-d308de refs). Now under _archive/pilots; the Kaveri auto-components-in Foundry world carries the idea forward.
- DEC-0b5a4c (D551): decided → implemented. Seed-store substrate (bc-core d4cc10ee) then retired by Amendment 1 (fcd0c5cd): no source.seed_source_table live, no seed-store surface in src; Odoo catalog admitted to source.* tables via extract-admission (b059b907). Shape changed from the original proposal.
- DEC-8849c8 (D552): decided → in_progress. Grammar amended: docs/foundation/the-contract-grammar.md declares semantic_preconditions[] (DEC-8849c8).
- DEC-908548 (D555): decided → implemented. Determination (Track C retired; SC/AC authoring released) is in force; later lift DEC-794023 shows OC/CC authoring proceeded. Hold itself is a recorded ruling.
- DEC-3d4304 (D559): decided → implemented. Live master.master_source_data_type; source.source_field_typing.field_kind_code and reference_target_object; bc-core D559 commits (00e6e0f5, c63b8d67, 99a75902).
- DEC-3fe389 (D560): decided → in_progress. bc-core D560 P1 units 4/5 (89fac3f8 dedup on identity, a84525fe opt-in born-nameless); metric_contract_uid exists on mcf.*.
- DEC-8b17b1 (D561): decided → implemented. Doctrine in force: bc-demo README collection-of-demos model, sources/odoo19ee/demos/auto-components-in as flagship #1, Odoo-only, scratch-only pilots (pilots moved to _archive).
- DEC-88870a (D562): decided → implemented. bc-core ed6b8b86 source-agnostic object_type whitelist (admit only real tables); bc-demo ff6203b9 emits model_kind; live source_system holds only odoo.
- DEC-011ed2 (D563): decided → implemented. Re-verified at origin/main: bc-core 49ed53c4 per-source catalog adapter seam (Odoo adapter); bc-demo c97a495d global extract contract; ed6b8b86 shared whitelist.
- DEC-40b510 (D566): decided → implemented. bc-demo repo exists, README cites DEC-40b510 as founding decision; commit 05f71dc2.
- DEC-ea9bdc (D569): decided → implemented. Live source.source_system contains only odoo (SAP catalogs expunged under DEC-296505/D564); bc-core D570 retirement service commits (6649f6d3, 520a6877); source.catalog_retirement_log live.
- DEC-794023 (D571): decided → implemented. Re-verified at origin/main: Scoped hold-lift is a recorded ruling in force; OC/CC authoring over Odoo account.move has proceeded (later LE-C1 commits, AR Balance v2).
- DEC-67a7df (D572): decided → in_progress. bc-core code: expungeTestingContract controller/service, D572 writer (8dae98d8), docker/redesign migration 58 phases A-C.
- DEC-c05551 (D574): decided → implemented. Principle executed by successors: bc-db migrations 0044, tenant/0002, 0006, 0007 on main and bc-core binding-realized-identity.ts / ccv2-canonical-resolver binding resolution; legal_entity_code stays join key per B1.
- DEC-09fb2f (D575): decided → implemented. Re-verified at origin/main: bc-core 887b614f guarded tenant transaction seam + shrink-only gate; 915682e4 e6b.lineage.v2 in snapshot transaction; bc-db 0022_platform_served_login grants for bc_platform_runtime.
- DEC-0d5b39 (D576): decided → implemented. Live runtime.reader (admitted_entity_id), runtime.reader_binding, runtime.admission_run; docs/operating-model/the-runtime-ecosystem.md.
- DEC-01bd6b (D577): decided → in_progress. Doctrine in docs/operating-model/the-runtime-ecosystem.md; evaluation reads pinned inputs (rl110, rl58 architecture specs); runtime.admission_run live.
- DEC-48d222 (D578): decided → implemented. bc-core src/__architecture__/d578-proof-status-retired.spec.ts and e6b-proof-writer-v2.spec.ts; 13 commits cite DEC-48d222; proof written atomically in snapshot transaction (e6b.lineage.v2).
- DEC-64ad7c (D580): decided → implemented. bc-demo commits 6bf04bfb, ad198e9e (company-scoped canonical names, tombstone transition); JOIN-KEY-IDENTITY-DESIGN.md successor-6b. DEC-e4eb7c already marked superseded.
- DEC-ce4314 (D581): decided → implemented. Ten-lane taxonomy folded into docs/implementation/platform-readiness-program.md and docs/development/platform-refactor-program/functions-authoring-lanes.md; amended by DEC-a67bae.
- DEC-b390ef (D588): decided → implemented. ~40 listed ADRs carry status superseded with superseded_by: DEC-b390ef in bc-docs ADR frontmatter.
- DEC-a67bae (D590): decided → in_progress. L1-L10 lane set locked; certification-not-a-lane recorded; used as ownership axis in the readiness SSOT.
- DEC-39514f (D592): decided → implemented. bc-demo foundry/build_plan.py: build order is a projection of the world model (commit 1406da6f, TSK-68b767, DEC-39514f).
- DEC-1c5af4 (D593): decided → implemented. Re-verified at origin/main: Odoo-scoped declaration in bc-demo ops-ui README (D593) and foundry build_plan.py; LC6-PROGRAM.md cites it.
- DEC-0a614d (D594): decided → implemented. sap-odata-v2/v4 executors and sap-odata-v4.executor.spec.ts retained at origin/main.
- DEC-76aea4 (D595): decided → implemented. DEC-b0839a, DEC-594211, DEC-2589d0 carry superseded_by: DEC-76aea4 in bc-docs.
- DEC-826390 (D598): decided → implemented. Re-verified at origin/main: bc-db repository exists with baseline, migrations, governance, tools, versions, releases; used as schema authority (CLAUDE.md).
- DEC-75fc71 (D599): decided → implemented. Re-verified at origin/main: Program mandate executed and closed by DEC-fbf6ab/DEC-9dd4eb; docs/overview/platform-db-foundation.md status implemented.
- DEC-0e4547 (D601): decided → implemented. Re-verified at origin/main: Operating model (operator approves briefs, DB applies via governed runner) in force; program closed by DEC-9dd4eb; infrastructure.schema_migration_event live.
- DEC-c99f72 (D602): decided → implemented. Path B capture script in bc-db (captures/, tools/; commit cites DEC-c99f72); baseline capture done, program closed.
- DEC-3628b4 (D603): decided → implemented. Re-verified at origin/main: bc-core scripts/comparator/f7/** and acquisition files are absent on main; comparator core retained.
- DEC-7df811 (D604): decided → in_progress. Live tenant.onboarding_record CHECK = initiated/in_progress/ready/activated/cancelled; tenant.tenants CHECK = active/suspended/archived/provisioning/failed; database-per-tenant in use.
- DEC-33d436 (D606): decided → implemented. Re-verified at origin/main: docs/implementation/platform-readiness-program.md exists as SSOT (status closed 2026-09-21); overview/platform-readiness.md.
- DEC-489492 (D609): decided → in_progress. bc-db 0000 baseline is the authority; monolith 02-platform-tables.sql retired (bc-core d197a747); docker/redesign frozen by CI guard.
- DEC-4c1396 (D610): decided → implemented. bc-db migrations/ is the sole path (0127+ present), governed runner records in infrastructure.schema_migration_event; docker/redesign freeze spec; written into project instructions; DEC-b1a286 superseded.
- DEC-96cc78 (D612): decided → implemented. bc-admin commits ab4f6d2, 0aeee77 (tenant-attributed runtime surfaces, x-tenant-id allowlist); bc-core /api/admin/inspection bounded attestation surface.
- DEC-958d3a (D613): decided → implemented. Compositional engine-conformance proof recorded in platform-readiness-program.md (CLOSED 2026-09-21, Amendment 2).
- DEC-fbf6ab (D614): decided → implemented. Program closure recorded; docs/overview/platform-db-foundation.md status implemented; bc-db spine live.
- DEC-568d0b (D615): decided → implemented. Re-verified at origin/main: Retained verbatim coordination record; nothing further to build (record ADR).
- DEC-9dd4eb (D616): decided → implemented. Operator closure acceptance recorded; W0/W2/program dispositions in force.
- DEC-f44a71 (D617): decided → in_progress. docs/implementation/tenant-readiness-program.md exists (status drafting); platform half closed, JE pilot proven 2026-09-27.
- DEC-615cbd (D618): decided → implemented. Cancellation decision recorded with read-only AWS verification of teardown; nothing further to build.
- DEC-027ef6 (D619): decided → in_progress. Packages exist (docs/implementation/structural-integrity-packages/SI-B-1, SI-D-1); bc-core commits cite it.
- DEC-fbe2c2 (D620): decided → implemented. bc-core-dashboard archived, absent from project list and port table (4100 retired).
- DEC-ce3e7a (D621): decided → implemented. Re-verified at origin/main: No auth bypass in bc-core src (grep clean); real-Cognito rule written in project instructions.
- DEC-a57eb8 (D622): decided → implemented. concept_registry.business_concept.identity_role live; bc-core 281bf57b leg-scoped canonical resolution with complete-key identity; amended later by DEC-47c3fb (amends, not replaces).
- DEC-ea4523 (D623): decided → implemented. Re-verified at origin/main: bc-core b78073c5, 915682e4 (source-agnostic fiscal resolution); bc-db 2e7c1cc binding as-of model.
- DEC-bacbf5 (D624): decided → implemented. Re-verified at origin/main: bc-core ddd64fdf two-step key-domain resolution, 6bbec86a; bc-db tenant 0002 successor key domains (ea4e482). Tenant-DB apply not checkable from platform DB.
- DEC-7a8cbc (D626): decided → implemented. Re-verified at origin/main: bc-core le-c2 commits 36106383, 0993fa9a (DEC-7a8cbc enforcement points); bc-db 0044 contract_version_legal_entity_key_form.
- DEC-fbc085 (D627): decided → implemented. Live contract.canonical_contract_version_transition and contract.observation_contract_version_transition with emit columns (contract_json_sha256, transition_cause_code, transaction_id).
- DEC-093e56 (D628): decided → implemented. Re-verified at origin/main: bc-core 281bf57b, 53558926: one run per group, lowest admission_id primary, repeated observations refused (spec).
- DEC-f4a6b9 (D629): decided → implemented. Re-verified at origin/main: Live rulebook.rule, rule_version, rule_enforcement, rule_act and rule_version_decision tables; architecture specs named rlNN; later amended by DEC-53dc2d.
- DEC-3016e4 (D630): decided → implemented. fiscal-calendar-window.ts shared predicate plus src/__architecture__/fiscal-calendar-window.spec.ts class guard; WildcardLegalEntityRefusedException spec.
- DEC-fa7c63 (D631): decided → in_progress. bc-core enforces D-7/D-8 at evaluation (co-candidate-reader.ts, composite-guards.ts, campaign-evaluation); posting-date classification (335689bc).
- DEC-6fd09d (D632): decided → implemented. Live mcf.metric_variable_binding.calendar_context_code; composite-metric-evaluation.service.ts resolves calendar_context bindings and refuses without a fiscal-period window.
- DEC-44456d (D633): decided → implemented. Re-verified at origin/main: bc-external-audit repo exists with branches; barecount-devhub scripts/exchange/ validator and gen- publisher in use.
- DEC-6be41d (D634): decided → in_progress. DevHub credential map (src/lib/credential-map.js, Systems>Credentials) and probe slices are on main; no rotation helper (AdminSetUserPassword/PutSecretValue helper) found in DevHub, and src/lib/cognito-credentials.js mint residual still exists.
- DEC-41e4bc (D637): decided → implemented. DevHub tables controller, responsibility_area, responsibility_match, responsibility_reviewer, controller_message live; session protocol in project instructions.
- DEC-c562d5 (D638): decided → implemented. bc-portal apps/web/src/surfaces with SURFACE_MAP.md, DashboardEntry.tsx; old components archived under _archived.
- DEC-e0a8ca (D639): decided → in_progress. bc-docs docs-control/frontmatter-baseline.json and frontmatter-audit.md; procedure documents authority axis.
- DEC-79b62f (D640): decided → implemented. Foundation gate written into project instructions (four questions, A-F); cited by 38 bc-core and 91 bc-db files; self_audit foundation_gate_override enforced by close tool.
- DEC-ec1991 (D641): decided → implemented. bc-demo README cites DEC-ec1991 (37129c03); ADR README and refactor chapter reference the split.
- DEC-6f7615 (D643): decided → implemented. Re-verified at origin/main: stand-in tooling in barecount-devhub (src/lib/liveness-screen.js, watcher.js; devhub_stand_in_* tools); deputy charter text in bc-docs
- DEC-c220e4 (D644): decided → implemented. rule in force applied: bc-core 7ee307ee/380fffd8 (tenant views cite DEC-c220e4), DEC-4aa2fd superseded_by it; entitlement docs exist in operations/ and operating-model/
- DEC-c897cd (D645): decided → implemented. docs/reference/vocabulary.md exists in bc-docs as the status-word authority.
- DEC-f7d4fc (D646): decided → in_progress. tenant.tenant_binding and tenant.contract_binding live; bc-db 0104/0105/0110 maintain them; no code reads contract_binding for source adoption.
- DEC-b5978c (D648): decided → implemented. audit-panel-rules.ts derivePanelOutcome, audit-panel-calibration-manifest/service for the N=5 calibration set.
- DEC-ca8943 (D650): decided → in_progress. entry gate in place: bc-db 0036 applied, metric_directory.member_precheck_* tables live
- DEC-b36e15 (D652): decided → implemented. bc-core 1f335dd2, 54f4e7dd, 7537340c (pool-ready binds to approved-and-beyond); bc-db 0037 freeze-from-approval applied (superseded by 0120)
- DEC-93be49 (D654): decided → implemented. Re-verified at origin/main: clearing_date seed field and open_at/closed_at in bc-core boundary/governed-selection.ts; declaration of semantics only
- DEC-92f709 (D655): decided → implemented. Re-verified at origin/main: mcf.mcv_chain_status, mcf.certification_record live; bc-core chain-status checks; amended by DEC-346ae7 and DEC-24e06e
- DEC-71c027 (D660): decided → implemented. bc-docs vocabulary.md Slice 6 defines Integrity Assurance citing DEC-71c027.
- DEC-346ae7 (D661): decided → implemented. certification-panel-decision.service.ts advisory panel / deterministic-gate regime in bc-core; ADR decided and amends DEC-92f709 in place.
- DEC-3926bf (D664): decided → in_progress. aggregate_as_of (Amendment 2) built: bc-core 9c266975; demo.co_customer_invoice/co_supplier_invoice live
- DEC-c741a3 (D665): decided → implemented. Re-verified at origin/main: bc-core 305f76bc, 9c266975, 1ac4612d (aggregate_as_of evaluator)
- DEC-4c1f0c (D666): decided → implemented. Re-verified at origin/main: bc-core closure-runtime-authority RUNTIME_SOURCE_PINS re-hashed by closure-dependency-record spec at CI
- DEC-c3a47e (D667): decided → in_progress. DB half applied: bc-db 0040/0041, infrastructure.fixture_reset_event live
- DEC-4aa1ff (D668): decided → in_progress. opaque LE ids and LE-axis work in bc-core (le-c1/le-c2 commits, 1146 legal_entity_id refs); bc-db 0044/0045
- DEC-6e951e (D669): decided → implemented. bc-core ec853ed3 fail-closed currency gate + local_currency, MC_DEFECT_LOCAL_* codes, chain check currency_policy_supported
- DEC-b01ed4 (D670): decided → implemented. Re-verified at origin/main: bc-core 28eaf243/42b93ab3 (spec_assembles, shared evaluability predicate), closed_set_conformance check, d7fa774f
- DEC-cf6d3b (D671): decided → in_progress. Activation/Onboarding split written in bc-docs onboarding/tenant-onboarding.md; tenant.onboarding_record live
- DEC-ffbc24 (D673): decided → in_progress. bc-core 304309f6, 74d5d847, 335624da (LE-bearing classification, per-LE partition); bc-db 6 commits
- DEC-89db41 (D677): decided → implemented. Re-verified at origin/main: bc-db 0047 demo runtime plane applied; bc-core d575 plane specs; demo.* schema live
- DEC-470a41 (D678): decided → implemented. Re-verified at origin/main: bc-core d575-plane-eval-path.spec.ts, RuntimePlane on eval path
- DEC-025bfc (D680): decided → implemented. demo-proof-projection.service.ts and demoed-serving-gate.ts in bc-core; live mcf.demoed_evidence_bridge/demoed_bridge_* tables and demo.fn_emit_demo_proof* routines (T2/T3/T4).
- DEC-b269fd (D681): decided → implemented. Live role bc_demo_prover exists; bc-db 0051 demo proof substrate and routines; bc_demo_runtime unchanged.
- DEC-e8dd2d (D682): decided → implemented. demo.oracle_custody live.
- DEC-3f6b1b (D683): decided → implemented. demo.world_label_cc_pin live in DB.
- DEC-eb612b (D688): decided → implemented. Re-verified at origin/main: bc-db 0065/0066 demoed bridge tables live (mcf.demoed_evidence_bridge); bc-core fix7 bridge isolation spec
- DEC-2f720a (D689): decided → implemented. Re-verified at origin/main: bc-core 7702fd10 classification authority, 309b9da4 P1-P4 guards and reclassification service
- DEC-45200d (D690): decided → implemented. Re-verified at origin/main: bc-core bbab0813 as-of schedule engine, chain check schedule_cc_active; bc-db 0069/0071; demo.co_receivable_application
- DEC-71f15e (D691): decided → in_progress. program doc in bc-docs development/; program PAUSED
- DEC-cecdfc (D693): decided → in_progress. bc-core guide1-path-doors.metadata.spec CI gate; rule written in docs
- DEC-94d478 (D694): decided → in_progress. bc-db 0079 applied (live: 3 MCVs, 1 directory member)
- DEC-6187a8 (D695): decided → implemented. the-contract-grammar.md grounding section; metric_directory.group_version table with trg_group_version_template_guard trigger.
- DEC-e99811 (D696): decided → implemented. bc-db 0091 locked reference, 0092 place door, 0100 expected values from locked reference applied
- DEC-c7762c (D697): decided → implemented. Re-verified at origin/main: 'Grounding additions' in the-contract-grammar.md; FND-ERR-011 present; bc-db 0098/0101 applied
- DEC-47c3fb (D698): decided → in_progress. bc-db 0108, 0109 (one active CC), 0115 (Source-Canonical Contract Map) applied; DEC-97bb94 superseded
- DEC-5b01b8 (D699): decided → in_progress. rules loaded in rulebook (8, ci/runtime); no concept_registry reads under bc-core boundary/evaluation/metrics
- DEC-afedb9 (D700): decided → in_progress. bc-db 0106 one active version, 0109, 0111 never deleted, 0114 pins name versions applied; 12 rules loaded
- DEC-b7d985 (D701): decided → implemented. precedence row in bc-docs foundation/the-authority-model.md line 194
- DEC-53dc2d (D702): decided → in_progress. rule register: bc-db 0102, rulebook export (67 rules); devhub check:rule-block
- DEC-69bde7 (D703): decided → in_progress. hook scripts versioned in barecount-devhub scripts/git-hooks
- DEC-b53011 (D704): decided → in_progress. bc-db 0115 SCCM applied; 2 rules loaded
- DEC-69b802 (D706): decided → in_progress. bc-db 0043 evaluation object class; evaluation_tier in bc-core (62 refs); 3 rules loaded
- DEC-cb9d4f (D707): decided → in_progress. 'Source-Canonical Contract Map' used across bc-docs (221 refs)
- DEC-3d5070 (D708): decided → in_progress. 2 rules loaded (ci, database); decided 2026-11-30
- DEC-fea2a6 (D709): decided → in_progress. bc-db 0114 pins name versions, 0126 proof pin MCV applied
- DEC-07fcff (D710): decided → in_progress. bc-db 0127 state legality, 0105 override refused applied; 5 rules loaded
- DEC-3d8726 (D713): decided → in_progress. no-conversion half exists via DEC-6e951e fail-closed gate; 1 rule loaded
- DEC-24e06e (D714): decided → in_progress. bc-db 0102 rulebook applied; export in bc-docs; vocabulary cites chain-status words
- DEC-485cd0 (D715): decided → in_progress. bc-db 0126 proof pin MCV applied; DEC-1002c9 superseded
