---
uid: DEC-c7762c
title: "Concept grounding of metric groups: the grounding additions (amends DEC-6187a8 and DEC-61850f)"
description: "Second amendment of the concept-grounding grammar commitment: eight grounding additions (pinned measure context, canonical governed values carried forward, pre-write refusal of an unmapped code at canonical evaluation, one population, a total adds like with like, observed vs holding-at-P vs result concepts, a counting key that individuates, a part carried before it is grounded), with FND-ERR-011; allowed values become typed rows. No invariant is added."
status: proposed
date: 2026-11-29T13:33:36.549Z
project: bc-docs
domain: metrics
subdomain: foundation/contract-grammar
focus: concept grounding additions
---

# Concept grounding of metric groups: the grounding additions (amends DEC-6187a8 and DEC-61850f)

## Context

DEC-6187a8 adopted the grammar commitment "Concept grounding of metric groups" on 2026-11-26. The first area's hygiene study (customer invoices), its red team and the auditor's rounds (gen-82719f-01 to -03, 2026-11-29) found eight things the grammar leaves unstated, and one execution defect: a declared `reject` stores an unmapped code as empty, and the run goes on. DEC-61850f stores allowed values as a JSON list and requires one for status and strategic-filter versions (D6.1); typed rows replace both. DEC-6187a8 Decision 6 orders "the sweep of all groups"; the owner replaced that with area by area on 2026-11-27. The full text is the batch D design package (barecount-devhub artifacts/chief/batch-D-design-package-2026-11-29.md, revision 4.1 at 0a14a90b), sections 3.2 and 3.3.

## Decision

1. **Adoption.** The eight grounding additions of the batch D design package section 3.2 (3.2.1 to 3.2.8) are adopted as a subsection, "Grounding additions", of the grammar commitment "Concept grounding of metric groups" in `the-contract-grammar.md`, with Foundation erratum FND-ERR-011. The enforcement detail of additions 1, 2, 4 and 7 is in `business-concept-registry.md`. Coordinated edits: `metric-directory.md` section 6 (the total member) and `the-evaluation-boundaries.md` (the canonical boundary's pre-write refusal of addition 3).
2. **No invariant is added**, and no further explanatory bullet under Invariant I.
3. **Allowed values are typed rows.** DEC-61850f's JSON storage and its D6.1 requirement are replaced by a deferred row-or-master check.
4. **Order.** DEC-6187a8 Decision 6 item (5) reads "the groups, area by area, customer invoices first".
5. **Member-side JSON.** The member-side JSON columns of the package's section 2.5 follow DEC-6187a8 Decision 5's retirement rule: kept for history, new writes refused.

## Boundary

Authorizes no schema change, migration, concept act, contract act, directory act or live apply.
