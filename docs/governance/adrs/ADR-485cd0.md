---
uid: DEC-485cd0
title: "A metric contract version pins its canonical contract versions and fields; it reads no business concept"
description: "Metric contract version pins canonical contract versions and fields, names no business concept; supersedes DEC-1002c9; with FND-ERR-017"
status: proposed
date: 2026-12-01T16:35:22.366Z
project: bc-docs
domain: metrics
subdomain: mcf-trust-chain
focus: metric contract version input pinning by canonical contract version and field
supersedes: DEC-1002c9
---

# A metric contract version pins its canonical contract versions and fields; it reads no business concept

## Context

The registry is a dictionary for authoring (RL-104); a run reads only pinned versions (RL-110); Foundation Invariants II and IV. Served bc-core selects the active canonical contract version and joins the registry at run time, which the concept-mediated declaration of DEC-1002c9 forces. Owner rule-text approval: grant 747 (2026-12-01T16-29-37-530Z-7e195d8c, sha256 7e195d8c08194bb69104fbf4a80a7741a85f5d9dadc9b544ebfb35e393b67058). Decided status needs its own recorded grant.

## Decision

The owner's rulings of 2026-12-01 (D1 to D5, D1 as corrected; a contract exists only as its versions). A metric contract version names each input, filter and group-by dimension by a pinned canonical contract version and a field that version declares, and its grain by a pinned canonical contract version; it stores no business concept, concept version, entity or entity version. Concepts connect at authoring and realization only (RL-18 v2). A run reads only Canonical Objects of its pinned canonical contract versions, never selects an active one, never reads the Business Concept Registry, and records the versions it read (equal to its pins). The identity of a metric contract version and every reference it makes are built from pinned canonical contract versions and fields (mcf-hash-v4 under its own ADR); a new canonical contract version reaches a metric only through a new, proven metric contract version that pins it and realizes the same Metric Directory definition. The 3 Customer Invoice Count metric contract versions stay history. DEC-1002c9 Decision 7 carried forward. Effective with the batch D split. Supersedes DEC-1002c9; amends DEC-c3e57f, DEC-47c3fb, DEC-5b01b8, DEC-afedb9. With FND-ERR-017. Open point for the owner: parent rows above versions.
