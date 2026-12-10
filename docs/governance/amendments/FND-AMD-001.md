---
id: FND-AMD-001
title: "Foundation leaves the input correction and the unsigned total to their rules, and states where an amount's sign is applied"
status: closed
authority: authoritative
affected: The Contract Grammar (the "Derived metrics" paragraph and the bullet "A total adds like with like"); The Evaluation Boundaries (canonical evaluation boundary, after "All or none")
opened: 2026-12-10
---

# FND-AMD-001: the input correction, the unsigned total and the sign of an amount

*Filed by the PRG-10 controller (unit SES-734be6, task TSK-52673a) and closed in the landing of the PRG-10 M6.1 decision record acts.*

**The owner's grants:**
- **Request 907:** grant id `2026-12-10T12-23-07-109Z-e79e7450`, text sha256 `e79e74500eb35d60fe04d59e71f2a3101a68e79cd6b7cb5bcf119f7c28f83944`.
- **Request 908:** grant id `2026-12-10T12-30-08-045Z-1a610e60`, text sha256 `1a610e60fb3f3db66daf6a03abc84ec71945e3d73a16a2656355d74a6ac08bf7`. Request 908 replaces part A of request 907 with this amendment.
- **Request 909:** grant id `2026-12-10T12-33-08-355Z-3797a9d4`, text sha256 `3797a9d40b2bc0e2f02aaf3697fa8202513f6de998b137018eb10228e9feec23`. It adds the removal of the refusal sentence that followed (item 2), and the active wording of one sentence of the sign paragraph.

**The owner in chat, 2026-12-10:**
- On the first wording: "Foundation erratum" sounds wrong, and the narrowed net-total sentence and the corrected-input sentence cannot go into the Foundation.
- On this change: "Yes, remove both, keep the sign paragraph".
- On the refusal sentence that pointed at the removed rule: "Yes, remove it too".
- On the passive sentence of the sign paragraph, which the writing rule RL-115 refuses: "Yes, use the active wording".

## Removed

1. **The Contract Grammar, "Derived metrics":** "A correction of an input cascades: every derived metric that pins it is checked again before the correction goes live."
   - It contradicted DEC-fea2a6 decision 6 and RL-33, which now govern on their own. A correction goes live, and the derived metrics that pin the old input are out of date.
   - This was contradiction C-05 of the PRG-10 register.
2. **The Contract Grammar, "A total adds like with like":** the sentence on a group whose measure is an unsigned amount over document types of opposite business signs. RL-17 governs on its own.
   - The refusal sentence that followed it is also removed (grant 909): "A metric contract that realizes a member of such a group without that type selection is refused at realization." The last sentence of the bullet stays.
   - This was contradiction C-08 of the PRG-10 register.

## Added

**The Evaluation Boundaries, canonical evaluation boundary,** a paragraph after "All or none":

> **The sign of an amount (DEC-3d5070, RL-17, FND-AMD-001).** Canonical evaluation applies the sign of each amount exactly once. The sign comes from the signs that the pinned Canonical Contract version holds for its canonical values. Only an amount concept declared unsigned magnitude takes that sign. The Canonical Contract declares as signed an amount that the source records with its sign, and that amount keeps its sign. Metric evaluation never applies a sign.
