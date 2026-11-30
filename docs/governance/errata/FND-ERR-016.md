---
id: FND-ERR-016
title: "Foundation sends a plain notice for a change that alters values without a change of meaning"
status: open
authority: authoritative
affected: The Contract Grammar (Versioning and immutability on publish, the row "Notice by kind of change"); coordinated: docs/reference/vocabulary.md (entry "value-affecting change"), DEC-d5fb43 (amendment of 2026-11-22)
temporary_governance:
  - DEC-56d140 (proposed; the owner's ruling of 2026-11-30, RL-125)
target_resolution: applied; the-contract-grammar.md is updated in the same landing as DEC-56d140, and this erratum closes when DEC-56d140 is decided
opened: 2026-11-30
---

# FND-ERR-016 — A plain notice for a value change

*Lands with DEC-56d140 (the owner's ruling of 2026-11-30, "critical for every value change"). FND-ERR-016 is the next free number after FND-ERR-015 (checked against bc-docs main `1831eb74`, the open pull requests and the remote branches, 2026-11-30).*

## Contradiction summary

The line number is at bc-docs main `1831eb74`.

| Affected statement | What it says | The correction |
|---|---|---|
| The Contract Grammar, Versioning and immutability on publish, row "Notice by kind of change" (line 385) | A change of meaning sends a critical notice. Any other change that alters values sends a plain notice. A wording-only change sends no notice. | Any change that alters a metric value sends each allowed recipient of each tenant using the metric a critical notice, and the changed metric is marked until each recipient acknowledges it. A change that alters no value sends no notice (DEC-56d140 R1). |

The row "Tenants move by a recorded act" (line 384) is unchanged: the move happens at the moment of the notice.

## Implementation behavior

Nothing is built. Live on 2026-11-30, `infrastructure.notification_log` holds 0 rows, no bc-core code at `99fd52cf` sends a contract-change notice, and no recipient permission exists. No tenant is moved by an automatic act today.

## Temporary governance

Until DEC-56d140 is decided, the current grammar row governs, and a departure from it carries a Foundation-gate override (DEC-b7d985 R2). On landing, DEC-56d140 governs.

## Resolution state

Open. The same landing replaces the row in `the-contract-grammar.md`. The erratum closes when DEC-56d140 is decided.

## References

- DEC-56d140, DEC-afedb9, DEC-b7d985
- FND-ERR-009 (rejected; the engine moves no tenant and sends no notice)
- Owner ruling: barecount-devhub `artifacts/operator-review/DECISIONS-workflow-review.md` (branch `claude/operator-review-content`), entry "Shortlist inspection completed"
