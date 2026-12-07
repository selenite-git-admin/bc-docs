---
id: FND-ERR-019
title: "Foundation lets the canonical grain merge source records, checks values at canonical evaluation, pins derived inputs by entity only, and does not say when a result is final"
status: closed
authority: authoritative
affected: The Invariants (I, V, VI); The Object Model (Source Object, Canonical Object, Metric Snapshot, Evidence Object); The Evaluation Boundaries (admission, canonical, metric); The Contract Grammar (Admission, Observation and Canonical Contract, Source-Canonical Contract Map, versioning, tenancy, grounding additions); The Governed Selection (starting position, knowledge time)
temporary_governance:
  - DEC-e48fde (decided 2026-12-07, grant 858)
target_resolution: applied; the five chapters take the replacement texts in the landing of DEC-e48fde, under the owner's own grant (desk request 858), and this erratum closes then
opened: 2026-12-07
---

# FND-ERR-019 — Foundation on record identity, admission checks, derived pins and final results

*Filed by the Chief (unit SES-b8164e), 2026-12-07, and closed in the same landing, under the owner's grant on the bc-exchange desk: request 858, grant id `2026-12-07T06-44-14-425Z-37d3f727`, text sha256 `37d3f72756825882e523c614a59a2e73edcd0ef2d862d8efd4f86a55cf820ded`. FND-ERR-019 is the next free number after FND-ERR-018, checked against the files on bc-docs main `c67de943` and every open pull request branch on 2026-12-07. Draft: barecount-devhub `463e9fe76383a6e03fd7040fb854b93a4c32a2e9`, `artifacts/chief/foundation-amend-2026-12-07/ADR-DRAFT.md`.*

## Contradiction summary

The exact current and replacement text of every passage is under "Current and replacement texts" below, by the edit ids in the last column.

| # | Statement | What it says today | What replaces it | Edits |
|---|---|---|---|---|
| 1 | Contract Grammar, `grain[]` | "and therefore how N inputs compose into one Canonical Object" | A repeated canonical grain value never merges source records. Only a declared combination merges source records. | G-7, G-11, G-16, G-31, G-32, G-34, B-3, B-11, B-12, B-14, I-2, O-5 |
| 2 | Object Model, Source Object identity | "source business keys" | The Connection, the source object type, the source record key and its governed key domain. | O-2, G-1, B-8 |
| 3 | Contract Grammar, "One answer per key" | "per business identity and period, the one row that no other row replaces" | Per source record, declared combination or derived canonical grain, within the pinned versions. | G-19 |
| 4 | Contract Grammar, registry table | "the legal-entity key form" is carried by the canonical contract version | Admission records the legal entity, its currency and its fiscal calendar, by posting date. | G-17, G-2, B-1, B-6, O-1, I-1 |
| 5 | Evaluation Boundaries, "Refusal before any write" | "refuses the whole run" for one unmapped code or disallowed value | Admission refuses the source record. The activation compares the allowed values. The run writes all or none. | B-4, B-16, B-17, G-28, G-30 |
| 6 | Contract Grammar, governed values | "The binding maps a source literal to a governed value at the canonical boundary", and values from "the active rows of its master" | Admission applies the map. Each contract version pins its exact value set. | G-26, G-27, G-6, G-28 |
| 7 | Evaluation Boundaries and Contract Grammar, tier 2 | derived inputs are pinned "never by Canonical Contract version" | Pinned by exact canonical contract version and field. | B-2, B-13, B-18, G-10 |
| 8 | Three chapters, past periods of a derived entity | "from the current input Canonical Objects" | From the pinned input versions, under a new derived version. A corrected input is a third reason for a new version. | I-5, B-20, G-23, G-14, G-12, G-13, G-20, G-21, G-25 |
| 9 | Evaluation Boundaries, metric boundary | "an admitted record in scope has a standing canonical refusal" | A total is complete, or metric evaluation withholds the total. | B-21, B-26, G-37, I-7, O-7 |
| 10 | Object Model, Metric Snapshot lifecycle | Snapshots are never "replaced" | Nothing alters a Metric Snapshot. A newer Metric Snapshot may name the earlier Metric Snapshot as replaced, within stated limits. | O-9, O-10, G-38, G-39, B-26, B-27, S-2 |
| 11 | The five chapters | Silent on when a result is final, and on what a result knows | Open, final and corrected results, the source time, the cut-off and what a reading proves. | B-26, B-28, B-30, B-10, B-19, S-1, S-3 |
| 12 | Contract Grammar, row selection | `source_filter` is the only source slice | A tenant declaration may also limit the declared scope. | G-24, G-40, G-41 |
| 13 | Governed Selection, states at P | Silent on what came before the first record read | A confirmed starting position. | S-4 |
| 14 | Evaluation Boundaries, admission | "validates state under a newer version after the original admission act" is disallowed, with no word on a new act | Admitting a source record again from its preserved payload is a new act. | B-31, I-6 |

## Implementation behavior

The platform does not follow the new text yet. At bc-core `2e1962ee` the canonical resolver groups rows by identity values, sets the legal entity and selects the fiscal calendar. The resolver also refuses untranslated codes and commits each Canonical Object alone. Admission makes none of those checks. CONSEQUENCES.md lists the places.

## Temporary governance

DEC-e48fde governs. The five chapters now carry the replacement texts. A change that departs from the text in force carries a Foundation-gate override (DEC-79b62f item 5).

## Resolution state

Closed. DEC-e48fde was decided under desk request 858 (grant `2026-12-07T06-44-14-425Z-37d3f727`), and the same landing replaces the passages below in the five chapters with the replacement texts. The platform does not yet follow the new text. No rule changes in this landing.

## Current and replacement texts

Each edit is copied from FOUNDATION-EDITS.md of the draft. Registration edits (frontmatter and references) are not copied.

### I-1. Invariant I, Behavior

