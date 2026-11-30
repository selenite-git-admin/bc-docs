---
id: canonical-evaluation
order: 10
title: "Canonical Evaluation"
status: drafting
authority: authoritative
depends_on: [the-object-model, the-contract-grammar, the-evaluation-boundaries, the-authority-model, admission-and-observation]
governing_sources:
  - Platform P02 Contract Registry (Canonical Contract dossier)
  - The Contract Grammar, Canonical Contract section
  - The Contract Grammar, Canonical Mapping section
  - The Contract Grammar, The Source-Canonical Contract Map section
  - The Evaluation Boundaries, Canonical evaluation boundary section
governing_adrs:
  - DEC-97bb94 (N:1 Source Object to Canonical Object cardinality)
  - DEC-0d5b39 (Evaluator umbrella — Canonical/Metric/Action Evaluators as distinct boundary acts)
  - DEC-136a23 (Canonical Mapping)
  - DEC-b53011 (The canonical contract is the evaluation map in concept terms; the Source-Canonical Contract Map is wiring only — proposed)
  - DEC-49ea38 (Canonical resolution binds at canonical evaluation; metric formulas aggregate across Canonical Objects — proposed)
  - DEC-69b802 (Derived canonical contracts exist by design — proposed)
  - DEC-771baf (Tenant database architecture and run scope)
  - DEC-f02230 (Tenant DB schema organization)
errata_referenced:
  - FND-ERR-004
  - FND-ERR-014
v2_sources:
  - system/platform/P02-contract-registry/canonical-contract/index.md
  - system/platform/P02-contract-registry/canonical-contract/01-specification.md
  - system/platform/P02-contract-registry/canonical-contract/02-architecture.md
  - system/foundation/contract-schemas/canonical-v1.md
  - system/foundation/contract-schemas/schemas/canonical-mapping-v1.json
---

# Canonical Evaluation

> **Bridging note (BCF).** Where this chapter uses *Business Field*, *Business Object*, or *Canonical Field*, the semantic-identity role those primitives served is superseded by the **Business Concept Framework (BCF)** — the `concept_registry` schema (Entity / Characteristic / Business Concept), authored through governed ceremonies (AI panel + operator-confirm certification + single-writer). The legacy `contract.business_field` / `contract.business_object` / canonical-field tables remain in use for OC/CC `field_selection` binding, so the mechanics described here stay valid for that purpose; for semantic identity — "what does this field mean?" — consult the BCF registry. Governing ADRs: DEC-02f5a9 (greenfield), DEC-61850f (adoption). See Business Concept Registry.

## Scope

This chapter defines the runtime components and execution behavior at the canonical evaluation boundary under the current Foundation execution model. It describes the Canonical Evaluator and the tenant-scoped Canonical Evaluation Run; defines how the Canonical Contract and the Source-Canonical Contract Map are applied at runtime; defines the readiness gate at the level authorized by the current contract grammar; defines the evaluation sequence that produces a Canonical Object together with Evidence and Lineage; and defines the tenant-scoped run record that preserves invocation outcomes. It distinguishes contract authority from runtime application so that governed contract shape and operational behavior are not conflated. It does not redefine the contract grammar (The Contract Grammar), the canonical evaluation boundary as an execution-model concept (The Evaluation Boundaries), the admission components that produce Source Objects (Admission and Observation), tenant-scoped binding records (Tenancy and Binding), the full relational schema (Data Model and Schema), or the API surface for evaluator operations (API Surface).

The **Canonical Evaluator** is one of the three boundary machines under the Evaluator umbrella (Canonical, Metric, Action — DEC-0d5b39); each is an independently invoked Foundation boundary act, and the umbrella is a naming convenience that never collapses the boundaries. Canonical evaluation emits Canonical Objects from one of two input classes (DEC-69b802, FND-ERR-014). A tier 1 Canonical Contract reads Source Objects, through the Source-Canonical Contract Map of each source type that feeds it. A tier 2 (derived) Canonical Contract reads the Canonical Objects of other entities, pinned by entity and concept version and never by Canonical Contract version; it has no Source-Canonical Contract Map; derived Canonical Contracts form an acyclic graph and are evaluated in its order; and a correction of an input cascades to them. Derived Canonical Contracts exist by design (the owner's ruling of 2026-11-30; DEC-5f11f8 and DEC-a7c0f9 stand; DEC-0d5b39's exclusion is amended). A derived act stays at the canonical boundary and never reads a Metric Snapshot.

