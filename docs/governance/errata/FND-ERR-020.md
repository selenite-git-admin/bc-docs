---
id: FND-ERR-020
title: "Foundation makes each total wait for every source, ties a usable Canonical Object to the one map version of the metric's proof, assumes that every source identifies a company, orders cut-offs over all sources, and dates every source record by a posting date"
status: closed
authority: authoritative
affected: The Evaluation Boundaries (Admission boundary, Inputs; Canonical evaluation boundary, Cut-off and Outputs; Metric evaluation boundary, Complete or withheld, and Open, final and corrected results); The Contract Grammar (Admission Contract, Body elements; Corrections and history, One answer per key)
temporary_governance:
  - DEC-e98827 (decided 2026-12-07, grant 859)
target_resolution: applied; the two chapters take the replacement texts in the landing of DEC-e98827, under the owner's own grant (desk request 859), and this erratum closes then
opened: 2026-12-07
---

# FND-ERR-020 — Foundation on legal entities with their own source systems

*Filed with DEC-e98827 (TSK-58992b, unit SES-b8164e) and closed in the same landing, under the owner's grant on the bc-exchange desk: request 859, grant id `2026-12-07T15-26-37-586Z-9c582cf6`, text sha256 `9c582cf6492309929160bfe4caa6754ad5e589e7f85b51c8b18ba7916f104e77`. FND-ERR-020 is the next free number after FND-ERR-019, checked against bc-docs main `bf77bbc`, the open pull requests and the fetched remote branches on 2026-12-07.*

## Contradiction summary

| # | What Foundation says | What the owner ruled on 2026-12-07 | Edits |
|---|---|---|---|
| 1 | A closing evaluation needs a complete reading of each source. A stopped run of the period, or an uncovered part of the period, withholds the total. | Each legal entity depends only on its own source systems. | S-1, S-2, S-4, S-5, S-6, S-9 |
| 2 | A usable Canonical Object stands under the exact versions that the proof of the metric names. "What a proof binds" in The Contract Grammar says that a new source needs only its own map proof. | A metric is proven once. The Source-Canonical Contract Map of each source type has its own proof. | S-3 |
| 3 | The legal-entity binding ties a source company, and a source field identifies the source company. | A source with no company concept is mapped as a whole (DEC-bacbf5 D3, DEC-4aa1ff D6). | S-7, S-8 |
| 4 | A cut-off states a time for each source, and the runs of one entity stand in one order over all sources. | Each legal entity depends only on its own source systems, so their runs may state different sources. | S-10, S-11, S-12 |
| 5 | No case withholds a total when a source record is admitted but canonical evaluation has not read it, for example before the Source-Canonical Contract Map of its source type is active. | A total is complete or withheld (DEC-e48fde, decision 4). There is no separate ruling on this case. | S-13 |
| 6 | The posting date selects the legal-entity binding, the currency and the fiscal calendar assignment. The Admission Contract declares which source values mean posted, for every record kind. | Every business record must have a legal entity: an event, or a balance that a source reports for a day. A production order, a delivery or a stock level has no posting date and may have no posted state. | S-8, S-14 |
| 7 | The Contract Grammar returns the row that no other row replaces, and a correcting row names the row it replaces. The two statements do not settle which row stands when a correction is evaluated behind a row with a later cut-off. | No separate ruling. DEC-e48fde already orders the rows by cut-off, then by evaluation. The auditor found the gap (gen-03f6b0-01). | S-15, S-16 |

**The case of row 7.** One subject has row A at cut-off 10 and row B at cut-off 20. Later, a correction at cut-off 10 writes row C.

| Question | Answer |
|---|---|
| Which row does C name? | A, the row directly before C in the order. |
| Does B change? | No. B still names A. |
| What is the order? | A, C, B. |
| What does a read at cut-off 10 return? | C. B has a later cut-off, so the read ignores B. |
| What does a read at cut-off 20, or without a cut-off, return? | B, although the platform evaluated C after B. |
| What if the mistake also affects B? | A correction at cut-off 20 writes row D, which names B. The order is A, C, B, D. A read at cut-off 20 returns D. |

## Implementation behavior

This entry corrects Foundation against the owner's rulings and decided ADRs. No platform behavior was read for it. FND-ERR-019 records that the platform does not yet follow the text of DEC-e48fde.

## Temporary governance

DEC-e98827 governs. The two chapters now carry the replacement texts. A change that departs from the text in force carries a Foundation-gate override (DEC-79b62f item 5).

## Resolution state

Closed. DEC-e98827 was decided under desk request 859 (grant `2026-12-07T15-26-37-586Z-9c582cf6`), and the same landing replaces the passages below in the two chapters with the replacement texts. The platform does not yet follow the new text. No rule changes in this landing.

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
To **withhold** a total is to report no value for that period and legal entity. A source **can feed** a total when its declared scope and its legal-entity bindings allow the total to depend on its source records. A source can also feed each total that one of its source records can still withhold.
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

**Place:** line 167. **Serves decision:** 3 and 6.

**Current text:**

```text
The Admission Contract also declares which source field identifies the source company, and which source values mean posted (DEC-e48fde).
```

**Replacement text:**

```text
Where the record kind requires a legal entity, the Admission Contract also declares which source field holds the business date. The Admission Contract declares which source field, if any, identifies the source company. Where the record kind has a posted state, the Admission Contract declares which source values mean posted (DEC-e48fde).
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

### S-13. The Evaluation Boundaries, Metric evaluation boundary, "Complete or withheld", added case

**Place:** line 169. **Serves decision:** 5.

**Current text:**

```text
An uncovered part of a period is never a zero.
```

**Replacement text:**

```text
An uncovered part of a period is never a zero.
- The Canonical Objects that the metric reads do not account for an observation or input row within the cut-off on which the total can depend.
```

### S-14. The Evaluation Boundaries, Admission boundary, "Inputs"

**Place:** line 97. **Serves decision:** 6.

**Current text:**

```text
The posting date of the source record selects the three versions, never the observation time.
```

**Replacement text:**

```text
The **business date** of a source record is the date that the Admission Contract declares for its record kind. For an accounting posting, the business date is the posting date. The business date selects the three versions, never the observation time.
```

### S-15. The Evaluation Boundaries, Canonical evaluation boundary, "Outputs"

**Place:** line 131. **Serves decision:** 4.

**Current text:**

```text
A later row in that order replaces each earlier row (DEC-e48fde).
```

**Replacement text:**

```text
A later row in that order replaces each earlier row, whichever row the platform evaluated first. Each new row names the row directly before it in that order, if any. The references of the existing rows stay unchanged. Among the rows that a read considers, the order alone decides which row the read returns (DEC-e48fde).
```

### S-16. The Contract Grammar, Corrections and history, "One answer per key", returned row

**Place:** line 398. **Serves decision:** 4.

**Current text:**

```text
The returned row is the row that no other row under the named versions replaces.
```

**Replacement text:**

```text
The returned row is the last row of its subject under the named versions, in the order of cut-off, then of evaluation (The Evaluation Boundaries).
```

## References

- DEC-e98827; DEC-e48fde; DEC-7a8cbc; DEC-bacbf5; DEC-c05551; DEC-ffbc24; DEC-afedb9; DEC-4aa1ff; DEC-a8e8fc; DEC-b53011; DEC-79b62f
- FND-ERR-019 (closed; the earlier texts that this entry corrects)
- TSK-58992b, TSK-4e07ff