**Place:** line 60. **Serves principle:** 2.

**Current text:**

```text
No other operation produces, modifies, or reinterprets meaning.
```

**Replacement text:**

```text
No other operation produces, modifies, or reinterprets meaning. Admission records the legal entity, its currency and its fiscal calendar for a source record. All three stand as recorded references, not as meaning (DEC-e48fde).
```

### I-2. Invariant I, Cardinality

**Place:** line 64. **Serves principle:** 1.

**Current text:**

```text
N Source Objects may feed one Canonical Object evaluation (FND-ERR-004, DEC-97bb94).
```

**Replacement text:**

```text
N Source Objects may feed one Canonical Object evaluation (FND-ERR-004, DEC-97bb94). Each source record keeps its own identity. Source records combine only where the pinned Canonical Contract version declares the combination (DEC-e48fde).
```

### I-5. Invariant V, "A correction is not a replay" (tier 2)

**Place:** line 151. **Serves principle:** 5.

**Current text:**

```text
For a tier 2 (derived) Canonical Contract, past periods are evaluated again from the current input Canonical Objects (per period, the latest rows no later row replaces), in the order of the derived graph and after the inputs' own re-evaluation, both after its own correction and after a correction of any input it reads directly or through others; that act reads other entities' Canonical Objects, never a prior version of its own, so it is not a replay either (DEC-69b802).
```

**Replacement text:**

```text
A tier 2 (derived) Canonical Contract takes a correction only through a new version that pins its exact inputs. The new version fixes a mistake in the Canonical Contract or pins a corrected input. The platform then evaluates the past periods of the derived entity again, in the order of the derived graph. This evaluation reads the Canonical Objects of the pinned versions. This evaluation never reads a prior version of its own Canonical Objects, so it is not a replay (DEC-69b802, DEC-e48fde).
```

### I-6. Invariant V, new paragraph after "A correction is not a replay"

**Place:** line 151. **Serves principles:** 2, 6.

**Current text:**

```text
Audit of the past still reads preserved state.
```

**Replacement text:**

```text
Audit of the past still reads preserved state.

**Admitting again is not a replay (DEC-e48fde, FND-ERR-019).** An admission act uses a **setup**. The setup consists of the pinned contract versions of each kind, the recorded facts of the tenant that the act reads, and the admission software. After a correction of the setup, the platform admits each affected source record again from its **preserved payload**. The preserved payload is the payload that the earlier Source Object preserves. The new admission is a distinct act, with its own Source Object, Evidence and Lineage. The new Source Object keeps the observation time and the source time of the preserved payload, and names the earlier Source Object. The earlier Source Object stays unchanged. The new admission act serves the corrected setup, never an audit of the past.
```

### I-7. Invariant VI, Consequence (second paragraph)

**Place:** line 163. **Serves principle:** 4.

**Current text:**

```text
Both are descriptive records of what the platform did, not operational inputs to what the platform is doing.
```

**Replacement text:**

```text
Both are descriptive records of what the platform did, not operational inputs to what the platform is doing. One bounded use exists. Metric evaluation withholds a total while a refusal or a fault stands (The Evaluation Boundaries). This use never changes a value (DEC-e48fde).
```

### B-1. Boundary inventory, Admission row

**Place:** line 54. **Serves principles:** 2, 8.

**Current text:**

```text
| Source Contract as structural reference; Admission Contract; Observation Contract | Evidence, Lineage |
```

**Replacement text:**

```text
| Source Contract as structural reference; Admission Contract; Observation Contract; where required, the legal-entity binding, the currency and the fiscal calendar assignment of the legal entity (DEC-e48fde) | Evidence, Lineage |
```

### B-2. Boundary inventory, Canonical row

**Place:** line 55. **Serves principle:** 5.

**Current text:**

```text
or Canonical Objects of other entities (tier 2, derived) |
```

**Replacement text:**

```text
or Canonical Objects of other entities, under the exact pinned Canonical Contract versions (tier 2, derived) |
```

### B-3. Canonical resolution and metric aggregation, table

**Place:** line 84. **Serves principle:** 1.

**Current text:**

```text
The inputs that the grain composes into one Canonical Object, to one value per concept
```

**Replacement text:**

```text
The inputs that the Canonical Contract declares as combining into one Canonical Object, to one value per concept
```

### B-4. Admission boundary, Purpose

**Place:** line 91. **Serves principle:** 2.

**Current text:**

```text
It applies structural validation and field selection before any authoritative Source Object is emitted.
```

**Replacement text:**

```text
The admission boundary makes every check on a source record before it emits a Source Object. The checks cover structure, required fields, posted state, code translation, legal entity, fiscal calendar and local currency. Each check applies where the record kind requires the check. No later boundary judges, filters or drops an admitted source record (DEC-e48fde).
```

### B-6. Admission boundary, Inputs

**Place:** line 95. **Serves principles:** 2, 8.

**Current text:**

```text
The Source Contract referenced by the Admission Contract describes the structural shape the observation must satisfy.
```

**Replacement text:**

```text
The Source Contract referenced by the Admission Contract describes the structural shape the observation must satisfy. Where the record kind requires a legal entity, the admission act also reads recorded facts of the tenant. The legal-entity binding ties a **source company**, which is a company as the source identifies it, to a legal entity. The other recorded facts are the currency and the fiscal calendar assignment of that legal entity. Each of these three facts has its own recorded versions, and each version applies from a stated date. A correction is a new version that names the version it corrects. No act overwrites an earlier version. The posting date of the source record selects the three versions, never the observation time. For a source record admitted for a starting position (The Governed Selection), the start day selects the three versions. Admission refuses a source record for which no legal-entity binding, no currency or no fiscal calendar assignment applies (DEC-e48fde).
```

### B-8. Admission boundary, Once-only guarantee

**Place:** line 99. **Serves principle:** 1.

