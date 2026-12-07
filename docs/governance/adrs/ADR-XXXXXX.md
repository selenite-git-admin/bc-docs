---
uid: DEC-XXXXXX
title: "Each legal entity depends only on its own sources; a metric is proven once; a source without a company is bound as a whole"
description: "The owner's three rulings of 2026-12-07 on legal entities that have their own source systems, as thirteen corrections of Foundation text: a total waits only for the sources that can feed it; a usable Canonical Object stands under an active and proven Source-Canonical Contract Map version; a source that identifies no company and serves one legal entity is bound as a whole; cut-offs are compared per subject. Amends DEC-e48fde. With FND-ERR-020."
status: proposed
date: 2026-12-07T00:00:00.000Z
project: bc-docs
domain: contracts
subdomain: foundation
focus: legal entities with their own source systems
amends: DEC-e48fde
related_adrs: [DEC-afedb9, DEC-bacbf5, DEC-4aa1ff, DEC-b53011, DEC-79b62f, DEC-c48b0f]
---

# Each legal entity depends only on its own sources; a metric is proven once; a source without a company is bound as a whole

*Proposed. DEC-XXXXXX is a placeholder until the Chief allocates the uid. Draft under TSK-58992b, unit SES-b8164e. Base wording: barecount-devhub `3b7d32aa`, `artifacts/chief/foundation-amend-2026-12-07/SEPARATE-SOURCES.md`. Every wording here is proposed. The owner agreed eight corrections in an earlier wording and none of the new texts. No desk grant exists.*

## Context

One of the tenant's legal entities can run on Odoo and another on SAP. Read literally, DEC-e48fde says that India cannot close June until SAP, which only Germany uses, has a complete reading.

The owner ruled in chat on 2026-12-07:
1. "Yes, only its own": each legal entity depends only on its own source systems.
2. "Yes, proven once": a metric is proven once, and the Source-Canonical Contract Map of each source type has its own proof.
3. "Yes, follow the ADRs": the tenant declares its legal entities at tenant onboarding. Each source is mapped to them when it is added. A source with no company concept is mapped as a whole.

## Decision

1. **A total waits only for the sources that can feed it.** On a day that the total can include, a legal-entity binding ties the source to that legal entity, and the declared scope of the source includes an entity that the metric reads. A source can also feed each total to which its unresolved source record can belong: a refused one, or one to admit again.
2. **A metric is proven once.** A usable Canonical Object stands under the pinned canonical contract version that the proof of the metric names. Its Source-Canonical Contract Map version is active and proven.
3. **A source that identifies no company and serves one legal entity is bound as a whole** to that legal entity. Where such a source serves more than one legal entity, no legal-entity binding applies.
4. **Cut-offs are compared per subject.** A cut-off states one source time for each source whose source records the evaluation can include. The order of runs, and a read at a cut-off, compare only the sources of one subject.
5. **A total counts only what canonical evaluation has read.** Metric evaluation withholds a total while no row at the cut-off has the latest source time of a source record on which the total can depend. The same holds while a derived entity has not read such an input row.

## Rules

- **R1.** A closing evaluation requires a complete reading of each source that can feed the total, and of no other source.
- **R2.** A stopped canonical evaluation run withholds only the totals for which the run can write a Canonical Object. Only a later completed run that covers its scope up to its cut-off ends this.
- **R3.** A Source-Canonical Contract Map version needs its own proof. No metric contract version is proven again for it.

## What changes in each earlier record

| ADR | Exact point | Change |
|---|---|---|
| DEC-e48fde | Decision 4, second bullet | "The exact versions that the proof of the metric names" becomes the text of decision 2. |
| DEC-e48fde | Decision 7, first bullet | "One source time for each source" becomes the text of decision 4. |
| DEC-e48fde | Decision 7, third bullet; R14 | "Each source" becomes each source that can feed the total. |
| DEC-e48fde | R11 | A stopped run counts as in R2. An uncovered part counts only where the total can include its events. Unread observations, exits and input rows are added causes (decision 5). |

**Read, no change:**
- DEC-afedb9, point 10 and R10: a new source needs only its own map proof.
- DEC-bacbf5, D1 and D3: `connection_scoped` is only for a source with no company concept.
- DEC-4aa1ff, D2, D6 and D8: declaration, sources without a company key, and readiness per legal entity.
- DEC-b53011, point 6: two source types for one legal entity at the same time stays open.

## Foundation gate (DEC-79b62f)

1. **Why this location.** A, for the binding of a source without a company: admission reads the binding. B, for what a total depends on, what a proof covers and how cut-offs compare.
2. **Why not an upper layer.** The source cannot name the tenant's legal entities.
3. **Why not a lower layer.** A read model that hides the wait for another legal entity's source would compensate for a wrong statement.
4. **Design act or execution act (DEC-c48b0f).** Design act: it corrects declarations. Code and schema changes come later.

## What this record does not decide

- The scope of one canonical evaluation run.
- Two source types for one legal entity at the same time.
- A tenant total across legal entities.
- What the proof of a Source-Canonical Contract Map version consists of (TSK-4e07ff).
- Any rule text, schema, code or live run.

FND-ERR-020 shows the thirteen corrections before and after. This record adds no invariant.
