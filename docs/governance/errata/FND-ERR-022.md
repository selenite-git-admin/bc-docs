---
id: FND-ERR-022
title: "Foundation has no time zone for a legal entity, so a date with a time takes its day from how the source stores it"
status: closed
authority: authoritative
affected: The Evaluation Boundaries (Boundary inventory, Admission row; Admission boundary, Purpose and Inputs; Metric evaluation boundary, Corrected result; Canonical evaluation boundary, Inputs); The Contract Grammar (Admission Contract, Body elements); The Object Model (Source Object, Behavior); The Invariants (Invariant I, Behavior)
temporary_governance:
  - DEC-3b5831 (decided 2026-12-09, grant 872)
target_resolution: applied; the four chapters take the replacement texts in the landing of DEC-3b5831, under the owner's own grant on the bc-exchange desk, and this erratum closes then
opened: 2026-12-09
---

# FND-ERR-022 — Foundation on the time zone of a legal entity

*Filed with DEC-3b5831 (TSK-1e431b, unit SES-6f9a4d). Closed in the same landing, under the owner's grant on the bc-exchange desk: request 872, grant id `2026-12-09T07-40-03-416Z-629810f1`, text sha256 `629810f1db596e2e93518468061e16deec026249d939fb4d6eedc532416e0464`. FND-ERR-022 is the next free number after FND-ERR-021, checked against bc-docs main `42c7e69` and the open bc-docs pull requests on 2026-12-09.*

## Contradiction summary

| What Foundation says | What the owner ruled | Edits |
|---|---|---|
| Admission uses three tenant facts. The business date selects the three versions. Nothing says how a date with a time gives its day. | The time-zone answer of 2026-12-08: every legal entity has a time zone, with no default, before its business records are read, and the zone decides the day of a date with a time. | M-1, M-2, M-3, M-6, M-7, M-8 |
| A move of a source company takes effect by business date, which a known instant does not have before a zone applies. | M.2: a move or a time-zone change starts at midnight on the start date in the earlier zone. | M-3 |
| A recorded mistake can be in one of three tenant facts. | M.1: a wrong time zone is a recorded mistake; June is corrected at its original cut-off and the original stays readable. | M-4 |
| Canonical evaluation uses the legal entity, currency and fiscal calendar on the Source Object. | Admission determines the business date and records the four versions; canonical evaluation uses them. | M-5 |

## Implementation behavior

This entry corrects Foundation against the owner's answers. Current platform behavior was not verified for this entry. Implementing the proposed behavior requires separate software and database changes.

## Temporary governance

Foundation at `42c7e69` governs until the owner's grant. DEC-3b5831 and the replacement texts in this pull request are pending. Once the owner decides DEC-3b5831, it governs, and this erratum closes in the same landing.

## Resolution state

Closed. The owner decided it by grant 872, and the auditor accepted the wording on thread gen-0724f7, reply 01. The owner agreed the wording in chat (M.4). The platform will not follow the new text until a separate software and database change. M.3 (a source time without an offset) and the date fields beyond the business date stay open.

## Current and replacement texts

The current texts are at bc-docs main `42c7e69`. The replacement texts are those agreed in FOUNDATION-AMENDMENTS-L-M.md (barecount-devhub `d2df882e`), with the sentence splits listed below.

### M-1. `docs/foundation/the-evaluation-boundaries.md` — `## Boundary inventory` (table, `Admission` row, `Governed artifacts applied` column)

**Current text:**

```text
Source Contract as structural reference; Admission Contract; Observation Contract; where required, the legal-entity binding, the currency and the fiscal calendar assignment of the legal entity (DEC-e48fde)
```

**Replacement text:**

```text
Source Contract as structural reference; Admission Contract; Observation Contract; where required, the legal-entity binding, the currency, the fiscal calendar assignment and the time zone of the legal entity (DEC-e48fde; new ADR)
```

### M-2. `docs/foundation/the-evaluation-boundaries.md` — `## Admission boundary` → `**Purpose.**`

**Current text:**

```text
The checks cover structure, required fields, posted state, code translation, legal entity, fiscal calendar and local currency.
```

**Replacement text:**

```text
The checks cover structure, required fields, posted state, code translation, legal entity, the applicable time-zone version, fiscal calendar and local currency.
```

### M-3. `docs/foundation/the-evaluation-boundaries.md` — `## Admission boundary` → `**Inputs.**`

**Current text:**

```text
The other recorded facts are the currency and the fiscal calendar assignment of that legal entity. Each of these three facts has its own recorded versions, and each version applies from a stated date. A correction is a new version that names the version it corrects. No act overwrites an earlier version. The **business date** of a source record is the date that the Admission Contract declares for its record kind. For an accounting posting, the business date is the posting date. The business date selects the three versions, never the observation time. For a source record admitted for a starting position (The Governed Selection), the start day selects the three versions. Admission refuses a source record for which no legal-entity binding, no currency or no fiscal calendar assignment applies (DEC-e48fde).
```

**Replacement text:**

```text
The other recorded facts are the currency, the fiscal calendar assignment and the time zone of that legal entity. Every legal entity must have a time zone, with no default. The platform must wait until the legal entity has a time zone before reading the entity’s business records.

Each of the four facts has recorded versions that apply from a stated date. A correction is a new version that names the version it corrects. No act overwrites an earlier version.

The Admission Contract declares which source field gives the business date for the record kind. For an accounting posting, it is the posting date. When the field gives a date on its own, admission uses that date as supplied to select all four versions. When the field gives a known instant, admission uses that instant to select the legal-entity binding and time zone. For this selection, two changes take effect at midnight on the start date in the earlier zone. They are a source company’s move to another legal entity and a change of time zone. Before that instant the earlier binding and zone apply. From that instant the applicable new binding or zone applies. The applicable zone gives the business date, with the start date as the earliest day. Admission uses the resulting business date to select the currency and fiscal calendar versions. Observation time does not select any of these versions. For a record admitted for a starting position (The Governed Selection), the start day selects all four versions. Admission refuses a source record for which a required version is missing.

After a correction to a time-zone version, the platform admits each affected record again from its saved original. The new admission keeps the source time and observation time of the saved record.
```