**Current text:**

```text
The boundary does not coalesce repeated admissions.
```

**Replacement text:**

```text
The boundary does not coalesce repeated admissions.

**One source record, observed again (DEC-e48fde).** The **source time** of an observation is the time of the source state that the observation shows. Where the reading proves no such time, the source time is the observation time. Admission records the source time. Admission also records the order of the observations of one source record under one Observation Contract. The order follows the source time, then the order of the admission acts. A canonical evaluation run reads only the latest eligible observation in that order. An older observation that arrives late therefore never counts beside a newer observation. Every admitted observation stays unchanged.
```

### B-30. Admission boundary, new paragraphs after edit B-8

**Place:** the new text of edit B-8. **Serves principles:** 1, 7.

**Current text:**

```text
Every admitted observation stays unchanged.
```

**Replacement text:**

```text
Every admitted observation stays unchanged.

**What a reading proves (DEC-e48fde).** A **reading** is one act of observing a source for the declared scope. The platform records when each reading began and ended. The begin and the end of a reading prove no source state. A source record **exits** when it leaves the declared scope or when the source no longer holds it. A **complete reading** proves the state of the source, for the declared scope, at one source time. The state consists of each source record in scope that the source holds at that source time, with its values. A snapshot of the source proves the state at the source time of the snapshot. A snapshot proves no earlier state and no change between two states. A capture of changes proves each creation, change and exit after a proved state, up to a later source time. The proved state and the captured changes together prove the state at that later source time. Where an earlier observation exists, the absence of the source record from a proved state proves its exit. Every observation of a complete reading shows the source state at that source time. In a complete reading, admission has admitted or refused each source record in scope, or has recorded its exit. A failed or partial reading, or lost access to the source, never proves a complete total. A failed or partial reading, or lost access, also never proves that the source no longer holds a source record.

**The exit of a source record (DEC-e48fde).** An observation can prove an exit. Admission then records the exit, with Evidence, in the order of the observations of that source record. The canonical evaluation run writes an **empty row** for the exit. An empty row replaces the earlier row of the source record and contributes to no total. The kept Source Objects stay unchanged.
```

### B-31. Admission boundary, Disallowed behaviors (second item)

**Place:** line 103. **Serves principle:** 2.

**Current text:**

```text
- An Admission Contract validates state under a newer version after the original admission act.
```

**Replacement text:**

```text
- An Admission Contract validates state under a newer version after the original admission act. Admitting a source record again from its preserved payload is a new admission act, which this item does not disallow (DEC-e48fde).
```

### B-10. Admission boundary, Disallowed behaviors (added item)

**Place:** line 105. **Serves principle:** 7.

**Current text:**

```text
- A Source Object is produced without a referenced Admission Contract version and Observation Contract version.
```

**Replacement text:**

```text
- A Source Object is produced without a referenced Admission Contract version and Observation Contract version.
- The platform takes a failed or partial reading as proof of a complete total (DEC-e48fde).
- The platform takes a failed or partial reading as proof that the source no longer holds a source record (DEC-e48fde).
```

### B-11. Canonical evaluation boundary, Contract governance

**Place:** line 113. **Serves principle:** 1.

**Current text:**

```text
identity-bearing concepts (and with it how N inputs compose into one Canonical Object), the resolution rules that reduce them,
```

**Replacement text:**

```text
identity-bearing concepts, any combination of several source records into one Canonical Object, the resolution rules that reduce them,
```

### B-12. Canonical evaluation boundary, Inputs (tier 1)

**Place:** line 117. **Serves principles:** 1, 2.

**Current text:**

```text
The Canonical Contract names no observation or source contract; the Source-Canonical Contract Map determines which Source Objects are eligible, and the grain composes them, over concepts (DEC-47c3fb, DEC-b53011; FND-ERR-013, FND-ERR-014).
```

**Replacement text:**

```text
The Canonical Contract names no Observation Contract or Source Contract. The Source-Canonical Contract Map determines which Source Objects are eligible (DEC-47c3fb, DEC-b53011, FND-ERR-013, FND-ERR-014). Each source record gives its own Canonical Object, unless the Canonical Contract declares a combination over concepts. The canonical evaluation run uses the legal entity, the currency and the fiscal calendar that the Source Object records. The run selects none of the three (DEC-e48fde).
```

### B-13. Canonical evaluation boundary, Inputs (tier 2)

**Place:** line 117. **Serves principle:** 5.

**Current text:**

```text
the Canonical Objects of other entities, pinned by entity and concept version, never by Canonical Contract version; it has no Source-Canonical Contract Map; the derived Canonical Contracts form an acyclic graph, and a correction of an input cascades to them (DEC-69b802).
```

**Replacement text:**

```text
the Canonical Objects of other entities, under the exact pinned Canonical Contract versions and fields. A derived Canonical Contract has no Source-Canonical Contract Map. The derived Canonical Contracts form an acyclic graph (DEC-69b802, DEC-e48fde).
```

### B-28. Canonical evaluation boundary, new paragraph before "Outputs"

**Place:** line 117. **Serves principles:** 6, 7.

**Current text:**

```text
A derived act stays at this boundary and never reads a Metric Snapshot.
```

**Replacement text:**

```text
A derived act stays at this boundary and never reads a Metric Snapshot.

**Cut-off (DEC-e48fde).** The **cut-off** of an evaluation states one source time for each source. The evaluation takes no observation with a later source time from that source. Each canonical evaluation run names its cut-off as a declared parameter. The run reads the latest eligible observation of each source record up to the cut-off. A source record admitted again keeps the source time of its preserved payload. Any other observation admitted after the run counts as later than the cut-off of the run. The cut-offs of the runs of one entity stand in one order. The platform refuses a run whose cut-off is earlier for one source and later for another source than the cut-off of another run. The Canonical Object rows that stood at the cut-off of a final result stay readable.
```