## Runtime inventory

Canonical evaluation uses one platform-scoped runtime component and one tenant-scoped execution record.

| Component | Role | Scope | Persistent store |
|---|---|---|---|
| Canonical Evaluator | Platform runtime that applies a Canonical Contract version (and, for tier 1, a Source-Canonical Contract Map version) to its inputs to produce one Canonical Object version | Platform | Platform-scoped service definition |
| Canonical Evaluation Run | Per-invocation tenant execution record for canonical evaluation outcomes | Tenant | Tenant canonical-run store defined by current tenant-schema ADRs and Data Model and Schema |

The Canonical Evaluator is governed centrally and reused across tenants. Canonical Evaluation Run is tenant-scoped under DEC-771baf. The run record preserves the operational result of invoking platform-governed evaluation logic against tenant-held Source Objects.

## Canonical Evaluator

**Purpose.** The Canonical Evaluator is the platform runtime component that applies a Canonical Contract version and, for a tier 1 contract, the Source-Canonical Contract Map version of the source type to one or more Source Objects (for a tier 2 contract, to the Canonical Objects of its input entities) to produce one Canonical Object version together with its Evidence and Lineage.

**Behavior.** At invocation, the Evaluator resolves the Canonical Contract referenced by its evaluation target, resolves the Source-Canonical Contract Map version of the source type (tier 1), gathers the inputs the grain composes, evaluates whether the declared temporal gate is satisfied, applies field selection, resolution rules, the translation to canonical fields, and semantic rules over the gathered inputs, emits one Canonical Object per evaluation act, and writes Evidence, per-object Lineage, and the Canonical Evaluation Run at the same act.

**Constraints.**
- The Evaluator does not infer canonical field values not declared by the governed Canonical Contract.
- The Evaluator does not modify a previously emitted Canonical Object version.
- The Evaluator does not apply Metric Contract logic.
- The Evaluator does not admit Source Objects.
- The Evaluator does not treat previously emitted Canonical Objects as inputs, except the Canonical Objects of the input entities of a tier 2 (derived) Canonical Contract (DEC-69b802).
- The Evaluator does not join Source Objects on source fields; inputs compose only by the grain, over concepts (DEC-b53011).

**Failure modes.** Evaluator failures decompose into gate failures, input-resolution failures, schema-conformance failures, and semantic-rule failures. A gate failure records a terminal gated outcome on the Run and emits no Canonical Object. An input-resolution or schema-conformance failure records a terminal failed outcome on the Run and emits no Canonical Object. A semantic-rule failure records Evidence for the failed rule; whether a Canonical Object is emitted depends on the rule's declared severity.

**Governing source.** P02 Canonical Contract dossier; the Canonical evaluation boundary section of The Evaluation Boundaries.

## Canonical Contract application

The Canonical Contract referenced by an evaluation target governs canonical evaluation at runtime. the Canonical Contract section of The Contract Grammar defines the responsibility of the Canonical Contract and names its eight body keys. The exact body schema lives in the Contract Schemas reference and the P02 Canonical Contract dossier. This section describes runtime application order and effect. It does not redefine the schema.

