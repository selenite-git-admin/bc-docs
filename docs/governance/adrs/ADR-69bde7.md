---
uid: DEC-69bde7
title: "Working rules in the rule register"
description: "The owner's Q10 ruling of 2026-11-30: working rules (how builders, controllers and the auditor work) go in the rule register under this ADR, with the same fields and ladder as platform rules, enforced by versioned hooks, DevHub and the desk; an unversioned host hook never counts as enforced."
status: in_progress
date: 2026-11-30T05:28:00.000Z
project: bc-docs
domain: governance
subdomain: governance/rule-register
focus: working rules
related_adrs: [DEC-53dc2d, DEC-ebf0b4, DEC-081931, DEC-b7d985]
---

# Working rules in the rule register

*Recorded in DevHub as D703. Part of the rulebook package of 2026-11-30. The owner's ruling is in barecount-devhub `artifacts/operator-review/DECISIONS-workflow-review.md` (branch `claude/operator-review-content`, commit `770acd24`), entry "The 10 rule decisions, Q10 agreed: working rules in the register". The candidate rules are RL-64 to RL-101 of `artifacts/chief/rules-merged-list-2026-11-30.md` on that branch; it settles C-11.*

## Context

The lessons study of 2026-11-30 found recurring lessons from live-risk incidents held only by memory files, CLAUDE.md, or a host-only hook that is neither versioned nor tested (for example the pkill refusal). No ADR hosts the sentences of these rules.

## Decision

1. **Working rules go in the register** under this ADR, with the same fields, locations, derived state and ladder as platform rules (DEC-53dc2d).
2. **They are enforced by versioned hooks, DevHub and the desk** (bc-exchange). Their `runtime` targets name a file in a repository.
3. **The Mac-only hooks move into the barecount-devhub repository with tests,** and are installed from committed bytes.
4. **An unversioned host hook never counts as enforced.**
5. **A memory lesson enforced by a rule is archived,** pointing at the rule id.
6. **Each working rule enters this ADR's `## Rules` section by its own amendment,** with its enforcer, or as `missing` with an owner and a task. This record states the frame and the rules above; it loads none of RL-66 to RL-101 yet.

## Rules

- **R1.** A working rule counts as enforced only through a hook, DevHub route or desk check whose file is versioned in a repository and has a refusal test in that repository's CI.
- **R2.** A memory file whose lesson is enforced by a register rule is archived and names the rule id.

The rules files are not written by this landing (register unit U1, DEC-53dc2d).

## Boundary

This record authorizes no hook change, DevHub change or desk change. Its status change needs the owner's recorded grant.

*Status reconciled 2026-12-03 (DEC-623f8f Amendment 1): in_progress — hook scripts versioned in barecount-devhub scripts/git-hooks. Left: working-rule entries and Mac-only hook moves to confirm.*

## Rule uids

The rules this record names by code, with their uids.

| Code | Uid | State |
|---|---|---|
| RL-64 | RUL-43b1ee | listed |
| RL-65 | RUL-24a898 | listed |
| RL-66 | RUL-d37fff | withdrawn |
| RL-67 | RUL-b0f1e1 | listed |
| RL-68 | RUL-3fc408 | listed |
| RL-69 | RUL-566a0b | withdrawn |
| RL-70 | RUL-1526a8 | listed |
| RL-71 | RUL-3d2bd5 | listed |
| RL-72 | RUL-e4d37c | listed |
| RL-73 | RUL-71cc95 | listed |
| RL-74 | RUL-f6bae9 | listed |
| RL-75 | RUL-85295a | listed |
| RL-76 | RUL-a75fde | listed |
| RL-77 | RUL-4e75c9 | listed |
| RL-78 | RUL-b5b012 | listed |
| RL-79 | RUL-181afe | withdrawn |
| RL-80 | RUL-f78dc9 | listed |
| RL-81 | RUL-2ad76f | listed |
| RL-82 | RUL-c7fdbe | listed |
| RL-83 | RUL-04b91b | listed |
| RL-84 | RUL-710998 | listed |
| RL-85 | RUL-8c845a | withdrawn |
| RL-86 | RUL-4d355b | listed |
| RL-87 | RUL-19ea30 | withdrawn |
| RL-88 | RUL-a75f17 | listed |
| RL-89 | RUL-5502d9 | withdrawn |
| RL-90 | RUL-ed9b69 | listed |
| RL-91 | RUL-ad0640 | listed |
| RL-92 | RUL-414788 | listed |
| RL-93 | RUL-b51e3d | listed |
| RL-94 | RUL-d07892 | listed |
| RL-95 | RUL-8b5e29 | listed |
| RL-96 | RUL-ab8110 | listed |
| RL-97 | RUL-93d941 | listed |
| RL-98 | RUL-9c3716 | listed |
| RL-99 | RUL-76ac7d | listed |
| RL-100 | RUL-e8a974 | listed |
| RL-101 | RUL-78ff6c | withdrawn |
