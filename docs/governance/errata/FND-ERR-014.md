---
id: FND-ERR-014
title: "Foundation calls the canonical contract 'meaning only', gives its source joins and fields to the per-source map, leaves its resolution rules unbound, and excludes derived canonical contracts"
status: closed
authority: authoritative
affected: The Contract Grammar (Observation Contract, Body elements and Referenced by; Canonical Contract, Purpose, Body elements, Governs, Cardinality, Changes and Disallowed behaviors; "The source mapping of a source type", rewritten as "The Source-Canonical Contract Map"; Supporting schema Canonical Mapping, superseded note; Versioning, Corrections and history, the change row); The Evaluation Boundaries (Boundary inventory, Canonical row; Boundary-independent rules, a named rule added; Canonical evaluation boundary, Contract governance, Inputs and Disallowed behaviors); Canonical Evaluation (operating chapter: Scope, Evaluator, Canonical Contract application, the Canonical Mapping application section, Resolution rules at runtime, Evaluation sequence, Lineage, Run, Chapter boundaries); Contract Chain Assembly (operating chapter: Assembly Summary rows 3 and 4, Observation Contract interactions, Canonical Contract, Vocabulary Transition, Chain Cardinality, Chain Integrity rows "Vocabulary partition" and "Certification reachability")
temporary_governance:
  - DEC-b53011 (proposed; amends DEC-47c3fb, DEC-02f5a9, DEC-f5018a, DEC-5b01b8)
  - DEC-49ea38 (proposed; amends DEC-35b34b)
  - DEC-69b802 (proposed; amends DEC-0d5b39)
target_resolution: applied; the-contract-grammar.md, the-evaluation-boundaries.md, docs/operating-model/canonical-evaluation.md and docs/operating-model/contract-chain-assembly.md are updated in the same landing as DEC-b53011, DEC-49ea38 and DEC-69b802
opened: 2026-11-30
---

# FND-ERR-014 — The canonical contract as the evaluation map; resolution rules bind; derived canonical contracts

