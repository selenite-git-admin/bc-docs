---
id: FND-ERR-011
title: "Metric groups lack the grounding additions: the measure's context, canonical values, one population, signed totals, the value basis, the counting key and carried parts are unstated, and an unmapped code is stored as empty"
status: closed
authority: authoritative
affected: The Contract Grammar, Metric Directory Member family, "Grammar commitment: concept grounding of metric groups" (as amended by DEC-6187a8); The Evaluation Boundaries, Canonical evaluation boundary and Metric evaluation boundary (disallowed behaviours); Business Concept Registry §5 (governed values, sign, value source, the measure's context) and §8 (one population, identity and grain key); Metric Directory §6 item 3 (the total member)
temporary_governance:
  - DEC-c7762c (proposed; amends DEC-6187a8 and DEC-61850f)
target_resolution: applied; Foundation and the two descriptive chapters are updated in the same landing as DEC-c7762c (the-contract-grammar.md, the-evaluation-boundaries.md, business-concept-registry.md §5 and §8, metric-directory.md §6 item 3)
opened: 2026-11-29
---

# FND-ERR-011 — Metric groups lack the grounding additions

*Lands with DEC-c7762c, the second amendment of the grammar commitment adopted by DEC-6187a8. The full text, evidence and dispositions are in the batch D design package, barecount-devhub `artifacts/chief/batch-D-design-package-2026-11-29.md`, revision 4.1 at `0a14a90b`, sections 2.4, 3.2 and 3.3. Closed: the resolution is applied in the same landing, by updating Foundation and the descriptive chapters themselves.*

## Contradiction summary

The adopted grammar (DEC-6187a8) and the earlier chapters leave eight things unstated, and the registry stores allowed values in a form the amended grammar replaces. Each affected statement:

| Affected statement | What it says or leaves out | The grounding addition |
|---|---|---|
| The Contract Grammar, concept grounding, "Currency and unit" | A monetary `sum` is partitioned by its currency context; it does not say where the context is, how it is pinned, or what a missing parent does | the measure's context is a pinned part, reached by one identity-bearing step; a missing parent refuses the sum, never `unmatched` |
| The Contract Grammar, concept grounding, "Members select governed values"; Business Concept Registry §5 | Governed values are named but not defined as canonical; a code's spelling and its carry-forward to a successor version are unstated | governed values are canonical, spelled to one pattern, carried forward unchanged, never silently renamed |
| The Evaluation Boundaries, Canonical evaluation boundary; Metric evaluation boundary | No rule for a code its governed set does not hold, or for a period with a refused record | the whole run is refused before any write, with durable failure Evidence; such a period is refused |
| Metric Directory §6 item 3; Business Concept Registry §8 | The empty discriminator is the total member; the population it covers is not bounded | the grain is one population; the total member means every record of it and nothing else |
| Metric Directory §6 item 3; The Contract Grammar, concept grounding, typed parameters ("signs") | A total over an unsigned amount across document types of opposite business sign is not refused | a total adds like with like: a total needs a signed measure; an unsigned mixed-sign group is partitioned by type, with each type's sign declared |
| The Contract Grammar, concept grounding, "Temporal selection" | Observed, holding-at-P and result concepts are not told apart as measures | they are different; a stock at P needs stamped effective facts and a governed `as_of` rule |
| Business Concept Registry §4 and §8 ("Grain is structural") | The registry's identity and the canonical contract's grain key are not checked together | a count needs a key that tells records apart, bound one to one to the governed identity |
| The Contract Grammar, concept grounding, "Realization equality" | A part a group names need not be carried by any pinned canonical contract version | a part is carried before it is grounded, checked at opening and again at realization |
| DEC-61850f (storage; D6.1) | Allowed values are a JSON list on the concept version, required for status and strategic-filter versions | allowed values are typed rows with a declared sign and a value source; D6.1 becomes a deferred row-or-master check |

## Implementation behavior

Read at bc-core `96f564bb` (package section 2.4). An unmapped source code becomes an empty value even under `reject`: `applyCodeLookup` returns the raw value only for `passthrough` and NULL otherwise, and the runtime closed-set check passes a NULL. The value map is applied at canonical evaluation, not at admission. A failed record is skipped and counted, and the run's Evidence is fail-open. A new source document type would therefore be stored with no document type and counted in every total member, silently. Allowed values are the JSONB `business_concept_version.canonical_value_set`; the Customer Invoice amounts are unsigned totals with no declared sign; the Customer Invoice grain key is the document number alone.

The typed value rows, the declared sign and the record of intake were merged as code and migration on 2026-11-29 (bc-db PR 225, bc-core PR 1125; auditor gen-aa1cf9-02, ACCEPTED WITH BOUNDARY); they are not applied to the live database. The resolver's `reject` fix is its own engine unit, landed before the first area is evaluated. Neither is tracked by this erratum.

## Temporary governance

Until the landing, the current Foundation text and DEC-6187a8 govern. On landing, DEC-c7762c governs, and the amended Foundation text and chapters state it. Existing concept versions, groups, contracts and their historical versions stay as recorded (Invariant III).

## Resolution state

Closed. The resolution is a Foundation update, not an implementation change: the same landing adds the "Grounding additions" subsection to `the-contract-grammar.md`, the canonical boundary's refusal before any write and two disallowed behaviours to `the-evaluation-boundaries.md`, the enforcement detail to `business-concept-registry.md` §5 and §8, and the total-member rule to `metric-directory.md` §6 item 3. It lands `closed`, as FND-ERR-010 did. Bringing the registry, the resolver and the directory to the amended grammar is the later units' work (B1, the resolver unit, B2, B3), each its own act.

## References

- DEC-c7762c (the grounding additions), DEC-6187a8 (the grammar commitment), DEC-61850f, DEC-b01ed4, DEC-3926bf, DEC-c4c742, DEC-1918d0, DEC-79b62f
- barecount-devhub `artifacts/chief/batch-D-design-package-2026-11-29.md` (revision 4.1, `0a14a90b`)
- The Contract Grammar, Metric Directory Member family; The Evaluation Boundaries, Canonical and Metric evaluation boundaries; Business Concept Registry §5 and §8; Metric Directory §6
- Auditor: bc-external-audit `RESPONSE-Codex-gen-82719f-01`, `-02`, `-03` (the design); `RESPONSE-Codex-gen-aa1cf9-01`, `-02` (the B1 and B3 landing)
- Owner rulings: barecount-devhub `artifacts/operator-review/DECISIONS-workflow-review.md`, entries `b128ef61`, `93ffd0ce`, `d4df0bd2`, `f49ed04e`
- FND-ERR-010 is the previous erratum of this commitment; FND-ERR-011 is the next free number on main
