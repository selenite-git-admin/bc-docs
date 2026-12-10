---
id: the-evaluation-boundaries
order: 6
title: "The Evaluation Boundaries"
status: drafting
authority: authoritative
depends_on: [the-object-model, the-contract-grammar]
governing_sources:
  - Foundation §2.3 (evaluation boundaries)
  - Foundation §§3-7 (per-boundary specifications)
  - Foundation §8 (evidence and lineage at boundaries)
governing_adrs:
  - DEC-97bb94 (N:1 Source Object to Canonical Object cardinality)
  - DEC-29c324 (N:1 Metric Contract to Canonical Contract cardinality)
  - DEC-02f5a9 (Business Concept Registry — supersedes the BF/BO/CF vocabulary model)
  - DEC-c7762c (Concept grounding of metric groups: the grounding additions — the canonical boundary's refusal before any write)
  - DEC-47c3fb (One universal canonical contract per entity, meaning only; one Source-Canonical Contract Map per source type)
  - DEC-5b01b8 (The Business Concept Registry is a dictionary for authoring only)
  - DEC-afedb9 (Corrections, history, one active version and proof)
  - DEC-b53011 (The canonical contract is the evaluation map in concept terms; the Source-Canonical Contract Map is wiring only)
  - DEC-49ea38 (Canonical resolution binds at canonical evaluation; metric formulas aggregate across Canonical Objects; the boundary rule)
  - DEC-69b802 (Derived canonical contracts exist by design)
  - DEC-cb9d4f (Rulebook vocabulary)
  - DEC-e48fde (Records keep their own identity; admission makes every check; a final result is never recalculated)
  - DEC-e98827 (Each legal entity depends only on its own sources; a metric is proven once; every business record has a legal entity; amends DEC-e48fde; FND-ERR-020)
errata_referenced:
  - FND-ERR-003
  - FND-ERR-004
  - FND-ERR-006
  - FND-ERR-011
  - FND-ERR-012
  - FND-ERR-013
  - FND-ERR-014
  - FND-ERR-015
  - FND-ERR-019
v2_sources:
  - system/foundation/principles/evaluation-boundaries.md
  - system/foundation/principles/execution-model.md §§2-7
diagrams:
  - DG-evaluation-boundaries
---

# The Evaluation Boundaries

## Scope

This chapter defines the four evaluation boundaries at which the platform produces authoritative state. It names each boundary, its governing contract family, its inputs, its produced progression object, and the proof artifacts emitted alongside. It states the rules that apply uniformly at every boundary: once-only evaluation, synchronous proof emission, non-replayability, and the rule that read access does not trigger evaluation. Per-boundary runtime behavior, the Readers and services that perform evaluation, is described in Sources and the Catalog through Action Evaluation.

![The Four Evaluation Boundaries · Admission, Canonical, Metric, and Action. Each boundary applies one or more governed contracts to admitted inputs, emits one progression object class, and emits Evidence and Lineage at the same act.](/docs/assets/diagrams/DG-evaluation-boundaries.svg)

## Boundary inventory

The platform produces authoritative state at exactly four evaluation boundaries. Each boundary produces one class of progression object and emits Evidence and Lineage alongside. No other operation produces authoritative state.

| Boundary | Primary inputs | Progression output | Governed artifacts applied | Proof emitted |
|---|---|---|---|---|
| Admission | Observed external state | Source Object | Source Contract as structural reference; Admission Contract; Observation Contract; where required, the legal-entity binding, the currency, the fiscal calendar assignment and the time zone of the legal entity (DEC-e48fde; DEC-3b5831) | Evidence, Lineage |
| Canonical | One or more Source Objects (tier 1), or Canonical Objects of other entities, under the exact pinned Canonical Contract versions (tier 2, derived) | Canonical Object | Canonical Contract version; for tier 1, the Source-Canonical Contract Map version of the source type (DEC-47c3fb, DEC-b53011, DEC-69b802; FND-ERR-013, FND-ERR-014) | Evidence, Lineage |
| Metric | One or more Canonical Object versions; any governed upstream Metric Snapshot references for secondary evaluation | Metric Snapshot | Metric Contract | Evidence, Lineage |
| Action | One or more Metric Snapshots | Action Object | Intervention Contract | Evidence, Lineage |

The boundary ordering is fixed by Invariant II (the Invariant II. Object ordering is fixed section of The Invariants). No boundary receives input from a later boundary, and no boundary produces output that skips a level.

The `FND-ERR-006` entry records a Foundation inconsistency on boundary count. Foundation `evaluation-boundaries.md` names five boundaries by treating observation preservation as a distinct boundary before admission. Foundation `execution-model.md` the Invariant I. Meaning is evaluated once section of The Invariants names four. This chapter holds the four-boundary reading. Observation of external state is the input to the admission boundary, not a separate authoritative-producing boundary.

## Boundary-independent rules

Six rules apply at every evaluation boundary. They are consequences of the invariants in The Invariants applied to boundary operation.

| Rule | Statement | Invariant source |
|---|---|---|
| Upstream-only input | A boundary act reads only declared upstream state and the governed artifacts permitted for that boundary. | Invariants II and IV |
| Boundary-specific output | A boundary act produces only its own progression object type. It does not emit a later-sequence progression object. | Invariant II |
| Once-only evaluation | A boundary act produces exactly one progression-object version. The same inputs evaluated at a later boundary act produce a new version, not the same version. | Invariant V |
| Synchronous proof emission | Evidence and Lineage are emitted in the same boundary act that produces the progression object. Proof is not written after the fact. | Invariant VI |
| Reads do not trigger evaluation | Reading a progression object, a Source-Canonical Contract Map, or a Contract does not cause a boundary act. Evaluation is explicitly invoked, not implicit in access. | Invariants I and V |
| Non-replayability | A boundary act is not re-executable. Rerunning with the same inputs produces a distinct new object version with its own proof, not a recreation of an earlier object. | Invariant V |

These rules are invariant-grade. A boundary implementation that relaxes any of them is incorrect under the execution model.

### Canonical resolution and metric aggregation are different acts (DEC-49ea38, FND-ERR-014)

> **Canonical resolution and metric aggregation are different acts at different boundaries; neither carries the other's meaning.**

| Act | Boundary | What it reduces | Declared by |
|---|---|---|---|
| Canonical resolution | Canonical evaluation | The inputs that the Canonical Contract declares as combining into one Canonical Object, to one value per concept | The Canonical Contract's `resolution_rules[]` |
| Metric aggregation | Metric evaluation | Many Canonical Objects of a period or group, to one value | The Metric Contract's formula (SUM, AVG, COUNT, COUNT_DISTINCT, MIN, MAX, filters) |

A count, a filter or a ratio that defines a metric is never a canonical resolution rule; a reduction of one Canonical Object's inputs is never left to a metric formula. This is a named rule, not a seventh invariant: it applies Invariant I (meaning is evaluated once) to the canonical and metric boundaries.

## Admission boundary

**Purpose.** The admission boundary admits observed external state into the platform as Source Objects. The admission boundary makes every check on a source record before it emits a Source Object. The checks cover structure, required fields, posted state, code translation, legal entity, the applicable time-zone version, fiscal calendar and local currency. Each check applies where the record kind requires the check. No later boundary judges, filters or drops an admitted source record (DEC-e48fde).

**Contract governance.** Two contract families govern this boundary. The Admission Contract declares validation rules (required fields, nullability, identity semantics, temporal discipline, rejection versus warning policy). The Observation Contract declares field selection from the Source Contract structure to the business vocabulary preserved on the Source Object. Both contracts are resolved by reference; the boundary act does not author contracts.

**Inputs.** Observed external state from a named source system. The Source Contract referenced by the Admission Contract describes the structural shape the observation must satisfy. Where the record kind requires a legal entity, the admission act also reads recorded facts of the tenant. The legal-entity binding ties a **source company**, which is a company as the source identifies it, to a legal entity. Where a source identifies no company and serves one legal entity, the legal-entity binding ties the whole source to that legal entity. Each statement about a source company then applies to the whole source. The other recorded facts are the currency, the fiscal calendar assignment and the time zone of that legal entity. Every legal entity must have a time zone, with no default. The platform must wait until the legal entity has a time zone before reading the entity’s business records.

Each of the four facts has recorded versions that apply from a stated date. A correction is a new version that names the version it corrects. No act overwrites an earlier version.

The Admission Contract declares which source field gives the business date for the record kind. For an accounting posting, it is the posting date. When the field gives a date on its own, admission uses that date as supplied to select all four versions. When the field gives a known instant, admission uses that instant to select the legal-entity binding and time zone. For this selection, a change of the legal entity’s time zone takes effect at midnight on the start date in the earlier zone. Before that instant the earlier zone applies. From that instant the new zone applies. The business date is the date that the applicable zone gives for the known instant. If that date is earlier than the start date of the zone version in force, the start date is the business date. Admission records the date the zone gave and that the start date set the business date (DEC-3b5831, decision 5). A source company’s system of record records its move to another legal entity. Admission resolves each source record’s legal entity through the declared binding of the source company that the record carries. The record’s instant selects that binding (DEC-3b5831, decision 4). BareCount never infers or re-dates a move: if the source system reassigns a company, its records carry what it assigned. Admission uses the resulting business date to select the currency and fiscal calendar versions. Observation time does not select any of these versions. For a record admitted for a starting position (The Governed Selection), the start day selects all four versions. Admission refuses a source record for which a required version is missing.

After a correction to a time-zone version, the platform admits each affected record again from its saved original. The new admission keeps the source time and observation time of the saved record.

**Outputs.** For each admitted observation, the boundary emits one Source Object together with its Evidence and Lineage. Rejected observations emit Evidence recording the rejection reason and do not emit Source Objects.

**Once-only guarantee.** Admitting the same observed state at two different admission acts produces two distinct Source Objects, each with its own observation timestamp and proof. The boundary does not coalesce repeated admissions.

**One source record, observed again (DEC-e48fde).** The **source time** of an observation is the time of the source state that the observation shows. Where the reading proves no such time, the source time is the observation time. Admission records the source time. Admission also records the order of the observations of one source record under one Observation Contract. The order follows the source time, then the order of the admission acts. A canonical evaluation run reads only the latest eligible observation in that order. An older observation that arrives late therefore never counts beside a newer observation. Every admitted observation stays unchanged.

**What a reading proves (DEC-e48fde).** A **reading** is one act of observing a source for the declared scope. The platform records when each reading began and ended. The begin and the end of a reading prove no source state. A source record **exits** when it leaves the declared scope or when the source no longer holds it. A **complete reading** proves the state of the source, for the declared scope, at one source time. The state consists of each source record in scope that the source holds at that source time, with its values. A snapshot of the source proves the state at the source time of the snapshot. A snapshot proves no earlier state and no change between two states. A capture of changes proves each creation, change and exit after a proved state, up to a later source time. The proved state and the captured changes together prove the state at that later source time. Where an earlier observation exists, the absence of the source record from a proved state proves its exit. Every observation of a complete reading shows the source state at that source time. In a complete reading, admission has admitted or refused each source record in scope, or has recorded its exit. A failed or partial reading, or lost access to the source, never proves a complete total. A failed or partial reading, or lost access, also never proves that the source no longer holds a source record.

**The exit of a source record (DEC-e48fde).** An observation can prove an exit. Admission then records the exit, with Evidence, in the order of the observations of that source record. The canonical evaluation run writes an **empty row** for the exit. An empty row replaces the earlier row of the source record and contributes to no total. The kept Source Objects stay unchanged.

**Disallowed behaviors.**
- External state is emitted as a Source Object outside the admission boundary.
- An Admission Contract validates state under a newer version after the original admission act. Admitting a source record again from its preserved payload is a new admission act, which this item does not disallow (DEC-e48fde).
- Rejected observations do not emit Evidence.
- A Source Object is produced without a referenced Admission Contract version and Observation Contract version.
- The platform takes a failed or partial reading as proof of a complete total (DEC-e48fde).
- The platform takes a failed or partial reading as proof that the source no longer holds a source record (DEC-e48fde).

**Governing source.** Foundation; the Admission Contract section of The Contract Grammar and the Observation Contract section of The Contract Grammar.

## Canonical evaluation boundary

**Purpose.** The canonical evaluation boundary produces business-meaningful Canonical Object versions from one or more Source Objects. It resolves semantic state.

**Contract governance.** Two governed artifacts are applied together at a tier 1 evaluation (DEC-47c3fb, DEC-b53011; FND-ERR-013, FND-ERR-014). The Canonical Contract version is the evaluation map, in concept terms: it names an Entity, selects Business Concepts, declares the grain key bound to the entity's identity-bearing concepts, any combination of several source records into one Canonical Object, the resolution rules that reduce them, the translation to canonical fields, the resolved output schema, the semantic rules and the readiness meaning of the temporal gate. The Source-Canonical Contract Map version of the source type is the wiring: which observation contract versions supply which concepts, in which input role. The source tables, the joins between them and the translation of each source field and code into a concept are declared by those observation contract versions, applied at admission. The boundary reads the pinned versions, and never the Business Concept Registry (DEC-5b01b8).

> **DEC-02f5a9.** The Business Concept Registry superseded the Business Object / Business Field / Canonical Field vocabulary model and eliminated the Canonical Mapping identity layer. The Source-Canonical Contract Map is not an identity mapping. The four evaluation boundaries and their once-only semantics are unchanged.

**Inputs.** For a tier 1 Canonical Contract: one or more Source Objects admitted under the observation contract versions that the pinned Source-Canonical Contract Map version names. The Canonical Contract names no Observation Contract or Source Contract. The Source-Canonical Contract Map determines which Source Objects are eligible (DEC-47c3fb, DEC-b53011, FND-ERR-013, FND-ERR-014). Each source record gives its own Canonical Object, unless the Canonical Contract declares a combination over concepts. Canonical evaluation uses the business date, legal entity, currency and fiscal calendar recorded on the Source Object. Admission determines the business date and records the versions of the four tenant facts it used. Canonical evaluation uses those recorded choices. A canonical evaluation act may read N Source Objects (FND-ERR-004; DEC-97bb94's N:1 cardinality stands); the N:1 cardinality supersedes Foundation's earlier linear framing. For a tier 2 (derived) Canonical Contract: the Canonical Objects of other entities, under the exact pinned Canonical Contract versions and fields. A derived Canonical Contract has no Source-Canonical Contract Map. The derived Canonical Contracts form an acyclic graph (DEC-69b802, DEC-e48fde). A derived act stays at this boundary and never reads a Metric Snapshot.

**Cut-off (DEC-e48fde).** The **cut-off** of an evaluation states one source time for each source whose source records the evaluation can include, directly or indirectly. The evaluation takes no observation with a later source time from that source. Each canonical evaluation run names its cut-off as a declared parameter. The run reads the latest eligible observation of each source record up to the cut-off. A source record admitted again keeps the source time of its preserved payload. Any other observation admitted after the run counts as later than the cut-off of the run. The cut-offs of the runs that write rows for one subject stand in one order. The order compares only the sources of that subject. The platform refuses a run whose cut-off is earlier for one of these sources and later for another than that of another such run. The Canonical Object rows that stood at the cut-off of a final result stay readable.

**Outputs.** One Canonical Object version per evaluation act, together with its Evidence and Lineage. A tier 1 Canonical Object records the Canonical Contract version and the Source-Canonical Contract Map version applied; a tier 2 (derived) Canonical Object records the Canonical Contract version and the input Canonical Object versions it read, and no Source-Canonical Contract Map version (DEC-69b802). Canonical Objects are kept in one table per entity; a correcting row names the row it replaces (DEC-afedb9). A row replaces the earlier row of the same source record, even when the business number, legal entity or period changed. The rows of one subject (The Object Model, Canonical Object) stand in order of cut-off, then of evaluation. A later row in that order replaces each earlier row, whichever row the platform evaluated first. Each new row names the row directly before it in that order, if any. The references of the existing rows stay unchanged. Among the rows that a read considers, the order alone decides which row the read returns (DEC-e48fde).

**Once-only guarantee.** A canonical evaluation act produces exactly one Canonical Object version. Subsequent evaluations of the same inputs (for tier 1, the same Source Objects under the same Canonical Contract version and Source-Canonical Contract Map version; for tier 2, the same input Canonical Object versions under the same Canonical Contract version; DEC-69b802) produce new Canonical Object versions, not replacements of the prior version. Multiple Canonical Object versions coexist.

**All or none (DEC-e48fde, FND-ERR-019, amends DEC-c7762c).** A canonical evaluation run writes all of its Canonical Objects or none. A **fault** is an error in a declaration or a failure in the system that prevents a run from finishing. A defect of an admitted source record is never the cause. A run that meets a fault stops, writes no Canonical Object and records the fault as durable Evidence. If the platform cannot write that Evidence, the run halts as an infrastructure failure. No run guesses a value, maps a value to a neighbouring value or stores a value as empty.

**The sign of an amount (DEC-3d5070, RL-17, FND-AMD-001).** Canonical evaluation applies the sign of each amount exactly once. The sign comes from the signs that the pinned Canonical Contract version holds for its canonical values. Only an amount concept declared unsigned magnitude takes that sign. The Canonical Contract declares as signed an amount that the source records with its sign, and that amount keeps its sign. Metric evaluation never applies a sign.

**Disallowed behaviors.**
- A Canonical Object is produced outside this boundary.
- A canonical evaluation run judges, filters or drops an admitted source record (DEC-e48fde).
- A canonical evaluation run leaves some of its Canonical Objects standing after a fault (DEC-e48fde).
- A canonical evaluation run combines source records because a business number repeats, without a declared combination (DEC-e48fde).
- A prior Canonical Object version is re-evaluated under a newer Canonical Contract version. A derived (tier 2) act reads the Canonical Objects of other entities under the pinned Canonical Contract versions. A derived act never reads a prior version of its own Canonical Objects (DEC-69b802, DEC-e48fde).
- A canonical evaluation reads the Business Concept Registry (DEC-5b01b8).
- A canonical evaluation reduces several inputs to one value by anything other than the Canonical Contract's resolution rules, such as a reduction keyed on a source field (DEC-49ea38).
- A canonical resolution rule carries a metric's count, filter or ratio (DEC-49ea38).

- A canonical evaluation act omits Lineage to its input Source Objects (tier 1) or its input Canonical Object versions (tier 2).
- A read of Source Objects or Canonical Objects triggers canonical evaluation.

**Past periods after a correction (DEC-afedb9, FND-ERR-013).** After a Canonical Contract correction, the platform evaluates every past period again under the corrected version. The evaluation reads the kept Source Objects. The platform evaluates a period with a final result at the cut-off of that result (DEC-e48fde). This is a new recorded act with its own Evidence and Lineage, and its rows replace the earlier rows by reference; the earlier rows and their Evidence are unchanged. It is not the act the third disallowed behavior above forbids: its input is Source Objects, not a prior Canonical Object version, and it is never presented as the original evaluation (Invariant V). A tier 2 (derived) Canonical Contract takes a correction only through a new version that pins its exact inputs. The new version fixes a mistake in the Canonical Contract or pins a corrected input. The platform then evaluates the past periods of the derived entity again, in the order of the derived graph. This evaluation reads the Canonical Objects of the pinned versions. This evaluation never reads a prior version of its own Canonical Objects, so it is not a replay (DEC-69b802, DEC-e48fde).

**Governing source.** Foundation; the Canonical Contract and Source-Canonical Contract Map sections of The Contract Grammar; DEC-47c3fb; FND-ERR-013.

## Metric evaluation boundary

**Purpose.** The metric evaluation boundary produces a Metric Snapshot from one or more Canonical Object versions. It computes a numeric assertion over canonical state.

**Contract governance.** The Metric Contract governs the boundary. The Metric Contract version declares the Canonical Contract versions it pins, with their fields, for its inputs, filters, dimensions and grain. It also declares the formula, the grain alignment, the temporal gate, the thresholds, and the unit semantics. It names no Business Concept (DEC-485cd0). The Canonical Contract version a run reads is the one the Metric Contract version pins. The metric's proof names the same version. The run records it in Lineage (DEC-afedb9, DEC-485cd0).

**Inputs.** One or more Canonical Object versions, produced under the Canonical Contract versions the Metric Contract version pins. Its proof names those versions (DEC-afedb9 rule 8, as amended by DEC-485cd0). Where a governed secondary metric chain is declared, the boundary may also read one or more input Metric Snapshot versions explicitly referenced by that chain. A metric evaluation act may read N Canonical Object versions across N Canonical Contracts (FND-ERR-003, DEC-29c324).

**Outputs.** One Metric Snapshot per evaluation act, together with its Evidence and Lineage. The snapshot records the Metric Contract version, the specific Canonical Object versions referenced, and the resolved numeric value.

**Once-only guarantee.** A metric evaluation act produces exactly one Metric Snapshot. The same Canonical Object inputs evaluated at a later metric evaluation act produce a new Metric Snapshot, not the same snapshot. Secondary Metric Snapshots (those whose Lineage references other Metric Snapshots) are each a distinct evaluation act; traversal of the secondary chain reads preserved Lineage and does not trigger re-evaluation of any snapshot.

**Complete or withheld (DEC-e48fde).** A **total** covers every value of a metric for one period and one legal entity. A value by a further dimension is part of the total. To **withhold** a total is to report no value for that period and legal entity. A source **can feed** a total when its declared scope and its legal-entity bindings allow the total to depend on its source records. A source can also feed each total that one of its source records can still withhold. Metric evaluation withholds a total in each of these cases:
- A canonical evaluation run that can write a Canonical Object for the total stopped. No later completed run covers the scope of that run up to its cut-off.
- The total can include a source record that admission refused, or that the platform must admit again. The observation falls within the cut-off, and the source record has no usable Canonical Object.
- The total can include events before the cut-off that the declared scope or the readings do not cover. An uncovered part of a period is never a zero.
- The Canonical Objects that the metric reads do not account for an observation or input row within the cut-off on which the total can depend.

A source record with an unknown period or an unknown legal entity can belong to each possible total. A source record to admit again can belong to its earlier total and to its corrected total. A **usable Canonical Object** of a source record meets each of these conditions:
- The Canonical Object comes from the refused or affected observation, or from a later observation of the same source record.
- After a correction of the setup, the Canonical Object comes from an admission under the corrected setup.
- The Canonical Object stands under the pinned Canonical Contract version that the proof of the metric names. The Source-Canonical Contract Map version of the Canonical Object is active and proven.

After an exit, a source record that counted causes no withheld total once its empty row stands. After an exit, a source record that never counted causes no withheld total.

**What a result claims (DEC-e48fde).** A **result** is a Metric Snapshot for one period. Each result names its cut-off and the readings on which the result rests. A result claims no more than those readings prove. A creation, change or exit after the cut-off is outside the claim.

**Open, final and corrected results (DEC-e48fde).** Each period has its own result. A result is open until a **closing evaluation** makes the result final. The tenant declares when a period may close. A closing evaluation requires an ended period, a total that is not withheld, and a complete reading of each source that can feed the total. The source time of each reading is after the last day of the period that the source covers. That source time is also no earlier than the tenant declaration allows. The cut-off of the closing evaluation states, for each of these sources, the source time of that complete reading. The cut-off, the proof and the claim therefore refer to the same source state. Without a complete reading of each of these sources, the result stays open.
- **Open result.** A later Metric Snapshot may replace an earlier Metric Snapshot. Late source records and source changes count.
- **Final result.** The platform never recalculates a final result. No later source change, refusal or tenant declaration changes a final result. When a later source change touches a final result, the platform records a **remark**. A remark names the final result and the source change, and changes neither.
- **Corrected result.** Only a recorded mistake leads to a corrected result. A corrected result is also final. A **recorded mistake** is a recorded error in a contract of any kind, in the software or in one of four tenant facts. The four tenant facts are the legal-entity binding, the currency of a legal entity, the fiscal calendar assignment and the legal entity’s time zone. A time-zone correction requires a separate corrected result for each affected final result. The correction uses the original cut-off and keeps the original result unchanged and readable. The corrected result names the reason and the date of the correction. A corrected result uses the corrected setup and the cut-off of the result that it corrects. No later source change therefore enters a corrected result.

A newer Metric Snapshot **replaces** an earlier Metric Snapshot by naming the earlier Metric Snapshot as replaced. A read returns the Metric Snapshot that no other Metric Snapshot replaces. The earlier Metric Snapshot, its Evidence and its Lineage stay unchanged and readable.

**Disallowed behaviors.**
- A Metric Snapshot value is produced by read-time query rather than boundary evaluation.
- A metric evaluation reports an incomplete total as complete (DEC-e48fde).
- A metric evaluation reads a Canonical Contract version other than the one its proof names (DEC-afedb9).
- A Metric Snapshot is rewritten to correct a value.
- A Metric Snapshot replaces a final result without naming a recorded mistake (DEC-e48fde).
- A final result claims a source state that its readings do not prove (DEC-e48fde).
- A metric evaluation act references raw Source Objects.
- A metric evaluation act omits Lineage to its input Canonical Object versions.

**Governing source.** Foundation; the Metric Contract section of The Contract Grammar.

## Action evaluation boundary

**Purpose.** The action evaluation boundary produces an Action Object bound to one or more Metric Snapshots. It records declared intent, applies outcome resolution rules against the referenced snapshots, and resolves closure.

**Contract governance.** The Intervention Contract governs the boundary. The Intervention Contract declares activation mode, trigger conditions against one or more Metric Snapshots, assignee pool, closure window, and the evaluation model that resolves outcome against preserved snapshots.

**Inputs.** One or more Metric Snapshots that satisfy the trigger conditions of the Intervention Contract.

**Outputs.** One Action Object per action-creation act, together with its Evidence and Lineage. The Action Object records the Intervention Contract version, the specific Metric Snapshot versions referenced at creation time, and the declared intent. If the governing contract defines a later outcome-resolution act, that act emits additional Evidence and Lineage against the preserved Action Object and referenced Metric Snapshots.

**Once-only guarantee.** An action-creation act produces exactly one Action Object. The references to Metric Snapshots are fixed at creation time and are not rebound. Any governed outcome-resolution act compares preserved referenced snapshots under the governing Intervention Contract. It does not re-enter metric evaluation and it does not rebind the Action Object to newer snapshot state.

**Disallowed behaviors.**
- An Action Object is rebound to newer Metric Snapshots after creation.
- An outcome is reassigned by reading updated metric state.
- An operational workflow outside the platform modifies the Action Object.
- An Action Object permits open-ended non-closure with no terminal state declared.

**Governing source.** Foundation; the Intervention Contract section of The Contract Grammar.

## Proof emission at every boundary

Evidence and Lineage are emitted at every progression-producing boundary act. Their emission is part of the same act that produces the progression object. Proof emission is not a deferred or compensating operation.

Some governed acts emit proof without producing a new progression object. Rejected admissions emit Evidence for the failed admission act. A governed action outcome-resolution act may emit additional Evidence and Lineage against a preserved Action Object. These acts do not change the four-boundary inventory and they do not introduce new progression object types.

| Proof artifact | What it records | Emitted at |
|---|---|---|
| Evidence Object | Evaluation type, inputs, outputs, evaluation context, outcome, timestamp | Every progression-producing boundary act; rejected admissions; any governed action outcome-resolution act |
| Lineage Object | Direct reference relationships between the produced progression object and its input progression objects, and between the produced progression object and the contract versions applied | Every progression-producing boundary act; any additional governed act that establishes a new explicit reference relationship |

Retention of Evidence and Lineage is a policy concern governed at the storage layer. Retention does not change the execution-model status of a boundary act. If no Evidence exists on the authoritative evidence chain for a boundary act, the platform does not treat that boundary act as authoritatively proved for audit (Invariant VI).

The proof chain is described in full in Evidence and Lineage.

## Read access does not trigger evaluation

Evaluation is an explicit act performed at a named boundary with a governed contract. Reading a progression object, a Source-Canonical Contract Map, a Contract, or any other platform artifact does not cause a boundary act.

Four consequences follow.

| Operation | Triggers evaluation | Notes |
|---|---|---|
| A consumer reads a Canonical Object version | No | The Canonical Object is returned as preserved state. The canonical evaluation boundary is not re-entered. |
| A dashboard queries a Metric Snapshot | No | The snapshot is returned as preserved state. The metric evaluation boundary is not re-entered. |
| A surface layer computes a value from Canonical Objects | No (and the surface layer must not produce a Metric Snapshot) | Metric values are produced only at the metric evaluation boundary. Computation at the surface produces display values, not authoritative state. |
| An operational workflow executes against an Action Object | No | Workflow execution consumes the preserved Action Object. It does not create, rebind, or modify authoritative action state. |

A platform implementation that allows a read to trigger a boundary act is incorrect under the execution model. An implementation that allows a surface-layer computation to produce a Metric Snapshot or a Canonical Object is incorrect under Invariant II (object ordering) because the object bypasses its governing boundary.

## Chapter boundaries

This chapter has defined the four evaluation boundaries, the contract families that govern each, the rules that apply uniformly at every boundary, the proof emission rules, and the read-access rule. It has deferred:

- Runtime components that perform each evaluation (Sources and the Catalog through Action Evaluation).
- Evidence and Lineage service implementation (Evidence and Lineage).
- Chain completeness across all four boundaries (Chain Completeness and Verdict).
- Database-level storage and indexing of progression objects and proof artifacts (Data Model and Schema).

## References

- Foundation: Evaluation boundaries (authoritative count reconciled in §5.1)
- Foundation: Admission boundary specification
- Foundation: Canonical evaluation boundary specification
- Foundation: Metric evaluation boundary specification
- Foundation: Action evaluation boundary specification
- Foundation: Evidence and Lineage emission at boundaries
- DEC-97bb94: N:1 Source Object to Canonical Object (Decisions)
- DEC-29c324: N:1 Metric Contract to Canonical Contract (Decisions)
- DEC-02f5a9: Business Concept Registry — supersedes the BF/BO/CF vocabulary model (Decisions)
- FND-ERR-003: N:1 Metric cardinality (Errata)
- FND-ERR-004: N:1 Canonical cardinality (Errata)
- FND-ERR-006: Boundary count reconciliation, four not five (Errata)
- FND-ERR-011: Metric groups lack the grounding additions; an unmapped code is stored as empty (Errata)
- FND-ERR-012: Groups pin canonical contract versions; values are checked against the registry (Errata)
- FND-ERR-013: The canonical contract, its Source-Canonical Contract Map, corrections and proof (Errata)
- DEC-c7762c: Concept grounding of metric groups: the grounding additions (Decisions)
- DEC-b53011: The canonical contract is the evaluation map in concept terms (Decisions)
- DEC-49ea38: Canonical resolution binds at canonical evaluation; the boundary rule (Decisions)
- DEC-69b802: Derived canonical contracts exist by design (Decisions)
- DEC-cb9d4f: Rulebook vocabulary (Decisions)
- FND-ERR-014: The canonical contract as the evaluation map; resolution rules bind; derived canonical contracts (Errata)
- FND-ERR-015: Foundation's vocabulary (Errata)
- DEC-e48fde: Record identity, admission checks, derived pins and final results (Decisions)
- FND-ERR-019: Foundation on record identity, admission checks, derived pins and final results (Errata)
- The Invariants: The Invariants (Invariants I, II, V, VI referenced here)
- The Object Model: The Object Model (describes the progression objects produced at each boundary)
- The Contract Grammar: The Contract Grammar (describes the contracts that govern each boundary)
- Admission and Observation: Admission and Observation
- Canonical Evaluation: Canonical Evaluation
- Metric Evaluation: Metric Runtime
- Action Evaluation: Intervention and Action
- Evidence and Lineage: Evidence and Lineage
- Chain Completeness and Verdict
- Contract Schemas reference
- Decisions: ADR Registry
- Errata: Errata Ledger
