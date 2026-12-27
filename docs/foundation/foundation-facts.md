---
title: Foundation facts (generated)
authority: generated
status: generated
generator: scripts/docs-control/foundation_facts.py
source_repo: bc-db, bc-core, bc-docs
source_commit: 92d4ac70e90c5b14715aaf1d3682ca3087b9459d
generated_at: 2026-12-26
---

# Foundation facts (generated)

GENERATED. Do not edit. Regenerate with `python scripts/docs-control/foundation_facts.py write`; CI runs `python scripts/docs-control/foundation_facts.py check`, which refuses a section that differs from its source (RL-61).

Sources: the catalog snapshot of `bc_platform_dev` read on 2026-12-26 (`docs-control/foundation-facts/schema-facts.json`, made by the read-only queries in `schema-facts.sql`), bc-core `92d4ac70e90c5b14715aaf1d3682ca3087b9459d` (`code-facts.json`), the frontmatter check `scripts/docs-control/audit_frontmatter.py`, and the enumerating tables of the Foundation chapters. `pin.json` holds the sha256 of each snapshot.

<!-- BEGIN GENERATED foundation-facts id=adr.status-set -->
*The allowed status set of a decision record (held row F-011).*

| Status |
|---|
| `cancelled` |
| `decided` |
| `implemented` |
| `in_progress` |
| `proposed` |
| `reversed` |
| `superseded` |

Source: `KIND_RULES["adr"]` in `scripts/docs-control/audit_frontmatter.py`, the check that refuses a decision record with any other status.

Statuses: 7.
<!-- END GENERATED foundation-facts id=adr.status-set -->

<!-- BEGIN GENERATED foundation-facts id=foundation.counts -->
*The Foundation counts (held row F-015).*

| Subject | Count | Counted from | Items |
|---|---|---|---|
| Execution invariants | 6 | `the-invariants.md`, Invariant summary | Invariant I. Meaning is evaluated once; Invariant II. Object ordering is fixed; Invariant III. All state is immutable; Invariant IV. All references are explicit; Invariant V. Evaluation is non-replayable; Invariant VI. Evidence is emitted, not inferred |
| Authoritative object types | 6 | `the-object-model.md`, Object inventory | Source Object (SO); Canonical Object (CO); Metric Snapshot; Action Object (AO); Evidence Object (EV); Lineage Object (LO) |
| Progression objects | 4 | `the-object-model.md`, Authoritative progression objects | Source Object; Canonical Object; Metric Snapshot; Action Object |
| Proof objects | 2 | `the-object-model.md`, Orthogonal proof objects | Evidence Object; Lineage Object |
| Evaluation boundaries | 4 | `the-evaluation-boundaries.md`, Boundary inventory | Admission; Canonical; Metric; Action |
| Grammar artifacts | 15 | `the-contract-grammar.md`, Artifact classification | Source Contract; Admission Contract; Observation Contract; Canonical Contract; Metric Contract (legacy); MCF Metric Contract; Business Concept Registry; Metric Directory Member; Intervention Contract; Canonical Mapping; Business Object; Business Field; Canonical Field; AI Contract; Extraction Contract |
| Contract families active at runtime | 6 | `the-contract-grammar.md`, Artifact classification (last column `Yes`) | Source Contract; Admission Contract; Observation Contract; Canonical Contract; MCF Metric Contract; Intervention Contract |

Each count is the number of rows or headings of the enumeration it names, so it cannot differ from its list.
<!-- END GENERATED foundation-facts id=foundation.counts -->

<!-- BEGIN GENERATED foundation-facts id=contract.kinds -->
*The contract kinds (RL-61; DEC-cb9d4f).*

| Kind | Foundation name | Version table | States |
|---|---|---|---|
| `source` | Source Contract | `contract.source_contract_version` | `draft`, `review`, `approved`, `pending_provisioning`, `active`, `superseded` |
| `admission` | Admission Contract | `contract.admission_contract_version` | `draft`, `review`, `approved`, `pending_provisioning`, `active`, `superseded` |
| `observation` | Observation Contract | `contract.observation_contract_version` | no state CHECK in the substrate |
| `canonical` | Canonical Contract | `contract.canonical_contract_version` | `draft`, `review`, `approved`, `pending_provisioning`, `active`, `superseded` |
| `metric` | MCF Metric Contract | `mcf.metric_contract_version` | `draft`, `review`, `approved`, `active`, `superseded`, `audit_pending`, `audit_blocked` |
| `intervention` | Intervention Contract | `contract.intervention_contract_version` | no state CHECK in the substrate |

