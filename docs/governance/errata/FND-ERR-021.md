---
id: FND-ERR-021
title: "Foundation lets a metric contract version become active on one matching demo value"
status: closed
authority: authoritative
affected: The Contract Grammar (Lifecycle and deprecation policy, MCF Metric Contract family, Demoed and Derived metrics); the Vocabulary (S7.5, the row Demoed and a new row)
temporary_governance:
  - DEC-47eff5 (decided 2026-12-09, grant 872)
target_resolution: applied; the chapter and the Vocabulary take the replacement texts in the landing of DEC-47eff5, under the owner's own grant on the bc-exchange desk, and this erratum closes then
opened: 2026-12-09
---

# FND-ERR-021 — Foundation on a metric that the demo data never really tested

*Filed with DEC-47eff5 (TSK-1e431b, unit SES-6f9a4d). Closed in the same landing, under the owner's grant on the bc-exchange desk: request 872, grant id `2026-12-09T07-40-03-416Z-629810f1`, text sha256 `629810f1db596e2e93518468061e16deec026249d939fb4d6eedc532416e0464`. FND-ERR-021 is the next free number after FND-ERR-020, checked against bc-docs main `42c7e69` and the open bc-docs pull requests on 2026-12-09.*

## Contradiction summary

| What Foundation says | What the owner ruled | Edits |
|---|---|---|
| A version reaches `active` only when it is Demoed: one value that agrees with the locked reference is enough. A derived metric becomes `active` when its inputs are proven and `active` and its own value matches. | L.1 to L.4 (2026-12-08 and 2026-12-09): activation also requires eligible demo evidence with at least two different values that agree with the locked reference, and no "not tested by the demo data" mark. A reviewer may keep the mark with a written reason. Later evidence for the same version may supply the second value. | L-1 to L-4 |

## Implementation behavior

This entry corrects Foundation against the owner's answers. L.3 records that bc-db migration 0076 permits one Demoed declaration per metric contract version. Runtime activation was not verified in this review.

## Temporary governance

Foundation at `42c7e69` governs until the owner's grant. DEC-47eff5 and the replacement texts in this pull request are pending. Once the owner decides DEC-47eff5, it governs, and this erratum closes in the same landing.

## Resolution state

Closed. The owner decided it by grant 872, and the auditor accepted the wording on thread gen-0724f7, reply 01. The owner agreed the wording in chat (L.4). The platform will not follow the new text until a separate software and database change.

## Current and replacement texts

The current texts are at bc-docs main `42c7e69`. The replacement texts are those agreed in FOUNDATION-AMENDMENTS-L-M.md (barecount-devhub `d2df882e`), with the sentence splits listed below.

### L-1. `docs/foundation/the-contract-grammar.md` — `## Lifecycle and deprecation policy` → `### MCF Metric Contract family` → `**Demoed.**`

**Current text:**

```text
A
version reaches `active` only when it is Demoed: its value, evaluated on the demo plane, agrees
with the expected value of its locked reference. A later change of the demo world does not
undo it.
```

**Replacement text:**

```text
Demoed records that the value evaluated on the demo plane agrees with the expected value of its locked reference. A version reaches `active` only when it is Demoed and no “not tested by the demo data” mark remains. Eligible demo evidence must also show at least two different values that agree with its locked reference. A later change of the demo world does not undo Demoed. A proof that is no longer current blocks a new activation.
```

### L-2. `docs/foundation/the-contract-grammar.md` — `## Lifecycle and deprecation policy` → `### MCF Metric Contract family` → `**Derived metrics (DEC-afedb9).**`

**Current text:**

```text
It becomes `active` when every input it pins is proven and
`active` on those exact versions, and its own value matches its locked reference from the same
source.
```

**Replacement text:**

```text
It becomes `active` only when every input it pins is proven and `active` on those exact versions. Its own value must also match its locked reference from the same source, and it must meet the same demo-evidence and mark conditions.
```

### L-3. `docs/reference/vocabulary.md` — `## Slice 7: the frame's words` → `### S7.5 The word for proof on the demo plane` (row `**Demoed**`, `True when` column)

**Current text:**

```text
A version reaches `active` only when Demoed (The Contract Grammar)
```

**Replacement text:**

```text
Demoed records agreement with the locked reference. Activation also requires two different matching demo values and no remaining “not tested by the demo data” mark.
```

### L-4. `docs/reference/vocabulary.md`, S7.5, new row

**Current text:**

```text
(no row)
```

**Replacement text:**

```text
| **not tested by the demo data** | The sample data leaves this metric contract version untested. | The version cannot become active while this mark remains. The mark clears when eligible demo evidence shows two different values that agree with the locked reference, however small the difference, unless a reviewer keeps it with a written reason. | Rule L, once locked |
```

## Sentences split for the writing rules

The writing rules RL-114 (at most 25 words in a sentence) and RL-115 (passive voice) block a merge at a shrink-only baseline. These agreed sentences were split with the same meaning:

| Edit | Agreed sentence | Sentence in the replacement text | Writing rule |
|---|---|---|---|
| L-1 | A version reaches `active` only when it is Demoed, eligible demo evidence shows at least two different values that agree with its locked reference, and no “not tested by the demo data” mark remains. | A version reaches `active` only when it is Demoed and no “not tested by the demo data” mark remains. Eligible demo evidence must also show at least two different values that agree with its locked reference. | RL-114, RL-115 |
| L-2 | It becomes `active` only when every input it pins is proven and `active` on those exact versions, its own value matches its locked reference from the same source, and it meets the same demo-evidence and mark conditions. | It becomes `active` only when every input it pins is proven and `active` on those exact versions. Its own value must also match its locked reference from the same source, and it must meet the same demo-evidence and mark conditions. | RL-114 |

## A repetition removed

The replacement text of L-1 ends with "A proof that is no longer current blocks a new activation." The next sentence of the chapter repeated it. The repetition is removed and the rest of that sentence stays:

| Current sentence | Sentence in the pull request |
|---|---|
| A proof that is no longer current blocks a new activation but never undoes Demoed (the owner's ruling of 2026-11-23, ...). | Such a proof never undoes Demoed (the owner's ruling of 2026-11-23, ...). |

## Not in bc-docs

The Glossary entries "Metric Demoed" (TRM-e2142f) and "Not tested by the demo data" (TRM-4963fb) live in DevHub. They change in a separate act (FOUNDATION-AMENDMENTS-L-M.md, amendment L, Part 2 items 5 and 6).

## References

- DEC-47eff5; DEC-afedb9, DEC-fea2a6, DEC-025bfc (amended); DEC-e99811 (read, no change).
- barecount-devhub `artifacts/chief/rules-missing-ten-2026-12-08/DECISIONS.md`, entries L.1, L.2, L.3 and L.4.