| Runtime application step | Runtime behavior |
|---|---|
| Business Object resolution | The Evaluator resolves `business_object_code` to the governed Business Object and confirms that the Contract is active for that Business Object. |
| Evaluation tier interpretation | The Evaluator reads `evaluation_tier` as part of the governed Contract body. Tier 1: Source Objects are the admissible input class, through the Source-Canonical Contract Map. Tier 2 (derived): the Canonical Objects of the input entities the Canonical Contract pins by entity and concept version (DEC-69b802). |
| Grain resolution | The Evaluator applies `grain[]` to identify the dimensional identity of the Canonical Object being produced. Grain identity determines which Source Objects compose into the same Canonical Object. |
| Input gathering | The Evaluator gathers the Source Objects admitted under the observation contract versions the Source-Canonical Contract Map names (tier 1), or the input Canonical Objects (tier 2), for the resolved grain identity. Per FND-ERR-004, a single canonical evaluation act may consume N Source Objects across N observation contracts to produce one Canonical Object version. |
| Field selection | The Evaluator applies `field_selection[]` to determine which concepts the emitted Canonical Object carries and their canonical fields. |
| Resolution | The Evaluator applies `resolution_rules[]` to reduce the inputs that supply one Business Concept (`entity.property`, carried on the Source Objects or input Canonical Objects) into one resolved value per selected concept (DEC-49ea38). Resolution semantics are described in the Resolution rules at runtime section. |
| Schema conformance | The Evaluator verifies that the resolved Canonical Object payload conforms to `resolved_schema`. Evaluations that fail schema conformance do not emit a Canonical Object. |
| Semantic evaluation | The Evaluator applies `semantic_rules[]` over the resolved payload. Semantic-rule outcomes are recorded as Evidence; rule severity governs whether the Canonical Object is emitted. |
| Gate application | The Evaluator applies `temporal_gate` to determine whether the evaluation act is eligible to proceed for the current target and input interval. Gate behavior is described in the Temporal gate and readiness section. |

The Evaluator applies the Canonical Contract as governed. It does not override governed rule actions, downgrade a blocking semantic rule at runtime, or introduce undeclared resolution logic.

**Governing source.** the Canonical Contract section of The Contract Grammar; Contract Schemas reference; P02 Canonical Contract dossier.

## Source-Canonical Contract Map application

The Source-Canonical Contract Map of the source type is the wiring between that source type and the Canonical Contract (DEC-b53011): which observation contract versions supply which of the Canonical Contract's concepts, in which input role, plus any source preference. It restores the wiring role of the Canonical Mapping (canonical contract SOP, CM-INV-001: one per Canonical Contract and source system; CM-INV-002: platform-scoped). The Canonical Mapping as a Business Field to Canonical Field identity mapping stays superseded (DEC-02f5a9). A tier 2 (derived) Canonical Contract has no Source-Canonical Contract Map.

| Runtime application step | Runtime behavior |
|---|---|
| Map resolution | The Evaluator resolves the active Source-Canonical Contract Map version for the Canonical Contract and the source type of the inputs. |
| Input eligibility | Only Source Objects admitted under the observation contract versions the map names are eligible. Their source fields were already translated into concepts at admission, by those observation contract versions. |
| Coverage check | The Evaluator confirms that every concept in `field_selection[]` that the Canonical Contract requires is supplied by an observation contract version the map names. |

The Source-Canonical Contract Map is platform-scoped and names no tenant. It declares no meaning, source field, join or reduction.

**Governing source.** The Source-Canonical Contract Map section of The Contract Grammar; DEC-47c3fb; DEC-b53011; canonical contract SOP, CM-INV-001 and CM-INV-002.

## Resolution rules at runtime

The Canonical Contract's `resolution_rules[]` declare the deterministic reduction when several inputs that the grain composes into one Canonical Object supply the same concept. They bind at canonical evaluation (DEC-49ea38, which reverses DEC-35b34b's R2 for canonical resolution). The same input set under the same Contract version produces the same resolved Canonical payload.

| Resolution semantics | Effect when several inputs supply one concept |
|---|---|
| Aggregation (`sum`, `average`) | The reduction combines numeric inputs into one resolved value. |
| Selection by ordering (`latest`, `earliest`) | The reduction selects one input value by a declared ordering over a concept, such as the greatest admissible date. |
| Selection by input role | The reduction selects one input value by the input role the Source-Canonical Contract Map assigns (for example primary). The Canonical Contract names the role, never a source. |
| Equality assertion (`assert_equal`) | The reduction asserts that all inputs are equal. Disagreement is recorded as an evaluation failure, with Evidence. |
| Conflict policy | When the declared rule does not produce a unique outcome, the concept's declared conflict policy applies. |