Source: the contract family CHECK `schema_provisioner.provisioning_command.ck_provisioning_command_family` allows `source`, `admission`, `observation`, `canonical`, `metric`, `intervention`, `ai`. Not a contract kind: `ai`: The AI Contract is a provisional family outside the six contract kinds (owner, 2026-12-15, Q1).

Contract kinds: 6.
<!-- END GENERATED foundation-facts id=contract.kinds -->

## Contract version families (source, admission, observation, canonical, AI)

<!-- BEGIN GENERATED foundation-facts id=contract.states -->
*Contract version families (source, admission, observation, canonical, AI): states (held rows F-016, F-018).*

| Table | CHECK | States |
|---|---|---|
| `contract.source_contract_version` | `source_contract_version_governance_state_code_check` | `draft`, `review`, `approved`, `pending_provisioning`, `active`, `superseded` |
| `contract.admission_contract_version` | `admission_contract_version_governance_state_code_check` | `draft`, `review`, `approved`, `pending_provisioning`, `active`, `superseded` |
| `contract.observation_contract_version` | no state CHECK in the substrate | none declared |
| `contract.canonical_contract_version` | `canonical_contract_version_governance_state_code_check` | `draft`, `review`, `approved`, `pending_provisioning`, `active`, `superseded` |
| `contract.ai_contract_version` | `ai_contract_version_governance_state_code_check` | `draft`, `review`, `approved`, `pending_provisioning`, `active`, `superseded` |

States of the code machine (`governanceMachine`, bc-core `92d4ac70`, declaration order): `draft`, `review`, `approved`, `pending_provisioning`, `active`, `superseded`.

States: 6.
<!-- END GENERATED foundation-facts id=contract.states -->

<!-- BEGIN GENERATED foundation-facts id=contract.transitions -->
*Contract version families (source, admission, observation, canonical, AI): transitions (held row F-017).*

| From | To | Disposition |
|---|---|---|
| `draft` | `review` | open |
| `draft` | `active` | open |
| `draft` | `pending_provisioning` | open |
| `review` | `approved` | open |
| `review` | `draft` | open |
| `approved` | `active` | open |
| `approved` | `pending_provisioning` | open |
| `pending_provisioning` | `active` | open |
| `active` | `superseded` | open |

Edges from bc-core `governanceMachine` (`src/registry/contracts/contract.service.ts` at `92d4ac70`). The database guard `contract.fn_contract_version_transition_legal` declares the same edges; the check refuses when they differ.
Guarded tables: `contract.admission_contract_version` (`trg_cv_transition_legal`); `contract.ai_contract_version` (`trg_cv_transition_legal`); `contract.canonical_contract_version` (`trg_cv_transition_legal`); `contract.observation_contract_version` (`trg_cv_transition_legal`); `contract.source_contract_version` (`trg_cv_transition_legal`).

Edges: 9.
<!-- END GENERATED foundation-facts id=contract.transitions -->

## MCF Metric Contract family

<!-- BEGIN GENERATED foundation-facts id=mcf.states -->
*MCF Metric Contract family: states (held rows F-016, F-018).*

| Table | CHECK | States |
|---|---|---|
| `mcf.metric_contract_version` | `mcv_governance_state_chk` | `draft`, `review`, `approved`, `active`, `superseded`, `audit_pending`, `audit_blocked` |

States: 7 (`draft`, `review`, `approved`, `active`, `superseded`, `audit_pending`, `audit_blocked`).
<!-- END GENERATED foundation-facts id=mcf.states -->

<!-- BEGIN GENERATED foundation-facts id=mcf.transitions -->
*MCF Metric Contract family: transitions (held row F-017).*

| From | To | Disposition |
|---|---|---|
| `draft` | `review` | open, subject to its gates |
| `review` | `approved` | open, subject to its gates |
| `approved` | `audit_pending` | open, subject to its gates |
| `audit_pending` | `active` | open, subject to its gates |
| `audit_pending` | `audit_blocked` | open, subject to its gates |
| `active` | `audit_blocked` | open, subject to its gates |
| `active` | `audit_pending` | open, subject to its gates |
| `audit_blocked` | `audit_pending` | hard-closed: listed, then refused |
| `superseded` | `audit_pending` | open, subject to its gates |
| `active` | `superseded` | open, subject to its gates |

