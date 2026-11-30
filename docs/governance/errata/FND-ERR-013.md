---
id: FND-ERR-013
title: "Foundation still places per-source content in the canonical contract, names a 'Canonical Mapping' and a 'Business Object' at the canonical boundary, and does not say what a correction does to history, what a proof binds, or what one active version means"
status: closed
authority: authoritative
affected: The Contract Grammar (Canonical Contract family; Metric Contract family, Purpose and Body elements; Supporting schema Canonical Mapping, superseded note; Versioning and immutability on publish; Lifecycle, legacy envelope; MCF Metric Contract family, "Demoed"; Grounding additions, "Governed values are canonical, and a produced code is never silently renamed"); The Evaluation Boundaries (Boundary inventory, Canonical row; Canonical evaluation boundary, Contract governance, Inputs, Outputs, Once-only guarantee and Disallowed behaviors; Metric evaluation boundary, Contract governance, Inputs and Disallowed behaviors); The Invariants (Invariant V)
temporary_governance:
  - DEC-47c3fb (decided 2026-11-30, grant 713; supersedes DEC-97bb94; amends DEC-3785f8, DEC-7a8cbc, DEC-a57eb8, DEC-093e56, DEC-3926bf, DEC-6e951e, DEC-f5018a, DEC-02f5a9, DEC-6187a8, DEC-c7762c)
  - DEC-afedb9 (decided 2026-11-30, grant 713)
target_resolution: applied; the-contract-grammar.md, the-evaluation-boundaries.md and the-invariants.md are updated in the same landing as DEC-47c3fb and DEC-afedb9
opened: 2026-11-30
---

# FND-ERR-013 — The canonical contract, its Source-Canonical Contract Map, corrections and proof

*Lands with DEC-47c3fb (the owner's D1 ruling) and DEC-afedb9 (the owner's Q3, Q4, Q5, Q7 and Q8 rulings), 2026-11-30. FND-ERR-013 was the next free number after FND-ERR-012 at bc-docs main `146e4fb` and in no open pull request (checked 2026-11-30). Kept apart from FND-ERR-012: that one corrects the grounding commitment of the Metric Directory Member family; this one corrects the Canonical Contract family, the canonical and metric boundaries and the lifecycle of canonical and metric contracts. Closed: the resolution is applied in the same landing.*

## Contradiction summary

Line numbers are at bc-docs main `146e4fb`.

