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

*Filed for TSK-da3df0 (unit SES-4a8cad). FND-ERR-024 was the next free number. Read at 2026-12-15: bc-docs origin/main `5ecd130` held FND-ERR-001 to FND-ERR-023. Source of the decisions: barecount-devhub `artifacts/chief/owner-decisions-2026-12-15.md` at merge commit `02c33c3b6f634841e36384ad25ea5aa05244a69f` (barecount-devhub PR 656), items Q1, Q2 and Q3 under "Still open". The owner's grant is operator grant `2026-12-15T05-21-37-398Z-981a12a9` (text sha256 `981a12a9424aa0b1a27fc83e559098b7e3e2e66255657650dee4f6a6eb585b5c`).*

*Provenance of the reads below, re-run for TSK-2d77ac on 2026-12-15 at 06:27 UTC (read-only, platform database `bc_platform_dev`, through the read-only `bc-postgres` tool; the file's first reads, taken earlier the same day, gave the same results).*

*Number check, run 2026-12-15 06:26 UTC after `git fetch --prune origin` in bc-docs: `for b in $(git branch -r | grep -v 'HEAD ->'); do git ls-tree -r --name-only $b -- docs/governance/errata | grep -E 'FND-ERR-02[4-9]'; done`. It covered all 50 remote branches (origin/main and 49 others). Only origin/main answered, with this file after its merge (0cbe942); the 49 other branches hold no file named FND-ERR-024 to FND-ERR-029. Before the merge, origin/main `5ecd130` held none of them either.*

## Contradiction summary

| What Foundation said | What is true | Owner decision |
|---|---|---|
| Five states are common to every contract family, and the metric contract family adds two. No other state exists. | The state CHECK of five contract version tables also allows `pending_provisioning` (live read below). Three canonical contract versions hold it today (read 2026-12-15 06:27 UTC; query below). | Q2, option (a): amend Foundation to name the state. No engine change. |
| FND-ERR-008: the looser edges `review → draft` and `draft → active` belonged only to the frozen legacy metric contract family. | Both edges are live in today's contract state machine, together with `draft → pending_provisioning`. | Q3: correct FND-ERR-008, name the live edges, keep `review → draft`, and send the skip edges to a design task. |
| The AI Contract is a provisional family (unchanged). | Its version table carries the same state CHECK and the same transition trigger as the live families. | Q1: `ai` stays provisional, outside the six contract kinds. No Foundation change beyond saying so here. |

## Implementation behavior

**The state.** `pending_provisioning` is a pre-active state for commanded provisioning (DEC-3f6b1b). Activation has fired and the declaration is frozen, but the version is not yet globally active. The demo plane pins such versions through `holdForProvisioning`.

**How many versions hold it.** Read-only, 2026-12-15 06:27 UTC: `select count(*) filter (where governance_state_code='pending_provisioning') as held, count(*) as total from contract.canonical_contract_version` returned `held = 3`, `total = 25`.

**Where the CHECK allows it.** Read-only on 2026-12-15 (06:27 UTC) with the query `select conrelid::regclass, pg_get_constraintdef(oid) from pg_constraint where contype='c' and pg_get_constraintdef(oid) ilike '%pending_provisioning%'`. Five rows came back, one per table, each with the same list of six states:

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

On 2026-12-15 (06:27 UTC) the trigger `trg_cv_transition_legal` of migration 0127 is present on the source, admission, observation, canonical and AI contract version tables (query: `select c.relname from pg_trigger t join pg_class c on c.oid=t.tgrelid where t.tgname='trg_cv_transition_legal' and not t.tgisinternal`; five rows). The bulk transition route already refuses `draft → active` and `draft → pending_provisioning` for canonical and metric contracts (DEC-b36e15).

**Worked example (live transition tables, 2026-12-15).** Read-only, 2026-12-15 06:27 UTC. Each version's path is its recorded transitions in order of `transition_seq`, grouped with `string_agg(coalesce(from_state_code,'(none)')||'>'||to_state_code, ', ' order by transition_seq)` over `contract.canonical_contract_version_transition` and `contract.observation_contract_version_transition`, one group per (contract id, version code).

- Observation contract versions: 18 versions have recorded transitions. Read again 2026-12-15 06:33 UTC with `with p as (select observation_contract_id, version_code, string_agg(coalesce(from_state_code,'(none)')||'>'||to_state_code, ', ' order by transition_seq) as path from contract.observation_contract_version_transition group by 1,2) select path, count(*) as versions from p group by path order by 2 desc, 1`. Five groups, disjoint, summing to 18:

  | Path | Versions |
  |---|---|
  | `draft>review, review>approved, approved>active` | 11 |
  | `active>superseded` (no earlier row) | 3 |
  | `draft>review, review>approved, approved>active, active>superseded` | 2 |
  | `draft>active` (direct) | 1 |
  | `draft>review, review>approved` (stops at approved) | 1 |
  | Total | 18 |
- Canonical contract versions: 25 versions exist; 14 have recorded transitions (44 transition rows) and 11 have none. Ten of the 14 passed through `approved → pending_provisioning`: four went on to `active` and then `superseded` (each `draft → review → approved → pending_provisioning → active → superseded`), two stand at `active` after `draft → review → approved → pending_provisioning → active`, one has `approved → pending_provisioning → active` with no earlier row, and three stand at `pending_provisioning` (the three that hold the state). Three show only `active → superseded` and one stops at `approved`. No canonical contract version went `draft → active` or `draft → pending_provisioning`.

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
