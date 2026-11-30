---
id: FND-ERR-015
title: "Foundation's vocabulary: 'source mapping' stands alone, the Metric Directory and the concept registry read as run-time authority, and the contract kinds are not counted"
status: closed
authority: authoritative
affected: The Contract Grammar (Artifact classification, the taxonomy paragraph and the Business Concept Registry and Metric Directory Member rows; Metric Directory Member family; every use of "source mapping"); The Evaluation Boundaries (every use of "source mapping"); docs/implementation/business-concept-registry.md (one use of "source mapping")
temporary_governance:
  - DEC-cb9d4f (decided 2026-11-30, grant 717; amends the wording of DEC-47c3fb, DEC-5b01b8 and DEC-afedb9)
target_resolution: applied; the-contract-grammar.md, the-evaluation-boundaries.md and business-concept-registry.md are updated in the same landing as DEC-cb9d4f
opened: 2026-11-30
---

# FND-ERR-015 — Foundation's vocabulary

*Lands with DEC-cb9d4f (the owner's vocabulary rulings of 2026-11-30). FND-ERR-015 was the next free number after FND-ERR-014 (checked against bc-docs main `4e68fdae`, open pull requests and remote branches, 2026-11-30). Kept apart from FND-ERR-014 because it changes words and definitions, not what any contract kind declares. Closed: the resolution is applied in the same landing.*

## Contradiction summary

Line numbers are at bc-docs main `4e68fdae`.

| Affected statement | What it says | The correction |
|---|---|---|
| The Contract Grammar, 21 lines (22, 202, 204, 208, 219 to 237, 277, 369, 372, 448, 452, 558, 564, 588, 597); The Evaluation Boundaries, 11 lines (17, 49, 67, 96, 98, 100, 102, 104, 119, 180, 218) | "source mapping", standing alone | "Source-Canonical Contract Map", written with both ends where an instance is named (DEC-cb9d4f R2). The owner: "source mapping is misleading confusing when stated stand alone." |
| The Contract Grammar, Artifact classification (line 59) | the Business Concept Registry and the Metric Directory Member "create authority alongside the contract families" | they create authority over vocabulary and directory intent at authoring, never at run time; no evaluation, scheduled run or proof reads either (DEC-5b01b8; DEC-cb9d4f, RL-102) |
| The Contract Grammar, taxonomy rows (lines 71 and 72) | "Active at runtime: Yes" for the Business Concept Registry and the Metric Directory Member | "No": the registry is for authoring only (DEC-5b01b8, decided), and the Metric Directory is reference only (DEC-cb9d4f R1, RL-102). The served bc-core `99fd52cf` has no `metric_directory` read under `src/boundary`, `src/evaluation`, `src/metrics` or `src/canonical` (the Chief's check, 2026-11-30) |
| The Contract Grammar, Artifact classification (line 59) | six contract families active at run time, with no statement of the contract kinds | six contract kinds: source, admission, observation, canonical, metric and intervention; the registry, the Metric Directory and the Source-Canonical Contract Map are not contract kinds (DEC-cb9d4f R3) |
| The Contract Grammar, Metric Directory Member family (line 489) | the family is "never realized metric authority", with no definition of the Metric Catalog beside it | the definition pair: Metric Directory (definitions, reference only, never read at run time) and Metric Catalog (metric contract versions, executable) (DEC-cb9d4f) |

Business Field and Canonical Field are already marked superseded in the taxonomy (DEC-02f5a9); DEC-cb9d4f R4 retires them for business concept in new text. No Foundation line needed a change for that ruling.

## Implementation behavior

The words are documentation only. The Chief checked the served bc-core `99fd52cf` on 2026-11-30: no `metric_directory` read under `src/boundary`, `src/evaluation`, `src/metrics` or `src/canonical`; RL-102's enforcement location is set by register unit U1 (DEC-53dc2d). The glossary (barecount-devhub PR 461, and `rulebook.term` in bc-db migration 0102) carries the same terms, and rule draft RL-103 scans for the prohibited forms.

## Temporary governance

Until the landing, the current text governs; "source mapping" and "Source-Canonical Contract Map" name the same object. On landing, DEC-cb9d4f governs.

## Resolution state

Closed. The same landing renames "source mapping" in Foundation, in `docs/implementation/business-concept-registry.md`, in DEC-47c3fb, DEC-5b01b8, DEC-afedb9, FND-ERR-012 and FND-ERR-013, and in the amendment notices bc-docs PR 282 added to nine ADRs. These vocabulary renames, each under a notice citing DEC-cb9d4f, are the only in-place change this landing makes to the text of decided records, apart from the stale labels PR 282 left; it adds the Directory and Catalog definitions and the contract-kind count to the grammar.

## References

- DEC-cb9d4f, DEC-b53011, DEC-02f5a9, DEC-5b01b8, DEC-47c3fb, DEC-afedb9, DEC-b5c7ff, DEC-5a9dee, DEC-53dc2d
- FND-ERR-013, FND-ERR-014
- Owner rulings: barecount-devhub `artifacts/operator-review/DECISIONS-workflow-review.md` (branch `claude/operator-review-content`), entries "'Source mapping' renamed: Source-Canonical Contract Map", "Glossary usage: allowed and prohibited forms; RL-103" and "Glossary: two rulings"
