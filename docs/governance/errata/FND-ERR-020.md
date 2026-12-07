---
id: FND-ERR-020
title: "Foundation makes each total wait for every source, ties a usable Canonical Object to the one map version of the metric's proof, assumes that every source identifies a company, and orders cut-offs over all sources"
status: open
authority: authoritative
affected: The Evaluation Boundaries (Admission boundary, Inputs; Canonical evaluation boundary, Cut-off; Metric evaluation boundary, Complete or withheld, and Open, final and corrected results); The Contract Grammar (Admission Contract, Body elements; Corrections and history, One answer per key)
temporary_governance:
  - DEC-e48fde (decided; governs until DEC-XXXXXX is decided)
target_resolution: the two chapters take the replacement texts in the landing of DEC-XXXXXX, under the owner's own grant, and this erratum closes then
opened: 2026-12-07
---

# FND-ERR-020 — Foundation on legal entities with their own source systems

*Proposed with DEC-XXXXXX, a placeholder until the Chief allocates the uid (TSK-58992b, unit SES-b8164e). No desk grant exists. FND-ERR-020 is the next free number after FND-ERR-019, checked against bc-docs main `bf77bbc`, the open pull requests and the fetched remote branches on 2026-12-07.*

## Contradiction summary

| # | What Foundation says | What the owner ruled on 2026-12-07 | Edits |
|---|---|---|---|
| 1 | A closing evaluation needs a complete reading of each source. A stopped run of the period, or an uncovered part of the period, withholds the total. | Each legal entity depends only on its own source systems. | S-1, S-2, S-4, S-5, S-6, S-9 |
| 2 | A usable Canonical Object stands under the exact versions that the proof of the metric names. "What a proof binds" in The Contract Grammar says that a new source needs only its own map proof. | A metric is proven once. The Source-Canonical Contract Map of each source type has its own proof. | S-3 |
| 3 | The legal-entity binding ties a source company, and a source field identifies the source company. | A source with no company concept is mapped as a whole (DEC-bacbf5 D3, DEC-4aa1ff D6). | S-7, S-8 |
| 4 | A cut-off states a time for each source, and the runs of one entity stand in one order over all sources. | Each legal entity depends only on its own source systems, so their runs may state different sources. | S-10, S-11, S-12 |
| 5 | No case withholds a total when a source record is admitted but canonical evaluation has not read it, for example before the Source-Canonical Contract Map of its source type is active. | A total is complete or withheld (DEC-e48fde, decision 4). There is no separate ruling on this case. | S-13 |

## Implementation behavior

This entry corrects Foundation against the owner's rulings and decided ADRs. No platform behavior was read for it. FND-ERR-019 records that the platform does not yet follow the text of DEC-e48fde.

## Temporary governance

Until DEC-XXXXXX is decided, the current texts below govern. A departure from them carries a Foundation-gate override (DEC-79b62f item 5).

## Resolution state

Open. The branch of this proposal carries the replacement texts in both chapters. Every text below is proposed. The owner agreed eight corrections in an earlier wording, in chat (barecount-devhub `3b7d32aa`, SEPARATE-SOURCES.md), and none of the new texts. This entry closes when DEC-XXXXXX is decided and the texts land.

## Current and replacement texts

Line numbers are at bc-docs main `bf77bbc`.

### S-1. The Evaluation Boundaries, Metric evaluation boundary, "Complete or withheld"

**Place:** line 166. **Serves decision:** 1.

**Current text:**

```text
To **withhold** a total is to report no value for that period and legal entity.
```

**Replacement text:**

```text
To **withhold** a total is to report no value for that period and legal entity. A source **can feed** a total when two conditions hold on a day that the total can include. A legal-entity binding ties the source, or one of its source companies, to that legal entity. The declared scope of the source includes an entity that the metric reads, directly or through derived entities or input metrics. A source can also feed each total to which its refused source record, or its source record to admit again, can belong. This ends when the source record has a usable Canonical Object or, after an exit, causes no withheld total.
```

### S-2. The Evaluation Boundaries, Metric evaluation boundary, "Complete or withheld", first case

**Place:** line 167. **Serves decision:** 1.

**Current text:**

```text
A canonical evaluation run of the period stopped, and no later run of the period has completed.
```

**Replacement text:**

```text
A canonical evaluation run that can write a Canonical Object for the total stopped. No later completed run covers the scope of that run up to its cut-off.
```

### S-3. The Evaluation Boundaries, Metric evaluation boundary, usable Canonical Object, third condition

**Place:** line 174. **Serves decision:** 2.

**Current text:**

```text
The Canonical Object stands under the exact versions that the proof of the metric names.
```