| Affected statement | What it says | The correction |
|---|---|---|
| The Evaluation Boundaries, Boundary inventory, Canonical row (line 44) | governed artifacts: "Canonical Contract; Canonical Mapping (superseded … persists until cutover)" | the canonical contract version and the Source-Canonical Contract Map version of the source type |
| The Evaluation Boundaries, Boundary-independent rules (line 62) and Read access does not trigger evaluation (line 170) | "Reading a progression object, a Canonical Mapping, or a Contract" | "a Source-Canonical Contract Map" in place of the superseded Canonical Mapping |
| The Evaluation Boundaries, Canonical evaluation boundary, Contract governance (lines 91 and 93) | the canonical contract "references a Business Object"; "the Canonical Mapping governs the field-level binding from Business Fields … to Canonical Fields" | the canonical contract names an entity and holds meaning only; the Source-Canonical Contract Map of a source type holds the per-source inputs; "Business Object", "Business Field" and "Canonical Field" are retired words here |
| The Evaluation Boundaries, Canonical evaluation boundary, Inputs and Once-only guarantee (lines 95 and 99) | Source Objects "of the types the Canonical Contract references"; evaluations "under the same Canonical Contract" | Source Objects admitted under the observation contract versions the pinned Source-Canonical Contract Map version names; the Canonical Contract names no observation or source contract; once-only is per Canonical Contract version and Source-Canonical Contract Map version |
| The Evaluation Boundaries, Canonical evaluation boundary, Outputs (line 97) | "The Canonical Object records the Canonical Contract version and Canonical Mapping version applied" | it records the canonical contract version and the Source-Canonical Contract Map version applied |
| The Evaluation Boundaries, Canonical evaluation boundary, Disallowed behaviors (line 106); The Invariants, Invariant V (lines 140-145) | a prior Canonical Object version is not re-evaluated under a newer canonical contract version; a backfill is not the original act | kept, and the lawful act is named beside it: after a correction, past periods are evaluated again from the kept Source Objects as a new recorded act whose rows replace the earlier rows (DEC-afedb9) |
| The Evaluation Boundaries, Metric evaluation boundary, Disallowed behaviors (line 126); The Contract Grammar line 481, last part | a period with a standing refusal and "no Canonical Object under the pinned contract version" | "the pinned contract version" is the canonical contract version the metric's proof names (DEC-afedb9 rule 8); no metric contract pins one in its declaration |
| The Contract Grammar, Metric Contract, Purpose and Body elements (lines 212 and 214); The Evaluation Boundaries, Metric evaluation boundary, Contract governance (line 116) and Inputs (line 118) | the Metric Contract declares "referenced Canonical Contract versions through `metric_binding`" | the Metric Contract binds pinned concept and entity versions, never a Canonical Contract version (DEC-1002c9; live `mcf.metric_variable_binding`); the Canonical Contract version a run used is named by its proof and recorded in Lineage (DEC-afedb9) |
| The Contract Grammar, Canonical Contract (lines 193-208) | the canonical contract declares "resolution rules across multiple Source Objects"; "One Canonical Contract may reference N Source Contracts" (DEC-97bb94) | meaning only; one per entity; one active version; the N Source Objects reach it through the Source-Canonical Contract Map; per-source content in a canonical contract version is disallowed |
| The Contract Grammar, Canonical Mapping superseded note (line 248) | field-resolution content "survives within the Observation and Canonical Contract bodies" | per-source resolution is in the observation contracts and the Source-Canonical Contract Map; meaning-level resolution stays in the canonical contract (DEC-02f5a9 §2 as amended) |
| The Contract Grammar, Grounding additions, governed values (line 480) | a produced code changes only by "a new concept version, successor observation and canonical contract versions" plus a governed historical selection rule | a new concept version, a successor observation contract version and a Source-Canonical Contract Map version; a successor canonical contract version adopts the new concept version wherever a canonical contract carries the concept (DEC-afedb9 rule 4); history follows the correction rule of DEC-afedb9 |
| The Contract Grammar, Versioning and immutability on publish (lines 310-319) | versions coexist; nothing on how corrections are stored or what a reader sees | one table per kind; a correction adds rows that replace earlier rows; one answer per period; a new canonical contract version only fixes a mistake or adopts a newer concept version, never for a source change or a new meaning, and both go through the correction path |
| The Contract Grammar, Lifecycle, legacy envelope (lines 351-361) | the prior version moves to `superseded` when a new one enters `active` | adds: one active version per canonical contract and one active metric contract version per directory member; handing over is a distinct state, not active; at most one version handing over; automatic recorded retirement |
| The Contract Grammar, MCF Metric Contract family, "Demoed" (lines 378-389) | the record names the metric version and the demo world's version; nothing names the canonical contract version or the Source-Canonical Contract Map, or when a certified metric must be proven again | a proof names the metric contract version, the canonical contract version and the Source-Canonical Contract Map; serving equals proven; a correction is proven again first; a new source needs only its Source-Canonical Contract Map proof; derived metrics; the demo world plane as the only plane with no tenants |

## Implementation behavior

All 25 canonical contract versions (23 on non-archived contracts) carry `observation_references` (live query, 2026-11-30). Canonical Object tables are per canonical contract version and the reader takes the newest (contradictions study R04). Two canonical contracts (`cc-das36`, `cc-x13pb`) have two `active` versions each (live query; S8, R05). The demo world labels pin `cc-das36` 5.1.0, 5.0.0 or 4.0.0, and 5.0.0 and 5.1.0 are not active (live query; R07). A composite metric is refused on the demo plane (R26). The refusal Evidence store exists on the tenant plane only (R12).

## Temporary governance

Until the landing, the current Foundation text and the in-force ADRs govern; a change that departs from them carries a Foundation-gate override (DEC-b7d985). On landing, DEC-47c3fb and DEC-afedb9 govern, and the amended Foundation text states them.

## Resolution state

Closed. The same landing amends `the-contract-grammar.md`, `the-evaluation-boundaries.md` and `the-invariants.md`. Bringing the engine and the database to the amended text (the D1 split, one table per kind, the one-active constraints, the proof gate, the derived-metric route, the demo-plane refusal store) is later units, each its own act under its own gate.

## References

- DEC-47c3fb, DEC-afedb9, DEC-5b01b8, DEC-b7d985, DEC-1002c9, DEC-97bb94, DEC-02f5a9, DEC-1b32a9, DEC-f5018a, DEC-3f6b1b, DEC-e99811, DEC-79b62f
- FND-ERR-004 (N:1 Source Objects to a Canonical Object: kept); FND-ERR-012
- barecount-devhub `artifacts/chief/source-agnostic-study-2026-11-30.md`, `rule-contradictions-study-2026-11-30.md`, `rules-merged-list-2026-11-30.md` (C-02 to C-05, C-07, C-09, C-15), on branch `claude/operator-review-content`
- Owner rulings: `artifacts/operator-review/DECISIONS-workflow-review.md` at `770acd24`, entries "Rules study, D1 ruled" and "The 10 rule decisions", Q3, Q4, Q5, Q7, Q8; and at `95ac3a67`, entry "Q3 wording widened"