*Lands with DEC-b53011, DEC-49ea38 and DEC-69b802 (the owner's rulings of 2026-11-30, "The canonical contract is the evaluation map; reverse DEC-35b34b", "Derived canonical contracts exist by design" and "Correction package: go"). FND-ERR-014 was the next free number after FND-ERR-013 at bc-docs main `4e68fdae`, and no open pull request or remote branch holds an FND-ERR-014 file (checked 2026-11-30). Kept apart from FND-ERR-015, which corrects vocabulary only. Closed: the resolution is applied in the same landing.*

## Contradiction summary

Line numbers are at bc-docs main `4e68fdae`.

| Affected statement | What it says | The correction |
|---|---|---|
| The Contract Grammar, Canonical Contract, Purpose (line 198) and Body elements (line 200) | the Canonical Contract declares the canonical form of one entity, "its meaning only"; "the meaning keys name entities, concepts and canonical fields only" | it is the evaluation map in concept terms: concept selection, grain (identity and composition of N inputs), resolution rules, translation to canonical fields, resolved schema, semantic rules and the readiness meaning of the temporal gate; it names no source artifact (DEC-b53011) |
| The Contract Grammar, Canonical Contract, Cardinality (line 204) | the Source Objects reach the Canonical Contract through the per-source map, "which names the observation contract versions and their joins" | the map names the observation contract versions and their input roles; the Source Objects compose by the grain, over concepts, never by a join on source fields (DEC-b53011) |
| The Contract Grammar, "The source mapping of a source type", Contents (line 223) | the map holds the joins between observation contract versions keyed on source fields, the source fields each concept comes from, the raw-signal cases, the legal-entity derivation inputs and the cross-check inputs | the map is the wiring only: which observation contract versions supply which concepts in which input role, plus any source preference; source tables, joins within one source and field and code translation are the observation contract's (DEC-b53011; the canonical contract SOP, CM-INV-001) |
| The Contract Grammar, Observation Contract, Referenced by (line 186) | Canonical Contracts reference it "through the shared business vocabulary" | Source-Canonical Contract Maps name its versions; it owns the joins within one source and the field and code translation |
| The Contract Grammar, Canonical Mapping superseded note (line 277) | per-source resolution, including joins, is in the observation contracts and the per-source map | joins and translation are in the observation contracts; the wiring is the Source-Canonical Contract Map's; reduction over grain is the Canonical Contract's |
| The Contract Grammar, Canonical Contract, Changes (line 208) and Corrections and history (line 372) | "a source change is a new source mapping version" | a source change is a new observation contract version and, where the wiring changes, a new Source-Canonical Contract Map version |
| The Contract Grammar, Canonical Contract (lines 196-217); The Evaluation Boundaries, Canonical evaluation boundary (lines 92-119) | nothing says where `resolution_rules[]` bind, and DEC-35b34b R2 makes them documentary | they bind at canonical evaluation over concepts and replace `join_semantics[].reduce`; a reduction keyed on a source field and a metric's count, filter or ratio in canonical resolution are disallowed (DEC-49ea38) |
| The Evaluation Boundaries, Boundary-independent rules (after line 70) | no rule separates canonical resolution from metric aggregation | the named rule: "Canonical resolution and metric aggregation are different acts at different boundaries; neither carries the other's meaning" (DEC-49ea38) |
| The Evaluation Boundaries, Boundary inventory, Canonical row (line 49), Contract governance (line 96) and Inputs (line 100) | the inputs are Source Objects only; the per-source map holds the joins and source fields | tier 1 reads Source Objects through the Source-Canonical Contract Map; tier 2 (derived) reads other entities' Canonical Objects pinned by entity and concept version, has no map, forms an acyclic graph and receives a correction's cascade (DEC-69b802) |
| Canonical Evaluation (operating chapter), Scope (line 37) and Chapter boundaries | "Canonical evaluation consumes Source Objects only"; "there is no secondary Canonical Object"; derived behavior deferred "pending Foundation update" | derived canonical contracts exist by design (DEC-69b802; DEC-5f11f8 and DEC-a7c0f9 stand; DEC-0d5b39's exclusion amended) |
| Contract Chain Assembly, Canonical Contract, Vocabulary Transition and Chain Integrity "Vocabulary partition" | the Canonical Contract references a Canonical Mapping that translates Business Fields to Canonical Fields; "Canonical Contract names both" vocabularies | the four-layer model: the Observation Contract is the only vocabulary boundary (source fields to concepts); the Source-Canonical Contract Map is wiring; the Canonical Contract names concepts and canonical fields only |
| Canonical Evaluation, Canonical Mapping application and Resolution rules at runtime | the Canonical Mapping binds Business Fields to Canonical Fields; "selection by source preference … among contributing Source Contracts" | the Source-Canonical Contract Map's wiring is applied; the resolution rules bind over concepts, and preference is by input role, never by naming a source |

## Implementation behavior

Live `bc_platform_dev`, read-only, 2026-11-30: 25 canonical contract versions (23 on non-archived contracts). All 25 carry `observation_references` and `join_semantics`; all 25 carry `resolution_rules`, 129 rules in all, every one `assert_equal`. Two versions, `cc-das36` 5.0.0 and 5.1.0 (both `pending_provisioning`), carry a `join_semantics[].reduce` with strategy `sum` on the source field `amount_residual_currency`. Every live temporal gate read on `cc-das36` is the cron `0 16 * * 1-5` (UTC). At bc-core main `3dcca0de`, `src/boundary/ccv2-canonical-resolver.service.ts` applies `reduce` (strategies `latest_by` and `sum`) and never reads `resolution_rules`. No tier 2 canonical contract was read live for this erratum.

## Temporary governance

Until the landing, the current Foundation text and the in-force ADRs govern, DEC-47c3fb and DEC-35b34b among them; a change that departs from them carries a Foundation-gate override (DEC-b7d985). On landing, DEC-b53011, DEC-49ea38 and DEC-69b802 govern, and the amended Foundation text states them.

## Resolution state

Closed. The same landing amends `the-contract-grammar.md`, `the-evaluation-boundaries.md`, `docs/operating-model/canonical-evaluation.md` and `docs/operating-model/contract-chain-assembly.md`, and the canonical contract SOP's resolution-rule paragraph and drift row. Bringing the engine, the canonical contracts and the observation contracts to the amended text (resolution rules applied at the resolver, the `cc-das36` reduce restated as a resolution rule, joins moved into observation contracts, the Source-Canonical Contract Map as its own record) is the batch D split unit, under its own gates.

**Open, not resolved by this erratum:** cross-source identity (TSK-f11ebd, held for the owner); the grain key binding details; where the run schedule now in `temporal_gate` lives (rule draft RL-106, not ruled); who stamps the legal entity (rule draft RL-37).

## References

- DEC-b53011, DEC-49ea38, DEC-69b802, DEC-cb9d4f, DEC-47c3fb, DEC-35b34b, DEC-0d5b39, DEC-5f11f8, DEC-a7c0f9, DEC-02f5a9, DEC-f5018a, DEC-5b01b8, DEC-afedb9, DEC-b7d985, DEC-79b62f
- FND-ERR-004, FND-ERR-013, FND-ERR-015
- `docs/onboarding/canonical-contract-creation.md` (body keys, resolution rules, "Canonical Mapping: Wiring OC to CC", CM-INV-001 and CM-INV-002); `docs/onboarding/observation-contract-creation.md` (scope, join semantics)
- barecount-devhub `artifacts/chief/canonical-contract-convergence-study-2026-11-30.md` (sections 0 and 6, findings F1 to F7), branch `claude/operator-review-content`
- Owner rulings: barecount-devhub `artifacts/operator-review/DECISIONS-workflow-review.md`, same branch, entries "Derived canonical contracts exist by design; identity needs deeper discussion", "The canonical contract is the evaluation map; reverse DEC-35b34b" and "Correction package: go"
