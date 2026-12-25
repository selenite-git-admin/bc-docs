---
id: contract-chain-assembly
order: 8.6
title: "Contract Chain Assembly"
status: drafting
authority: authoritative
depends_on: [the-contract-grammar, business-vocabulary, sources-and-the-catalog]
governing_sources:
  - Foundation (scope and non-negotiability)
governing_adrs:
  - DEC-02f5a9 (Business Concept Registry; the vocabulary identity model)
  - DEC-0e3c64 (Observation Contract is canonical-chain mapping-binding)
  - DEC-97bb94 (N:1 SO to CO multi-source canonical evaluation)
  - DEC-29c324 (N:1 MC to CC metric contracts reference N canonical objects)
  - DEC-bebaec (D305 Chain Completeness SSOT)
  - DEC-762336 (Contract Chain Reconciliation)
  - DEC-d72560 (D301 Canonical Field as 3rd Contract Primitive)
  - DEC-490520 (PII classification at Source Field, propagated through chain)
  - DEC-47c3fb (One universal canonical contract per entity; one Source-Canonical Contract Map per source type)
  - DEC-b53011 (The canonical contract is the evaluation map in concept terms; the Source-Canonical Contract Map is wiring only)
  - DEC-49ea38 (Canonical resolution binds at canonical evaluation)
  - DEC-69b802 (Derived canonical contracts exist by design)
errata_referenced:
  - FND-ERR-001
  - FND-ERR-003
  - FND-ERR-004
  - FND-ERR-014
diagrams:
  - DG-binding-chain
v2_sources: []
word_target: 4000
---

# Contract Chain Assembly

> **Bridging note (BCF).** Where this chapter uses *Business Field*, *Business Object*, or *Canonical Field*, the semantic-identity role those primitives served is superseded by the **Business Concept Framework (BCF)** — the `concept_registry` schema (Entity / Characteristic / Business Concept), authored through governed ceremonies (AI panel + operator-confirm certification + single-writer). The legacy `contract.business_field` / `contract.business_object` / canonical-field tables remain in use for OC/CC `field_selection` binding, so the mechanics described here stay valid for that purpose; for semantic identity — "what does this field mean?" — consult the BCF registry. Governing ADRs: DEC-02f5a9 (greenfield), DEC-61850f (adoption). See Business Concept Registry.

> **Where the older sections differ (DEC-02f5a9).** The note above is too wide for this chapter. Rows 1 and 2 of the Assembly Summary still use the old primitive names. So do the Source, Admission, Observation and Metric Contract sections and the diagram. Those parts have not been rewritten. Where they differ from The Contract Grammar or from Vocabulary Transition below, those two govern:
>
> - A Source Contract declares the source fields of one table or endpoint.
> - An Admission Contract declares the rules for admitting those source fields.
> - An Observation Contract binds each source field to a Business Concept.

## Scope

This chapter defines how the six active contract families compose into the governed chain that connects an observed Source Field to a trusted metric value and an associated action. It defines each link's assembly role, the value identifier each link passes forward, the cardinality rules for multi-source canonical evaluation and multi-canonical metric binding, and the assembly-level integrity rules that determine whether the chain is complete.

This chapter does not redefine the contract grammar or the runtime acts that apply each contract version. The Contract Grammar defines the families. Admission and Observation, Canonical Evaluation, Metric Evaluation, and Action Evaluation define runtime application. Later runtime material defines the detailed gate set and persisted readiness records; this chapter names only the assembly rules that those mechanisms validate.

**Governing source.** Foundation; The Contract Grammar; Business Vocabulary.

## Assembly Summary

The platform recognizes six active contract families in the contract chain. Each family carries one assembly decision and passes a declared identifier set to the next family.

![Binding Chain · field resolution path from a Source Table through the active contract families to a Metric Snapshot. The Observation Contract acts as a double bridge: it directs the Reader against the Source Contract and maps to Business Fields consumed by the Canonical Contract.](/docs/assets/diagrams/DG-binding-chain.svg)

