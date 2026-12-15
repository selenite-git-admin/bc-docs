---
id: FND-ERR-024
title: "Foundation omits the pending_provisioning state and records live lifecycle edges as legacy only"
status: closed
authority: authoritative
affected: The Contract Grammar (Common header, the governance.state paragraph; Lifecycle and deprecation policy, the contract-family envelope subsection); FND-ERR-008
temporary_governance:
  - DEC-3f6b1b
  - DEC-5a9dee
target_resolution: applied; the chapter takes the corrected text in the same landing as this erratum, on the owner's decisions of 2026-12-15 (Q1, Q2, Q3), and this erratum closes then
opened: 2026-12-15
---

# FND-ERR-024 — Foundation omits `pending_provisioning` and records live lifecycle edges as legacy only

*Filed for TSK-da3df0 (unit SES-4a8cad). FND-ERR-024 is the next free number. Read at 2026-12-15: bc-docs origin/main `5ecd130` holds FND-ERR-001 to FND-ERR-023, and no remote branch of bc-docs holds a file named FND-ERR-024 to FND-ERR-029. Source of the decisions: barecount-devhub `artifacts/chief/owner-decisions-2026-12-15.md`, items Q1, Q2 and Q3 under "Still open" (owner, 2026-12-15, Q1/Q2/Q3).*

## Contradiction summary

| What Foundation said | What is true | Owner decision |
|---|---|---|
| Five states are common to every contract family, and the metric contract family adds two. No other state exists. | The state CHECK of five contract version tables also allows `pending_provisioning` (live read below). Three canonical contract versions hold it today. | Q2, option (a): amend Foundation to name the state. No engine change. |
| FND-ERR-008: the looser edges `review → draft` and `draft → active` belonged only to the frozen legacy metric contract family. | Both edges are live in today's contract state machine, together with `draft → pending_provisioning`. | Q3: correct FND-ERR-008, name the live edges, keep `review → draft`, and send the skip edges to a design task. |
| The AI Contract is a provisional family (unchanged). | Its version table carries the same state CHECK and the same transition trigger as the live families. | Q1: `ai` stays provisional, outside the six contract kinds. No Foundation change beyond saying so here. |

## Implementation behavior

**The state.** `pending_provisioning` is a pre-active state for commanded provisioning (DEC-3f6b1b). Activation has fired and the declaration is frozen, but the version is not yet globally active. The demo plane pins such versions through `holdForProvisioning`.

**Where the CHECK allows it.** Read-only on 2026-12-15 with the query `select conrelid::regclass, pg_get_constraintdef(oid) from pg_constraint where contype='c' and pg_get_constraintdef(oid) ilike '%pending_provisioning%'`. Five tables answer, each with the same list of six states:

- `contract.source_contract_version`
- `contract.admission_contract_version`
- `contract.canonical_contract_version`
- `contract.canonical_mapping_version`
- `contract.ai_contract_version` (the provisional AI family)

The observation contract version table and the intervention contract version table carry no state CHECK on 2026-12-15. The intervention contract version table gets one later, as a bc-db migration under PRG-10 with its own database yes (owner, 2026-12-15, Q1).

**The nine live edges.** bc-core origin/main `51d2e8b5`, `src/registry/contracts/contract.service.ts` lines 60 to 71 (`governanceMachine`), and bc-db origin/main `124ba6c`, `migrations/0127_contract_version_state_legality.sql` (`contract.fn_contract_version_transition_legal`), declare the same nine edges:

- `draft → review`, `draft → active`, `draft → pending_provisioning`
- `review → approved`, `review → draft`
- `approved → active`, `approved → pending_provisioning`
- `pending_provisioning → active`
- `active → superseded`

On 2026-12-15 the trigger `trg_cv_transition_legal` of migration 0127 is present on the source, admission, observation, canonical and AI contract version tables. The bulk transition route already refuses `draft → active` and `draft → pending_provisioning` for canonical and metric contracts (DEC-b36e15).

**Worked example (live transition tables, 2026-12-15).** One observation contract version went `draft → active` directly. Every canonical contract version took `draft → review → approved → pending_provisioning → active`.

## Resolution state

Closed. The Contract Grammar names `pending_provisioning`, the tables whose CHECK allows it, and the code and migration that enforce the nine edges. It states the transition detail by reference, under DEC-5a9dee's rule that Foundation names states and delegates edges.

The owner's rulings on the edges (owner, 2026-12-15, Q3):

1. `review → draft` stays. It sends a version back for rework before approval, and a draft is still editable.
2. `draft → active` and `draft → pending_provisioning` stay open until design task TSK-a0aa1f under PRG-10 reports. The task finds every use of the skip and proposes closing it, so that every active contract version has passed review and approval unless an exception is named. Closing it is an engine change plus a bc-db migration, and it returns to the owner for a yes before any build.

FND-ERR-008 keeps its original text as history and carries a dated correction that points here.

## References

- DEC-3f6b1b (plane-scoped canonical contract version resolution; the `pending_provisioning` state)
- DEC-5a9dee (family-scoped lifecycle; Foundation names states and delegates transition detail)
- DEC-b36e15 (skip-path closure on the bulk route for canonical and metric contracts)
- DEC-cb9d4f (six contract kinds; the AI Contract is provisional)
- FND-ERR-008 (corrected by this erratum)
- TSK-a0aa1f (design task: close the skip edges)