**Replacement text:**

```text
The Canonical Object stands under the pinned Canonical Contract version that the proof of the metric names. The Source-Canonical Contract Map version of the Canonical Object is active and proven.
```

### S-4. The Evaluation Boundaries, Metric evaluation boundary, "Open, final and corrected results"

**Place:** line 180. **Serves decision:** 1.

**Current text:**

```text
and a complete reading of each source.
```

**Replacement text:**

```text
and a complete reading of each source that can feed the total.
```

### S-5. The Evaluation Boundaries, Metric evaluation boundary, "Open, final and corrected results"

**Place:** line 180. **Serves decision:** 1.

**Current text:**

```text
The cut-off of the closing evaluation states, for each source, the source time of that complete reading.
```

**Replacement text:**

```text
The cut-off of the closing evaluation states, for each of these sources, the source time of that complete reading.
```

### S-6. The Evaluation Boundaries, Metric evaluation boundary, "Open, final and corrected results"

**Place:** line 180. **Serves decision:** 1.

**Current text:**

```text
Without a complete reading of each source, the result stays open.
```

**Replacement text:**

```text
Without a complete reading of each of these sources, the result stays open.
```

### S-7. The Evaluation Boundaries, Admission boundary, "Inputs"

**Place:** line 97. **Serves decision:** 3.

**Current text:**

```text
a **source company**, which is a company as the source identifies it, to a legal entity.
```

**Replacement text:**

```text
a **source company**, which is a company as the source identifies it, to a legal entity. Where a source identifies no company and serves one legal entity, the legal-entity binding ties the whole source to that legal entity. Each statement about a source company then applies to the whole source.
```

### S-8. The Contract Grammar, Admission Contract, "Body elements"

**Place:** line 167. **Serves decision:** 3.

**Current text:**

```text
which source field identifies the source company
```

**Replacement text:**

```text
which source field, if any, identifies the source company
```

### S-9. The Evaluation Boundaries, Metric evaluation boundary, "Complete or withheld", third case

**Place:** line 169. **Serves decision:** 1.

**Current text:**

```text
The period holds events before the cut-off that the declared scope or the readings do not cover.
```

**Replacement text:**

```text
The total can include events before the cut-off that the declared scope or the readings do not cover.
```

### S-10. The Evaluation Boundaries, Canonical evaluation boundary, "Cut-off", first sentence

**Place:** line 129. **Serves decision:** 4.

**Current text:**

```text
The **cut-off** of an evaluation states one source time for each source.
```

**Replacement text:**

```text
The **cut-off** of an evaluation states one source time for each source whose source records the evaluation can include, directly or indirectly.
```

### S-11. The Evaluation Boundaries, Canonical evaluation boundary, "Cut-off", order of runs

**Place:** line 129. **Serves decision:** 4.

**Current text:**

```text
The cut-offs of the runs of one entity stand in one order. The platform refuses a run whose cut-off is earlier for one source and later for another source than the cut-off of another run.
```

**Replacement text:**

```text
The cut-offs of the runs that write rows for one subject stand in one order. The order compares only the sources of that subject. The platform refuses a run whose cut-off is earlier for one of these sources and later for another than that of another such run.
```

### S-12. The Contract Grammar, Corrections and history, "One answer per key"

**Place:** line 398. **Serves decision:** 4.

**Current text:**

```text
A canonical read at a cut-off ignores each row with a later cut-off (DEC-e48fde).
```

**Replacement text:**

```text
A canonical read at a cut-off ignores each row whose cut-off is later for a source of its subject (DEC-e48fde).
```

### S-13. The Evaluation Boundaries, Metric evaluation boundary, "Complete or withheld", two added cases

**Place:** line 169. **Serves decision:** 5.

**Current text:**

```text
An uncovered part of a period is never a zero.
```

**Replacement text:**

```text
An uncovered part of a period is never a zero.
- The total can depend on a source record of an entity that the metric reads, directly or through derived entities. A canonical read at the cut-off returns no row of that entity with the latest source time of the source record. Only admitted observations and exits for that entity, within the cut-off, give this source time. Where a result rests on a complete reading, each observation of that reading falls within the cut-off, also when admitted after a run.
- The total can depend on an input row of a derived entity. A canonical read at the cut-off returns the input row. No completed run of the derived entity, under the pinned Canonical Contract version and within the cut-off, has read the input row.
```

## References

- DEC-XXXXXX; DEC-e48fde; DEC-afedb9; DEC-bacbf5; DEC-4aa1ff; DEC-b53011; DEC-79b62f
- FND-ERR-019 (closed; the earlier texts that this entry corrects)
- TSK-58992b, TSK-4e07ff