| Position | Link | Input | Assembly decision | Output identifier | Consumed by |
|---|---|---|---|---|---|
| 1 | Source Contract | Source Catalog entries; Business Vocabulary | Declare observable Source Fields and select Business Fields | Business Field codes scoped to a Business Object | Admission Contract; Observation Contract |
| 2 | Admission Contract | Source Contract version | Declare structural and quality validation rules | Validation rules keyed to Business Field codes | Observation Contract; admission boundary |
| 3 | Observation Contract | Source Contract; Admission Contract; Entity | Read the source tables of one source, join them on source fields, translate each source field and code into a Business Concept, declare the optional `source_filter` row selection, and direct the Reader | Source Object payload keyed by Business Concepts | Source-Canonical Contract Map; admission boundary |
| 4 | Canonical Contract, with the Source-Canonical Contract Map of each source type | Entity; Business Concepts; for tier 1, the observation contract versions the map names; for tier 2, other entities' Canonical Objects | Declare the evaluation map in concept terms: selection, grain, resolution rules, translation to canonical fields, resolved schema, semantic rules, readiness. The map only wires which observation contract versions supply which concepts | Canonical Object payload keyed by canonical fields | Metric Contract; canonical evaluation boundary |
| 5 | Metric Contract | One or more Canonical Contract versions; Canonical Field codes | Bind formula variables to Canonical Field codes and declare grain, temporal gate, and thresholds | Metric value with classification on the emitted Metric Snapshot | Intervention Contract; metric evaluation boundary |
| 6 | Intervention Contract | Metric Contract version | Declare action triggers and outcome resolution against Metric Snapshots | Action Object emission terms | Action evaluation boundary |

Each link is governed and versioned. Each link reads prior outputs by explicit reference. Composition is forward-only: a later link cannot supply input to an earlier link.

Explicit reference means **native version pairs**: an Observation Contract pins its Source and Admission contracts as `(contract_id, version_code)` pairs, and an Admission Contract declares its parent Source Contract the same way (source-filter design v5, TSK-a83188). A bare contract UUID is not a version pin — the runtime cross-checks these pairs at resolution and refuses any mismatch as a chain-integrity failure.

**Governing source.** The Contract Grammar; Business Vocabulary; The Object Model; The Evaluation Boundaries.

## Source Contract

**Purpose.** A Source Contract declares what the platform observes from a specific Source Table by selecting Business Fields and binding them to Source Catalog entries.

**Scope.** A Source Contract covers one Source Table within one Source Version. It selects Business Fields by code and records the Source Field path each selection observes. It does not define validation rules, canonical translation, metric formulas, or action triggers.

**Behavior.** A Source Contract version is registered with a contract code, a Source Table reference, selected Business Field codes, and Source Field paths. Later links read the Source Contract version by explicit reference.

**Constraints.**

- A Source Contract references one Source Table.
- Business Field selections must reference certified Business Fields whose Business Object scope matches the Source Contract's declared scope.
- A Source Contract does not declare validation thresholds or value translation.
- Source Field paths must resolve to Source Catalog entries.

**Failure modes.**

- If a Source Contract selects an uncertified Business Field, registration is rejected.
- If a Source Field path does not resolve to a Source Catalog entry, registration is rejected.
- If two Source Contract versions select the same Business Field on the same Source Table with conflicting Source Field paths, chain integrity rejects the conflicting registration.

**Interactions.** The Source Contract is consumed by the Admission Contract for validation-rule scope and by the Observation Contract for Source Field to Business Field mapping. It does not reach canonical evaluation directly; the Observation Contract carries the selected Business Field identifiers forward.

**Governing source.** The Contract Grammar; Business Vocabulary; Sources and the Catalog.

## Admission Contract

