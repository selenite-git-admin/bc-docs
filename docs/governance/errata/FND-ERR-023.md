---
id: FND-ERR-023
title: "Foundation lets a time-zone change give a business date before its start date, and dates a company's move between legal entities itself"
status: closed
authority: authoritative
affected: The Evaluation Boundaries (Admission boundary, the paragraph "The Admission Contract declares which source field gives the business date…")
temporary_governance:
  - DEC-3b5831 Amendment 1 (decided 2026-12-10, grant 901)
target_resolution: applied; the paragraph takes the replacement text in the landing of DEC-3b5831 Amendment 1, under the owner's own grant on the bc-exchange desk, and this erratum closes then
opened: 2026-12-10
---

# FND-ERR-023 — Foundation on the business date at a time-zone change and on a company's move

*Filed with DEC-3b5831 Amendment 1 (TSK-181682, unit SES-734be6). Closed in the same landing, under the owner's grant on the bc-exchange desk: request 901, grant id `2026-12-10T10-50-50-991Z-32b5202b`, text sha256 `32b5202b7f4db16d9e994c547d3b0610984507904df6d4195808bf47c73de255`. FND-ERR-023 is the next free number after FND-ERR-022, checked against bc-docs main and the open bc-docs pull requests.*

## Contradiction summary

| What Foundation says | What the owner ruled | Edit |
|---|---|---|
| The applicable zone gives the business date, "with the start date as the earliest day", as a fact assumed. At a change to a zone behind the earlier one, the new zone gives a date before the start date (Asia/Tokyo to America/Los_Angeles effective 2024-01-02 gives 2024-01-01 at the changeover instant). | Q9, "keep it" (M.2 kept): the start date sets the business date, and admission records the date the zone gave. | N-1 |
| A source company's move to another legal entity takes effect at midnight on the start date in the earlier zone, so BareCount dates the move. | BareCount only observes the source: the system of record records the move, admission takes the legal entity each source record carries, and BareCount never infers or re-dates a move. | N-1 |

## Implementation behavior

Current platform behavior was not verified for this entry. Recording the date the zone gave needs storage on the Source Object, a separate database change under its own owner yes.

## Resolution state

Closed. The owner decided it by grant 901. The platform will not follow the new text until a separate software and database change.

## Current and replacement texts

**N-1, The Evaluation Boundaries, Admission boundary.** Current text (bc-docs main before this landing):

> For this selection, two changes take effect at midnight on the start date in the earlier zone. They are a source company’s move to another legal entity and a change of time zone. Before that instant the earlier binding and zone apply. From that instant the applicable new binding or zone applies. The applicable zone gives the business date, with the start date as the earliest day.

Replacement text:

> For this selection, a change of the legal entity’s time zone takes effect at midnight on the start date in the earlier zone. Before that instant the earlier zone applies. From that instant the new zone applies. The business date is the date that the applicable zone gives for the known instant. If that date is earlier than the start date of the zone version in force, the business date is that start date, and admission records the date the zone gave and that the start date set the business date (DEC-3b5831, decision 5). A source company’s move to another legal entity is recorded by its system of record: admission takes the legal entity that each source record carries, and BareCount never infers or re-dates a move.

The rest of the paragraph is unchanged.