### B-14. Canonical evaluation boundary, Outputs

**Place:** line 119. **Serves principles:** 1, 6.

**Current text:**

```text
Canonical Objects are kept in one table per entity; a correcting row names the row it replaces (DEC-afedb9).
```

**Replacement text:**

```text
Canonical Objects are kept in one table per entity; a correcting row names the row it replaces (DEC-afedb9). A row replaces the earlier row of the same source record, even when the business number, legal entity or period changed. The rows of one subject (The Object Model, Canonical Object) stand in order of cut-off, then of evaluation. A later row in that order replaces each earlier row (DEC-e48fde).
```

### B-16. Canonical evaluation boundary, "Refusal before any write" (whole paragraph)

**Place:** line 123. **Serves principle:** 3.

**Current text:**

```text
**Refusal before any write (DEC-c7762c, FND-ERR-011, FND-ERR-012).** Before a canonical evaluation run writes any Canonical Object, it checks every admitted record of the run: a present source code that the pinned observation contract's code lookup does not map under `reject`, or a value that is not among the allowed values the pinned Canonical Contract version declares, refuses the whole run. The refusal writes durable failure Evidence naming the canonical contract version, the admission, the field and the value; if that Evidence cannot be written, the run halts as an infrastructure failure. No Canonical Object is written by a refused run, and no value is guessed, mapped to a neighbour or stored as empty. The population is whole or absent: a successor observation contract that maps the code lets a new run write everything.
```

**Replacement text:**

```text
**All or none (DEC-e48fde, FND-ERR-019, amends DEC-c7762c).** A canonical evaluation run writes all of its Canonical Objects or none. A **fault** is an error in a declaration or a failure in the system that prevents a run from finishing. A defect of an admitted source record is never the cause. A run that meets a fault stops, writes no Canonical Object and records the fault as durable Evidence. If the platform cannot write that Evidence, the run halts as an infrastructure failure. No run guesses a value, maps a value to a neighbouring value or stores a value as empty.
```

### B-17. Canonical evaluation boundary, Disallowed behaviors (second item)

**Place:** line 127. **Serves principles:** 1, 2, 3.

**Current text:**

```text
- A canonical evaluation run writes a Canonical Object while an admitted record of the run carries a code its governed set does not hold (DEC-c7762c).
```

**Replacement text:**

```text
- A canonical evaluation run judges, filters or drops an admitted source record (DEC-e48fde).
- A canonical evaluation run leaves some of its Canonical Objects standing after a fault (DEC-e48fde).
- A canonical evaluation run combines source records because a business number repeats, without a declared combination (DEC-e48fde).
```

### B-18. Canonical evaluation boundary, Disallowed behaviors (derived act)

**Place:** line 128. **Serves principle:** 5.

**Current text:**

```text
A derived (tier 2) act reads the current Canonical Objects of other entities as its inputs, never a prior version of its own Canonical Objects (DEC-69b802).
```

**Replacement text:**

```text
A derived (tier 2) act reads the Canonical Objects of other entities under the pinned Canonical Contract versions. A derived act never reads a prior version of its own Canonical Objects (DEC-69b802, DEC-e48fde).
```

### B-19. Past periods after a correction (first sentence)

**Place:** line 136. **Serves principle:** 6.

**Current text:**

```text
After a Canonical Contract correction, every past period is evaluated again from the kept Source Objects under the corrected version.
```

**Replacement text:**

```text
After a Canonical Contract correction, the platform evaluates every past period again under the corrected version. The evaluation reads the kept Source Objects. The platform evaluates a period with a final result at the cut-off of that result (DEC-e48fde).
```

### B-20. Past periods after a correction (tier 2 sentence)

**Place:** line 136. **Serves principle:** 5.

**Current text:**

```text
For a tier 2 (derived) Canonical Contract, past periods are evaluated again from the current input Canonical Objects (per period, the latest rows no later row replaces), in the order of the derived graph and after the inputs' own re-evaluation, both after its own correction and after a correction of any input it reads directly or through others; that act reads other entities' Canonical Objects, never a prior version of its own, so it is not a replay either (DEC-69b802).
```

**Replacement text:**

```text
A tier 2 (derived) Canonical Contract takes a correction only through a new version that pins its exact inputs. The new version fixes a mistake in the Canonical Contract or pins a corrected input. The platform then evaluates the past periods of the derived entity again, in the order of the derived graph. This evaluation reads the Canonical Objects of the pinned versions. This evaluation never reads a prior version of its own Canonical Objects, so it is not a replay (DEC-69b802, DEC-e48fde).
```

### B-26. Metric evaluation boundary, new paragraphs after "Once-only guarantee"

**Place:** line 150. **Serves principles:** 4, 6, 7, 8.

**Current text:**

```text
traversal of the secondary chain reads preserved Lineage and does not trigger re-evaluation of any snapshot.
```

**Replacement text:**