A resolution rule reduces the inputs of one Canonical Object only. Aggregation across Canonical Objects belongs to the metric formula, and a count, filter or ratio that defines a metric is never a resolution rule (The Evaluation Boundaries, "Canonical resolution and metric aggregation are different acts").

The Canonical Object payload emitted at the end of evaluation contains exactly one resolved value per concept declared in `field_selection[]`. The payload structurally matches `resolved_schema`.

**Drift.** The served resolver reduces through `join_semantics[].reduce` keyed on source fields and does not read `resolution_rules[]` (bc-core `src/boundary/ccv2-canonical-resolver.service.ts` at `3dcca0de`). Bringing it to this section is the split unit's work (FND-ERR-014).

## Temporal gate and readiness

The Canonical Contract's `temporal_gate` declares when an evaluation act is eligible to proceed. Under the current Foundation contract grammar, this chapter defines the gate by runtime effect rather than by a full operational scheduler schema. Exact field-level realization, where present in the Contract Schemas reference or active ADR refinements, must remain consistent with the Canonical Contract grammar before it is treated as authoritative documentation.

| Gate concern | Runtime effect |
|---|---|
| Evaluation eligibility | The gate determines when an evaluation target may be considered for execution. |
| Readiness conditions | The gate determines what upstream readiness conditions must hold before evaluation proceeds. |
| Input interval | The gate determines which admissible input interval is in scope for the evaluation act. |
| Gated disposition | When the gate is not satisfied, the Run records a terminal gated outcome and no Canonical Object is emitted. |

Subsequent evaluation acts are independent. A gated outcome does not retract previously emitted Canonical Objects, and a later successful evaluation produces a new Canonical Object version.

## Evaluation sequence

Each Canonical Evaluator invocation executes a fixed sequence at the canonical evaluation boundary. The sequence is ordered and non-skippable.

| Step | Action | Governing authority |
|---|---|---|
| 1 | The Evaluator resolves the active Canonical Contract version and, for tier 1, the Source-Canonical Contract Map version for the evaluation target | Canonical Contract; Source-Canonical Contract Map |
| 2 | The Evaluator applies `temporal_gate` and confirms that the evaluation act is eligible to proceed | Canonical Contract |
| 3 | The Evaluator gathers the inputs (Source Objects for tier 1, input Canonical Objects for tier 2) for the resolved grain identity and admissible input interval | Canonical Contract; Source-Canonical Contract Map |
| 4 | The Evaluator applies `field_selection[]`, `resolution_rules[]` and the translation to canonical fields to produce a resolved payload | Canonical Contract |
| 5 | The Evaluator verifies the resolved payload against `resolved_schema` and applies `semantic_rules[]` | Canonical Contract |
| 6 | The Evaluator emits one Canonical Object together with Evidence and per-object Lineage referencing the consumed Source Objects (tier 1) or input Canonical Object versions (tier 2) and the applied governed versions | Object Model (The Object Model); Invariant VI |
| 7 | The Evaluator writes the tenant-scoped Canonical Evaluation Run with applied governed versions, input references, evaluation outcome, and proof references | DEC-771baf; DEC-f02230; Data Model and Schema |

Three consequences follow from this sequence.

1. A record that fails schema conformance or a blocking semantic rule does not produce a Canonical Object.
2. A gated outcome at step 2 prevents emission. The Run records the gated outcome; no Canonical Object is emitted.
3. A successful evaluation produces a new Canonical Object version. Prior Canonical Object versions are not modified or retracted.

## Evidence and Lineage at canonical evaluation

Canonical evaluation emits proof at the same boundary act that produces the Canonical Object. Proof is not deferred.