Edges parsed from the database guard `mcf.fn_mcv_state_transition_check`.
Guarded tables: `mcf.metric_contract_version` (`trg_mcf_mcv_state_transition`).

Edges: 10.
<!-- END GENERATED foundation-facts id=mcf.transitions -->

## Source-Canonical Contract Map

<!-- BEGIN GENERATED foundation-facts id=scc_map.states -->
*Source-Canonical Contract Map: states (held rows F-016, F-018).*

| Table | CHECK | States |
|---|---|---|
| `contract.source_canonical_contract_map_version` | `ck_scc_map_version_state` | `draft`, `review`, `approved`, `active`, `superseded` |

States: 5 (`draft`, `review`, `approved`, `active`, `superseded`).
<!-- END GENERATED foundation-facts id=scc_map.states -->

No transition guard in the substrate for this family.

## Canonical Mapping (superseded supporting schema)

<!-- BEGIN GENERATED foundation-facts id=canonical_mapping.states -->
*Canonical Mapping (superseded supporting schema): states (held rows F-016, F-018).*

| Table | CHECK | States |
|---|---|---|
| `contract.canonical_mapping_version` | `canonical_mapping_version_governance_state_code_check` | `draft`, `review`, `approved`, `pending_provisioning`, `active`, `superseded` |

States: 6 (`draft`, `review`, `approved`, `pending_provisioning`, `active`, `superseded`).
<!-- END GENERATED foundation-facts id=canonical_mapping.states -->

No transition guard in the substrate for this family.

## Business Concept Registry family

<!-- BEGIN GENERATED foundation-facts id=concept_registry.states -->
*Business Concept Registry family: states (held rows F-016, F-018).*

| Table | CHECK | States |
|---|---|---|
| `concept_registry.entity` | `entity_lifecycle_chk` | `draft`, `review`, `approved`, `active`, `superseded` |
| `concept_registry.characteristic` | `characteristic_lifecycle_chk` | `draft`, `review`, `approved`, `active`, `superseded`, `archived` |
| `concept_registry.business_concept` | `business_concept_lifecycle_chk` | `draft`, `review`, `approved`, `active`, `superseded`, `archived` |

States: 6 (`draft`, `review`, `approved`, `active`, `superseded`, `archived`).
<!-- END GENERATED foundation-facts id=concept_registry.states -->

No transition guard in the substrate for this family.

## Metric Directory Member family (intent states)

<!-- BEGIN GENERATED foundation-facts id=metric_directory.states -->
*Metric Directory Member family (intent states): states (held rows F-016, F-018).*

| Table | CHECK | States |
|---|---|---|
| `metric_directory.member` | `chk_member_intent` | `planned`, `blocked` |
| `metric_directory.member_feasibility_result` | `ck_member_feasibility_result_intent` | `planned`, `blocked` |

States: 2 (`planned`, `blocked`).
<!-- END GENERATED foundation-facts id=metric_directory.states -->

No transition guard in the substrate for this family.

## Intentional reuse pattern

<!-- BEGIN GENERATED foundation-facts id=reuse_pattern.states -->
*Intentional reuse pattern: states (held rows F-016, F-018).*

| Table | CHECK | States |
|---|---|---|
| `metric.intentional_reuse_pattern` | `intentional_reuse_pattern_governance_state_code_check` | `draft`, `active`, `retired` |

States: 3 (`draft`, `active`, `retired`).
<!-- END GENERATED foundation-facts id=reuse_pattern.states -->

<!-- BEGIN GENERATED foundation-facts id=reuse_pattern.transitions -->
*Intentional reuse pattern: transitions (held row F-017).*

| From | To | Disposition |
|---|---|---|
| `draft` | `active` | open, subject to its gates |
| `active` | `retired` | open, subject to its gates |

Edges parsed from the database guard `metric.fn_intentional_reuse_pattern_transition_legal`.
Guarded tables: `metric.intentional_reuse_pattern` (`trg_intentional_reuse_pattern_transition_legal`).

Edges: 2.
<!-- END GENERATED foundation-facts id=reuse_pattern.transitions -->

## Not in the substrate

<!-- BEGIN GENERATED foundation-facts id=not-in-substrate -->
*Subjects with no state declaration in the substrate.*

- `contract.intervention_contract_version`: Its state is held in status_code, which has no state CHECK in the substrate (design finding F3).
<!-- END GENERATED foundation-facts id=not-in-substrate -->