### M-4. `docs/foundation/the-evaluation-boundaries.md` — `## Metric evaluation boundary` → `**Open, final and corrected results (DEC-e48fde).**` → `- **Corrected result.**`

**Current text:**

```text
A **recorded mistake** is a recorded error in a contract of any kind, in the software or in one of three tenant facts. The three tenant facts are the legal-entity binding, the currency of a legal entity and the fiscal calendar assignment.
```

**Replacement text:**

```text
A **recorded mistake** is a recorded error in a contract of any kind, in the software or in one of four tenant facts. The four tenant facts are the legal-entity binding, the currency of a legal entity, the fiscal calendar assignment and the legal entity’s time zone. A time-zone correction requires a separate corrected result for each affected final result. The correction uses the original cut-off and keeps the original result unchanged and readable.
```

### M-5. `docs/foundation/the-evaluation-boundaries.md` — `## Canonical evaluation boundary` → `**Inputs.**`

**Current text:**

```text
The canonical evaluation run uses the legal entity, the currency and the fiscal calendar that the Source Object records. The run selects none of the three (DEC-e48fde).
```

**Replacement text:**

```text
Canonical evaluation uses the business date, legal entity, currency and fiscal calendar recorded on the Source Object. Admission determines the business date and records the versions of the four tenant facts it used. Canonical evaluation uses those recorded choices.
```

### M-6. `docs/foundation/the-contract-grammar.md` — `## Active contract families` → `### Admission Contract` → `**Body elements.**`

**Current text:**

```text
Where the record kind requires a legal entity, the Admission Contract also declares which source field holds the business date.
```

**Replacement text:**

```text
Where the record kind requires a legal entity, the Admission Contract declares which source field gives the business date. Admission uses a date given on its own as supplied. It derives the business date from a known instant in that field under the Admission boundary rules.
```

### M-7. `docs/foundation/the-object-model.md` — `## Authoritative progression objects` → `### Source Object` → `**Behavior.**`

**Current text:**

```text
Where the record kind requires a legal entity, the Source Object also records the legal entity, its currency and its fiscal calendar. The Source Object names the version of each tenant record that admission used.
```

**Replacement text:**

```text
Where the record kind requires a legal entity, the Source Object records the business date, the legal entity, its currency and its fiscal calendar. It names the versions of the legal-entity binding, time zone, currency and fiscal calendar assignment that admission used.
```

### M-8. `docs/foundation/the-invariants.md` — `## Invariant I. Meaning is evaluated once` → `**Behavior.**`

**Current text:**

```text
Admission records the legal entity, its currency and its fiscal calendar for a source record. All three stand as recorded references, not as meaning (DEC-e48fde).
```

**Replacement text:**

```text
Admission records the business date and the versions it used for the legal-entity binding, the time zone, the currency and the fiscal calendar assignment. The four versions stand as recorded references. Admission applies no canonical business meaning.
```

## Sentences split for the writing rules

The writing rules RL-114 (at most 25 words in a sentence) and RL-115 (passive voice) block a merge at a shrink-only baseline. These agreed sentences were split or reworded with the same meaning:

| Edit | Agreed sentence | Sentence in the replacement text | Writing rule |
|---|---|---|---|
| M-3 | The platform must wait until the time zone is set before reading the entity’s business records. | The platform must wait until the legal entity has a time zone before reading the entity’s business records. | RL-115 |
| M-3 | For this selection, a source company’s move to another legal entity or a change of time zone takes effect at midnight on the start date in the earlier zone. | For this selection, two changes take effect at midnight on the start date in the earlier zone. They are a source company’s move to another legal entity and a change of time zone. | RL-114 |
| M-3 | From that instant the applicable new binding or zone applies, and the applicable zone gives the business date, with the start date as the earliest day. | From that instant the applicable new binding or zone applies. The applicable zone gives the business date, with the start date as the earliest day. | RL-114 |
| M-4 | The four tenant facts are the legal-entity binding, the currency of a legal entity, the fiscal calendar assignment and the time zone of a legal entity. | The four tenant facts are the legal-entity binding, the currency of a legal entity, the fiscal calendar assignment and the legal entity’s time zone. | RL-114 |
| M-6 | Admission uses a date given on its own as supplied and derives the business date from a known instant in that field under the Admission boundary rules. | Admission uses a date given on its own as supplied. It derives the business date from a known instant in that field under the Admission boundary rules. | RL-114 |

## At the landing

M-1 cited "(DEC-e48fde; new ADR)", as agreed. "new ADR" is now DEC-3b5831, the uid the DevHub allocator assigned (D721), like the other placeholders.

## Not in bc-docs

The Glossary changes live in DevHub and change in a separate act: a new term "time zone" as a dated tenant fact of a legal entity, an addition to Business Date (TRM-83f8b8), and the first two sentences of Recorded Mistake (TRM-36f8cf) (FOUNDATION-AMENDMENTS-L-M.md, amendment M, Part 3).

## References

- DEC-3b5831; DEC-e48fde, DEC-e98827, DEC-c05551, DEC-bacbf5, DEC-7a8cbc (amended).
- barecount-devhub `artifacts/chief/rules-missing-ten-2026-12-08/DECISIONS.md`, entries "The time zone of a legal entity", M.1, M.2, M.4 and U.2.
