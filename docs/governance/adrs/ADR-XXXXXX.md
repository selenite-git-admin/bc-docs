---
uid: DEC-XXXXXX
title: "Each legal entity depends only on its own sources, a metric is proven once, and every business record has a legal entity"
description: "The owner's five rulings of 2026-12-07 on legal entities that have their own source systems, as fourteen corrections of Foundation text: a total waits only for the sources that can feed it; a usable Canonical Object stands under an active and proven Source-Canonical Contract Map version; a source that identifies no company and serves one legal entity is bound as a whole; cut-offs are compared per subject; the business date selects the legal entity. Amends DEC-e48fde, DEC-7a8cbc, DEC-bacbf5, DEC-c05551 and DEC-ffbc24. With FND-ERR-020."
status: proposed
date: 2026-12-07T00:00:00.000Z
project: bc-docs
domain: contracts
subdomain: foundation
focus: legal entities with their own source systems
amends:
  - DEC-e48fde
  - DEC-7a8cbc
  - DEC-bacbf5
  - DEC-c05551
  - DEC-ffbc24
related_adrs: [DEC-afedb9, DEC-a8e8fc, DEC-4aa1ff, DEC-6e951e, DEC-b53011, DEC-79b62f, DEC-c48b0f]
---

# Each legal entity depends only on its own sources, a metric is proven once, and every business record has a legal entity

*Proposed. DEC-XXXXXX is a placeholder uid (TSK-58992b, unit SES-b8164e). Every wording here is proposed. The owner agreed only eight corrections, in an earlier wording. No desk grant exists.*

## Context

One of the tenant's legal entities can run on Odoo and another on SAP. Read literally, DEC-e48fde says that India cannot close June until SAP, which only Germany uses, has a complete reading.

The owner ruled in chat on 2026-12-07:
1. "Yes, only its own": each legal entity depends only on its own source systems.
2. "Yes, proven once": a metric is proven once, and the Source-Canonical Contract Map of each source type has its own proof.
3. "Yes, follow the ADRs": the tenant declares its legal entities at tenant onboarding. Each source is mapped to them when added, and a source with no company concept as a whole.
4. "Yes, every event": every record of a business event must have a legal entity, for example a production order, a sales order or a delivery. Accounts, products and analytic accounts do not require one.
5. "Yes, levels too": a stock level, and any other balance that a source reports for a day, must also have a legal entity.

## Decision

1. **A total waits only for the sources that can feed it.** A source can feed a total when its declared scope and its legal-entity bindings allow the total to depend on its source records. A source can also feed each total that one of its source records can still withhold.
2. **A metric is proven once.** A usable Canonical Object stands under the pinned canonical contract version that the proof of the metric names. Its Source-Canonical Contract Map version is active and proven.
3. **A source that identifies no company and serves one legal entity is bound as a whole** to that legal entity. If it serves more than one, no legal-entity binding applies.
4. **Cut-offs are compared per subject.** A cut-off states one source time for each source whose source records the evaluation can include. The order of runs, and a read at a cut-off, compare only the sources of one subject.
5. **A total counts only what canonical evaluation has read.** Metric evaluation withholds a total while the Canonical Objects that the metric reads do not account for an observation or input row on which the total can depend.
6. **Every business record has a legal entity.** A business record is a record of an event, or of a balance that a source reports for a day. Its business date selects the legal entity, the currency and the fiscal calendar. The admission contract declares the business date for the record kind. For an accounting posting, it is the posting date. For a reported balance, it is the day of the balance. The rules name the record kinds.

## Rules

- **R1.** A closing evaluation requires a complete reading of each source that can feed the total, and of no other source.
- **R2.** A stopped canonical evaluation run withholds only the totals for which the run can write a Canonical Object.
- **R3.** A Source-Canonical Contract Map version needs its own proof, and no new proof of a metric contract version.
- **R4.** Admission refuses a business record without a legal entity.

## What changes in each earlier record

| ADR | Exact point | Change |
|---|---|---|
| DEC-e48fde | Decision 4, second bullet | "The exact versions that the proof of the metric names" becomes the text of decision 2. |
| DEC-e48fde | Decision 7, first bullet | "One source time for each source" becomes the text of decision 4. |
| DEC-e48fde | Decision 7, third bullet; R14 | "Each source" becomes each source that can feed the total. |
| DEC-e48fde | R11 | A stopped run counts as in R2. An uncovered part counts only where the total can include its events. Decision 5 adds a cause. |
| DEC-e48fde | Decision 2, second bullet; R3 | "The posting date" becomes the business date. |
| DEC-7a8cbc, DEC-bacbf5, DEC-c05551 | The as-of date of the legal-entity binding, as DEC-e48fde amended it | The posting date becomes the business date. |
| DEC-ffbc24 | Section 1 | Each entity of a business record bears a legal entity, not only a posting fact. The stored class names stay until a separate act. |

**Read, no change:**
- DEC-afedb9, point 10 and R10: a new source needs only its own map proof.
- DEC-bacbf5, D1 and D3: `connection_scoped` is only for a source with no company concept.
- DEC-a8e8fc and DEC-6e951e, D2: an accounting posting keeps its posting date.
- DEC-4aa1ff, D2, D6 and D8: declaration, missing company keys, readiness per legal entity.

## Foundation gate (DEC-79b62f)

1. **Why this location.** A, for the binding of a source without a company: admission reads the binding. B, for what a total depends on, what a proof covers and how cut-offs compare.
2. **Why not an upper layer.** The source cannot name the tenant's legal entities.
3. **Why not a lower layer.** A read model that hides the wait would hide a wrong statement.
4. **Design act or execution act (DEC-c48b0f).** Design act: it corrects declarations.

## What this record does not decide

- The scope of one canonical evaluation run.
- Two source types for one legal entity at the same time (DEC-b53011, point 6).
- A tenant total across legal entities.
- What the proof of a Source-Canonical Contract Map version consists of (TSK-4e07ff).
- The business date of each record kind, and the time zone of a source that stores a date with a time.
- Whether a metric may read a reported balance directly. Foundation derives a state from events (The Governed Selection).
- Any rule text, schema, code or live run.

FND-ERR-020 shows the fourteen corrections before and after. This record adds no invariant.
