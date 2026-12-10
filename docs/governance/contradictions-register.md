---
title: "Contradictions register"
status: locked
authority: reference
---

# Contradictions register

A contradiction is two authoritative texts that cannot both hold. This register lists the contradictions that are open today.

An entry stays only while it is open. The commit that writes its ruling removes the entry. There is no resolved state.

The DevHub page `/rules/contradictions` reads the block below at the bc-docs `origin/main` commit. It shows open entries only.

On 2026-12-10 the register held 24 entries, C-01 to C-24. The owner's rulings wrote all of them, and the register started empty.
- bc-docs PR 316, merged at `b258f5e047d0ee5f19580256195807f6260de7f0`, holds FND-AMD-001, the acts DEC-e8c6ed and DEC-e14211, and the ADR amendments.
- Rulebook act `f6f73228-c4ff-4b59-8f72-7131119ff458` holds RL-38 v2 and RL-44 v3, under grant 912.
- The earlier rulings Q1 to Q10 and D5 wrote the rest. The owner dropped C-06 and C-07.
- The 24 entries stay in git, in barecount-devhub `config/rules-register.draft.json` at commit `6f3b5687448fd7a974bfe049b5b4d2863f8efe00`.
- Their outcomes are in barecount-devhub `artifacts/prg10/m61-contradictions-2026-12-10/PLAN.md` at commit `5f2b96b3bb06c4899990a4eac4cf3f6f70120930`.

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