```text
traversal of the secondary chain reads preserved Lineage and does not trigger re-evaluation of any snapshot.

**Complete or withheld (DEC-e48fde).** A **total** covers every value of a metric for one period and one legal entity. A value by a further dimension is part of the total. To **withhold** a total is to report no value for that period and legal entity. Metric evaluation withholds a total in each of these cases:
- A canonical evaluation run of the period stopped, and no later run of the period has completed.
- The total can include a source record that admission refused, or that the platform must admit again. The observation falls within the cut-off, and the source record has no usable Canonical Object.
- The period holds events before the cut-off that the declared scope or the readings do not cover. An uncovered part of a period is never a zero.

A source record with an unknown period or an unknown legal entity can belong to each possible total. A source record to admit again can belong to its earlier total and to its corrected total. A **usable Canonical Object** of a source record meets each of these conditions:
- The Canonical Object comes from the refused or affected observation, or from a later observation of the same source record.
- After a correction of the setup, the Canonical Object comes from an admission under the corrected setup.
- The Canonical Object stands under the exact versions that the proof of the metric names.

After an exit, a source record that counted causes no withheld total once its empty row stands. After an exit, a source record that never counted causes no withheld total.

**What a result claims (DEC-e48fde).** A **result** is a Metric Snapshot for one period. Each result names its cut-off and the readings on which the result rests. A result claims no more than those readings prove. A creation, change or exit after the cut-off is outside the claim.

**Open, final and corrected results (DEC-e48fde).** Each period has its own result. A result is open until a **closing evaluation** makes the result final. The tenant declares when a period may close. A closing evaluation requires an ended period, a total that is not withheld, and a complete reading of each source. The source time of each reading is after the last day of the period that the source covers. That source time is also no earlier than the tenant declaration allows. The cut-off of the closing evaluation states, for each source, the source time of that complete reading. The cut-off, the proof and the claim therefore refer to the same source state. Without a complete reading of each source, the result stays open.
- **Open result.** A later Metric Snapshot may replace an earlier Metric Snapshot. Late source records and source changes count.
- **Final result.** The platform never recalculates a final result. No later source change, refusal or tenant declaration changes a final result. When a later source change touches a final result, the platform records a **remark**. A remark names the final result and the source change, and changes neither.
- **Corrected result.** Only a recorded mistake leads to a corrected result. A corrected result is also final. A **recorded mistake** is a recorded error in a contract of any kind, in the software or in one of three tenant facts. The three tenant facts are the legal-entity binding, the currency of a legal entity and the fiscal calendar assignment. The corrected result names the reason and the date of the correction. A corrected result uses the corrected setup and the cut-off of the result that it corrects. No later source change therefore enters a corrected result.

A newer Metric Snapshot **replaces** an earlier Metric Snapshot by naming the earlier Metric Snapshot as replaced. A read returns the Metric Snapshot that no other Metric Snapshot replaces. The earlier Metric Snapshot, its Evidence and its Lineage stay unchanged and readable.
```

### B-21. Metric evaluation boundary, Disallowed behaviors (second item)

**Place:** line 154. **Serves principle:** 4.

**Current text:**

```text
- A metric evaluation reports a period as a complete population while an admitted record in scope has a standing canonical refusal and no Canonical Object under the Canonical Contract version its proof names (DEC-c7762c, FND-ERR-013).
```

**Replacement text:**

```text
- A metric evaluation reports an incomplete total as complete (DEC-e48fde).
```

### B-27. Metric evaluation boundary, Disallowed behaviors (added item)

**Place:** line 156. **Serves principle:** 6.

**Current text:**

```text
- A Metric Snapshot is rewritten to correct a value.
```

**Replacement text:**

```text
- A Metric Snapshot is rewritten to correct a value.
- A Metric Snapshot replaces a final result without naming a recorded mistake (DEC-e48fde).
- A final result claims a source state that its readings do not prove (DEC-e48fde).
```

### G-1. Admission Contract, Body elements (record key)

**Place:** line 165. **Serves principle:** 1.

**Current text:**

```text
business-key composition,
```

**Replacement text:**

```text
the source record key (the key by which the source tells its records apart),
```

### G-2. Admission Contract, Body elements (added sentence)

**Place:** line 165. **Serves principle:** 2.

**Current text:**

```text
and admissibility rules defining rejection versus warning behavior.
```

**Replacement text:**

```text
and admissibility rules defining rejection versus warning behavior. For each record kind, the Admission Contract declares whether the record kind requires a legal entity. The Admission Contract also declares which source field identifies the source company, and which source values mean posted (DEC-e48fde).
```

### G-6. Observation Contract, Joins and translation

**Place:** line 188. **Serves principles:** 1, 2.

**Current text:**

```text
No later artifact names a source field, a join or a code translation: Source Objects of different Observation Contracts meet only at the Canonical Contract's grain, over concepts.
```

**Replacement text:**

```text
Admission applies the translation, and refuses a source record whose source code has no translation (DEC-e48fde). No later artifact names a source field, a join or a code translation. Source Objects of different Observation Contracts combine only where the Canonical Contract declares the combination, over concepts.
```

### G-40. Observation Contract, Row selection

**Place:** line 190. **Serves principle:** 8.

**Current text:**

```text
a record outside the slice is refused with recorded evidence, never admitted.
```

**Replacement text:**

```text
a record outside the slice is refused with recorded evidence, never admitted. A tenant declaration may also limit the declared scope (Three-level governance). A tenant declaration is not part of a contract of any kind (DEC-e48fde).
```

### G-41. Observation Contract, Disallowed behaviors (last item)

**Place:** line 200. **Serves principle:** 8.

**Current text:**

```text
- A source slice is expressed anywhere other than the Observation Contract's `source_filter` —
```

**Replacement text:**

```text
- Apart from a tenant declaration (DEC-e48fde), a source slice is expressed anywhere other than the Observation Contract's `source_filter` —
```

### G-7. Canonical Contract, Body elements, `grain[]`

**Place:** line 210. **Serves principle:** 1.

**Current text:**

```text
- `grain[]`: the Canonical Object's identity, bound to the entity's identity-bearing concepts, and therefore how N inputs compose into one Canonical Object;
```

**Replacement text:**

```text
- `grain[]`: the canonical grain, which says what one Canonical Object represents, bound to the entity's identity-bearing concepts. A repeated canonical grain value never merges two source records. Source records combine only where the pinned Canonical Contract version declares the combination, in concept terms (DEC-e48fde);
```

### G-10. Canonical Contract, Tiers

**Place:** line 217. **Serves principle:** 5.

**Current text:**

```text
A tier 2 (derived) Canonical Contract reads the Canonical Objects of other entities, pinned by entity and concept version and never by Canonical Contract version; it has no Source-Canonical Contract Map; derived Canonical Contracts form an acyclic graph; and a correction of an input cascades to it (DEC-69b802).
```

