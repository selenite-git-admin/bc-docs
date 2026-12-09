---
uid: DEC-XXXXXM
title: "The time zone of a legal entity is a dated tenant fact, and a known instant takes its business date from it"
description: "The owner's time-zone answer of 2026-12-08 and answers M.1, M.2 and M.4 of 2026-12-09: every legal entity has a time zone, with no default, before the platform reads its business records; the time zone is a fourth dated tenant fact; a business date given on its own stays as supplied; a known instant in the declared business-date field takes its date from the legal entity's time zone; a move of a source company or a change of time zone starts at midnight on the start date in the earlier zone; a wrong time zone is a recorded mistake, corrected at the original cut-off. Amends DEC-e48fde, DEC-e98827, DEC-c05551, DEC-bacbf5 and DEC-7a8cbc. With FND-ERR-022."
status: proposed
date: 2026-12-09
project: bc-docs
domain: contracts
subdomain: foundation
focus: time zone of a legal entity and the business date
amends:
  - DEC-e48fde
  - DEC-e98827
  - DEC-c05551
  - DEC-bacbf5
  - DEC-7a8cbc
related_adrs: [DEC-79b62f, DEC-c48b0f]
---

# The time zone of a legal entity is a dated tenant fact, and a known instant takes its business date from it

*Proposed by the PRG-10 controller (unit SES-6f9a4d, TSK-1e431b), 2026-12-09. DEC-XXXXXM is a placeholder: the DevHub allocator assigns the uid and the D-number when the controller records this decision. Draft wording: barecount-devhub branch claude/rules-missing-ten, `artifacts/chief/rules-missing-ten-2026-12-08/FOUNDATION-AMENDMENTS-L-M.md` at `d2df882e`, and the owner's answers in `DECISIONS.md` of the same folder.*

**Proposed, not in force.** This record takes effect only when the owner decides it in his own grant on the bc-exchange desk. Until then the earlier records stand as written.

## Context

A legal entity in India ships goods at 01:30 on 1 July, India time. Its source system stores this as 30 June, 20:00, in UTC. The month of the shipment then depends on how the software stores its times. DEC-e98827 left open "the time zone of a source that stores a date with a time".

The owner answered:
1. **The time zone of a legal entity** (2026-12-08, "A: legal entity's zone"): every legal entity must have a time zone, with no default. Until it is set, the platform reads no business records for that entity. Where a source gives a date with a time, the time zone of the legal entity decides the day. A plain date, such as an invoice date, stays as it is. A legal entity with sites in several time zones follows the one zone set for it.
2. **M.1** (2026-12-09, "Yes, correct June"): at Mira Foods the Indian entity's zone was set to London by mistake, and June closed at 804,000. June is corrected to 800,000 at its original cut-off, with the reason and date recorded, and the original 804,000 stays unchanged and readable. The time zone becomes a fourth tenant fact of a recorded mistake. Affected records are admitted again from their saved originals. Time zones have dated versions.
3. **M.2** (2026-12-09, "Yes, midnight earlier"): a move or a time-zone change starts at midnight in the earlier zone on its start date. From that moment the new zone gives the date, and no day falls before the start date.
4. **M.4** (2026-12-09, "Yes, agree M"): the wording of amendment M at `d2df882e`.

## Decision

1. **Every legal entity has a time zone, with no default.** The platform reads no business records of a legal entity until its time zone is set. The check comes before the Reader sends its source request, and before any bounded onboarding sample reads business records.
2. **The time zone is a fourth dated tenant fact.** It stands beside the legal-entity binding, the currency and the fiscal calendar assignment. Each version applies from a stated date. A correction is a new version that names the version it corrects. No act overwrites an earlier version.
3. **A business date given on its own stays as supplied.** It selects all four versions.
4. **A known instant takes its business date from the legal entity's time zone.** When the declared business-date field gives a known instant, admission uses that instant to select the legal-entity binding and the time zone. The applicable zone gives the business date. The business date then selects the currency and fiscal calendar versions. Observation time selects no version.
5. **A move or a time-zone change starts at midnight in the earlier zone.** A source company's move to another legal entity, or a change of time zone, takes effect at midnight on the start date in the earlier zone. Before that instant the earlier binding and zone apply. From that instant the applicable new binding or zone applies. The applicable zone gives the business date, with the start date as the earliest day.
6. **A starting position uses the start day.** For a record admitted for a starting position, the start day selects all four versions.
7. **Admission records the business date and the four versions it used.** Canonical evaluation uses these recorded choices and selects none of the tenant facts again.
8. **A wrong time zone is a recorded mistake.** After a correction of a time-zone version, the platform admits each affected record again from its saved original. The new admission keeps the source time and observation time of the saved record. Each affected final result receives its own corrected result at the original cut-off, with the reason and date recorded. The original result stays unchanged and readable.

