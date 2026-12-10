---
id: FND-AMD-002
title: "The Foundation follows the PRG-10 M7.1 integrity study"
status: closed
authority: authoritative
affected: All ten Foundation chapters in docs/foundation
opened: 2026-12-10
---

# FND-AMD-002: the Foundation follows the M7.1 integrity study

*Filed by the PRG-10 controller (unit SES-734be6, task TSK-6491ce). It closes in the landing that applies it.*

## What it is

This amendment applies 286 text edits to the ten Foundation chapters. Each edit carries out a ruling of the PRG-10 M7.1 Foundation integrity study (read only).

**The edit list:** `artifacts/prg10/m71-foundation-study-2026-12-10/AMENDMENT-EDITS.md` in barecount-devhub.
- Commit: `59f31ac6afabca642c620f7d6e512379f246a2ed` (the landing of barecount-devhub PR 604).
- sha256: `0ca50db1447f6d9ed1ae6cf6ad1135f38254d79a6fd5224c67a92dc2ff568301`.
- Each row names its file, its lines, the exact old and new text, its ruling and its findings. The list holds every sentence this amendment removes or adds.

## Authority

**The owner's grant (request 918, part 1):** grant id `2026-12-10T15-31-59-007Z-78559125`, text sha256 `78559125cff5ef2bdbe5dcd238d6b066c4cf84abc40efc792c365a232c713b20`.

The study's rulings came from the owner on 2026-12-10. The Chief cast the remaining votes under the owner's standing direction of that day. The study folder records each ruling with its source.

## The rulings it carries

A row that carries several rulings counts under the first group it names.

| Group | Subject | Rows |
|---|---|---|
| A | How the Foundation changes, and its own authority | 28 |
| B | Lifecycle states and the hand-over of a version | 3 |
| C | Derived canonical contracts and derived metrics | 15 |
| D | Canonical Mapping and Canonical Field described as live | 9 |
| E | Evaluating again, replacement and final results | 13 |
| F | Contradictions with locked rules or the Glossary | 14 |
| G | Conversation and Trust surface statements | 5 |
| H | Decision references that were superseded or wrong | 25 |
| I | References to sections that do not exist | 21 |
| J | Glossary terms and prohibited forms | 78 |
| K | Forbidden vocabulary | 14 |
| L | Detail that belongs in platform rules | 61 |
| **All** | | **286** |

## Held out

Five findings stay out of this amendment: F-011, F-015, F-016, F-017 and F-018. Each replaces a hand-typed list or count with a generated section (RL-61). No generator emits those lists yet. Task TSK-26979a builds the generator, and a later act applies these findings.

## How to verify

1. Read the edit list from git at commit `59f31ac6` and check its sha256.
2. Apply its rows to `docs/foundation` at the base commit of this landing. Each old text occurs exactly once, and every row applies.
3. Compare the result with the chapters of this landing. They match byte for byte.
4. Run `scripts/docs-control/check_writing_rules.py` and `scripts/docs-control/audit_frontmatter.py`. Both pass.