**Replacement text:**

```text
A tier 2 (derived) Canonical Contract reads the Canonical Objects of other entities. A derived Canonical Contract pins the exact Canonical Contract version and fields of each input. A derived Canonical Contract has no Source-Canonical Contract Map. The derived Canonical Contracts form an acyclic graph. A corrected input reaches a derived Canonical Contract only through a new version that pins the corrected input version (DEC-69b802, DEC-e48fde).
```

### G-11. Canonical Contract, Cardinality

**Place:** line 221. **Serves principle:** 1.

**Current text:**

```text
the Source Objects they admit compose into one Canonical Object by the grain, over concepts, and never by a join on source fields;
```

**Replacement text:**

```text
the Source Objects that they admit combine into one Canonical Object only by a combination that the Canonical Contract declares, over concepts (DEC-e48fde), and never by a join on source fields;
```

### G-12. Canonical Contract, Changes (first sentence)

**Place:** line 225. **Serves principle:** 5.

**Current text:**

```text
A new Canonical Contract version only fixes a mistake in the current one or adopts a newer concept version. A source change
```

**Replacement text:**

```text
A new Canonical Contract version only fixes a mistake, adopts a newer concept version or pins a corrected input version. Only a derived entity has the third reason (DEC-e48fde). A source change
```

### G-13. Canonical Contract, Changes (correction path)

**Place:** line 225. **Serves principle:** 5.

**Current text:**

```text
Both cases go through the correction path.
```

**Replacement text:**

```text
All three reasons use the correction path.
```

### G-14. Canonical Contract, Changes (derived)

**Place:** line 225. **Serves principle:** 5.

**Current text:**

```text
For a derived Canonical Contract, the platform evaluates them from the current input Canonical Objects. The correction cascades to every derived contract that reads it (DEC-69b802).
```

**Replacement text:**

```text
For a derived Canonical Contract, the platform evaluates past periods from the Canonical Objects of the pinned input versions. Every derived Canonical Contract that reads the corrected Canonical Contract, directly or through others, gets a new version (DEC-69b802, DEC-e48fde).
```

### G-16. Canonical Contract, Open

**Place:** line 236. **Serves principle:** 1.

**Current text:**

```text
Cross-source identity (whether identity is qualified by legal entity, and whether two source types may feed one entity for one legal entity at the same time) and the details of binding each grain key across sources are held for the owner (DEC-b53011, point 6).
```

**Replacement text:**

```text
The owner still decides on two source types for one entity (DEC-b53011, point 6). The question is whether both source types may feed the entity for one legal entity at the same time. Until that decision, one business record read through two Connections is two source records, and both count (DEC-e48fde).
```

### G-34. The Source-Canonical Contract Map, Contents

**Place:** line 244. **Serves principle:** 1.

**Current text:**

```text
in which input role (for example primary), and any source preference among them.
```

**Replacement text:**

```text
in which input role (for example primary), and any source preference among the named versions inside a declared combination.
```

### G-37. The Source-Canonical Contract Map, Scope (added sentences)

**Place:** line 246. **Serves principle:** 4.

**Current text:**

```text
At most one version per Canonical Contract and source type is active.
```

**Replacement text:**

```text
At most one version per Canonical Contract and source type is active. A new version takes over in one recorded act, and the earlier version serves until that act. At that act, each source record in scope has a usable Canonical Object under the new version (The Evaluation Boundaries). Where a source record has none, metric evaluation withholds each total that can include the source record (DEC-e48fde).
```

### G-17. Vocabulary, what each version carries, Canonical Contract row

**Place:** line 343. **Serves principle:** 2.

**Current text:**

```text
the allowed values of its code concepts and their signs; the legal-entity key form |
```

**Replacement text:**

```text
the allowed values of its code concepts and their signs |
```

### G-19. Corrections and history, "One answer per key" (canonical read)

**Place:** line 396. **Serves principles:** 1, 5, 6.

**Current text:**

```text
A canonical read returns, per business identity and period, the one row that no other row replaces.
```

**Replacement text:**

```text
A canonical read names the Canonical Contract version and the Source-Canonical Contract Map versions that apply. The read returns one row per source record, per declared combination or, for a derived entity, per canonical grain value. The returned row is the row that no other row under the named versions replaces. A canonical read at a cut-off ignores each row with a later cut-off (DEC-e48fde).
```

### G-38. Corrections and history, "One answer per key" (metric read)

**Place:** line 396. **Serves principle:** 6.

**Current text:**

```text
the one snapshot that no other snapshot replaces (DEC-fea2a6, FND-ERR-016).
```

**Replacement text:**

```text
the one snapshot that no other snapshot replaces (DEC-fea2a6, FND-ERR-016). The Evaluation Boundaries says what may replace a Metric Snapshot (DEC-e48fde).
```

### G-20. Corrections and history, reasons for a new version (label)

**Place:** line 397. **Serves principle:** 5.

**Current text:**

```text
| A new Canonical Contract version only fixes a mistake or adopts a newer concept version |
```

**Replacement text:**

```text
| A new Canonical Contract version only fixes a mistake, adopts a newer concept version or, for a derived entity, pins a corrected input version |
```

### G-21. Corrections and history, reasons for a new version (effect)

**Place:** line 397. **Serves principle:** 5.

**Current text:**

```text
a new meaning is a new entity or concept. Both cases are a correction:
```

**Replacement text:**

```text
a new meaning is a new entity or concept. Every case is a correction:
```

### G-23. Corrections and history, past periods (tier 2 sentence)

**Place:** line 398. **Serves principle:** 5.

**Current text:**