| Proof artifact | Scope at canonical evaluation | Purpose |
|---|---|---|
| Evidence | Per evaluation act and per rule outcome | Records validation outcome, boundary context, applied versions, and disposition |
| Lineage | Per emitted Canonical Object | Records direct references from the Canonical Object to the consumed Source Objects (tier 1), the applied Canonical Contract version, and the applied Source-Canonical Contract Map version (tier 1) or the input Canonical Object versions (tier 2) |

Run-level operational references may exist for diagnostics or reporting, but they do not replace per-object Lineage for emitted Canonical Objects.

## Canonical Evaluation Run

The Canonical Evaluation Run is the tenant-scoped execution record for one Evaluator invocation at the canonical evaluation boundary. The Run is tenant-scoped under DEC-771baf and is held in the tenant database.

| Property | Value |
|---|---|
| Scope | Tenant |
| Store class | Tenant canonical-run store in the progression-oriented tenant execution layer |
| Initiated by | Evaluator invocation against an evaluation target |
| Records | Canonical Contract version applied, Source-Canonical Contract Map version applied (tier 1), gathered input references, gate outcome, resolution outcome, schema-conformance outcome, semantic-rule outcomes, and references to emitted proof |
| Lifecycle | Queued or running state followed by a terminal outcome state (`emitted`, `gated`, or `failed`) |
| Retention | Append-only operational history |

DEC-771baf governs tenant ownership of execution data. DEC-f02230 and its active tenant-schema amendments govern where tenant execution records live structurally. This chapter therefore defines the Canonical Evaluation Run semantically and operationally; Data Model and Schema defines exact schema and table names.

The Canonical Evaluation Run is an operational record. It is authoritative for run accounting and invocation history. It does not replace Canonical Objects, Evidence, or Lineage as the authoritative outcome of canonical evaluation.

## Chapter boundaries

This chapter has defined the Canonical Evaluator, runtime application of the Canonical Contract and the Source-Canonical Contract Map, deterministic resolution semantics, the temporal-gate runtime effect, the ordered evaluation sequence, per-object proof emission, and the tenant-scoped Canonical Evaluation Run, under the Foundation reading in which canonical evaluation consumes Source Objects (tier 1) or the Canonical Objects of other entities (tier 2) and emits Canonical Objects. It has deferred:

- Metric evaluation and Metric Snapshot emission (Metric Evaluation).
- Tenant-scoped binding records that pair a Canonical Contract with environment-specific configuration (Tenancy and Binding).
- Relational schema details and exact persistent-store names for runtime and tenant execution records (Data Model and Schema).
- API endpoints and administrative workflows for evaluator operations (API Surface).

Subsequent chapters describe how Canonical Object versions participate in metric evaluation and how Evidence and Lineage accumulate as the authoritative proof chain.

## References

- Platform P02 Contract Registry: Canonical Contract dossier
- The Object Model: The Object Model
- the Canonical Contract section of The Contract Grammar: Canonical Contract
- the Supporting schema: Canonical Mapping section of The Contract Grammar: Canonical Mapping
- the Canonical evaluation boundary section of The Evaluation Boundaries: Canonical evaluation boundary
- Admission and Observation: Admission and Observation
- Metric Evaluation: Metric Evaluation
- Tenancy and Binding: Tenancy and Binding
- Data Model and Schema
- API Surface
- DEC-97bb94: N:1 Source Object to Canonical Object cardinality (Decisions)
- DEC-136a23: Canonical Mapping (Decisions)
- DEC-b53011: The canonical contract is the evaluation map in concept terms (Decisions, proposed)
- DEC-49ea38: Canonical resolution binds at canonical evaluation (Decisions, proposed)
- DEC-69b802: Derived canonical contracts exist by design (Decisions, proposed)
- DEC-771baf: Tenant database architecture and run scope (Decisions)
- DEC-f02230: Tenant DB schema organization (Decisions)
- FND-ERR-004: N:1 Source-to-Canonical cardinality (Errata)
- FND-ERR-014: The canonical contract as the evaluation map; resolution rules bind; derived canonical contracts (Errata)
- Contract Schemas reference
- Decisions: ADR Registry
- Errata: Errata Ledger
