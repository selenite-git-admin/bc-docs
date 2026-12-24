---
id: FND-AMD-003
title: "The contract grammar points to the generated lifecycle facts instead of typing counts"
status: closed
authority: authoritative
affected: docs/foundation/the-contract-grammar.md
opened: 2026-12-24
---

# FND-AMD-003: the contract grammar points to the generated lifecycle facts

*Filed by the Chief (unit SES-5d4982, task TSK-216c57). It closes in the landing that applies it.*

## What it is

The chapter `docs/foundation/the-contract-grammar.md` typed the number of states and edges of three families by hand. The generated, CI-checked sections of `docs/reference/foundation-facts.md` now state them (RL-61, bc-docs PR 331 and PR 361). This amendment replaces the hand-typed counts with pointers to those sections. It uses the pointer wording that bc-docs PR 331 proposed. No state, edge or rule changes.

## Authority

**Owner decision 32, item 3, of 2026-12-24 (13:19Z):** in barecount-devhub `artifacts/chief/owner-decisions-2026-12-24.md`.

**The owner's grant (request 1124):** grant id `2026-12-24T14-53-08-710Z-f7fec910`, text sha256 `f7fec910624ae5be577d045aea25121bb671ebddcb8cf081bc56d6518cf72484`.

## The edits, in "Lifecycle and deprecation policy"

1. **Added, at the head of the section, before "Lifecycle is FAMILY-SCOPED":**
   > The generated sections of `docs/reference/foundation-facts.md` state the states and edges of every contract family. Their section ids are `<family>.states` and `<family>.transitions`. `scripts/docs-control/foundation_facts.py` produces them from the substrate and code snapshots in `docs-control/foundation-facts/`. The bc-docs CI refuses a section that differs from its source (RL-61). Foundation does not restate them.
2. **Contract-family envelope, first two sentences.**
   - Removed: "The `governance.state` field in the common header uses the six states in the table below. Each version of a source, admission, observation, canonical or AI contract follows one state machine of nine edges."
   - Added: "The `governance.state` field in the common header uses the states in the table below. The generated section `contract.states` states them. Each version of a source, admission, observation, canonical or AI contract follows one state machine. The generated section `contract.transitions` states its edges."
3. **MCF Metric Contract family, first sentences.**
   - Removed: "Seven states: `draft`, `review`, `approved`, `audit_pending`, `active`, `audit_blocked`, `superseded`. The ten-transition matrix — including the C6 invalidation cascade, the C7 reintake gate, and the C8 activation gate — is enforced by substrate triggers and canonically rendered by the generated enforcement-surface map."
   - Added: "The generated section `mcf.states` states the family's states, and `mcf.transitions` states its transition matrix. The matrix includes the C6 invalidation cascade, the C7 reintake gate and the C8 activation gate. Substrate triggers enforce it, and the generated enforcement-surface map renders it."
4. **Business Concept Registry family, first sentence.**
   - Removed: "Registry concepts follow a six-state lifecycle (`draft`, `review`, `approved`, `active`, `superseded`, `archived`) — the five DEC-02f5a9 states plus the `archived` terminal introduced by admission-error withdrawal (DEC-1fbaf1); state vocabulary derived from the substrate CHECKs and rendered in the generated lifecycle map."
   - Added: "Registry concepts follow the lifecycle that the generated section `concept_registry.states` states, for each registry table. It holds the DEC-02f5a9 states. Where the substrate CHECK allows it, it also holds the `archived` terminal of admission-error withdrawal (DEC-1fbaf1)."
   - Why the wording changes: the generated section shows that `concept_registry.entity` has five states and `characteristic` and `business_concept` have six (PR 331, finding 5). The pointer states this per table.

The new sentences are short (RL-114). The writing-rules baseline loses the two long sentences removed here.

## Not in this amendment

- The state table of the contract-family envelope stays: it gives each state's meaning and entry rule, which the generated section does not.
- The sentence of "The common header" on `governance.state` (five states common to every family, `pending_provisioning` on five tables) stays as it is. It was outside owner decision 32.
- The pointers in `the-authority-model.md` (decision-record statuses and Foundation counts, PR 331 rows F-011 and F-015) are a separate act.
- The typed-count lint over `docs/foundation/` (PR 331 design §3.2, check 3) is built separately.