```text
For a tier 2 (derived) Canonical Contract, past periods are evaluated again from the current input Canonical Objects (per period, the latest rows no later row replaces), in the order of the derived graph and after the inputs' own re-evaluation, both after its own correction and after a correction of any input it reads directly or through others; that act reads other entities' Canonical Objects, never a prior version of its own, so it is not a replay either (DEC-69b802).
```

**Replacement text:**

```text
A tier 2 (derived) Canonical Contract takes a correction only through a new version that pins its exact inputs. The new version fixes a mistake in the Canonical Contract or pins a corrected input. The platform then evaluates the past periods of the derived entity again, in the order of the derived graph. This evaluation reads the Canonical Objects of the pinned versions. This evaluation never reads a prior version of its own Canonical Objects, so it is not a replay (DEC-69b802, DEC-e48fde).
```

### G-39. Corrections and history, past periods (metric results)

**Place:** line 398. **Serves principle:** 6.

**Current text:**

```text
and it is a new act, never presented as the original one.
```

**Replacement text:**

```text
and it is a new act, never presented as the original one. A final result gets a corrected result only where a recorded mistake made the final result wrong (DEC-e48fde).
```

### G-24. Three-level governance

**Place:** line 410. **Serves principle:** 8.

**Current text:**

```text
no tenant record changes what a contract means (DEC-3d5070 R5).
```

**Replacement text:**

```text
no tenant record changes what a contract means (DEC-3d5070 R5).

**Tenant declarations (DEC-e48fde).** A tenant may declare facts about the tenant that no source holds. One example is the legal entity to which a source company belongs. A **tenant declaration** is a governed, insert-only record that names its author and its date. A newer tenant declaration never overwrites an earlier tenant declaration. An act that uses a tenant declaration names the exact version. A tenant declaration selects no contract of any kind and changes no meaning. A tenant declaration alters no kept record and no final result. A tenant declaration may limit which source records and which days are in the declared scope. Each result that loses source records or days by such a limit names the tenant declaration. Without that reference, no limit removes a source record or a day from a result.
```

### G-25. One active version, and handing over

**Place:** line 442. **Serves principle:** 5.

**Current text:**

```text
a further correction waits until the hand-over ends.
```

**Replacement text:**

```text
a further correction waits until the hand-over ends. Three groups of versions become active as one set. The first group is the new version of the corrected Canonical Contract. The second group is each derived Canonical Contract version that pins a new version of the set. The third group is each Metric Contract version, with its proof, that pins a Canonical Contract version of the set. The earlier set serves until the new set becomes active (DEC-e48fde).
```

### G-26. Grounding additions, "Governed values are canonical" (place)

**Place:** line 589. **Serves principle:** 2.

**Current text:**

```text
The binding maps a source literal to a governed value at the canonical boundary; the registry holds no literal.
```

**Replacement text:**

```text
The Observation Contract translates a source literal into a governed value, and admission applies the translation (DEC-e48fde). The registry holds no literal.
```

### G-27. Grounding additions, "Governed values are canonical" (past periods)

**Place:** line 589. **Serves principle:** 2.

**Current text:**

```text
Past periods then follow the correction rule (Versioning, "Corrections and history"): they are evaluated again from the kept Source Objects, and no code is renamed in a kept row.
```

**Replacement text:**

```text
A kept Source Object keeps its translation. The platform therefore first admits the source records in scope again under the new version of the Observation Contract (DEC-e48fde). Past periods then follow the correction rule (Versioning, "Corrections and history"). The platform renames no code in a kept row.
```

### G-28. Grounding additions, "A value outside its governed set" (up to "it refuses that period (FND-ERR-013).")

**Place:** line 590. **Serves principles:** 2, 3.

**Current text:**

```text
- **A value outside its governed set is refused at canonical evaluation, before any object is written.** A code concept takes only its governed values: its value rows, or the active rows of its master. Before a canonical evaluation run writes any Canonical Object, it checks every admitted record of the run: a present source code that the pinned observation contract's code lookup does not map under `reject`, or a value that is not among the allowed values the pinned canonical contract version declares (its value rows, or the master rows it pins), refuses the whole run. The check reads the canonical contract version, never the registry (DEC-5b01b8, FND-ERR-012). The refusal writes durable failure Evidence naming the canonical contract version, the admission, the field and the value; if that Evidence cannot be written, the run halts as an infrastructure failure. No Canonical Object is written by a refused run, and no value is guessed, mapped to a neighbour or stored as empty. A metric evaluation never reports a period as a complete population while an admitted record in scope has a standing refusal and no Canonical Object under the canonical contract version its proof names: it refuses that period (FND-ERR-013).
```

**Replacement text:**

```text
- **A value outside its governed set never becomes a Source Object.** A business concept with canonical values takes only its governed values. The governed values are the value rows of the concept or the rows of its master. Each Observation Contract version and Canonical Contract version pins the exact set that it uses, master rows included. Admission refuses a source record whose source code the pinned set does not translate. The platform refuses an activation that would let an Observation Contract version feed a value that the Canonical Contract version does not allow. Both checks read pinned versions, never the registry or the current rows of a master (DEC-5b01b8, FND-ERR-012, DEC-e48fde).
```

### G-30. Grounding additions, "The grain is one population"

**Place:** line 591. **Serves principle:** 2.

**Current text:**

```text
A canonical contract for an entity admits only records of that entity's population, and the entity's governed values name only kinds within it.
```

**Replacement text:**

```text
Each version of an Observation Contract that feeds an entity admits only source records of that entity's population (DEC-e48fde). The entity's governed values name only kinds within that population.
```

### G-31. Grounding additions, "A count needs a key that tells records apart"

**Place:** line 594. **Serves principle:** 1.

**Current text:**

```text
Each grain key is bound, stably and one to one, to the entity's governed identity: an identity-bearing concept, or a technical key proved one to one with it.
```

**Replacement text:**

```text
A count uses the identity of the source record as its key, never a business number. A business number may repeat (DEC-e48fde). Each canonical grain key binds stably to an identity-bearing concept of the entity.
```