**Purpose.** An Admission Contract declares validation rules applied at the admission boundary to records observed under a Source Contract.

**Scope.** An Admission Contract covers structural and quality validation, including required Business Field presence, data type conformance, controlled-list membership, and per-record quality rules. It does not define source-to-business mapping or canonical translation.

**Behavior.** An Admission Contract version is registered with a contract code, the Source Contract version it scopes, and validation rules keyed to Business Field codes. The admission boundary applies the rules per record. Passing records can produce Source Objects with Evidence and Lineage. Rejected records produce Evidence according to admission rules.

**Constraints.**

- An Admission Contract references exactly one Source Contract version.
- Validation rules are keyed by Business Field code.
- A validation rule that references a Business Field code not selected by the Source Contract is rejected.
- An Admission Contract does not produce canonical state.

**Failure modes.**

- If a validation rule references a Business Field code not selected by the Source Contract version, registration is rejected.
- If a record fails a validation rule at admission, the boundary emits Evidence recording the rejection and does not produce a Source Object for that record.
- If the referenced Source Contract version is superseded before republishing, chain integrity routes the authoring act to the superseding version.

**Interactions.** The Admission Contract is consumed alongside the Observation Contract at the admission boundary. The Admission Contract validates. The Observation Contract maps. Both must reference the same Source Contract version.

**Governing source.** The Contract Grammar; Admission and Observation; The Evaluation Boundaries.

## Observation Contract

**Purpose.** An Observation Contract declares the Source Field path to Business Field code mapping that the Reader applies at admission, and identifies the Business Object scope that canonical evaluation later reads.

**Scope.** An Observation Contract covers the field-mapping declaration and the Business Object reference. It is admission-side in runtime execution and canonical-chain-bridging in assembly scope. This dual role is recorded by DEC-0e3c64 and FND-ERR-001.

**Behavior.** An Observation Contract version is registered with a contract code, Source Contract version, Admission Contract version, Business Object code, and field-mapping declaration. The admission boundary admits Source Objects whose payload is keyed by Business Field codes produced by the mapping.

**Constraints.**

- An Observation Contract references exactly one Source Contract version, one Admission Contract version, and one Business Object.
- The field-mapping declaration must cover every Business Field selected by the Source Contract that the Business Object marks as required for canonical evaluation.
- The Observation Contract does not define Business Field to Canonical Field translation.
- PII classification recorded on Source Fields propagates through the Observation Contract to the Source Object payload.

**Failure modes.**

- If a Business Field code in the mapping declaration is not certified or is not a member of the referenced Business Object, registration is rejected.
- If a required Business Field for canonical evaluation is missing from the mapping declaration, chain integrity marks the Observation Contract incomplete.
- If a Source Field path fails Source Catalog resolution at runtime, admission rejects the affected records and Evidence records the failure.

**Interactions.** The Observation Contract is consumed at the admission boundary alongside the Admission Contract. It supplies Source Objects keyed by Business Concepts; a Source-Canonical Contract Map names its version as a supplier of concepts to a Canonical Contract (DEC-b53011). Joins between source tables are declared here, within one source.

**Governing source.** The Contract Grammar; Admission and Observation; DEC-0e3c64; DEC-490520; FND-ERR-001.

## Canonical Contract

**Purpose.** A Canonical Contract is the evaluation map of one entity, in concept terms: it declares how the inputs of one Canonical Object become that object (DEC-b53011, FND-ERR-014).

