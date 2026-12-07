---
uid: DEC-XXXXXX
title: "Each legal entity depends only on its own sources; a metric is proven once; a source without a company is bound as a whole"
description: "The owner's three rulings of 2026-12-07 on legal entities that have their own source systems, as eight corrected Foundation sentences: a total waits only for the sources that can feed it; a usable Canonical Object stands under a proven Source-Canonical Contract Map version; a source that identifies no company is bound as a whole. Amends DEC-e48fde. With FND-ERR-020."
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

*Proposed. DEC-XXXXXX is a placeholder until the Chief allocates the uid. Draft under TSK-58992b, unit SES-b8164e. Base wording: barecount-devhub `3b7d32aa`, `artifacts/chief/foundation-amend-2026-12-07/SEPARATE-SOURCES.md`. The owner agreed that wording in chat on 2026-12-07. The texts of edits S-1 and S-7 changed after that and wait for his agreement. No desk grant exists.*

## Context

One of the tenant's legal entities can run on Odoo and another on SAP. DEC-e48fde speaks of "each source". Read literally, India cannot close June until SAP, which only Germany uses, has a complete reading.

The owner ruled in chat on 2026-12-07:
1. "Yes, only its own": each legal entity depends only on its own source systems.
2. "Yes, proven once": a metric is proven once, and the Source-Canonical Contract Map of each source type has its own proof.
3. "Yes, follow the ADRs": the tenant declares its legal entities at tenant onboarding. Each source is mapped to them when it is added. A source with no company concept is mapped as a whole.

## Decision

1. **A total waits only for the sources that can feed it.** A source can feed a total when two conditions hold. A legal-entity binding ties the source to that legal entity, and the source supplies Canonical Objects that the metric reads.
2. **A metric is proven once.** A usable Canonical Object stands under the exact canonical contract version that the proof of the metric names, and under a proven Source-Canonical Contract Map version.
3. **A source that identifies no company is bound as a whole** to one of the tenant's legal entities. Each statement about a source company then applies to the whole source.

## Rules

- **R1.** A closing evaluation requires a complete reading of each source that can feed the total, and of no other source.
- **R2.** A stopped canonical evaluation run withholds only the totals that the run can feed.
- **R3.** A Source-Canonical Contract Map version needs its own proof. No metric contract version is proven again for it.
- **R4.** An admission contract names the source field that identifies the source company, if the source has one.

## What changes in each earlier record

| ADR | Exact point | Change |
|---|---|---|
| DEC-e48fde | Decision 4, second bullet | "The exact versions that the proof of the metric names" becomes the text of decision 2. |
| DEC-e48fde | Decision 7, third bullet; R14 | "Each source" becomes each source that can feed the total. |
| DEC-e48fde | R11 | "A stopped run" becomes a stopped run that can feed the total. |

**Read, no change:**
- DEC-afedb9, point 10 and R10: a new source needs only its own map proof.
- DEC-bacbf5, D1 and D3: legal entities are declared without source identifiers. `connection_scoped` is only for a source with no company concept.
- DEC-4aa1ff, D2, D6 and D8: declaration, sources without a company key, and readiness per legal entity.
- DEC-b53011, point 6: two source types for one legal entity at the same time stays open.

## Foundation

FND-ERR-020 shows each of the eight sentences before and after. No invariant and no principle is added.

## Foundation gate (DEC-79b62f)

1. **Why this location.** A, for the binding of a source without a company: admission reads the binding. B, for what a total depends on and what a proof covers: both are semantics of the metric boundary.
2. **Why not an upper layer.** The source cannot name the tenant's legal entities.
3. **Why not a lower layer.** A read model that hides the wait for another legal entity's source would compensate for a wrong statement. No working implementation is bypassed.
4. **Design act or execution act (DEC-c48b0f).** Design act. It corrects eight declarations. Code and schema changes come later.

## What this record does not decide

- The scope of one canonical evaluation run.
- The order of cut-offs between runs.
- Two source types for one legal entity at the same time.
- A tenant total across legal entities.
- What the proof of a Source-Canonical Contract Map version consists of (TSK-4e07ff).
- Any rule text, schema, code, act on a contract of any kind, or live run.