## Rules

- **R1.** A write that overwrites a time-zone version, or records a correction that names no predecessor, is refused.
- **R2.** A Reader run, or a bounded onboarding sample, that would read business records of a legal entity without a time zone is refused before its source request.
- **R3.** Where the record kind requires a legal entity, admission refuses a source record if a required version or business date is missing or wrong.
- **R4.** Metric evaluation withholds a total if it can include a record that needs admission again after a time-zone correction. The observation must fall within the cut-off and the record must lack a usable Canonical Object.
- **R5.** A corrected result with a wrong cut-off, or without its reason or date, is refused, and the original final result never changes.

The rule text that will enter the rulebook is a separate act. Its draft is Part 4 of amendment M in FOUNDATION-AMENDMENTS-L-M.md.

## What changes in each earlier record

| ADR | Exact point | Change |
|---|---|---|
| DEC-e48fde | Decision 2, first and second bullets; R3; the amendment by DEC-e98827, item (e) | Four tenant facts, not three: the time zone of the legal entity is added. The check before reading, decision 3, decision 4 and the midnight rule of decision 5 decide the business date and the versions. Admission records the business date and all four version references. |
| DEC-e48fde | R4 | After a time-zone correction, each affected record is admitted again from its saved original, keeping its source and observation times. |
| DEC-e48fde | Decision 6, first bullet | A recorded mistake can be in one of four tenant facts. Affected final results are corrected at their original cut-offs, with the reason and date recorded, and the originals stay unchanged and readable. |
| DEC-e98827 | Decision 6 ("Its business date selects the legal entity, the currency and the fiscal calendar.") | For a known instant in the declared field, admission selects the binding and zone and derives the business date under decisions 4 and 5. |
| DEC-e98827 | "What this record does not decide", the time zone of a source that stores a date with a time | Settled by decisions 4 and 5, except a source time without an offset (below). |
| DEC-c05551, DEC-bacbf5, DEC-7a8cbc | The as-of date of the legal-entity binding, as DEC-e48fde and DEC-e98827 amended it | For a known instant, admission selects the binding under decisions 4 and 5. |
| DEC-bacbf5 | D4, the bounded sample of a candidate run | The check of decision 1 comes before the sample reads business records. |

**Read, no change:**
- RL-123: Reader and Connection schedules keep their own clock.
- RL-140 (agreed, U.2): admission keeps each source date and time as supplied in the preserved source record. UTC storage is a product standard, not a rule.
- RL-136: the derived business date supplies neither a reading time nor proof of completeness.

## Foundation gate (DEC-79b62f)

1. **Why this location.** A, the admission boundary: the business date and the tenant facts are recorded references of an observation, set once at admission (Invariant I). B for the Admission Contract's declaration of the business-date field.
2. **Why not an upper layer.** The source cannot know the tenant's legal entity or its time zone.
3. **Why not a lower layer.** Canonical evaluation must not select tenant facts again. A display setting would give two months for one shipment.
4. **Design act or execution act (DEC-c48b0f).** Design act: it adds a missing declaration, the time zone of a legal entity, and corrects how the business date is derived.

## What this record does not decide

- M.3: how to read a source time without an offset, and whether admission refuses it when no clock is declared. A product question.
- Which date fields besides the declared business-date field receive a derived local date.
- The steps and timing for admitting records again and issuing corrected results. They belong in the product specification (M.1).
- UTC storage, database connection settings and display: product standard U (U.2).
- Any rule text, Glossary entry, schema, code or live run.

FND-ERR-022 shows the Foundation texts before and after. This record adds no invariant.