**Scope.** One Canonical Contract per entity, the same for every source and tenant (DEC-47c3fb). It declares the concept selection (`field_selection`), the grain (the Canonical Object's identity, and so how N inputs compose into one Canonical Object), the resolution rules that reduce several inputs to one value per concept, the translation to canonical fields, the resolved schema, the semantic rules and the readiness meaning of the temporal gate. It names no source contract, observation contract, source table, source field, join key or code translation.

**The Source-Canonical Contract Map.** For each source type that feeds a tier 1 Canonical Contract there is one Source-Canonical Contract Map, written with both ends (for example "Odoo 19 EE → Customer Invoice"). It is the wiring only: which observation contract versions supply which concepts, in which input role, plus any source preference. It declares no meaning, source field, join or reduction, and it never names a tenant (DEC-47c3fb, DEC-b53011). The Canonical Mapping as a Business Field to Canonical Field identity mapping is superseded (DEC-02f5a9); the map restores only its wiring role (canonical contract SOP, CM-INV-001).

**Behavior.** At a tier 1 evaluation, the canonical evaluation boundary applies one Canonical Contract version and one Source-Canonical Contract Map version. It reads the Source Objects admitted under the observation contract versions the map names, composes them by the grain over concepts, reduces them by the resolution rules (DEC-49ea38), translates them to canonical fields, and emits a Canonical Object that records both versions. A tier 2 (derived) Canonical Contract reads other entities' Canonical Objects, pinned by entity and concept version, has no map, and sits in an acyclic graph (DEC-69b802).

**Constraints.**

- A Canonical Contract names one entity, and there is one Canonical Contract per entity.
- A Canonical Contract names no source artifact; Source Objects of different observation contracts meet only at its grain, never by a join on source fields.
- Every reduction of several inputs to one value is a resolution rule over concepts; a reduction keyed on a source field, or a metric's count, filter or ratio, is not admitted (DEC-49ea38).
- Every concept the Canonical Contract requires is supplied by an observation contract version the Source-Canonical Contract Map names.
- A Canonical Object can derive from N Source Objects under FND-ERR-004. A strict 1:1 source-to-canonical assertion is incorrect.

**Failure modes.**

- If a required concept is not supplied through the Source-Canonical Contract Map, chain integrity records the chain as incomplete for that source type; other source types are unaffected.
- If inputs composed into one Canonical Object disagree on an `assert_equal` concept, the boundary emits Evidence recording the failure and does not emit a Canonical Object for that act.
- If runtime canonical evaluation cannot resolve a required concept, the boundary emits Evidence recording the failure and does not emit a Canonical Object for that failed act.

**Interactions.** The Canonical Contract is consumed at the canonical evaluation boundary. Metric Contracts bind the concepts and entities it carries, never a Canonical Contract version (DEC-47c3fb). The Source-Canonical Contract Map is versioned on its own; a source change is a new observation contract version and, where the wiring changes, a new map version, never a new Canonical Contract version.

**Drift.** The served canonical contract versions still carry `observation_references` and `join_semantics` in their bodies, and the resolver reduces through `join_semantics[].reduce` rather than `resolution_rules[]` (FND-ERR-014). The batch D split unit brings them to this section.

**Governing source.** The Contract Grammar; Canonical Evaluation; DEC-47c3fb; DEC-b53011; DEC-49ea38; DEC-69b802; FND-ERR-004; FND-ERR-014.

## Metric Contract

**Purpose.** A Metric Contract binds formula variables to Canonical Field codes from one or more Canonical Contracts and declares the metric evaluation rules that produce Metric Snapshots.

**Scope.** A Metric Contract covers one metric definition. It declares `metric_binding`, formula, grain, temporal gate, and classification thresholds.

**Behavior.** A Metric Contract version is registered with a contract code, metric definition reference, `metric_binding`, formula, grain, temporal gate, and threshold structure. The metric evaluation boundary applies the formula deterministically per grain row and emits a Metric Snapshot.

**Constraints.**

- A Metric Contract references one or more Canonical Contract versions.
- N Canonical Contract versions can feed one Metric Contract under DEC-29c324 and FND-ERR-003.
- Canonical Field codes in `metric_binding` must be certified and present in the selected `field_selection` of the referenced Canonical Contract versions.
- The grain must be consistently declared across every referenced Canonical Contract version.
- Shared-dimension Business Fields exempted under BO-scoped composition can align grains across Canonical Contracts. Non-shared dimensions cannot.

**Failure modes.**

- If `metric_binding` references a Canonical Field not present in the referenced Canonical Contract version, registration is rejected.
- If the grain Canonical Field is not present in every referenced Canonical Contract, publication is rejected.
- If the temporal gate's posting-date binding does not resolve to a Canonical Field role, metric evaluation emits Evidence and does not emit a Metric Snapshot for the affected period.

**Interactions.** The Metric Contract is consumed at the metric evaluation boundary. It produces Metric Snapshot values and classifications that Intervention Contracts read when declaring action triggers.

**Governing source.** The Contract Grammar; Metric Evaluation; DEC-29c324; FND-ERR-003.

## Intervention Contract

**Purpose.** An Intervention Contract declares action triggers and outcome-resolution rules applied at the action evaluation boundary against Metric Snapshots.

**Scope.** An Intervention Contract covers one intervention definition. It binds to Metric Contract versions, declares trigger conditions against emitted Metric Snapshot fields, and declares the outcome-resolution model that produces or resolves Action Objects.

**Behavior.** An Intervention Contract version is registered with a contract code, Metric Contract version references, trigger conditions, assignee pool, closure window, and outcome-resolution model. The action evaluation boundary applies the contract to Metric Snapshots and emits Action Objects through action-creation acts and outcome-resolution acts.

**Constraints.**

- An Intervention Contract references one or more Metric Contract versions.
- Trigger conditions reference fields produced by those Metric Contract versions.
- An Action Object outcome is set once against a specific Metric Snapshot version.
- The outcome-resolution model uses explicit Metric Snapshot versions. Resolutions such as `latest` or `current` are not admitted.

**Failure modes.**

- If a trigger condition references a Metric Snapshot field not produced by the bound Metric Contract version, registration is rejected.
- If outcome resolution references a Metric Snapshot version that does not exist, action evaluation records the failure and does not produce the outcome.
- If the assignee pool is empty at action-creation time, action evaluation records the failure and does not emit the Action Object.

**Interactions.** The Intervention Contract is consumed at the action evaluation boundary. It is the terminal contract-family artifact in the assembly chain.

**Governing source.** The Contract Grammar; Action Evaluation; The Evaluation Boundaries.

## Vocabulary Transition

The chain has one vocabulary boundary, and it sits at the Observation Contract: source fields and source codes are translated into Business Concepts there, at admission. Everything after it speaks in concepts (DEC-02f5a9, DEC-b53011).

| Chain position | Identifier carried forward |
|---|---|
| Source Contract output | Source fields of one source table or endpoint |
| Admission Contract output | Validation rules keyed by source field |
| Observation Contract output | Source Object payload keyed by Business Concepts |
| Source-Canonical Contract Map | Which observation contract versions supply which concepts, in which input role |
| Canonical Contract output | Canonical fields on the Canonical Object payload, translated from concepts |
| Metric Contract output | Metric value and classification on Metric Snapshot payload |
| Intervention Contract output | Action Object emission and outcome-resolution terms |

Source Contract, Admission Contract and Observation Contract name source fields. The Observation Contract is the only family that names both source fields and concepts. The Source-Canonical Contract Map names observation contract versions and concepts. The Canonical Contract names concepts and canonical fields only. Metric Contract and Intervention Contract name concepts, entities and canonical fields, never a source artifact.

**Governing source.** Business Vocabulary; The Contract Grammar; DEC-02f5a9; DEC-47c3fb; DEC-b53011.

## Chain Cardinality

The chain is not a strict one-to-one path from Source Field to Action Object. Two cardinality rules govern multi-input behavior.

| Rule | Statement | Authority |
|---|---|---|
| Multi-source canonical evaluation | A Canonical Object can derive from N Source Objects, where N is greater than or equal to 1. One canonical evaluation act can read Source Objects of the several observation contract versions that the Source-Canonical Contract Map names; the grain composes them. A tier 2 (derived) act reads other entities' Canonical Objects. | DEC-97bb94; FND-ERR-004; DEC-b53011; DEC-69b802 |
| Multi-canonical metric binding | A Metric Snapshot can derive from N Canonical Objects across N Canonical Contracts, where N is greater than or equal to 1. One Metric Contract `metric_binding` can reference multiple Canonical Contract versions. | DEC-29c324; FND-ERR-003 |

Both rules supersede earlier linear framings recorded in Foundation. The Errata Ledger entries name the supersession explicitly.

**Constraints.**

- A Canonical Contract that asserts strict 1:1 source-to-canonical correspondence is incorrect.
- A Metric Contract that asserts strict 1:1 metric-to-canonical correspondence is incorrect.
- Multi-input cardinality does not relax once-per-act evaluation. A multi-input act reads N inputs; it does not authorize mutation of prior outputs.

**Failure modes.**

- If a Canonical Contract publication asserts strict 1:1 source-to-canonical cardinality, publication is rejected.
- If a Metric Contract `metric_binding` references multiple Canonical Contract versions whose grain Canonical Field is inconsistently declared, publication is rejected.

**Governing source.** The Object Model; The Evaluation Boundaries; DEC-97bb94; DEC-29c324; FND-ERR-003; FND-ERR-004.

## Chain Integrity

The chain is complete only when every link's outputs are reachable from the next link's inputs without unresolved references. The platform records chain status as the persisted source of truth for completeness. This section names the assembly-level rules that the chain-readiness mechanism evaluates.

| Rule | Statement |
|---|---|
| Forward composition | A later link's input set is a subset of prior links' output sets. No later link supplies input to an earlier link. |
| Versioned references | Every reference between links identifies a version. Resolution of `latest` or `current` is not admitted. |
| Vocabulary partition | Source Contract, Admission Contract and Observation Contract name source fields; the Observation Contract alone also names Business Concepts. The Source-Canonical Contract Map names observation contract versions and concepts. The Canonical Contract, Metric Contract and Intervention Contract name concepts, entities and canonical fields only, never a source artifact (DEC-47c3fb, DEC-b53011). |
| Cardinality conformance | Multi-source canonical evaluation and multi-canonical metric binding are admissible under FND-ERR-004 and FND-ERR-003. Strict 1:1 assertions are rejected. |
| Certification reachability | Every Business Concept and entity referenced through the chain is certified (legacy rows: Business Field, Business Object and Canonical Field, until the greenfield cutover). |
| Provenance preservation | PII classification declared at Source Field level propagates through the chain under DEC-490520. No link silently drops the classification. |

**Failure modes.**

- If a later link's input references an unresolved prior output, chain status records the chain as incomplete.
- If a versioned reference resolves to a superseded artifact during readiness evaluation, the authoring path identifies the superseding version before republication.
- If a referenced primitive is not certified, chain status records the chain as incomplete and identifies the missing certification.
- If PII classification is declared at the Source Field but missing from the Source Object payload at admission, registration or admission is rejected according to the failing act.

**Governing source.** DEC-bebaec; DEC-762336; DEC-490520; The Object Model; The Evaluation Boundaries.

## References

- Foundation: Scope and Non-Negotiability
- The Object Model: The Object Model
- The Contract Grammar: The Contract Grammar
- The Evaluation Boundaries: The Evaluation Boundaries
- The Authority Model: The Authority Model
- Business Vocabulary: Business Vocabulary
- Sources and the Catalog: Sources and the Catalog
- Admission and Observation: Admission and Observation
- Canonical Evaluation: Canonical Evaluation
- DEC-b53011, DEC-49ea38, DEC-69b802 (Decisions); FND-ERR-014 (Errata)
- Metric Evaluation: Metric Evaluation
- Action Evaluation: Action Evaluation
