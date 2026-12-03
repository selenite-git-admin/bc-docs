---
uid: DEC-cecdfc
title: "Every act has a door: nothing is done without a screen or a command, and one act has one implementation"
description: "An act a person makes on the platform is Built only when a screen or a command reaches it; request-only is Partly built; one act has one implementation behind its doors."
status: in_progress
date: 2026-11-21T02:26:21.842Z
project: platform
domain: governance
subdomain: governance/product-discipline
focus: every act has a screen or a command; one implementation per act
---

# Every act has a door: nothing is done without a screen or a command, and one act has one implementation

## Context

The code-first service audit of 2026-11-21 read 386 service and controller classes of bc-core and found live requests that no screen and no command calls (by-hand observation and admission routes, older catalog routes), with checks nobody exercises. A door is where confirmation, a dry run, the role and the evidence reference are asked for the same way every time; a raw request skips them. An act with neither door is then either missing its door or dead code, which makes the audit a yes or no question. It also fits the confirmed intent of one metric's value reached by commands and proven against the source.

## Decision

Decided by the owner on 2026-11-21 during the workflow review, after the code-first service audit found live acts that only a raw request reaches. His words: "NOTHING should be allowed without UI or CLI. Hygiene/discipline -- that will save costly errors." and "Agreed on both, record the decision and update states."

1. An act a person makes on the platform (a feature of type functional on the Workflows page) is finished only when a screen or a command reaches it. An act that works by request only is Partly built, with the note "works by request only; no screen or command". This replaces the earlier rule of this review that a feature is Built when its request or command works even with no screen.

2. The rule applies to acts. A validation (a rule such as "refuse an ungoverned reader") and a quality ride on the act they belong to and need no door of their own. A feature the platform carries out by itself, on a schedule or an event, names its trigger instead of a door.

3. A customer's own system calling the platform (webhooks, machine credentials) is a legitimate door when it is declared as one on the feature.

4. The rule is discipline, not protection. A screen and a command both call the same request, and the request stays callable by anyone holding a token. "No screen calls it" is never a reason to call a request safe; the checks on the server must hold whatever doors exist.

5. Nothing new is accepted as done without its screen or command. An existing act with no door gets a command, gets a screen, or is retired; the list of such acts is the work list of the command-line program.

6. One act has one implementation. The owner raised it as a question in the same conversation ("any FEATURE should not be implemented in more than ONE way/door??") and confirmed this wording ("Yes, confirmed"): a screen and a command may both exist for an act, and both call the same single implementation, holding no logic of their own; two separate code paths that perform the same act are not allowed. Where two exist today (for example the older metric catalog and definition routes beside the governed catalog), one is retired.

No enforcement mechanism is built by this decision. The Workflows page shows which acts lack a door.

## Amendment 1 (2026-11-21): the words, the layers, and point 3 replaced

The original text above stays as decided and is not rewritten. This amendment says three things.

AUTHORITY: recorded operator grant `2026-11-21T15-01-48-960Z-a0f7000f`, text sha256 `a0f7000f76998a96c2330519d6f4a0dcaebbda44127fa95965539219abf28c4b`, method totp.

**1. The words.**

| The record says | It means |
|---|---|
| a door | a declared interface |
| a screen or a command | a declared interface of kind screen or command |
| a request | an endpoint: one operation of the API, a method and a path |
| a feature of type functional | an act |
| Built | Done |
| Partly built | WIP |

**2. The layers.** A service does the act. The API stands in front of the service, and one operation of it is an endpoint. The interfaces stand in front of the API: the UI, the CLI and the Public API. A schedule and an event start the service directly and skip the endpoint's checks.

**3. Point 3 of the record is replaced.**

- Data is admitted only through readers. No customer system hands the platform data by calling it.
- Webhooks are dropped from the product. Their features stay listed as to be retired until their code is gone.
- The Public API is read only.

Points 1, 2, 4, 5 and 6 hold as decided.

*Status reconciled 2026-12-03 (DEC-623f8f Amendment 1): in_progress — bc-core guide1-path-doors.metadata.spec CI gate; rule written in docs. Left: acts that only a raw request reaches are being closed per refactor program.*
