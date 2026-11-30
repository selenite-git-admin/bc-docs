---
id: FND-ERR-012
title: "The grounding additions pin canonical contract versions on metric groups, and check values against the registry: groups pin entity and concept versions only, and values are checked against the pinned canonical contract version"
status: closed
authority: authoritative
affected: The Contract Grammar, Metric Directory Member family, "Grammar commitment: concept grounding of metric groups" ("One step and the event input") and its "Grounding additions" (the measure's context; a value outside its governed set; a part is carried before it is grounded), as adopted by DEC-6187a8 Decision 4 and DEC-c7762c additions 1, 3 and 8; The Evaluation Boundaries, Canonical evaluation boundary ("Refusal before any write")
temporary_governance:
  - DEC-47c3fb (decided 2026-11-30, grant 713; amends DEC-6187a8 and DEC-c7762c)
  - DEC-5b01b8 (decided 2026-11-30, grant 713; amends DEC-c7762c addition 3)
target_resolution: applied; the-contract-grammar.md and the-evaluation-boundaries.md are updated in the same landing as DEC-47c3fb and DEC-5b01b8
opened: 2026-11-30
---

# FND-ERR-012 — Groups pin canonical contract versions; values are checked against the registry

*Lands with DEC-47c3fb (the owner's D1 and D2 rulings) and DEC-5b01b8 (the registry is a dictionary for authoring only), 2026-11-30. FND-ERR-011 is the previous erratum of this commitment; FND-ERR-012 was the next free number at bc-docs main `146e4fb` and in no open pull request (checked 2026-11-30). Closed: the resolution is applied in the same landing, by updating Foundation itself.*

## Contradiction summary

The owner ruled D2 on 2026-11-30: groups pin only entity and concept versions. The adopted Foundation text requires the opposite in three places, and checks values against the registry in a fourth.

| Affected statement (the-contract-grammar.md at `146e4fb`) | What it says | The correction |
|---|---|---|
| "One step and the event input" (lines 462-467; DEC-6187a8 Decision 4) | a step pins "the exact target Canonical Object version set"; a residual group's event input is "a separately pinned event-grain canonical input" | a step pins the reference concept version, the target entity version and the target concept version; an event input pins its entity and concept versions; the Canonical Object versions an evaluation resolved are recorded in Lineage |
| Grounding additions, the measure's context (line 479; DEC-c7762c addition 1) | "The step pins the parent's exact canonical contract version set" | the step pins the parent's entity and concept versions; the parent Canonical Object versions resolved are recorded in Lineage |
| Grounding additions, a part is carried before it is grounded (line 486; DEC-c7762c addition 8) | every part "is selected by its own pinned canonical contract version when the group is opened" | the fit of each carried part is checked at realization against the Source-Canonical Contract Map the member is realized and proven against, and recorded as evidence; a gap in another Source-Canonical Contract Map is a diagnostic only |
| Grounding additions, a value outside its governed set (line 481; DEC-c7762c addition 3); The Evaluation Boundaries, line 101 | refuses "a value that is not a governed value or an active master row", read in the registry | the value is checked against the allowed values the pinned canonical contract version declares (DEC-5b01b8); no evaluation reads the registry |

With canonical contract versions that carry source legs (live 2026-11-30: all 25 canonical contract versions, 23 of them on non-archived contracts, carry `observation_references`), a pin on a canonical contract version makes a group source-dependent, and a second source would force group, member and metric successors (study section 4). After the D1 split a canonical contract version carries no source legs, but a group still pins entity and concept versions only: what a group means does not depend on which canonical contract version a run reads.

## Implementation behavior

No live group pins a canonical contract version (study 2.4; merged list RL-02, "holds" for canonical contract pins). Live `metric_directory.group_version.grain_entity_id` and `temporal_anchor_concept_id` name identities without a version (merged list K-07); the B2 database proposal adds the version pins. The canonical value check of DEC-c7762c addition 3 is not implemented at evaluation (contradictions study R02: no file under bc-core `src/boundary` reads governed values).

## Temporary governance

Until the landing, the current Foundation text and DEC-6187a8 and DEC-c7762c govern; a change that departs from them carries a Foundation-gate override (DEC-b7d985). On landing, DEC-47c3fb and DEC-5b01b8 govern, and the amended Foundation text states them.

## Resolution state

Closed. The same landing rewrites the four statements in `the-contract-grammar.md` and the value clause in `the-evaluation-boundaries.md`. Building the version pins (B2), the realization check and the value check against the canonical contract version are later units, each its own act.

## References

- DEC-47c3fb, DEC-5b01b8, DEC-6187a8, DEC-c7762c, DEC-79b62f, DEC-b7d985
- FND-ERR-010, FND-ERR-011 (the earlier errata of this commitment); FND-ERR-013 (the canonical contract and its Source-Canonical Contract Map)
- barecount-devhub `artifacts/chief/source-agnostic-study-2026-11-30.md` (S1, S2, section 4), `rule-contradictions-study-2026-11-30.md` (R02), `rules-merged-list-2026-11-30.md` (RL-02, RL-04, K-07), `registry-runtime-reads-sweep-2026-11-30.md`, on branch `claude/operator-review-content`
- Owner rulings: `artifacts/operator-review/DECISIONS-workflow-review.md` at `770acd24`, entries "Rules study, D1 ruled", "Rules study, D2 to D5 ruled as recommended", "CORE: the Business Concept Registry is a dictionary only, never runtime"
