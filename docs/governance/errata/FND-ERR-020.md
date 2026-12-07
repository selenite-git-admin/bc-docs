---
id: FND-ERR-020
title: "Foundation makes each total wait for every source, ties a usable Canonical Object to the one map version of the metric's proof, and assumes that every source identifies a company"
status: open
authority: authoritative
affected: The Evaluation Boundaries (Admission boundary, Inputs; Metric evaluation boundary, Complete or withheld, and Open, final and corrected results); The Contract Grammar (Admission Contract, Body elements)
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
| 1 | A closing evaluation needs a complete reading of each source. A stopped run of the period withholds the total. | Each legal entity depends only on its own source systems. | S-1, S-2, S-4, S-5, S-6 |
| 2 | A usable Canonical Object stands under the exact versions that the proof of the metric names. "What a proof binds" in The Contract Grammar says that a new source needs only its own map proof. | A metric is proven once. The Source-Canonical Contract Map of each source type has its own proof. | S-3 |
| 3 | The legal-entity binding ties a source company, and a source field identifies the source company. | A source with no company concept is mapped as a whole (DEC-bacbf5 D3, DEC-4aa1ff D6). | S-7, S-8 |

## Implementation behavior

This entry corrects Foundation against the owner's rulings and decided ADRs. No platform behavior was read for it. FND-ERR-019 records that the platform does not yet follow the text of DEC-e48fde.

## Temporary governance

Until DEC-XXXXXX is decided, the current texts below govern. A departure from them carries a Foundation-gate override (DEC-79b62f item 5).

## Resolution state

Open. The branch of this proposal carries the replacement texts in both chapters. The owner agreed the base wording in chat (barecount-devhub `3b7d32aa`, SEPARATE-SOURCES.md). The texts of S-1 and S-7 changed after that and wait for his agreement. This entry closes when DEC-XXXXXX is decided and the texts land.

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
To **withhold** a total is to report no value for that period and legal entity. A source **can feed** a total when two conditions hold. A legal-entity binding ties the source to that legal entity, and the source supplies Canonical Objects that the metric reads.
```

### S-2. The Evaluation Boundaries, Metric evaluation boundary, "Complete or withheld", first case

**Place:** line 167. **Serves decision:** 1.

**Current text:**

```text
A canonical evaluation run of the period stopped, and no later run of the period has completed.
```

**Replacement text:**

```text
A canonical evaluation run that can feed the total stopped, and no later such run has completed.
```

### S-3. The Evaluation Boundaries, Metric evaluation boundary, usable Canonical Object, third condition

**Place:** line 174. **Serves decision:** 2.

**Current text:**

```text
The Canonical Object stands under the exact versions that the proof of the metric names.
```

**Replacement text:**

```text
The Canonical Object stands under the exact Canonical Contract version that the proof of the metric names, and under a proven Source-Canonical Contract Map version.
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
a **source company**, which is a company as the source identifies it, to a legal entity. Where a source identifies no company, the legal-entity binding ties the whole source to one of the tenant's legal entities. Each statement about a source company then applies to the whole source.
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

## References

- DEC-XXXXXX; DEC-e48fde; DEC-afedb9; DEC-bacbf5; DEC-4aa1ff; DEC-b53011; DEC-79b62f
- FND-ERR-019 (closed; the earlier texts that this entry corrects)
- TSK-58992b, TSK-4e07ff