### G-32. Grounding additions, same item (proof on a restore)

**Place:** line 594. **Serves principle:** 1.

**Current text:**

```text
is proved first on a restore: object identity, deduplication, Lineage and successor handling.
```

**Replacement text:**

```text
is proved first on a restore: object identity, replacement, Lineage and successor handling.
```

### O-1. Source Object, Behavior

**Place:** line 67. **Serves principles:** 2, 6.

**Current text:**

```text
and records the observation context required for later interpretation.
```

**Replacement text:**

```text
and records the observation context required for later interpretation. Where the record kind requires a legal entity, the Source Object also records the legal entity, its currency and its fiscal calendar. The Source Object names the version of each tenant record that admission used. Each Source Object records its source time (The Evaluation Boundaries). The payload keeps the values of the source, also where admission translates a value (DEC-e48fde).
```

### O-2. Source Object, Identity

**Place:** line 69. **Serves principle:** 1.

**Current text:**

```text
Each Source Object is identified by source system identifier, source object type, source business keys, and observation timestamp.
```

**Replacement text:**

```text
Three parts identify each Source Object: its source record, its observation timestamp and its admission act. A **source record** is one record of one Connection and source object type, under the key by which the source tells its records apart. Where that key has a governed key domain, the key domain is part of the key. The source table or API endpoint is provenance, not part of this identity. A new version of a contract of any kind leaves this identity unchanged. A business number that can repeat is a value, not an identity (DEC-e48fde).
```

### O-5. Canonical Object, Identity

**Place:** line 92. **Serves principle:** 1.

**Current text:**

```text
Each Canonical Object is identified by canonical object type, business identity keys, contract version, and evaluation timestamp.
```

**Replacement text:**

```text
Four parts identify each Canonical Object: its type, its subject, the pinned Canonical Contract version and the evaluation timestamp. The **subject** is one source record, one declared combination or, for a derived entity, one canonical grain value. Two source records with the same business keys give two Canonical Objects (DEC-e48fde).
```

### O-9. Metric Snapshot, Lifecycle

**Place:** line 119. **Serves principle:** 6.

**Current text:**

```text
They are never rewritten, recomputed in place, or replaced.
```

**Replacement text:**

```text
They are never rewritten, recomputed in place, or deleted.
```

### O-10. Metric Snapshot, Lifecycle (last sentence)

**Place:** line 119. **Serves principle:** 6.

**Current text:**

```text
It does not recreate or replace the earlier snapshot.
```

**Replacement text:**

```text
It does not recreate or alter the earlier snapshot. The new Metric Snapshot may name the earlier Metric Snapshot as replaced. That reference decides only which Metric Snapshot a read returns (The Evaluation Boundaries, DEC-e48fde).
```

### O-7. Evidence Object, Behavior

**Place:** line 160. **Serves principle:** 4.

**Current text:**

```text
It does not influence later evaluation.
```

**Replacement text:**

```text
It does not influence later evaluation. One bounded use exists. Metric evaluation withholds a total while a refusal or a fault stands (The Evaluation Boundaries). This use never changes a value (DEC-e48fde).
```

### S-4. Why the model requires it (new paragraph on a starting position)

**Place:** line 42. **Serves principles:** 8, 6.

**Current text:**

```text
No single object carries it; it is read by selecting the objects that, at P, still constitute it.
```

**Replacement text:**

```text
No single object carries it; it is read by selecting the objects that, at P, still constitute it.

**A starting position (DEC-e48fde).** The declared scope of a legal entity can begin after the first events of its source companies. A source company can also pass to a legal entity from another legal entity. In both cases, a **starting position** names one or more source companies and a **start day**. The starting position accounts for every event of those source companies before the start day. A starting position consists of admitted source records, never of figures entered by hand. The tenant confirms the starting position in a tenant declaration. In a state on or after the start day, those events count only through the starting position. Those events count only for the legal entity that holds the starting position. Where more than one starting position names a source company, a state uses the latest start day that is not after P. Until the tenant confirms the starting position, that legal entity has no value for a state on or after the start day. A confirmed starting position stands as a final result does. Only a recorded mistake corrects a confirmed starting position.
```

### S-1. Knowledge time (first sentence)

**Place:** line 102. **Serves principles:** 6, 7.

**Current text:**

```text
A state at P is taken with the facts known at the moment of evaluation.
```

**Replacement text:**

```text
A state at P is taken with the facts known at the moment of evaluation. Where the evaluation names a cut-off (The Evaluation Boundaries), the state takes the facts from observations up to the cut-off. The state takes a starting position as the tenant confirmed the position (DEC-e48fde).
```

### S-2. Knowledge time (end of first paragraph)

**Place:** line 102. **Serves principle:** 6.

**Current text:**

```text
Neither replaces the other.
```

**Replacement text:**

```text
Neither result alters the other result. The Evaluation Boundaries says which result a read returns (DEC-e48fde).
```

### S-3. Knowledge time (second paragraph)

**Place:** line 104. **Serves principles:** 6, 7.

**Current text:**

```text
A mechanism for querying a state at P under a chosen earlier knowledge-time record is not introduced here;
```

**Replacement text:**

```text
An evaluation uses no other earlier knowledge time (DEC-e48fde). A mechanism for querying a state at P under a freely chosen earlier knowledge-time record is not introduced here;
```

## References

- DEC-e48fde; DEC-79b62f; DEC-c48b0f; the ADRs in "What changes in each ADR"
- FND-ERR-011, FND-ERR-012, FND-ERR-013, FND-ERR-014, FND-ERR-016 (earlier texts that this entry replaces in part); FND-ERR-018 (open, same chapters, different lines)
- TSK-f11ebd, TSK-24a29a, TSK-8b905e, TSK-088938, TSK-d6247a, TSK-75d65c
