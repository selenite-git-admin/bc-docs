---
title: Lifecycle map (generated)
authority: generated
status: generated
generator: scripts/docs-control/foundation_facts.py
source_repo: bc-db, bc-core, bc-docs
source_commit: 92d4ac70e90c5b14715aaf1d3682ca3087b9459d
generated_at: 2026-12-26
---

# Lifecycle map (generated)

GENERATED. Do not edit. Regenerate with `python scripts/docs-control/foundation_facts.py write`.

Sources: the catalog snapshot of `bc_platform_dev` read on 2026-12-26 (`docs-control/foundation-facts/schema-facts.json`, made by the read-only queries in `schema-facts.sql`), bc-core `92d4ac70e90c5b14715aaf1d3682ca3087b9459d` (`code-facts.json`), the frontmatter check `scripts/docs-control/audit_frontmatter.py`, and the enumerating tables of the Foundation chapters. `pin.json` holds the sha256 of each snapshot.

This map is a level-3 generated rendering. Foundation names the families and their states; this map states each family's states and edges from the substrate. The verbatim guard and gate bodies are in `enforcement-surface-map.md`. Map beats memory, substrate beats map.

## Contract version families (source, admission, observation, canonical, AI)

| Table | CHECK | States |
|---|---|---|
| `contract.source_contract_version` | `source_contract_version_governance_state_code_check` | `draft`, `review`, `approved`, `pending_provisioning`, `active`, `superseded` |
| `contract.admission_contract_version` | `admission_contract_version_governance_state_code_check` | `draft`, `review`, `approved`, `pending_provisioning`, `active`, `superseded` |
| `contract.observation_contract_version` | no state CHECK in the substrate | none declared |
| `contract.canonical_contract_version` | `canonical_contract_version_governance_state_code_check` | `draft`, `review`, `approved`, `pending_provisioning`, `active`, `superseded` |
| `contract.ai_contract_version` | `ai_contract_version_governance_state_code_check` | `draft`, `review`, `approved`, `pending_provisioning`, `active`, `superseded` |

| # | From | To | Disposition |
|---|---|---|---|
| 1 | `draft` | `review` | open |
| 2 | `draft` | `active` | open |
| 3 | `draft` | `pending_provisioning` | open |
| 4 | `review` | `approved` | open |
| 5 | `review` | `draft` | open |
| 6 | `approved` | `active` | open |
| 7 | `approved` | `pending_provisioning` | open |
| 8 | `pending_provisioning` | `active` | open |
| 9 | `active` | `superseded` | open |

Guard function `contract.fn_contract_version_transition_legal`; guarded tables: `contract.admission_contract_version` (`trg_cv_transition_legal`); `contract.ai_contract_version` (`trg_cv_transition_legal`); `contract.canonical_contract_version` (`trg_cv_transition_legal`); `contract.observation_contract_version` (`trg_cv_transition_legal`); `contract.source_contract_version` (`trg_cv_transition_legal`).
The same edges are declared in bc-core `governanceMachine`.

## MCF Metric Contract family

| Table | CHECK | States |
|---|---|---|
| `mcf.metric_contract_version` | `mcv_governance_state_chk` | `draft`, `review`, `approved`, `active`, `superseded`, `audit_pending`, `audit_blocked` |

| # | From | To | Disposition |
|---|---|---|---|
| 1 | `draft` | `review` | open |
| 2 | `review` | `approved` | open |
| 3 | `approved` | `audit_pending` | open |
| 4 | `audit_pending` | `active` | open |
| 5 | `audit_pending` | `audit_blocked` | open |
| 6 | `active` | `audit_blocked` | open |
| 7 | `active` | `audit_pending` | open |
| 8 | `audit_blocked` | `audit_pending` | hard-closed |
| 9 | `superseded` | `audit_pending` | open |
| 10 | `active` | `superseded` | open |

Guard function `mcf.fn_mcv_state_transition_check`; guarded tables: `mcf.metric_contract_version` (`trg_mcf_mcv_state_transition`).

## Source-Canonical Contract Map

| Table | CHECK | States |
|---|---|---|
| `contract.source_canonical_contract_map_version` | `ck_scc_map_version_state` | `draft`, `review`, `approved`, `active`, `superseded` |

No transition guard in the substrate for this family.

## Canonical Mapping (superseded supporting schema)

| Table | CHECK | States |
|---|---|---|
| `contract.canonical_mapping_version` | `canonical_mapping_version_governance_state_code_check` | `draft`, `review`, `approved`, `pending_provisioning`, `active`, `superseded` |

No transition guard in the substrate for this family.

## Business Concept Registry family

| Table | CHECK | States |
|---|---|---|
| `concept_registry.entity` | `entity_lifecycle_chk` | `draft`, `review`, `approved`, `active`, `superseded` |
| `concept_registry.characteristic` | `characteristic_lifecycle_chk` | `draft`, `review`, `approved`, `active`, `superseded`, `archived` |
| `concept_registry.business_concept` | `business_concept_lifecycle_chk` | `draft`, `review`, `approved`, `active`, `superseded`, `archived` |

No transition guard in the substrate for this family.

## Metric Directory Member family (intent states)

| Table | CHECK | States |
|---|---|---|
| `metric_directory.member` | `chk_member_intent` | `planned`, `blocked` |
| `metric_directory.member_feasibility_result` | `ck_member_feasibility_result_intent` | `planned`, `blocked` |

No transition guard in the substrate for this family.

## Intentional reuse pattern

| Table | CHECK | States |
|---|---|---|
| `metric.intentional_reuse_pattern` | `intentional_reuse_pattern_governance_state_code_check` | `draft`, `active`, `retired` |

| # | From | To | Disposition |
|---|---|---|---|
| 1 | `draft` | `active` | open |
| 2 | `active` | `retired` | open |

Guard function `metric.fn_intentional_reuse_pattern_transition_legal`; guarded tables: `metric.intentional_reuse_pattern` (`trg_intentional_reuse_pattern_transition_legal`).
