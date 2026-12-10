---
title: "Contradictions register"
status: locked
authority: reference
---

# Contradictions register

A contradiction is two authoritative texts that cannot both hold. This register lists the contradictions that are open today.

An entry stays only while it is open. The commit that writes its ruling removes the entry. There is no resolved state.

The DevHub page `/rules/contradictions` reads the block below at the bc-docs `origin/main` commit. It shows open entries only.

On 2026-12-10 the earlier DevHub register held 24 entries, C-01 to C-24. Each entry's ruling is now written or dropped, so this register starts empty.

The evidence can be reproduced from these commits:
- The 24 entries are in barecount-devhub `config/rules-register.draft.json` at commit `6f3b5687448fd7a974bfe049b5b4d2863f8efe00`. The command `git show 6f3b5687448fd7a974bfe049b5b4d2863f8efe00:config/rules-register.draft.json | jq '.contradictions | length'` prints 24.
- The outcome of each entry is one row of the table "Table of all 24" in barecount-devhub `artifacts/prg10/m61-contradictions-2026-12-10/PLAN.md` at commit `39d2c9b7ee94b730b402e9356ad2781b7086e500`. The command `git show 39d2c9b7ee94b730b402e9356ad2781b7086e500:artifacts/prg10/m61-contradictions-2026-12-10/PLAN.md | grep -cE '^[|] C-[0-9]{2} [|]'` prints 24.
- In that table, 13 rows read DROP-ONLY. Their rulings were already written in earlier decided records, which each row names.
- Two rows, C-06 and C-07, are drops the owner confirmed on 2026-12-10.
- Nine rows needed requests A, B or C. Requests A and B are written in bc-docs PR 316, merged at `b258f5e047d0ee5f19580256195807f6260de7f0`. That merge holds FND-AMD-001, the decided records DEC-e8c6ed and DEC-e14211, and the ADR amendments.
- Request C is written in rulebook act `f6f73228-c4ff-4b59-8f72-7131119ff458`, which locks RL-38 version 2 and RL-44 version 3 under desk grant 912. Its read-back is in barecount-devhub `artifacts/prg10/m61-contradictions-2026-12-10/relock-912/` at commit `39d2c9b7ee94b730b402e9356ad2781b7086e500`.
- The owner's answers to the questions on C-08 and C-23 are written in FND-AMD-001 and in the amendments of PR 316.

## The entries

The block below holds one JSON array. Keep exactly one block with the info string `json contradictions`. Today the array is empty.

Each entry is an object with these fields. Text fields may use only `code` and **bold** marks.
- `id`: the entry number, "C-nn".
- `group`: the topic the entry belongs to.
- `conflict`: the two texts and where they disagree.
- `decision`: the question the owner must rule on.
- `options`: the ways to settle it, as a list of text.
- `recommendation`: the option the controller proposes.
- `layer`: the repair layer, A to F.
- `blocks`: what the entry holds up, as a list of text.

```json contradictions
[]
```
