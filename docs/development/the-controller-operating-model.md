---
id: the-controller-operating-model
order: 38.5
title: "The Controller Operating Model"
status: drafting
authority: authoritative
depends_on: [devhub, decision-and-change-procedure, developer-experience]
governing_sources:
  - DevHub
  - Decision and Change Procedure
  - Developer Experience
  - "Mac auditor runbook (operations/mac-auditor-operations.md)"
governing_adrs:
  - DEC-41e4bc (Controller fleet; roster, responsibility map, roles, ownership, review ledger, close gates, hooks, availability, daily rhythm, five phases)
  - DEC-ebf0b4 (Session Discipline and Data Integrity Rules; the ten D268 rules every controller runs under)
  - DEC-081931 (The permanent gen- exchange; authority never travels in a message)
  - DEC-44456d (bc-external-audit as the auditor's home; Codex on the Mac under the bcauditor account)
  - DEC-a4e550 (ADR-First Decision Workflow; the ADR file is the source of truth, DevHub holds metadata)
  - DEC-623f8f (ADR Hygiene Policy; the supersession pair and the other seven rules the Architect enforces)
  - DEC-6f7615 (The Chief's deputy; the Architect stands in on operator-facing duties when the Chief is silent, and the Chief for the Architect)
  - DEC-1918d0 (cited by a controller charter in this chapter)
  - DEC-3395bc (cited by a controller charter in this chapter)
  - DEC-40b510 (cited by a controller charter in this chapter)
  - DEC-4c1396 (cited by a controller charter in this chapter)
  - DEC-5a9dee (cited by a controller charter in this chapter)
  - DEC-5b760c (cited by a controller charter in this chapter)
  - DEC-69bde7 (Working rules in the rule register; rule R2, a memory lesson enforced by a rule is archived)
  - DEC-69f09e (cited by a controller charter in this chapter)
  - DEC-8dc51d (cited by a controller charter in this chapter)
  - DEC-96cc78 (cited by a controller charter in this chapter)
  - DEC-9c0da7 (cited by a controller charter in this chapter)
  - DEC-a6cdae (cited by a controller charter in this chapter)
  - DEC-ae331f (cited by a controller charter in this chapter)
  - DEC-b049f6 (cited by a controller charter in this chapter)
  - DEC-b97390 (cited by a controller charter in this chapter)
  - DEC-c40e7a (cited by a controller charter in this chapter)
  - DEC-c48b0f (cited by a controller charter in this chapter)
  - DEC-e39ed3 (cited by a controller charter in this chapter)
  - DEC-e50b83 (cited by a controller charter in this chapter)
  - DEC-ecd55c (cited by a controller charter in this chapter)
  - DEC-ee6018 (cited by a controller charter in this chapter)
  - DEC-f0c0f7 (cited by a controller charter in this chapter)
  - DEC-f0e78e (cited by a controller charter in this chapter)
  - DEC-fa7c63 (cited by a controller charter in this chapter)
errata_referenced:
  - ADR-ERR-004 (roster of thirteen; amends DEC-41e4bc point 1)
v2_sources: []
diagrams: []
---

# The Controller Operating Model

**Status of this chapter.** The fleet (DEC-41e4bc) and the deputy pair (DEC-6f7615) have status `implemented`. This revision reads barecount-devhub `07cd0743b`, bc-docs `08ad618` and bc-infra `dff04fc`, with live reads dated 2026-12-26. Phases 0, 1 and 2 are built. No source read here records phase 3 as finished. Phase 4 is not built. The charters keep their verification of 2026-09-30, except where a line gives a later date. The roster of thirteen controllers is the operator's amendment of the ADR's twelve, recorded as erratum ADR-ERR-004. On 2026-09-30 the operator approved the nine recommendations of the research report "Controller charters from documentation" (where this chapter lives, how the roster is recorded, one authority vocabulary, the dead citations, the auditor as a Compliance control, the canonical portal design, DEC-96cc78, the documentation reader, and the provisional human role map); this chapter records them as decided, and the human role map remains provisional until people are named.

## Scope

This chapter defines the controller operating model: the fleet of controller sessions that owns the engineering work of BareCount. It gives the collective rules the fleet runs under and how far each rule has rolled out. It gives the escalation ladder and the roster of thirteen controllers with one charter each. It also states how a controller's brief derives from its charter. It covers messages between controllers, workers and model choice, the external builder lanes, and the Chief's reset and watch. It is written for a person taking a role in the fleet with no prior context. It states which parts are built and which are not.

This chapter leaves three things to other chapters. The registry substrate that records sessions, tasks, plans, decisions, change records and review verdicts is the DevHub chapter. The procedure for recording an architecture decision record and the plan-and-report change-record pair is the Decision and Change Procedure chapter. The operation of the independent auditor (what runs on the Mac Mini, who authorises what, how to re-arm, upgrade or roll back the service) is the Mac auditor runbook, `operations/mac-auditor-operations.md`. The documentation integrity register (the punch-list of stale documents with an owning controller per row) and the operator's nine open decisions live in the research report named above; this chapter references them and does not reproduce them.

**Governing source.** DEC-41e4bc; Development: Overview ("What Development Means").

## The Fleet

The fleet is a set of long-lived Claude sessions, each answering for one area of the platform, coordinated by one of them and enforced by the coordination registry. The terms below are used throughout this chapter with these meanings.

| Term | Meaning |
|---|---|
| Controller | A long-lived Claude session that owns one area of the BareCount platform: its documents, its repositories, its live systems, and the judgement rules that govern changes there. Each controller later reports to a human role |
| Worker | A short-lived session that a controller spawns for one bounded task. A worker names its controller when it opens |
| Chief | The controller of controllers. It runs the daily rhythm with the operator, routes work that no controller maps to, and holds the escalation ladder |
| Operator | The founder, today the only human in the loop. The operator talks to the Chief and the controllers, never to workers, and is the only source of authority for live acts |
| DevHub | The coordination registry (repository `barecount-devhub`), a Node and SQLite service on the AWS box. The Mac reaches it on `127.0.0.1:4000`. It records sessions, tasks, plans, decisions, change records and review verdicts, and it enforces the session-close gates. The DevHub chapter describes it |
| Session | The unit of governed engineering work in DevHub. A session is opened, carries a saved plan, records checkpoints, and closes with a report and a self-audit |
| Task | A unit of work recorded in DevHub (`TSK-xxxxxx`), with a lifecycle of parked, planned, in progress, and completed, aborted or failed |
| ADR | An architecture decision record, a file under `docs/governance/adrs/ADR-{uid}.md` in bc-docs, identified by a `DEC-xxxxxx` UID. ADR files are the source of truth for decisions; DevHub holds metadata (DEC-a4e550) |
| bc-docs | The documentation repository and the single source of truth for platform documentation, under `docs/` |
| bc-core | The platform's engine and API service, served on port 3100 |
| Codex | The independent auditor: a separate model session that reviews engine changes it did not author. It runs on the Mac Mini under the macOS account `bcauditor` (DEC-44456d) |
| The gen- exchange | The permanent message protocol between a session and Codex (DEC-081931). Threads are named `gen-xxxxxx`; a session publishes a message and waits for a protocol-valid reply |
| The desk (bc-exchange) | The auditor exchange desk, a service on port 3040 running as `bcauditor`, where the operator records grants. A request on the desk is never authority; only a recorded grant is |
| Grant | An operator authorisation recorded on the desk by entering the current six-digit code from an authenticator app. Every grant carries the SHA-256 of its text and a `grant_id` ending in the first eight hex characters of that hash |
| Serve move | The governed procedure that puts a pinned bc-core build (one detached worktree per served commit) on the live port 3100. It needs a review and an operator grant |
| Live window | The announced period during which a serve move, a database apply, or both are performed on the live host |
| Foundation | The architectural authority of the platform: the chapters under `docs/foundation/`, above all the six invariants and the authority model |
| MCF, MCV | The metric context framework (the `mcf` database schema and the bc-core services that author, certify, activate, bind and evaluate metric contracts) and a metric contract version, one governed version of a metric contract |
| Live tenant | `kaveri`, the only active tenant; the demo world it observes runs in Odoo on demand |

### Controllers, workers, the Chief and the operator

ADR DEC-41e4bc states the model in one sentence: BareCount work runs as a fleet of controller sessions with short-lived workers, and its rules are enforced by DevHub, not by memory or instructions. Every session declares a role, controller or worker; a worker names its controller; every session binds to exactly one task before it changes anything. Every task and plan has an owning controller. The operator talks to the Chief and the controllers, never to workers.

The operator has exactly three kinds of act, all verified against the live desk and the runbook. Authority: every live act (a database apply, a serve move, a cloud change, a secret) needs the operator's own recorded grant for that act (`mac-auditor-operations.md`, section 2); merges by Codex through the auditor GitHub App run under recorded grants (`4e95a6b8` for bc-core, bc-db, bc-portal and barecount-devhub; `1bea8fcd` for bc-docs; `22d493f8` for bc-exchange); production applies and any promotion beyond local development are Gate ④, operator-only (DEC-4c1396). Decision: where no document settles a question, the operator's direct word is the authority (ADR DEC-fa7c63). Rhythm: the start-of-day and the wind-down with the Chief (DEC-41e4bc, point 10). A grant is recorded only when the operator enters the current code; the desk's `recordGrant` verifies the code before writing, and all 103 grants on the desk at the time of verification were recorded that way.

### The roster

The fleet is thirteen controllers: Chief, Architect, Platform, Metric, DB, DevHub, Customer Portal, Admin Portal, Infra & CI, Audit, Docs, Demo, and Compliance & Quality. ADR DEC-41e4bc's text names twelve (with one "UI" controller and "Metrics & Onboarding"); the operator split UI into Customer Portal and Admin Portal and renamed Metrics & Onboarding to Metric on 2026-09-30. Erratum ADR-ERR-004 (`adopted`) records that amendment. DevHub seeds the same thirteen in its `controller` table (`src/lib/controllers.js`).

### The human roles

Each controller will later report to a human role. No document names those roles; the nearest statement is DEC-623f8f's quarterly sweep, owned by a "platform lead". The provisional map below is the default. Several roles may be held by one person until people are hired. The DevHub `controller` table has no column for a human role, so DevHub does not hold this map.

| Human role | Controllers |
|---|---|
| Operator (authority roles) | Chief, Architect, Audit |
| Platform engineering lead | Platform, DB, DevHub, Infra & CI |
| Product lead | Customer Portal, Admin Portal, Demo |
| Metric lead | Metric |
| Documentation and compliance lead | Docs, Compliance & Quality |

**Governing source.** DEC-41e4bc, ADR-ERR-004, `operations/mac-auditor-operations.md` section 2, DEC-4c1396, DEC-fa7c63, DEC-623f8f rule 8.

## The Collective Rules

The rules below restate ADR DEC-41e4bc's ten decision points and its stated principles (guard the class, not the instance; detect, don't trust self-report; visible overrides; one source of truth; agents lift and controllers verify) in plain words. Each rule carries its rollout status: decided (in the ADR), built (merged code exists), or live (verified running on the host). Verification is as of 2026-12-26, against the commits named at the top of this chapter and read-only checks on the Mac.

| Rule | In plain words | Status |
|---|---|---|
| Session roles | Every session declares controller or worker; a worker names its controller; every session binds to exactly one task before it changes anything (point 3) | Built. `src/lib/controllers.js` requires a role and a controller at open, and a bound task before a plan is saved. It refuses a second open controller session for the same controller |
| Ownership and task binding | Every task and plan has an owning controller. The column is added as nullable and backfilled with an `owner_basis_code` that says how the owner was derived (point 4) | Built. Every new task and plan needs an owner. An owner changes only through an accepted transfer, or by the Chief with a reason of at least 40 characters |
| Operator entry points | The operator talks to the Chief and the controllers, never to workers (point 5) | Decided. A rule of conduct; nothing enforces it and nothing needs to |
| Review ledger | Deliverables carry immutable required-reviewer snapshots bound to the content's SHA-256. What a session changed comes from an independent inventory, never from the session's own report. Codex and operator verdicts are derived by DevHub from committed replies and exact-template grants; controller verdicts are labelled "attested". Governing kinds (ADR, design, skill text, SOP) need an authenticated verdict from Codex or the operator; attested-only acceptances of other kinds are sealed daily by one operator grant (point 6) | Built, phase 2 (`src/lib/phase2-schema.js`, `src/lib/review-ledger.js`). DevHub records operator verdicts from desk grants. The reader of Codex item verdicts is inactive (`src/lib/review-evidence.js`) |
| Close gates | Close is one server-side route that gates on the report, the deliverables, open gen- threads, the controller self-audit, worker handoff and chain status; "unverified" never passes; the direct REST PATCH close path is removed (point 7) | Built, phase 2. The close route runs the gates in `src/lib/close-gates.js`. A `PATCH` with close fields returns HTTP 410. A blocked chain-status verdict refuses the close, unless `self_audit_json.chain_status_override` carries at least 40 characters. The override spawns one `chain-status-regression` task. An unreachable bc-core gives a warning, unless the DevHub host is set to refuse |
| Hooks | Layered Claude Code hooks: layer 1 blocks the first prompt of a session that starts outside barecount-devhub; layer 2 is the phase-4 work gate; a memory-write hook ships in phase 2 (point 8) | Partly built. `scripts/host/install-user-hooks.sh` installs the commit hook and seven Claude Code hooks, the memory-write hook among them. All were installed on the Mac on 2026-12-26. None of them is layer 1. Layer 2 is not built, and nothing reads the stop flag |
| Availability (phase 0) | No `--watch`. A liveness restart. launchd for `process-compose`. An outage watchdog, with a Slack alert after 2 minutes and a stop flag after 10. Incidents reconciled after recovery (point 9) | Built. The launch agents `com.barecount.process-compose` and `com.barecount.devhub-watchdog` were loaded on the Mac on 2026-12-26. DevHub itself runs on the AWS box as `devhub.service` |
| Daily seal and rhythm | The Chief runs a start-of-day and a wind-down with the operator; the Slack channel `#chief-daily` is one-way and the operator answers in the Claude app (point 10); attested-only acceptances are sealed daily by one operator grant (point 6) | The seal tables and the seal reader are built (`src/lib/phase2-schema.js`, `src/lib/review-evidence.js`). No source read here records the daily rhythm as built |
| Phasing | 0 availability; 1 roster, map, roles, ownership, binding, transfers; 2 ledger, inventory, close, memory hook; 3 briefs and full sweep; 4 work gate. Each phase needs the operator's separate database approval | Phases 0, 1 and 2 are built. Phase 3 is not recorded as finished. Phase 4 is not built |

Two existing rule sets carry the same philosophy and bind every controller.

The ten D268 session-discipline rules (ADR DEC-ebf0b4, `implemented`) forbid bulk contract-chain generation, cosmetic status changes and unverified chain wiring; require one-then-many (prove on one before scaling) and independent verification (script output is not proof, the side effect is); and require a self-audit at close, where fabrication of a clean report, not omission, is the violation.

The eight ADR hygiene rules (ADR DEC-623f8f, `decided`) require the supersession pair (when a new ADR supersedes another, the target is flipped to `superseded` in the same commit), flag records stuck in `proposed` after 30 days, tie implementation to `closes: DEC-xxxxxx` commit tokens, and set a monthly audit and a quarterly sweep. Verified enforcement: rule 1 runs on every push and pull request through `.github/workflows/adr-hygiene.yml` running `scripts/docs-control/audit_adrs.py`, and reports zero supersession issues; rule 2 is checked on every run but is advisory only (no `adr-stuck-proposed` task has ever been spawned); rule 4's monthly schedule and `docs/governance/adr-audit-history.md` do not exist. The ADR names a script, `scripts/adr-audit.js`, that does not exist; the live enforcer is the Python auditor named above.

**Governing source.** DEC-41e4bc (decision points 3 to 10 and Phases), DEC-ebf0b4, DEC-623f8f, `barecount-devhub/src/lib/close-gates.js`, `src/lib/controllers.js` and `src/routes/projects.js`, and `.github/workflows/adr-hygiene.yml` in bc-docs.

## Controller Review Steps

Two controller practices have a named reviewer step. Each leaves a review record.

### Design review: a change of premise

A change of premise goes to the owner as its own question.

1. Identify a design that changes what a contract carries, or another premise of the platform.
2. Measure the cost per metric across the whole planned metric set first.
3. Send the owner the change of premise as its own question, with the measured cost.
4. Refuse a design that is built without that question.
5. Leave the refusal in the review record.

The owner sets the method of measuring when the question arises.

**Governing source.** RUL-181afe (a change of premise goes to the owner), which the rulebook export lists as withdrawn.

### Memory: a lesson that becomes a rule

1. Archive the memory file of a lesson that becomes a register rule.
2. Name the rule id in the archive note.

The Rules page in DevHub lists the memory files that cite an enforced rule (`src/lib/rule-memory-citations.js`). When the DevHub copy of the memory files is incomplete or unreadable, DevHub gives the cause and no list.

**Governing source.** DEC-69bde7 rule R2 (archive of a memory lesson that a rule enforces). RUL-ad0640 (the Rules page list of memory files).

## The Escalation Ladder

ADR DEC-41e4bc, decision point 2: escalation runs worker, then its controller, then the area's owner, then the Chief, then the operator (authority only); an unmapped area goes to the Chief. In plain words: a worker that cannot proceed raises to the controller that spawned it. That controller raises to the controller that owns the area if the blocker is in another area. That owner raises to the Chief if two controllers disagree or the blocker is cross-cutting. The Chief raises to the operator only when authority is needed: a grant, a database approval, a merge, a live act, or a decision no document settles. The operator is not an escalation for work; the operator is the source of authority. Every escalation that reaches the operator arrives as a plain decision with a recommendation. When the Chief's session is silent, the Architect stands in on the Chief's operator-facing duties under DEC-6f7615. The ladder itself does not change, and nothing the Chief decides is decided by the deputy.

Review escalation has one more rule, from the Audit area. Desk rule R3 allows at most two review rounds per unit, then the auditor escalates to the operator. Round three needs no new grant when it meets desk rule R21. That rule limits the round to fixes, each named with its finding and commit. Desk rule R25 lists the work that never takes this fast track. The Mac auditor runbook lists the grants behind the cap and the later grants that widen it.

**Governing source.** DEC-41e4bc point 2, DEC-6f7615, bc-exchange `src/rules.json` rules R3, R21 and R25 and the grants they cite, and `operations/mac-auditor-operations.md`.

## Messages Between Controllers

DevHub carries messages between controllers. A sender records a message, a driver outside every session releases it, and the recipient acknowledges it in its own session. The driver is not running, and its retirement is proposed.

### How a message moves

A message is one row in `controller_message`. Every later step is an added row in `controller_message_event`, and `src/lib/exchange.js` derives the state from those rows.

1. The sender's open controller session records the message with `devhub_message_send`.
2. The driver marks the message `delivered`, which releases it.
3. The recipient's own session accepts, declines or redirects it with `devhub_message_ack`.
4. The recipient closes an accepted message that needs an answer or work.

The sender states what the message needs: `ack`, `answer` or `done`. Accepting a `done` message requires an owed task and a due time. It closes only when that task is `completed`. An `answer` message closes only after a reply that names it. A declined or redirected message closes at once, as does an accepted `ack` message.

A message that replaces an earlier one names it in `supersedes_uid` (RUL-04b91b). DevHub refuses a typed "Supersedes:" opening line.

### What the driver does

The driver is `scripts/host/bc-driver.js`. It releases waiting messages and alerts the operator on Slack in three cases:

- a released message stays unacknowledged for 20 minutes
- two deliveries fail
- an accepted message passes its due time without an answer

**Not running at this revision.** On 2026-12-26 the Mac had no loaded launch agent for the driver. The DevHub worklist held only messages in the `sent` state. The hooks and the close gate below act only on `delivered` messages, so they do not see an unreleased message.

### What the hooks and the close gate do

| Point | Behaviour |
|---|---|
| Session start | `session-start-reminder.js` lists the messages that are delivered and not acknowledged |
| End of a turn | `devhub-stop-hook.js` blocks the stop while the controller has an unacknowledged message, overdue owed work, or a `wip` task without a checkpoint in 25 minutes |
| Session close | The message gate refuses a controller's close while a delivered message is unacknowledged |

A recorded wait lifts the stop block. A wait is an owed task or an open outgoing message with a future due time. Both hooks let the session continue when DevHub is unreachable.

**Governing source.** DEC-41e4bc, RUL-04b91b, `barecount-devhub/src/lib/exchange.js`, `scripts/host/bc-driver.js` and `scripts/host/devhub-stop-hook.js`.

## Workers and Model Choice

A controller gives bounded work to a worker. This section records what DevHub enforces on a worker, the packet a worker receives, and the current practice for models and context.

### What DevHub enforces

A worker names its controller when it opens. DevHub refuses the open when that controller has no open controller session, unless the controller is marked dormant. A worker binds only to an open task that its controller owns. A worker cannot transfer a task. It closes with a summary, a state and next steps, which become its handoff.

### The worker packet

The Chief's packet template of 2026-10-19 holds a fixed protocol block and a task block. The protocol block tells the worker to do the following:

1. Open its own DevHub unit and put that unit's Session line on every commit.
2. Save a plan before any work.
3. Work only in its own worktree and add exact paths to a commit.
4. Verify with tests, the application or real API calls.
5. Open a draft pull request and leave the merge to the Chief.
6. Close through the gated close.
7. Report once to the Chief, then stop.

### Standing controllers and workers

A Chief proposal of the same date sorts the thirteen controllers by how much standing context each needs. The proposal is written for the operator to decide, and no source read for this chapter records its adoption. It changes no charter.

| Proposed posture | Controllers |
|---|---|
| Standing | Chief, Architect, Platform, Metric |
| Standing, with bounded work given to workers | DB, Docs, Infra & CI, Audit |
| Opened for a task | DevHub, Customer Portal, Admin Portal, Demo, Compliance & Quality |

### Models and context

The project instructions record this practice, dated 2026-11-19:

- The controller names the model for every worker, because a worker otherwise inherits the controller's model.
- The default model is `sonnet`. The choice is `opus` where the task is judgement. No worker runs on the controller's own top model.
- A controller gives a worker any task of more than a few reads. It resets at a step's exit, and before its context passes about 300,000 tokens.

DevHub does not measure context size. It counts a unit's checkpoints as a proxy (RUL-c7fdbe).

**Governing source.** DEC-41e4bc, RUL-c7fdbe, `barecount-devhub/CLAUDE.md` (Workers, models and context), `artifacts/chief/WORKER-PACKET-template-2026-10-19.md` and `artifacts/chief/OPERATING-MODEL-thin-standing-plus-workers-2026-10-19.md`.

## External Builder Lanes

Sessions also use three AI tools outside Claude. No decision record governs these lanes. This section describes current practice and adds no rule.

- **AGY.** The Antigravity CLI runs headless in a sandbox, for reading and drafting inside one worktree. A settings file lists what it may do, and the recorded file denies git write commands and network commands. A Claude session reads every diff and runs every check again.
- **Gemini.** Gemini models serve design drafts and independent reviews. The recorded runs reach them through AGY. A recorded review marks its figures as claims to derive again before use.
- **Aider.** Aider runs on the Mac outside any repository, from the Python environment `~/bc-stack/tools/aider-venv`, with Bedrock Qwen3-coder.

**Governing source.** None. The practice is recorded in `barecount-devhub/artifacts/chief/program-tracker-2026-12-07/AGY-RUNS.md` and `artifacts/chief/demo-world-review-2026-12-04/AGY-GEMINI-REVIEW.md`.

## Chief Reset, Unit Re-Binding and the Chief Watch

A reset clears a session's context while its DevHub unit stays open. This section covers the check around a Chief reset, the re-binding of the unit, and the two watches on a silent Chief.

### The Chief reset

The recorded check of 2026-10-14 has two parts, run by a fresh steward. The steward is neither the Chief nor a controller with a stake.

1. Ask the steward the cold-read questions, using only the written sources.
2. Correct the brief and repeat the questions after a wrong answer.
3. Clear the session only after the first part passes.
4. Boot DevHub and re-bind the open unit.
5. Ask the resumed Chief the second set, with live facts read again from source.

A wrong answer after the reset is corrected in place, without a second clear.

### Unit re-binding

A clear, an application restart or a reopened session gives the Claude session a new id. The unit takes the new id through `devhub_session_rebind`, which adds a row to `session_rebind`. DevHub refuses a closed unit, an id the unit held before, and an id bound to another open unit. The session-start hook prints the re-bind call when the id is bound to no unit. Until the re-bind, memory writes and acknowledgements from that session attach to no unit.

### The Chief watch

DEC-6f7615 sets two paths for a silent Chief. The primary path is an alert to the operator from outside every session. The secondary path is the deputy.

**Primary path.** The launch agent `com.barecount.devhub-watchdog` runs on the Mac every 30 seconds. It alerts Slack when DevHub or bc-core has not answered for 2 minutes. The operator dropped Slack on 2026-12-26, and `TSK-66e703` plans to remove this alert. DEC-6f7615 still names it as the primary path, and no replacement is decided. While DevHub answers, it also relays the alerts of `GET /api/liveness`. That read reports the Chief or the Architect after 20 minutes without progress.

**Secondary path.** The Architect names one watcher session, which records ticks and sends wakes. DevHub derives the state of a wake from its records in `src/lib/watcher.js`. The deputy opens a stand-in through a gate that requires all four conditions:

- The wake is unanswered: the Chief made no progress, and a watcher tick came at least 25 minutes after delivery.
- The deputy's last call was delivered at least five minutes earlier and is not acknowledged.
- No other stand-in is open for the Chief.
- The caller is the deputy's open controller session.

The same gate serves the Architect, with the Chief as deputy.

**Not running at this revision.** On 2026-12-26 `GET /api/liveness` gave the watcher's last tick as 2026-10-02. DEC-6f7615, item 9, sets the conditions before a stand-in counts as coverage.

**Proposed, not decided.** Since the Chief reset, the operator reminds the Chief and a low-cost subagent does the cold read. Retiring the watcher path is proposed. No decision record amends DEC-6f7615, so its two paths remain the decision.

**Governing source.** DEC-6f7615, DEC-41e4bc point 9, `barecount-devhub/src/lib/watcher.js` and `src/lib/session-rebind.js`, `bc-infra/ops/host-files/files/devhub-watchdog.js`, and `barecount-devhub/artifacts/chief/CHIEF-RESET-2026-10-14.md`.

## The Roster of Thirteen

Each charter below has the same shape: Purpose; Documents it answers for (path, authority and status, what it governs, and the verification remark from the 2026-09-30 pass, where **confirmed** means the document matches code, database, git or pull requests, **stale** means a verified fact contradicts it, **partly** means right with a qualifier, and **present, not verified** means no check of the body was possible); Repositories and systems; Boundaries; Relationships; Judgement rules with sources; First units of work; Reading list. Repository heads at verification: bc-docs main `3c03398`, bc-core main `802fdee3`, barecount-devhub main `750b421c`, bc-db main `0d1fb97a`, bc-admin main `5e3a2fc`, bc-portal main `b018178`, bc-demo main `c9711057`, bc-external-audit main `0412bbfd`; the live platform database `bc_platform_dev` (PostgreSQL 17.11) and DevHub's `data/devhub.db` were read on 2026-09-30, read-only.

### Chief

**Purpose.** The Chief exists so that thirteen independent controllers behave as one fleet: work lands on the controller that owns it, nothing important is unowned, escalations reach the operator only when authority is needed, review verdicts are sealed, and the operator sees one start-of-day and one wind-down picture rather than thirteen. Good looks like this: every task and plan in DevHub has an owning controller; the operator's day begins and ends with a brief derived from DevHub data, not written from memory; no controller's close has ever passed on an unverified deliverable; and the cost of running the fleet is known. The Chief has no documentary predecessor: no bc-docs chapter mentions a fleet, a roster or a Chief, and the only artifact is ADR DEC-41e4bc. The design document behind the ADR adds a "Cost Watch" area owned by the Chief (design table row "AWS cost | Infra & CI | Chief | operator"); that unmerged document is the only source for the Chief's cost remit.

**Documents it answers for.**

| Path | Authority / status | What it governs | Verification remark |
|---|---|---|---|
| `docs/governance/adrs/ADR-41e4bc.md` | ADR, `implemented` (read 2026-12-26) | Roster, responsibility map, roles, ownership, review ledger, close gates, hooks, availability, daily rhythm, phasing | Confirmed as text. Erratum ADR-ERR-004 amends the roster to thirteen. **Stale on the design pointer**: it names head `70f5cf35` of pull request 148, which closed without a merge |
| `barecount-devhub/artifacts/controllers/DESIGN-session-protocol-controllers-2026-09-30.md` | Design document, not on main (pull request 148, closed without a merge, read 2026-12-26) | The full design: exact responsibilities, escalation logic, ledger schema, the 625-task owner proposal, Cost Watch | **Partly**: not on main; its bullet list shows twelve names while its amendment paragraph says thirteen |
| `barecount-devhub/CLAUDE.md` (project instructions) | Repo-local, not bc-docs | Session protocol, Foundation gate, ports, Codex exchange, permissions | **Partly**: agrees with bc-docs on the derived index, the ADR file as truth and DevHub as metadata; contradicted on DevHub `npm start` (live is `--watch`), on `devhub_task_update` fields (it also accepts `title_text`, `clear_fields`, `move_to_project_slug`), on the `Sunset` header (removed), on the MCF re-entry index path, on "lands with bc-docs#62" (merged 2026-09-25), on coding rule 14 "enforced in CI" (no enforcer exists), on port 8600 running (nothing listens), and it cites DEC-804874, which is superseded by DEC-b390ef |
| `docs/development/development-overview.md` | `authoritative`, `drafting`, order 37.9 | The Development chapter map this chapter joins | **Stale** before this chapter's commit: "seven chapters" against eleven files in the tree; corrected in the same commit as this chapter |

**Repositories and systems.** The Chief uses barecount-devhub, the coordination registry. It has run on the AWS box since 2026-12-03, and the Mac reaches it on `127.0.0.1:4000` through `com.barecount.devhub-box-forward`. The Chief also uses the Slack channel `#chief-daily`, as named by the ADR, and the Claude app as the operator's answer channel. The Chief has no repository of its own beyond the DevHub artifacts directory.

**Boundaries.** The Chief never does a controller's work in its place; it routes. It never talks to workers on the operator's behalf. It never records a grant, approves a merge, applies a migration or moves a serve; those are operator acts, and the Chief prepares them as plain decisions with recommendations. It never fakes an override (`chain_status_override`, `foundation_gate_override`) and never lets a close pass on "unverified". It never quotes DevHub counts as truth for anything whose truth is a file or a database (decisions, documents, contracts).

**Relationships.** Depends on DevHub (the substrate that will enforce roles, ownership, ledger and close), Audit (the desk where the daily seal grant is recorded), and every controller (their attested verdicts and their closes). Depended on by every controller (routing of unmapped work, escalation above the area owner), the operator (the daily rhythm), and Infra & CI (Cost Watch consumes its AWS cost readings).

**Deputy.** The Architect is the Chief's deputy (DEC-6f7615). When the liveness check shows the Chief's session silent and a wake has gone unanswered through one tick, the Architect stands in: it reads the Chief's inbox and the desk's open questions, tells the operator what is waiting and who owns it, relays alerts and repeats the wake. It never rules on ownership or routing, approves a brief, builds or seals the attested-review list, opens or closes the day, or decides anything the operator gave the Chief. Each stand-in period is recorded and handed back with a summary the Chief acknowledges. The Chief is, in turn, the Architect's deputy on the same terms. That watcher session is not running: see "The Chief watch".

**Judgement rules.** Escalation follows worker, controller, area owner, Chief, operator, authority only (DEC-41e4bc point 2). Detect, don't trust self-report: what a session changed comes from an independent inventory (point 6). Governing kinds need an authenticated verdict; attested-only acceptances of other kinds are sealed daily (point 6). Unverified never passes at close (point 7). Agents lift and controllers verify (Context, Principles). Each phase needs the operator's separate database approval (Phases). The D268 rules, especially "if a shortcut tempts, stop and flag it" and "script output is not proof", apply to the Chief's own reporting (DEC-ebf0b4). The Development section's as-built rule governs how the Chief describes the fleet in documentation (`development-overview.md`).

**First units of work.** (1) Settle the record: amend ADR DEC-41e4bc, or record a successor that supersedes it in the same commit, so the roster reads thirteen and the design pointer names the merged design head; make the design document's bullet list match its amendment paragraph; land pull request 148. (2) Prove phase 0 live: confirm whether the process-compose DevHub entry has been switched to the no-watch launcher and the watchdog is armed; if not, prepare the install as an operator act with a rollback; then correct the project instructions' `npm start` sentence to match the live host. (3) Phase 1, with the operator's database approval: roster, responsibility map, roles, ownership with `owner_basis_code`, task binding, transfers; backfill the 625-task owner proposal; then start the daily brief from DevHub data, with the three digests as the seed.

These units date from 2026-09-30. The roster erratum is adopted, and phases 0 and 1 are built.

**Reading list.** `docs/governance/adrs/ADR-41e4bc.md` (the ten points and the phases); barecount-devhub pull request 148 at its current head (the design and the roster amendment); the research report's Part A and Part D; `barecount-devhub/CLAUDE.md` with the corrections in the table above in hand; `docs/development/devhub.md` and `decision-and-change-procedure.md` (the substrate and procedure the fleet's rules attach to, with the DevHub charter's corrections); ADRs DEC-ebf0b4 and DEC-623f8f.

**Governing source.** DEC-41e4bc, DEC-6f7615, the pull request 148 design document (closed without a merge), `barecount-devhub/CLAUDE.md`.

### Architect

**Purpose.** The Architect keeps what is decided (ADRs), documented (bc-docs), coded (bc-core) and stored (the databases) in agreement, with Foundation above all of them. Good looks like this: every Foundation chapter is indexed and consistent with the tree; every ADR's status is truthful and its supersessions are paired; every rule in daily use has a defining document; the architecture gates in bc-core fail on any breach of a frozen boundary; and every cross-controller design question resolves through a named invariant, ADR or erratum rather than through memory. Foundation is the architectural authority: every claim any other section makes about platform behaviour derives from a Foundation chapter, an ADR or an erratum, and Foundation derives nothing from a later section (`foundation-overview.md`). The authority ladder has five levels (DEC-5a9dee): Foundation; the ADR and errata layer; the generated enforcement map (`docs/reference/enforcement-surface-map.md`); the live substrate, which wins as fact while the ADR layer wins as intent; and the descriptive layer, which is never authority. The Errata Ledger is the only admissible form of "X takes precedence over Y until Z" (`docs/governance/errata/README.md`).

**Documents it answers for.**

| Path | Authority / status | What it governs | Verification remark |
|---|---|---|---|
| `docs/foundation/foundation-overview.md` | `authoritative`, `drafting` | Section opener; chapter map and reading groups | **Stale**: says "Foundation has nine chapters"; the tree holds ten |
| `docs/foundation/the-problem.md`, `the-solution.md`, `the-invariants.md`, `the-object-model.md`, `the-contract-grammar.md`, `the-evaluation-boundaries.md`, `the-authority-model.md`, `the-dual-layer-interaction-model.md` | `authoritative`, `drafting` | The invariants, object progression, contract grammar, evaluation boundaries, authority ladder, dual-layer model | Confirmed present with those frontmatter values |
| `docs/foundation/the-governed-selection.md` | `authoritative`, `drafting`; DEC-c4c742, DEC-83fda0 | The governed-selection artifact (Invariant IV) | Confirmed present; **not indexed** by the overview |
| `docs/implementation/architecture.md` | `authoritative`, `drafting` | Architectural shape | Confirmed frontmatter |
| `docs/implementation/structural-integrity-program.md` and `structural-integrity-packages/` | `drafting`; DEC-33d436, DEC-c48b0f, DEC-623f8f, DEC-027ef6 | Four planes (code structure; decision and doc hygiene; decision, code and database coherence; source-of-truth authority), the four-step method, the packages | Confirmed; its live-database numbers are dated 2026-09-21 and were not re-measured |
| `docs/governance/adrs/` (619 `ADR-*.md`) and `README.md` | ADR files are truth (DEC-a4e550) | Every decision | 619 files confirmed; **README stale**: generated 2026-07-03, reports 459 records and names `scripts/adr-audit.js`, which does not exist |
| `docs/governance/errata/` (15 entries and README) | `authoritative` | Governed contradictions and version-gap exceptions | Confirmed |
| `docs/governance/adrs/ADR-623f8f.md` | `decided`, 2026-04-22 | The eight ADR hygiene rules | Confirmed as text; **stale in detail**: rules 1 and 4 and the Rollout name `scripts/adr-audit.js`; rule 2 is advisory, not CI-blocking |
| `docs/governance/adrs/ADR-5a9dee.md`, `ADR-c48b0f.md`, `ADR-ebf0b4.md`, `ADR-a4e550.md`, `ADR-ee6018.md`, `ADR-5b760c.md` | `implemented` / `decided` | Ladder, plane discipline, D268, ADR format, coding rules, QA home | Confirmed statuses and quoted text |
| `docs/development/decision-and-change-procedure.md` | `authoritative`, `drafting`, order 39 | ADR-first procedure, change-record pair, D268, close gate | **Stale**: cites the ADR path `docs/adrs/` (now `docs/governance/adrs/`), `scripts/adr-audit.js`, and DEC-804874 (superseded by DEC-b390ef) |
| `bc-core/src/__architecture__/frozen-registry.json` | Repo-local governance artifact | Frozen modules and their allowed consumers (DEC-9c0da7) | Confirmed: nine frozen modules; `retiring.items` empty |

**Repositories and systems.** bc-docs (`docs/foundation/`, `docs/governance/`, the architecture chapters); bc-core `src/__architecture__/` (24 spec files, 7 baselines, 4 snapshots, run in CI as ordinary sharded vitest tests); the ADR auditor `bc-docs/scripts/docs-control/audit_adrs.py` (`npm run docs:audit:adrs`); the generated `docs/reference/enforcement-surface-map.md` and `lifecycle-map.md`; the DevHub `decisions` and `decision_supersedes` tables, a lagging mirror.

**Boundaries.** The Architect never edits a Foundation chapter without an ADR or an erratum. It never hand-edits the enforcement map (a map and ADR disagreement is a finding resolved by an ADR or a fix). It never quotes DevHub's decision counts as truth; files are truth (DEC-a4e550). It never absorbs programs that have owners ("reference, don't absorb": the structural-integrity program leaves D608, the DB Foundation, the ADR-hygiene punch-list and DEC-96cc78 with their owners). It never re-decides what a locked ADR decided.

**Relationships.** Depends on Docs (the hygiene check and the generators run in bc-docs CI), Audit (Codex approves each structural-integrity package before code), and DB (the live substrate that wins as fact). Depended on by every controller, because every section consumes Foundation as locked authority; Metric (invariants, contract grammar, plane discipline); Platform (the frozen-imports and forbidden-vocabulary gates); Chief (Foundation-gate overrides spawn tasks the Architect adjudicates).

**Deputy for the Chief.** The Architect stands in for the Chief on operator-facing duties when the Chief's session is silent (DEC-6f7615), through a small watcher session it owns that checks the Chief on the decided tick. Standing in is relay and visibility, never decision. What the Architect produces while standing in is reviewed by the operator or by the Chief on return, and the Architect gives no Foundation-fit verdict on anything it handled as deputy. When the Architect's own session is silent, the Chief stands in on the same terms: Foundation-fit reviews and override adjudications wait, and the Chief tells the operator. That watcher session is not running: see "The Chief watch".

**Judgement rules.** Any fix that would violate an invariant stops and is presented as a violation (the Foundation "Disallowed behaviors" lists in `the-invariants.md`). Before any architectural, data, contract, boundary or behaviour-changing fix, answer four questions: why this location; why not an upper layer; why not a lower layer; design act or execution act (the gate is defined by DEC-79b62f; the fourth question is DEC-c48b0f, item 5: an execution-plane detector is a net, not a fix). A rule discovered by a detector is a missing declaration; name the design act first. Supersession pair in the same commit (DEC-623f8f rule 1, CI-enforced). Use `DEC-xxxxxx` in code and cross-references; D-codes are nicknames (rule 5). Orphan ADRs are not automatically stale (rule 6). Quarterly sweep, owner "platform lead" (rule 8). Reads never trigger evaluation; no substrate hand-edits (structural-integrity program, section 4). Verified state the Architect inherits: 619 ADR files (implemented 272, decided 200, superseded 126, proposed 12, reversed 8, accepted 1); zero supersession issues over 74 `supersedes` links; 31 `superseded` records lacking `superseded_by`; three records stuck in `proposed` beyond 30 days (DEC-116641, DEC-7a18af, DEC-9e68e0); 62 records missing `subdomain` or `focus`; eight non-canonical filenames; the DevHub mirror at 610 rows against 619 files (22 missing, 14 orphans, 5 supersession links the files do not assert); and the "repair location A to F" vocabulary and the Foundation hard rules used in at least nine evidence records but defined in no Foundation chapter, ADR or governance page.

**First units of work.** (1) Restore the ADR index and close the hygiene punch-list: regenerate the README from `audit_adrs.py`, add `superseded_by` to the 31 records, decide or reverse the three stuck-proposed records, normalise the eight filenames, re-sync the DevHub mirror; fix the stale script name in DEC-623f8f by erratum or amendment. (2) Give the Foundation gate its missing definitions: an ADR (or a Foundation cross-reference plus erratum) that defines repair location A to F and the two hard rules and names DEC-b390ef as the override pattern's authority; then fix the tenth-chapter index in `foundation-overview.md`. (3) Automate hygiene rules 2 and 4: the stuck-proposed task spawner and the monthly audit with `adr-audit-history.md`, each proven to go red once before it is trusted, as a structural-integrity package approved by Codex first.

**Reading list.** `docs/foundation/foundation-overview.md`, then `the-invariants.md` and `the-authority-model.md`; ADR DEC-c48b0f item 5 and ADR DEC-ebf0b4; `docs/implementation/structural-integrity-program.md`; ADR DEC-623f8f with this charter's corrections; `bc-core/src/__architecture__/frozen-registry.json` and ADR DEC-5b760c; `docs/governance/errata/README.md`.

**Governing source.** `docs/foundation/foundation-overview.md`, `the-authority-model.md`, DEC-5a9dee, DEC-c48b0f, DEC-623f8f, DEC-a4e550, DEC-6f7615, `docs/implementation/structural-integrity-program.md`.

### Platform

**Purpose.** The Platform controller keeps bc-core correct, served and provable: the engine evaluates what the contracts declare, the API surface enforces the platform and tenant boundary, and the build on the live port is a pinned, identified, reversible artifact whose move is a governed act. Good looks like this: the served commit, its manifest hash and its rollback target are written down and true; a serve move follows one documented procedure with a rehearsal, a Codex serve review, a conditional operator grant, a window announcement and independent verification; and no engine change reaches the live port without passing bc-core CI and the architecture gates. Since 2026-09-26 the Mac Mini serves bc-core as a pinned build: process-compose runs a launcher against one clean, detached worktree per served commit, a plain `node dist/main` with no watch mode; a `git pull` in the main clone never changes what is served (`~/bc-stack/README.md`). Verified on 2026-09-30: at 08:00Z the listener on port 3100 ran `serve-guard.mjs` against `_wt/freeze-p/dist/main` at commit `acc30c6d` (serve move 8, grant `eb2b8c1a`, rollback `_wt/freeze-o` at `858d9a58`); by 10:20Z serve move 9 (grant `c8632c8e`) had put `_wt/freeze-q` at `802fdee3` (bc-core main) on the port with `freeze-p` as rollback, `/api/health` returned 200, and the numeric profile was scaled-decimal-int-v1.

**Documents it answers for.**

| Path | Authority / status | What it governs | Verification remark |
|---|---|---|---|
| `docs/implementation/architecture.md`, `backend-services.md`, `api-surface.md`, `internal-modules.md` | `authoritative`, `drafting` | Engine, API and module catalogue | Confirmed present; bodies not verified end to end |
| `docs/operations/runtime-operations.md` | `authoritative` (DEC-9c0da7) | Runtime doctrine, Retirement Register | Confirmed present; body not verified in full |
| `docs/operations/runtime-runbook.md` | `authoritative`, `active` | Services, nightly cycle, chain status, backup and recovery | Section 1 corrected on 2026-12-25. It now describes `~/bc-stack/`, the pinned bc-core build and DevHub on the AWS box. The other sections were not verified then. |
| `docs/operations/deployment-topology.md` | `authoritative` | Where the platform deploys and how the deploy procedure runs | **Stale**: cites `cd-deploy.yml`; bc-infra has `cd-prepare.yml`, `cd-execute.yml` and `ci-validate.yml` |
| `docs/operations/mac-auditor-operations.md` section 2 | `authoritative`, `active` | Anything live (database apply, serve move, cloud, secrets) needs the operator's own recorded grant | Confirmed verbatim |
| `docs/development/dev-workstation-mac-mini.md` | `authoritative`, `drafting`, order 43.5 | The Mac Mini and laptop split, daily commands, ports | Confirmed landed (bc-docs pull request 62, merged 2026-09-25); does **not** cover serve-move mechanics |
| `docs/operations/serve-moves-and-live-windows.md` | `authoritative`; merged 2026-09-30 (bc-docs pull request 115, merge commit 847d4467), task TSK-94f365 | The serve move, live window and rehearsal-kit procedure | On main since 2026-09-30; the gap is closed; the pointer from the dev-workstation chapter is still to add |
| `~/bc-stack/README.md` (Mac host, not bc-docs) | Operational | Port list, Odoo on demand, the pinned-build mechanism | **Stale** (read 2026-12-25). It states the served worktree of serve move 9, which `process-compose.yaml` no longer names. It lists DevHub among the Mac app servers. |
| `docs/implementation/tenant-readiness-program.md`, `docs/operating-model/evidence-and-lineage.md` | `authoritative` | Use "serve move" and "live window" in the tenant-readiness context | Confirmed present; not procedure chapters |

**Repositories and systems.** The controller works in these places.

- bc-core `main`, read live. It has no top-level README. It has `CLAUDE.md`, `CONTRIBUTING.md` and `docs/design/` with 22 design documents.
- The served worktrees under `~/MyProjects/_wt/`. At serve move 9 (2026-09-30), `freeze-q` served and `freeze-p` was the rollback.
- `~/bc-stack/process-compose.yaml`, and the v2 launcher `serve-core-ref-v2.sh` with `serve-guard.mjs`.
- Port 3100. bc-core listens on all interfaces because it is a node program, not a container.
- The DevHub serve-move artifacts (`artifacts/serve-move-8/`, `serve-move-9/`).
- bc-core CI: `npx eslint . --max-warnings 0`, `lint:columns`, `typecheck`, sharded vitest and the `__architecture__` gates.
- The `dev` secrets loader (`npm run start:dev:aws`, Secrets Manager `bcp-dev-aps1-sct-secret`, profile `default` on the Mac).

The global guard chain in bc-core is four guards: `JwtAuthGuard`, `ScopeGuard`, `RolesGuard` and `TenantClaimGuard`. The last one binds the resolved tenant slug to the JWT `custom:tenant_id` claim, with a `super_admin` bypass. The documented chain names only the first three.

**Boundaries.** Platform never rebuilds or checks out inside the served tree. It never moves a serve without the program's review and an operator grant recorded on the desk. It never equates "on main" with "live". It never uses an auth bypass. It never adds a platform-admin-on-behalf-of-tenant mode: a tenant header from a platform identity is rejected (ADR DEC-f0e78e, D-2). It never extends `IntegrityService` (deprecated) and never imports a frozen module from a new consumer. It never writes schema DDL in bc-core (`docker/redesign` is frozen by DEC-4c1396; the CI guard `src/database/schema/__tests__/docker-redesign-freeze.spec.ts` refuses additions). It never restarts bc-core while a BCF panel run is in flight (35 to 90 seconds).

**Relationships.** Depends on DB (schema applies happen in joint DDL and code windows), Infra & CI (CI runners, secrets, Cognito, the Mac host), Audit (the Codex serve review and the platform review lane), Architect (frozen boundaries and invariants), and DevHub (the session and change record for every move). Depended on by Metric (the MCF services run in bc-core), Customer Portal and Admin Portal (every API they call), Demo (the tenant runtime that observes the Odoo world), Compliance & Quality (the change records and evidence bc-core emits), and Chief (the live window calendar).

**Judgement rules.** Every live act is operator-granted (`mac-auditor-operations.md` section 2). An engine change that the live platform arcs are waiting on carries the header `Lane: platform` and is reviewed first, with one review slot kept for it; the lane changes order, never depth or authority (desk rule R13, grant `ca5846c1`). Reads never trigger evaluation: chain status is read with `GET /api/registry/mcf/chain-status/summary`; the diagnostic is re-read explicitly with `POST …/refresh`. Backend changes are verified with `npx vitest run` and real API calls; mock-heavy tests are prohibited (D082). Capability claims are proven by running the app. In the evaluation, reader, canonical, metric, boundary, admission and observation directories, functions are at most 40 lines, nesting at most 2, and console statements are errors (`@barecount/eslint-config` `pipeline.cjs`); the base rules are warnings and bind only where `--max-warnings 0` is set, which bc-core does. No commits while a governed chain runs.

**First units of work.** (1) Follow the serve-moves chapter (merged 2026-09-30). Section 1 of `runtime-runbook.md` was corrected on 2026-12-25. Correct `~/bc-stack/README.md`: served tree and commit, rollback target and where DevHub runs. Then record in `dev-workstation-mac-mini.md` where the app ports and the procedure live. (2) Document the guard chain as built: add `TenantClaimGuard` to `frontend-experience.md` and `api-surface.md` and state the `super_admin` bypass, because two Admin Portal defects hinge on it. (3) Serve move 9 was run on 2026-09-30 (`_wt/freeze-q` at `802fdee3`, grant `c8632c8e`; its closeout was accepted by Codex and its tooling and records still sit on the barecount-devhub draft branch `claude/serve-move-9`, to be consolidated to main under TSK-28659c): the next unit is the next serve move, run exactly per the merged chapter, with the rehearsal kit, the Codex serve review, the conditional grant and the independent verification, and its closeout filed as evidence.

**Reading list.** `~/bc-stack/process-compose.yaml` (the bc-core entry and its comment: what is served, by which launcher, with which rollback); `docs/operations/serve-moves-and-live-windows.md`; `docs/operations/runtime-operations.md` and `runtime-runbook.md` with the section 1 correction; `docs/implementation/api-surface.md` and `frontend-experience.md` ("Two Frontends, Two Scopes") with ADR DEC-f0e78e; `bc-core/src/__architecture__/frozen-registry.json` and `docker-redesign-freeze.spec.ts`; DevHub `artifacts/serve-move-8/`.

**Governing source.** `~/bc-stack/README.md` and `process-compose.yaml` (the pinned-build mechanism); `operations/mac-auditor-operations.md` section 2; DEC-9c0da7; DEC-f0e78e; DEC-4c1396.

### Metric

**Purpose.** The Metric controller carries a metric from intent to a number a tenant can trust, through the fixed object progression (Source State, Reader, Source Object, Admission, Observation, Canonical Evaluation, Canonical Object, Metric Snapshot), and keeps every metric contract's lifecycle state truthful. Good looks like this: every `active` MCV reached that state through the certification gate; every chain verdict is green or its red is understood and owned; the live tenant's coverage grows one metric at a time with a panel run, a certification record and a binding for each; and the onboarding procedure a new person would follow exists as a current chapter. Two panels govern a metric (ADR DEC-c48b0f): the admission panel (maker, checker, judge) judges a proposal and outputs a draft MCV; the certification panel (assessor, adversary, moderator) judges the frozen package and outputs the certification record that the C8 gate requires for activation. The lifecycle states are `draft`, `review`, `approved`, `audit_pending`, `active`, `audit_blocked` and `superseded`; the live CHECK constraint `mcv_governance_state_chk` enumerates exactly those seven, and the trigger `mcf.fn_mcv_state_transition_check` allows ten transitions. `active` has three kinds under ADR DEC-b049f6 (`certified_active`, `residue_legacy_active`, `unattributed_active`), and the full assertion holds only for `certified_active`. Certification and chain-readiness are separate planes: certification asks whether the definition is correct; chain-readiness asks whether it can evaluate and lives in `mcv_chain_status`. Verified on 2026-09-30 and confirmed by the operator: 93 current `active` MCVs, of which 67 have an `audit_admit` certification record and 26 do not, and 19 carry a red `mcv_chain_status` verdict; "active" is not uniformly "certified".

**Documents it answers for.**

| Path | Authority / status | What it governs | Verification remark |
|---|---|---|---|
| `docs/operating-model/metric-lifecycle.md` | `descriptive` (level 5 companion), subordinate to the generated maps | The lifecycle in plain words, the two-panel spine, plane separation | Confirmed against the live CHECK, trigger and certification rows; does not reflect the bc-core pull requests of 2026-09-19 to 09-30 |
| `docs/reference/lifecycle-map.md`, `docs/reference/enforcement-surface-map.md` | Generated from the live substrate | State machine and enforcers | Confirmed current (regenerated 2026-09-30, commit `c22f959`); the enforcement-map generator has no npm alias |
| `docs/operating-model/metric-management-system.md` | `draft-authoritative`, operator-ratified 2026-06-22, no ADR | The ten-step Creation Track; Recovery, Runtime and Evolution tracks named as future | Confirmed: the named services exist in bc-core |
| `docs/operating-model/metric-catalog.md` | `authoritative`, last touched 2026-07-06 | Metric Definition and Contract catalogue with a `seed→register→review→approve→active→superseded` lifecycle (DEC-da4c51) | **Stale (legacy)**: `metric.metric_definition` has 0 rows and no state column; the `contract.metric_contract` cluster was dropped (bc-core pull request 805, DEC-80eade); only the MCF machine is enforced |
| `docs/operating-model/mcf-legacy-bridge.md` | Retired 2026-07-03 (historical) | Legacy read-fallback | Confirmed retired |
| `docs/reference/technical-notes/implementation/mcf-re-entry-index.md` | Navigation, not authority | Authority stack, M-numbering | **Stale**: last content change 2026-08-01; still says the legacy POST is the live write path (false since 2026-07-03); lists the retired bridge as live. The project instructions cite it at `docs/implementation/mcf-re-entry-index.md`, a path that does not exist (TSK-c26758) |
| `docs/evidence/work-records/implementation/metric-context-framework-build-plan.md` | Not authority | The M0 to M20 gate map | Confirmed |
| `docs/onboarding/onboarding-overview.md` and the twelve live chapters | `authoritative`, `drafting` | The governed build-up sequence | Confirmed: thirteen live chapters; five metric SOPs moved to `docs/archive/onboarding/` |
| `docs/onboarding/metric-workstream.md` | `reference` | "The live metric procedure" | **Stale frontmatter**: `governing_sops` cite three archived SOPs; DevHub TSK-d4042a records that no current chapter teaches the MCF metric onboarding procedure |
| `docs/ai/*` (seven chapters) | `authoritative`, `drafting` | Panel and gate machinery, verdict routing | **Stale**: `ai-agents.md` and `ai-architecture.md` describe bc-ai as live; that repository is archived on GitHub (last push 2026-07-04) and the BCF panel runs inside bc-core (`src/registry/bcf/panel/registry-authoring-run.controller.ts`) |
| `docs/governance/errata/MCF-ERR-001.md` | Erratum | Corrects an intake-status mapping | Confirmed |
| `docs/governance/adrs/ADR-fa7c63.md` | `in_progress` (read 2026-12-26) | DSO semantics; records that Codex has no role in metric onboarding (grant `ead781aa`) | Confirmed; the grant text on the desk agrees; desk rule R15 restates it |
| `docs/implementation/demo-estate-metric-coverage.md` | `derived`, `approved` | Coverage of the demo estate by metric | Confirmed present |
| `bc-core/docs/design/adr-fa9424-directory-primary-metric-authoring.md`, `legacy-contract-metric-table-retirement-program.md`, `metric-world-grounded-study-2026-09-19.md`, `tsk-296271-contract-binding-mcf-substrate-migration.md` | Repo-local design, not promoted to bc-docs | Recent authoring, retirement and binding designs | Present on bc-core main; content not verified |

**Repositories and systems.** bc-core (`src/registry/mcf/`, `src/registry/metric-audit/`, `src/database/schema/mcf/`; the `mcf` schema with `metric_contract`, `metric_contract_version`, `metric_variable_binding`, `metric_filter_clause`, `certification_record`, `mcv_chain_status`); the tenant binding substrate (`tenant.contract_binding`, `tenant.tenant_binding`, `POST /schema-provisioner/onboard-metric`, `McfBindingResolverService`); the DevHub metric tools (`devhub_metric_drive`, `devhub_metric_preflight`, `devhub_metric_workflow`) and the `metric-lifecycle` skill; the BCF panel (`POST /api/bcf/registry-authoring-runs`, 35 to 90 seconds; high-risk `createCharacteristic` approvals park as `awaiting_operator_confirm` and complete through `POST /api/bcf/registry-shape-certifications/confirm` with a rationale of at least 40 characters); the live tenant `kaveri`; the demo world's Odoo source, on demand.

**Boundaries.** Metric never sends a metric onboarding act (authoring, certifying, admitting, binding, evaluating, or the source reads they need) to Codex; those run under operator grants and deterministic gates (grant `ead781aa`; ADR DEC-fa7c63). It never lets a panel judge a machine-checkable fact: a rule discovered by a panel is a missing rule, and the remedy is the rule, not another panel run (`metric-lifecycle.md`). It never re-runs a semantic reject without a new rule, never patches a prompt to answer a chain-groundedness objection, and never lets the chain-health overlay become a hidden gate. It never stamps one family's verdict onto another family's rows. It never bypasses directory identity (mint identity first). It never bulk-generates contract-chain data (D268 rules 1 and 2), never writes contracts or metrics through raw SQL (services only), never hardcodes counts (read `mcf.metric_contract` and `mcf.metric_contract_version` live; SI-D-1, DEC-027ef6), and never skips AI verification silently (record the outage as `verificationStatus: 'unverified'`).

**Relationships.** Depends on Architect (invariants, contract grammar, plane discipline), Platform (the services run in bc-core and are served through serve moves), DB (the `mcf` schema and its triggers are platform DDL under DEC-4c1396), Demo (the Odoo world is the evidence the metrics are proven against; it must be started before any Kaveri admission), Admin Portal (the console for lifecycle read and authoring), and Audit only for engine code changes. Depended on by Customer Portal (which consumes only `active` metrics through entitlement; ADR DEC-a1290e), Compliance & Quality (certification and chain records are evidence), and Chief (the coverage arc is the live platform's headline).

**Judgement rules.** Rules before judgement (DEC-c48b0f, section 4). Certification is not chain-readiness (DEC-a6cdae). Judgement never travels across families (`metric-lifecycle.md`). Readiness-screening overrides are a persisted row with a rationale of at least 40 characters (`metric-management-system.md`). One-then-many: the first item of a batch passes the full gate or the batch is rejected (`onboarding-overview.md`). Direct database writes are forbidden; catalog, contract and metric mutations route through the API (`onboarding-overview.md`). Cite build-plan gate IDs M0 to M20; never the requirements document's section 20 numbering. The generated maps win over the companion chapter. The panel driver's hatches (verified in `barecount-devhub/src/lib/metric-drive.js`): `partial_transcripts` is a vendor failure and re-drivable; `fixture_cfx_failed` is structural; `source_system_literal_in_filter` is semantic and must not be worked around. A tooling gap is a blocker, not a side quest; go or no-go first.

**First units of work.** (1) Write the current onboarding chapter: a bc-docs Onboarding chapter for the MCF metric procedure as practised (intake, panel run, the draft-substrate step, self-verification, certification, C8 admission, binding through `onboard-metric`, evaluation), replacing `metric-workstream.md`'s archived governing sources; banner `metric-catalog.md` as legacy; retire or rewrite the re-entry index; read the four bc-core design documents first (TSK-d4042a, TSK-c26758). (2) Disposition the 26 and the 19: classify each uncertified active MCV under DEC-b049f6, decide with the operator whether each is re-intaken (`audit_reintake`) or accepted with its label surfaced, and own or clear each red chain verdict; read the counts live, never hardcode them. (3) Fire M15 supersession once, by the book: the first end-to-end supersession with its closeout, before any further batch-2 coverage work; M15's machinery advanced in bc-core pull requests 870, 876 and 877, but no MCV is `superseded` live.

**Reading list.** The `metric-lifecycle` skill (mandatory before any lifecycle act); `docs/reference/lifecycle-map.md` and `enforcement-surface-map.md`; `docs/operating-model/metric-lifecycle.md`; ADRs DEC-c48b0f and DEC-b049f6; `docs/operating-model/metric-management-system.md`; `bc-core/docs/design/metric-world-grounded-study-2026-09-19.md` and `tsk-296271-contract-binding-mcf-substrate-migration.md`; `docs/onboarding/onboarding-overview.md`.

**Governing source.** `docs/operating-model/metric-lifecycle.md`; `docs/reference/lifecycle-map.md`; DEC-c48b0f; DEC-b049f6; DEC-a6cdae; DEC-fa7c63; the live `mcf` schema (CHECK constraint and transition trigger).

### DB

**Purpose.** The DB controller keeps the platform schema truthful: authored once as a bc-db forward migration, reviewed at an exact head, applied to every environment only by the governed runner, recorded in an append-only ledger, and mirrored into types and dictionaries that never claim authority. Good looks like this: the ledger and the migration series agree, or every difference is named and owned; no change reaches a database except through the runner; the data dictionary is generated from the spine; the frozen `docker/redesign` tree shrinks in reviewed slices to nothing; and every database change protocol conversation with the operator presents the table, the change and the reason before asking for a yes. ADR DEC-4c1396 (`decided`, 2026-09-20, supersedes DEC-b1a286) is the single path: every platform schema change is authored once as a bc-db forward migration (`migrations/NNNN_*.sql`), reviewed at an exact head, and applied only by the spine runner with one `infrastructure.schema_migration_event` row per apply; bc-core `docker/redesign` is frozen and retired in reviewed slices; production apply remains Gate ④, operator-only. Carried forward: the live database is ground truth for current state; the ledger is the append-only authority on what was applied; Drizzle in `bc-core/src/database/schema/` is a regenerated type surface, never the authority.

**Documents it answers for.**

| Path | Authority / status | What it governs | Verification remark |
|---|---|---|---|
| `docs/governance/adrs/ADR-4c1396.md` | `decided`, 2026-09-20, supersedes DEC-b1a286 | The single schema-change path, the freeze, the runner, Gate ④ | Confirmed verbatim; ADR-b1a286 is `superseded` with `superseded_by` and a banner |
| `docs/implementation/data-model-and-schema.md` | `authoritative`, `drafting`; DEC-1918d0, DEC-771baf, DEC-69f09e, DEC-c3e57f | Two-database split, the ten database rules, naming, schema shape, drift inventory | **Stale section-wide**: never cites DEC-4c1396; says the schema-change mechanism is `bc-core/docker/redesign/` (DEC-b1a286); its governing-source lines point at `docker/redesign`; its Scope names a data dictionary at `docs/data-dictionary/` (does not exist) generated from that frozen tree |
| `docs/implementation/platform-db-foundation-requirements.md` | `implemented`, `authoritative` | The DB foundation program, its waves, its closed status | Confirmed; its governing decision (DEC-b1a286) is superseded and should name DEC-4c1396 |
| `docs/overview/platform-db-foundation.md` | Overview | Program overview; Gate ④ defined by usage as any promotion beyond local development | Confirmed |
| `docs/reference/data-dictionary/` (README and 20 schema pages) | `generated-reference`, `source-derived` | Per-schema, per-table inventory | **Stale and wrongly sourced**: generated 2026-07-06 from Drizzle (commit `44767f0`, `generate_source_references.py`), the surface DEC-4c1396 says is never the authority |
| `docs/operations/upgrade-and-migration.md`, `docs/operations/evaluation-evidence-dbcp-application.md` | `authoritative` | Operational procedures touching forward migrations | Present, not verified |
| `bc-db/README.md` | Repo-local | The rules: no schema change without the Database Change Protocol (present, approve, apply with evidence); byte-exact storage; auditor review at an exact commit; merge is the operator's act | Rules confirmed; **stale status line**: still says "scaffold only" with no schema or migration, while the repository holds a ratified baseline, 26 platform and 4 tenant migrations, the runner and a generated schema inventory |
| `bc-db/docs/schema-shape.md` | Generated by `tools/docs/generate-schema-doc.js`; CI fails on drift | 272 tables across 20 schemas at generation | Confirmed; the only spine-derived, drift-checked inventory today |
| `bc-db/tools/runner/README.md`, `runner.js` | Repo-local | The governed runner | Confirmed: writes through `infrastructure.fn_record_migration_event(...)` in the same transaction as the DDL; tenant fleet applies target `admin.schema_migration_event` |
| `bc-core/docs/design/platform-db-unified-authoring-path.md` section 6 | Repo-local (bc-core) | The `docker/redesign` retirement plan by slices | Present on bc-core main; not verified |

**Repositories and systems.** bc-db (main `0d1fb97a`: platform migrations 0001 to 0019, 0021 to 0024, 0026, 0027 and 0029, plus tenant 0001 to 0004; `baseline/candidate/0000_baseline.sql` and its provenance; the runner; cloud tooling); the live platform database `bc_platform_dev` on PostgreSQL 17.11 at port 5435 (127.0.0.1); the project instructions say it has 11 schemas and `schema-shape.md` says 20 application schemas, and the two figures count different things; tenant databases `tbc_{slug}_dev`; the ledger `infrastructure.schema_migration_event`; bc-core `docker/redesign/` (frozen; 353 files remain after slice 6 tranche 1 removed 64; the guard `docker-redesign-freeze.spec.ts` pins a manifest that may only shrink); the bc-core Drizzle schema (type surface only); the bc-infra `dbap` stack (an ephemeral in-VPC CodeBuild runner for forward-only schema, infrastructure as code only, not deployed); the DB Manager thread in DevHub (pinned since 2026-09-30; unit 1 is TSK-723a3f, barecount-devhub pull request 147, thread `gen-c16ea6`). Verified ledger state, confirmed by the operator: applied 0004 to 0007, 0009 to 0019, 0021 to 0024, 0026 and 0027; not applied 0001, 0002, 0003, 0008 and 0029 (0029 merged 2026-09-30 as "authored, not applied"); the adopted baseline row cites a SHA (`e16f501e…`) that main's provenance file marks as superseded by `82c07c04…`; the ledger holds 32 rows with unexplained `event_seq` gaps at 4, 8 and 17.

**Boundaries.** DB never makes a database change without explicit operator approval, presented as table, change and reason (the Database Change Protocol overrides every permission mode). It never authors DDL in `docker/redesign` or as Drizzle migrations. It never hand-edits a row. It never applies to live without a committed database change protocol record and an exact-commit grant; a byte-level accept from Codex is not apply clearance. It never proves a migration on live: proofs run on an owner- and grant-faithful restore of a fresh read-only dump, including served-login (`bc_platform_runtime`) vectors. It never quotes the migration file list as "applied" (read the ledger). It never claims a migration number without checking open bc-db pull requests (numbers are claimed by in-flight branches: 0020 in pull request 72, 0028 in 95, 0030 in 98). It never uses `SET default_transaction_read_only` as a guard (it does not block writes; use `BEGIN READ ONLY`).

**Relationships.** Depends on Infra & CI (RDS and the `dbap` runner stack when the cloud track opens; CI runners for bc-db), Audit (every migration unit is reviewed at an exact commit; `Lane: platform` applies to schema changes the live arcs wait on), and Architect (Invariant III, immutability, and the database rules). Depended on by Platform (joint DDL and code windows, applies during serve moves), Metric (the `mcf` schema, its triggers and CHECK constraints are platform DDL), Admin Portal and Customer Portal (the Drizzle types they compile against), Demo (tenant database provisioning), Docs (the data dictionary generator's source must be the spine), and Compliance & Quality (the ledger is evidence).

**Judgement rules.** Authored once, reviewed at an exact head, applied only by the runner, one ledger row per apply (DEC-4c1396). Production apply is Gate ④, operator-only (DEC-4c1396). "On main" and "applied" are different states. The applied schema and the live database win over types (DEC-4c1396, carried forward). The header contract on every migration: `-- migration:`, `-- transactional:`, `-- plane:`, `-- purpose:` with DEC, TSK and Codex-review citations (confirmed in `migrations/0023_contract_version_transition_evidence.sql`). No JSONB for queryable data; foreign keys mandatory; at most 20 columns; indexes in the same migration (DEC-1918d0). Naming per ISO 11179: `{entity}_id`, `{noun}_code`, `{adj}_flag`, `{verb}_at`, `{noun}_json`, singular tables, `idx_{table}_{cols}`, `fk_{table}_{ref}` (DEC-69f09e). Clear-and-re-resolve violates Invariant III. Repin the runner to the reviewed head.

**First units of work.** (1) Reconcile the ledger with main: for each of 0001, 0002, 0003, 0008 and 0029, decide apply, adopt or record-as-not-applicable, and re-point or annotate the adopted baseline row whose SHA is superseded; every apply proven on a fresh read-only restore first, every live apply under its own grant. (2) Rewrite `data-model-and-schema.md` to DEC-4c1396 and regenerate the data dictionary from the spine, retiring the Drizzle-sourced pages; fix the bc-db README status line in the same unit. (3) Decide the local pick-up slice (replacing the golden dump versus applying pending migrations on the restored golden), which ADR DEC-4c1396 deliberately left open, as a reviewed unit, because every controller's local environment depends on it; and continue the `docker/redesign` retirement by slices with the manifest shrinking each time.

**Reading list.** ADR DEC-4c1396 and the superseded DEC-b1a286 banner; `bc-db/README.md` rules and `tools/runner/README.md`; the live ledger (`SELECT … FROM infrastructure.schema_migration_event ORDER BY event_seq`) read with `BEGIN READ ONLY`; `git ls-tree origin/main migrations/` and `gh pr list` on bc-db; `bc-db/docs/schema-shape.md`; `docs/implementation/data-model-and-schema.md` with this charter's corrections; the DB Manager thread in DevHub (TSK-723a3f).

**Governing source.** DEC-4c1396; DEC-1918d0; DEC-69f09e; `bc-db/README.md`; `bc-db/tools/runner/README.md`; the live ledger `infrastructure.schema_migration_event`.

### DevHub

**Purpose.** The DevHub controller keeps the coordination registry accurate, available and enforcing: sessions, tasks, plans, decision metadata, change records, review verdicts, the document, screen and tool registries, and the close gate. Good looks like this: the registry is up when any session starts; every derived index is a faithful mirror and never claims authority; the session-close gate blocks what it should and fails open only on infrastructure outages, visibly; the MCP tool surface is documented as built; and the fleet's own enforcement (roles, ownership, ledger, close, hooks) is delivered phase by phase with the operator's database approval each time. DevHub is deliberately a coordination registry, not a runtime; it records what engineering intends, what engineering did, and what governance bodies authored, and surfaces that record back to the session at boot (`devhub.md`). The registries are derived: authority is the file, and when a registry row contradicts the file, the file wins and the registry is rescanned (`src/lib/doc-scanner.js` rewrites authority, type, domain and title from the file on every scan). The stack is Node, Express, better-sqlite3 and EJS; the MCP server is `src/mcp-server.js` over stdio.

**Documents it answers for.**

| Path | Authority / status | What it governs | Verification remark |
|---|---|---|---|
| `docs/development/devhub.md` | `authoritative`, `drafting`, order 38 | The substrate: sessions, tasks, plans, decisions, change records, registries, tool surface, close gate, drift inventory | Read again on 2026-12-26: the chapter describes the current close gate and `chain_status_override`. The 2026-09-30 pass found this. **Stale in five places**: (a) the close gate is described with the retired `overall_verdict` vocabulary, while the code blocks on MCF chain-status items with `verdict=red` computed after the session started; (b) it names `devhub_l_node_verify`, `devhub_l_node_audit` and `devhub_l_node_refresh`, which never existed, and omits 24 real tools; (c) it names `api_registry`, `api_consumer` and `src/lib/api-scanner.js`, which were dropped; (d) it cites DEC-804874, superseded by DEC-b390ef; (e) its session table lists the REST PATCH as part of the lifecycle, true as built and due to change under DEC-41e4bc phase 2 |
| `docs/development/decision-and-change-procedure.md` | `authoritative`, `drafting`, order 39 | ADR-first procedure, change-record pair, D268, the semantic gate | **Stale**: ADR path `docs/adrs/`; `scripts/adr-audit.js`; DEC-804874; names `devhub_process_audit_run` and `devhub_qa_audit`, which do not exist |
| `docs/development/documentation-system.md`, the DevHub Document Scanner section | `authoritative`, `drafting` | Scanner cadence | **Stale**: says the scanner is operator-run and the boot output's "AUTO-SCAN" line is informational; the scan runs unconditionally at server start (`src/index.js`) and on `devhub_doc_scan`; the AUTO-SCAN line was removed on 2026-09-27 (`1ade8c7b`) |
| `docs/governance/adrs/ADR-41e4bc.md` | `implemented` (read 2026-12-26) | The fleet substrate DevHub must build (phases 0 to 4) | Confirmed |
| `docs/governance/adrs/ADR-a4e550.md` | `implemented` | DevHub as metadata registry; ADR files are truth | Confirmed; **partly**: the `decisions` row also stores the full `decision_text`, and DevHub writes the ADR file into bc-docs, so "metadata only" is loose wording |
| `barecount-devhub/.claude/api-reference.md` | Repo-local | The raw REST surface, subordinate to the MCP tools | **Stale** (read 2026-12-26): documents `PATCH …/sessions/:idOrUid` as close, which the route now refuses with HTTP 410 |
| `barecount-devhub/CLAUDE.md` | Repo-local | The session protocol | See the Chief's table; DevHub-specific corrections: `devhub_task_update` also accepts `title_text`, `clear_fields` and `move_to_project_slug`; health is `/health`, not `/api/health`; DevHub runs `npm run dev` (`--watch`) live, not `npm start` |

**Repositories and systems.** The repository is barecount-devhub, with its database `data/devhub.db`. DevHub has run on the AWS box as `devhub.service` since 2026-12-03, bound to `127.0.0.1`. The Mac reaches it on port 4000 through `com.barecount.devhub-box-forward`, with no relay on the Mac. `/health` gives liveness and `/` gives readiness.

The 2026-09-30 pass, at main `750b421c`, found the following:

- The repository had no README on main. `src/mcp-server.js` held 79 MCP tools.
- `scripts/exchange/` includes `gen-publish.sh`, with `gen-publish.test.sh` in CI. The codex-exchange skill source is `scripts/exchange/codex-exchange-skill/`, installed by `install-codex-exchange-skill.sh`.
- Live tables included `activity`, `decision_supersedes`, `mcp_tool_registry`, `process_audit`, `session_checkpoints`, `sessions`, `tasks` and `qa_audit_runs`.
- Row counts read on 2026-09-30 were `change_records` 2,063, `decisions` 610, `documents` 4,848 (3,659 retired) and `risks` 15.
- `qa_nc_records` held 1,581 records, frozen since 2026-08-24.
- Six `screen_*` tables, read on 2026-09-30, held 83 records, all for bc-admin and entered by hand. No generator exists.
- The live SQLite had no `api_registry`, `api_consumer` or `l_node` tables.
- The phase-0 host scripts came from pull requests 149 and 150.
- The pinned DevHub continuous-improvement thread has one session per unit and is never archived.

**Boundaries.** DevHub never treats a registry row as authority over a file (documents, decisions, screens, tools). It never bypasses the session-close gate for itself and never fakes an override. It never lets a scanner classification silently become a chapter's status (the scanner's vocabulary is `locked|authoritative|evolving|reference|retired`; it ignores the `status` axis, and `evidentiary` falls to `evolving`). It never adds npm dependencies without asking. It never edits the installed codex-exchange skill copy (install from committed `origin/main` bytes). It never hardcodes ports. It never shows non-BareCount products. It never ships a change to its own SQLite schema without the operator's approval; each DEC-41e4bc phase needs a separate approval.

**Relationships.** Depends on Platform (the close gate calls bc-core's chain-status route with a Cognito token and fails open when bc-core, Cognito or the endpoint is unreachable), Docs (the scanner reads `BC_DOCS_PATH`; ADR files are written into bc-docs), Audit (the publisher gate refuses a gen- message without an open DevHub session), and Infra & CI (the Mac host and process-compose). Depended on by every controller and every session (boot, open, plan, checkpoint, close, tasks), Chief (roles, ownership, ledger, digests, briefs), Compliance & Quality (change records, risks, the non-conformance register), Metric (the metric drive tools), and Admin Portal (the screen registry).

**Judgement rules.** Boot every session; research first; open; save the plan before work; checkpoint; close with a report and a self-audit (the session protocol). The chain-status gate refuses a close on a blocked MCF verdict that the session caused, or that no record ties to a session. An override in `self_audit_json.chain_status_override` needs at least 40 characters and spawns one `chain-status-regression` task. An unreachable bc-core gives a warning, unless the DevHub host is set to refuse. Omission of `self_audit_json` is honest absence; fabrication of a clean report is the discipline violation (`decision-and-change-procedure.md`). Task updates: prepend the reason to `details_text` above `--- original details ---`; `tags_json` replaces the whole list; verify the first write of a batch. Auto-scanners run at server start, not at session boot. Registries are derived; the file wins; rescan. The builder-side publisher `gen-publish.sh` enforces the session gate, one open message per thread, and the reply protocol (a `NEXT:` line and `**Answers:**` with the reply name and raw SHA-256).

**First units of work.** (1) Prove phase 0 and fix the chapter: confirm or perform the switch of the served DevHub entry to the no-watch launcher with the watchdog armed (an operator install act), then rewrite `devhub.md`'s close-gate, tool-surface and registry sections to what is built, in one unit. (2) Phase 1 substrate, under a separate operator database approval: roles on `sessions`, an owning controller on `tasks` and `plans` with `owner_basis_code`, the responsibility map and the escalation lookup tool, the 625-task backfill; prove each gate can go red once. (3) Phase 2: the review ledger with SHA-256-bound reviewer snapshots, the independent change inventory, the single gated close route (remove the PATCH close path and update `api-reference.md` and `devhub.md` in the same commit), and the memory-write hook.

These units date from 2026-09-30. Phases 0, 1 and 2 are now built.

**Reading list.** `barecount-devhub/CLAUDE.md` with the Chief's correction table; `src/mcp-server.js` on main (the 79 tools as built; cite it, not the chapter, for any "DevHub can do X" claim); `docs/development/devhub.md` with this charter's five corrections; ADR DEC-41e4bc and the pull request 148 design; `src/routes/projects.js` and `src/mcp-server.js` (the two close paths); `src/lib/doc-scanner.js` and `src/index.js` (the scanner's truth); `~/bc-stack/process-compose.yaml` (how DevHub runs).

**Governing source.** `docs/development/devhub.md` (intent, with the corrections above); `barecount-devhub/src/mcp-server.js`, `src/routes/projects.js`, `src/lib/doc-scanner.js`, `src/index.js` (as built); DEC-41e4bc; DEC-a4e550.

### Customer Portal

**Purpose.** The Customer Portal controller keeps bc-portal, the tenant-scope browser shell that a customer's CFO, controller or FP&A team uses, honest and current: every number it shows is a governed tenant value traceable to a snapshot, the tenant boundary is realised correctly, one canonical UI iteration replaces three incomplete ones, and its repository's own instructions point at the source of truth. It also owns bc-website-v2. Good looks like this: no page shows a hardcoded or mock figure as if real; the tenant header is derived from the signed identity; enum lists come from master data; the chapter that describes bc-portal is no longer a stub; and the public website has documentation. The platform serves browser experience through two frontends: bc-portal serves tenant-scope users and bc-admin serves platform-scope users; neither is a privileged surface above the API, and both go through the same global guard chain in bc-core (`frontend-experience.md`). bc-portal consumes `/api/t/...` routes and attaches the tenant identifier to every API call as the `x-tenant-id` header; verification corrected the mechanism the chapter describes: the header's value comes from the JWT `custom:tenant_id` claim through `getTenantSlugSync()` (ADR DEC-8dc51d), and `VITE_TENANT_ID` is a deprecated fallback whose retirement is TSK-7fc51d.

**Documents it answers for.**

| Path | Authority / status | What it governs | Verification remark |
|---|---|---|---|
| `docs/implementation/frontend-experience.md` | `authoritative`, `drafting`; a self-declared stub ("three incomplete UI iterations under active redesign; none is the canonical surface yet") | Both frontends' runtime stack, auth sequence, API client convention, master-data hooks, tenant context, drift inventory | **Partly**: the tenant-header mechanism is stale (JWT claim, not `VITE_TENANT_ID`); the guard chain omits `TenantClaimGuard`; it promises a Screen Registry "generated the same way the Data Dictionary is generated", and no generator exists |
| `docs/foundation/the-dual-layer-interaction-model.md` | `authoritative`, `drafting` | Conversation surface versus trust surface | Confirmed present |
| `docs/governance/adrs/ADR-f0e78e.md` | `decided`, 2026-04-29 | Platform and tenant authority classes; `x-tenant-id` from a platform identity is rejected (D-2); the audited inspection carve-out (D-3) | Confirmed at bc-core (`scope.guard.ts` throws Forbidden) |
| `docs/governance/adrs/ADR-8dc51d.md` | `decided` | The tenant header derived from the JWT claim | Confirmed |
| `docs/governance/adrs/ADR-b39a00.md` | `decided`, 2026-03-16 | bc-admin's layout matches bc-portal's section-first pattern | Confirmed as text |
| `docs/governance/adrs/ADR-f0c0f7.md` | `implemented` | No hardcoded enum arrays; consume master-data hooks | Confirmed status; **its enforcer never landed**: no `check-hardcoded-enums.sh` anywhere, no ESLint rule |
| `docs/development/quality-assurance.md` | `authoritative`, `drafting` | Names `check-hardcoded-enums.sh` and a severity table with bc-portal at `warn` | **Stale**: the script does not exist in any live or archived repository |
| `docs/operations/support-and-escalation.md`, `docs/reference/runbooks/operations/cognito-identity-remediation.md`, `docs/implementation/tenant-onboarding.md`, `tenant-readiness-program.md`, `docs/operating-model/tenant-entitlement-enforcement.md`, `docs/operations/tenant-lifecycle-and-subscription.md` | Various | Name bc-portal | Present; not verified |
| `bc-portal/CLAUDE.md` | Repo-local | Working agreement | **Stale and contradicting the single-source rule**: five `../bc-docs-archived/` references, a Windows DevHub path, and no reference to bc-docs |
| `bc-portal/HANDOFF-BEYOND-LOCK.md` (2026-04-20) | Repo-local | Locked ADRs and a surface inventory (`/beyond`, `/metrics`, `/data`, `/settings`) | ADRs confirmed filed (DEC-7e76b9 and DEC-6cdceb `implemented`, DEC-2cf250 `decided`); **route inventory superseded by code**: `/beyond` redirects to `/dashboard?mode=rooth`; no top-level `/metrics`, `/data` or `/settings` |
| `bc-portal/apps/web/src/components/help/articles/*.md` (13 files) | In-app help content | End-user documentation inside the product | Present; a third documentation surface beside bc-docs and the bc-admin reader |
| `bc-website-v2/README.md` | Repo-local | Title only | A documentation vacuum: one line, no other Markdown in the repository |

**Repositories and systems.** bc-portal (main `b018178`, `apps/web/`). Its CI runs `npm run lint` with `--max-warnings 0`. Also bc-website-v2 and port 3000 (DEC-e50b83). Cognito is one user pool shared with bc-admin. The audience claim distinguishes scope. The demo tenant is `demo-selenite`, user `[operator address redacted]`. The live tenant is `kaveri`. The Portal UI program (DevHub plan PLN-0527db) is a standing refactor thread since 2026-09-29, one session per unit. The Kaveri KPI arc (PLN-c96901), whose portal side was merged as bc-portal pull request 7 on 2026-09-29. Verified state: 2 `useMaster*` hooks defined with 5 call sites, 0 `qa-approved: static-enum` markers, and 162 `{ value: '...', label:` lines in 13 files plus 134 `{ label: ..., value:` lines; the DevHub screen registry holds 0 bc-portal rows; open sweeps TSK-28325e (pages showing hardcoded figures as real) and TSK-650a36 (finance overview mock tiles).

**Boundaries.** Customer Portal never adds a tenant header from a platform identity and never builds an on-behalf-of-tenant mode (ADR DEC-f0e78e, D-2). It never shows a placeholder, mock or default figure as if it were a governed value. It never hardcodes `{value,label}` enum arrays for master-data values (ADR DEC-f0c0f7; the escape hatch is the `// qa-approved: static-enum` marker). It never uses an auth bypass. It never reads across tenants. It never treats the archived documentation trees as authority. It never verifies a UI change by reading source: it runs the dev server against a real Cognito login.

**Relationships.** Depends on Platform (every `/api/t/*` route, the guard chain including `TenantClaimGuard`, the response envelope), Metric (only `active` metrics are visible through entitlement), Infra & CI (Cognito, the CI runner), DB (the tenant database and Drizzle types), and Admin Portal (shared conventions). Depended on by Demo (the demo is BareCount in the portal; Odoo is the evidence), Chief (the Kaveri KPI arc is the live headline), and Compliance & Quality (rule 14 compliance state; the frontend calls that reach no endpoint, TSK-5ba561).

**Judgement rules.** The tenant header must come from the signed identity (ADR DEC-8dc51d; `apps/web/src/api/client.ts`). There is no platform-admin-on-behalf-of-tenant mode on tenant routes (ADR DEC-f0e78e, D-2). Use `useMaster*` hooks; a static enum needs the `qa-approved: static-enum` marker (ADR DEC-f0c0f7). "Would a CXO disbelieve this?" is the triage question for anything shown in the demo tenant. Capability claims are proven by the running app with a real login. Per-page detail waits for the Screen Registry, which today has no generator.

**First units of work.** (1) Fix the repository's own compass and the chapter's mechanism: rewrite `bc-portal/CLAUDE.md` to bc-docs and the Mac; correct the tenant-header and guard-chain text in `frontend-experience.md`; read the six unverified chapters and complete this document table. (2) Zero-claims sweep: execute TSK-28325e and TSK-650a36 so no page shows a hardcoded or mock figure as real, verified with a real Cognito login against `kaveri`; then retire `VITE_TENANT_ID` (TSK-7fc51d). (3) Choose the canonical iteration with the operator and, in the same unit, seed the screen registry for bc-portal by hand as bc-admin's was, so the chapter can leave stub status.

**Reading list.** `docs/implementation/frontend-experience.md` with this charter's corrections; ADRs DEC-f0e78e and DEC-8dc51d; `bc-portal/apps/web/src/api/client.ts` and `AppRouter.tsx`; `docs/foundation/the-dual-layer-interaction-model.md`; DevHub plan PLN-0527db and the Kaveri arc PLN-c96901; ADR DEC-f0c0f7.

**Governing source.** `docs/implementation/frontend-experience.md`; DEC-f0e78e; DEC-8dc51d; DEC-f0c0f7; `bc-portal/apps/web/src/api/client.ts`.

### Admin Portal

**Purpose.** The Admin Portal controller keeps bc-admin, the platform-scope operator console, correct against the boundary it exists to enforce, complete as the governed UI door for the workflows the catalogue assigns to it, and honest about tenant attribution on every Operations surface. It also keeps the embedded documentation reader working or retires it deliberately. Good looks like this: no admin page reads tenant runtime data without explicit attribution and the audited inspection carve-out; every governed workflow that is supposed to have a UI door has one that calls a route that exists; the reader shows current bc-docs content; and the console's CI lints. bc-admin is the more matured of the two frontends, with route clusters mirroring the internal modules (`frontend-experience.md`). The chapter says bc-admin does not attach `x-tenant-id` on most requests; that is literally true and hides a live boundary defect: `src/api/runtime.ts` defines `tenantHeaders` and about 12 call sites (operator-confirmed) send `x-tenant-id` to `/t/runtime-console/*`, `/t/metric-evaluation-campaigns/*` and `/t/period-readiness` for five pages, and under ADR DEC-f0e78e D-2 and bc-core's `TenantClaimGuard` those calls fail for a `platform_admin` identity and pass only for `super_admin`. ADR DEC-96cc78 (`proposed`, 2026-09-20) records that the Operations "Boundary Health" surface displayed a tenant's admission throughput as an unattributed headline and decides that every tenant-runtime figure is sourced through the inspection surface or platform aggregates, attributed to an explicitly selected tenant, with reads audited; verification confirmed the page shape (`BoundariesPage.tsx` calls `/admission-runs` with no tenant parameter) and that the ADR remains `proposed` with no merged pull request touching it. The reader chain is bc-docs, then `bc-admin/scripts/sync-docs.js`, then bc-core `private-docs/`, then the JWT-guarded `/api/docs/manifest`, `/api/docs/file/*splat` and `/api/docs/asset/*splat` routes, then the React reader under `src/pages/docs/` (ADR DEC-b97390; confirmed as code).

**Documents it answers for.**

| Path | Authority / status | What it governs | Verification remark |
|---|---|---|---|
| `docs/implementation/frontend-experience.md` | `authoritative`, `drafting` | Shared conventions; bc-admin maturity | **Partly**: "does not attach `x-tenant-id` on most requests" hides the five-page defect; the guard chain omits `TenantClaimGuard` |
| `docs/development/documentation-system.md` | `authoritative`, `drafting`, order 42 | The reader, the endpoints, sync-docs | **Stale**: describes `sync-docs.js` as the live build-time bridge that must be re-run after a chapter is added; bc-admin's README says the `predev` and `prebuild` hooks were removed and populating `private-docs/` is not automated; the script is present and runnable by hand |
| `docs/governance/adrs/ADR-b97390.md` | `decided`, 2026-04-24 | The embedded reader in bc-admin, native React, deep-linking intent, a public site deferred | Confirmed |
| `docs/governance/adrs/ADR-b39a00.md` | `decided`, 2026-03-16 | Menu restructure, TopBar and LeftBar | Confirmed; a later nav restructure in bc-admin pull request 46 is not reflected in any ADR read |
| `docs/governance/adrs/ADR-f0e78e.md` | `decided` | Authority classes; the inspection carve-out | Confirmed at bc-core; **the contradiction sits in bc-admin** (`runtime.ts` headers) |
| `docs/governance/adrs/ADR-96cc78.md` | **`proposed`**, 2026-09-20 | Tenant attribution of Operations surfaces; tasks TSK-df381f (UI, now), TSK-c363d2, TSK-96684d | Confirmed proposed; the surface is as described; not remediated |
| `docs/reference/platform-workflow-catalog.md` | `reference`, `drafting` | Which platform workflows have a UI door in bc-admin and which are API-only | Confirmed as text; not cross-checked against live routes |
| `docs/onboarding/tenant-onboarding.md`; `docs/operations/mac-auditor-operations.md` (names bc-admin) | `authoritative` | The tenant onboarding UI (bc-admin pull request 41); merges by Codex under grant `4e95a6b8` | Present; the onboarding chapter not verified |
| `bc-admin/README.md` | Repo-local | States sync-docs is retired in place; `private-docs/` population out of scope | Confirmed; `package.json` has a `sync-docs` script and no `predev` or `prebuild` hooks |
| `bc-admin/docs/source-onboarding/README.md` | Repo-local | "All documentation lives in bc-docs" | Confirmed by the repository inventory; not read in full |

**Repositories and systems.** bc-admin (main `5e3a2fc`; CI runs OIDC, CodeArtifact login, `npm ci`, typecheck, vitest and build, and **no eslint step**; `package.json` has no `lint` script); port 3010; bc-core `src/docs/docs.controller.ts` and `docs.service.ts` (whose header still says "Populated by bc-admin/scripts/sync-docs.js"); the reader's own empty-state text (`DocsLayout.tsx`, `DocsIndexPage.tsx`) telling operators to run `npm run sync-docs`; the DevHub screen registry (83 rows, all bc-admin, hand-seeded); the master-data hooks (`src/api/masters.ts`: seven hooks, 36 uses, 11 `qa-approved: static-enum` markers, and still 91 `{ value:, label:` lines in 10 files). Recently merged: pull request 55 (typecheck to zero and gated in CI), 54 (retire Metric Landscape; `catalog/metrics/landscape` redirects to `catalog/metrics/readiness`, DEC-b049f6), 46 (nav restructure), 41 (tenant onboarding UI); none touches `BoundariesPage`, `sync-docs.js` or `CLAUDE.md`. Open tasks: TSK-df381f (the UI remedy under DEC-96cc78), TSK-8bc176 (`/api/canonical-objects` returns 404), TSK-5ba561 (19 bc-admin calls reach no endpoint), TSK-5dff49 (parked: one documentation store with role-based access), TSK-2367ac (release-status badge); TSK-90d47f (retire the reader) was aborted.

**Boundaries.** Admin Portal never displays a tenant-runtime figure without explicit tenant attribution and the audited inspection route or a platform-side aggregate (ADR DEC-96cc78 decision 1; ADR DEC-f0e78e D-3). It never relies on the `super_admin` bypass to make a page work. It never calls a bc-core route that does not exist. It never hardcodes master-data enums without the marker. It never extends `IntegrityService`. It never verifies by source reading; it runs the console against bc-core with a real login. It never uglifies reader URLs for security (rejected at the DEC-3395bc review; anti-scraping runs at bc-core).

**Relationships.** Depends on Platform (every `/api/*` route, `@PlatformOnly()`, `ScopeGuard`, the inspection carve-out, the docs endpoints), Docs (bc-docs content and the sync manifest; `SECTION_LABELS` is the source of truth for which sections the reader knows), Metric (lifecycle read and authoring surfaces; the chain verdict lit up by pull request 771), DevHub (the screen registry), and Infra & CI (Cognito; CI). Depended on by Metric and Platform operators (the console is the governed UI door), Docs (the reader is the canonical reading surface), Customer Portal (shared conventions), and Compliance & Quality (the 465 bc-admin non-conformance rows; the missing lint step).

**Judgement rules.** Platform identity never becomes tenant scope; the carve-out is read-only, audited, and takes the tenant as an explicit parameter, never a header (ADR DEC-f0e78e, D-2 and D-3). Every tenant-runtime figure is attributed, audited and degradable (ADR DEC-96cc78, once decided; today it is the only written remedy). `useMaster*` hooks are the pattern that needs to be mandatory (ADR DEC-f0c0f7). The reader rate-limits 60 per minute and 1,000 per day per Cognito subject, logs each response to JSONL, watermarks Markdown invisibly, and sets `Cache-Control: private, max-age=0, no-store` (`documentation-system.md`). A section folder without a `SECTION_LABELS` entry does not surface. High-risk BCF approvals park as `awaiting_operator_confirm` and complete with a rationale of at least 40 characters.

**First units of work.** (1) Close the boundary defect class, not the instance: decide DEC-96cc78; re-scope the five `runtime.ts` pages and `BoundariesPage` to the inspection carve-out or platform aggregates with explicit tenant selection; add a boundary guard in bc-admin's own test suite that fails on any `x-tenant-id` write site outside an allowlist, and prove it goes red. (2) Dead calls and lint: finish TSK-5ba561 and TSK-8bc176; add an eslint step with `--max-warnings 0` to bc-admin CI so the shared config binds there. (3) Settle the reader: either restore an automated `private-docs/` population with the three code comments and the chapter corrected, or retire the reader with the project instructions' "canonical reader" sentence changed. The working default is to keep the reader (ADR DEC-b97390's argument that documentation centralised away from its audience is documentation not read still holds) and restore an explicit, documented population step.

**Reading list.** ADRs DEC-f0e78e (D-1 to D-3) and DEC-96cc78; `bc-admin/src/api/runtime.ts` and `src/pages/BoundariesPage.tsx` on main; `docs/reference/platform-workflow-catalog.md`; `docs/development/documentation-system.md` (reader and sync-docs sections) with the three-sided correction, and `bc-admin/README.md`; ADR DEC-b97390; `docs/implementation/frontend-experience.md` ("bc-admin: Maturing Surface" and "Master-Data Hook Discipline").

**Governing source.** DEC-f0e78e; DEC-96cc78 (proposed); DEC-b97390; `docs/implementation/frontend-experience.md`; `bc-admin/src/api/runtime.ts`; `bc-admin/README.md`.

### Infra & CI

**Purpose.** The Infra & CI controller keeps the platform's cloud, identity, secrets, package supply chain, CI runners and the Mac Mini host correct, cheap and provable: everything deployed is infrastructure as code with a stated cost ceiling and a teardown plan, every CI run lands on a runner by a documented rule, no secret lives in a repository, and production remains an operator-only gate. Good looks like this: the account holds only the stacks the documents say it holds; the runner tiers behave as the CI chapter says; the AWS spend is watched; and the deploy definition named in the documents is the one that exists. The platform runs in AWS account `546549546538`, region `ap-south-1` (confirmed by `aws sts get-caller-identity`). Stacks follow `{scope}-{stage}-{region}-{dom}` naming (ADR DEC-e39ed3), with guardrails in bc-infra that fail the build on any naming or tag violation; non-production provisioning proceeds under the DEC-c40e7a standing conditions (a reviewed unit, a stated cost ceiling, a teardown plan), and production is Gate ④, operator-only. CI runs on three tiers in priority order. The first is EC2 machines, the default on bc-core and bc-db since 2026-09-30. Each run gets fresh machines, one per heavy CI task, which terminate themselves. The launcher asks for on-demand capacity first, and for spot on a capacity error (`ci-runner-stack.ts`, read 2026-12-26). The stack is configured for bc-core, bc-db, barecount-devhub and bc-demo (`cdk/cdk.json`). The second tier is the self-hosted MacBook, a fallback. The third is GitHub-hosted `ubuntu-latest`, gated by a queue-depth check (`docs/development/continuous-integration.md`). The 2026-09-30 pass confirmed this in both `ci.yml` files, with `MAX_QUEUED: 4`, `MAX_WAIT: 600` and `CI_RUNNER_MODE = ec2`. Cancelling any run needs its own recorded operator grant naming that run.

**Documents it answers for.**

| Path | Authority / status | What it governs | Verification remark |
|---|---|---|---|
| `docs/implementation/infrastructure.md` | `authoritative` | Account, region, what is deployed, what is infrastructure as code but not deployed, what is not code, what was never formalised | **Stale**: cites `cd-deploy.yml` (does not exist); names the local CLI profile `barecount` (the laptop; the Mac uses `default`) |
| `docs/operations/deployment-topology.md` | `authoritative` | Deploy procedure and prerequisites (OIDC trust, GitHub Environment gate, `cdk synth` and `cdk diff` in `ci-validate.yml`) | **Stale**: `cd-deploy.yml`; the definitions on bc-infra main are `cd-prepare.yml`, `cd-execute.yml` and `ci-validate.yml` |
| `docs/operations/security-operations.md` | `authoritative` | JWT boundary, per-tenant scope, secrets surface, PII classification (DEC-490520), pre-commit hooks, gaps | Present; body not verified in full |
| `docs/compliance/infosec-and-access-control.md` | `authoritative`, `drafting` | Cognito boundary, `ScopeGuard`, `@PlatformOnly()`, two-database isolation, anti-scraping, CodeArtifact, AWS profile discipline | Present; cites the bc-qa pre-commit hook, which is retired |
| `docs/development/continuous-integration.md` | `authoritative`, order 40.5; set up 2026-09-26 to 09-29 under TSK-e0dab5 | Runner tiers, labels, fallback, cancellation, the 2026-09-29 queue incident | Confirmed against the definition files, repository variables and a live run; its task and thread references not cross-checked |
| `docs/development/dev-workstation-mac-mini.md` | `authoritative`, `drafting` | The Mac Mini host, ports, maintenance | Confirmed; shared with Platform |
| `docs/development/build-and-release.md`, `developer-experience.md` | `authoritative` | Mention the `docker/redesign` freeze | Present; not verified in full |
| `docs/governance/adrs/ADR-e39ed3.md`, `ADR-c40e7a.md` (proposed), `ADR-441665.md`, `ADR-ecd55c.md`, `ADR-e50b83.md` | Various | Naming and tagging; RDS realisation; CodeArtifact; secrets; port reservation | Present; DEC-c40e7a and DEC-e39ed3 are among the 12 `proposed` records |
| `bc-infra/README.md` | Repo-local pointer | Stacks, guardrails, gates | Confirmed quotes; **incomplete**: omits the deployed CI-runner stack (`cdk/lib/stacks/ci-runner-stack.ts`) |
| `~/bc-stack/README.md`, `process-compose.yaml`, `~/.zprofile` | Mac host | Docker services, relays, `BC_*` variables, `BC_DEV_SECRETS_PROFILE=default` | Confirmed; see the Platform charter for staleness |

**Repositories and systems.** bc-infra (CDK in TypeScript; guardrail files `aws-naming-registry.v1.json`, `naming.ts`, `template-conformance.ts`); live CloudFormation stacks in CREATE or UPDATE_COMPLETE: `bcp-dev-aps1-cir` (CI runners), `bcp-dev-aps1-sct` (secrets), `bc-dev-0200-auth` (Cognito) and `CDKToolkit`; `ntw` (shared VPC), `dbs` (RDS PostgreSQL 17) and `dbap` are code only, not deployed, at zero standing cost; the EC2 spot runner launcher (Lambda) and the sweeper; the MacBook runner (one registered, labels `self-hosted, Linux, ARM64, bc-ci`, one slot per repository); GitHub repository variables and secrets (`CI_RUNNER_MODE`, `RUNNER_STATUS_TOKEN`); CodeArtifact (`barecount` / `npm-mirror`; a 401 or 403 means the 12-hour token expired; on the Mac, `aws codeartifact login --tool npm --domain barecount --repository npm-mirror --region ap-south-1`); Secrets Manager (DEC-ecd55c; bc-core loads `bcp-dev-aps1-sct-secret` through `npm run start:dev:aws` using `BC_DEV_SECRETS_PROFILE`); Cognito (one pool; `custom:tenant_id`); the Mac Mini (zsh, Homebrew, nvm Node 22.18.0, Colima Docker binding 127.0.0.1 only, process-compose, `socat` relays); the Odoo EC2 instance `i-0944d13adbafaa542` (Demo owns the world; Infra owns the account it runs in). The Mac uses profile `default` (an operator decision of 2026-09-25, because the `aws login --remote --profile bc-login` to `bc-dev` route was failing; that route is deployed and is the target).

**Boundaries.** Infra & CI never uses another AWS account. It never publishes container ports on `0.0.0.0` (Colima publishes on every interface by default). It never sets the npmjs registry or bypasses the committed `.npmrc`. It never commits a secret or a `.env` backup inside a repository. It never provisions production or promotes beyond local development without an operator grant (Gate ④). It never cancels a CI run without its own grant naming the run. It never stops the MacBook runner while a run is in progress. It never changes a port without updating the port table first (DEC-e50b83). It never deploys a cloud change without a reviewed unit, a cost ceiling and a teardown plan (DEC-c40e7a conditions). It never runs a non-login shell for platform commands on the Mac.

**Relationships.** Depends on Audit (every infra change is reviewed; cloud changes need a direct grant), Chief (Cost Watch), and DB (RDS and the `dbap` runner exist for the DB go-live track). Depended on by every repository (CI runners, CodeArtifact tokens, OIDC roles), Platform (the Mac host, the secrets loader, Cognito), Demo (the EC2 instance and SSM port-forward for Odoo), Customer Portal and Admin Portal (Cognito), and Compliance & Quality (the InfoSec evidence).

**Judgement rules.** Runner choice follows `CI_RUNNER_MODE`, then the automatic routing with `MAX_QUEUED` and `MAX_WAIT` (the CI chapter; `ci.yml`). Run cancellation needs a named grant (the CI chapter). Naming and tagging must pass the guardrail tests (bc-infra README; DEC-e39ed3). Non-production under the DEC-c40e7a standing conditions; production Gate ④ (DEC-4c1396). Verify CI outcomes with `gh run view <id> --json conclusion`, never the `gh run watch` tail. The 12-hour token is renewed per machine. Secrets changes are operator-run on the laptop (`npm run dev-secrets:fill -- --profile default` as a dry run first; `--apply` to write).

**First units of work.** (1) Correct the two deploy chapters and the README to the real definition files, profiles and stack inventory, in one unit, with the live `aws cloudformation list-stacks` output as evidence. (2) Stand up Cost Watch: a read-only AWS cost reading surfaced to the Chief's daily brief, with the spot-runner spend as the first line, so the "stated cost ceiling" condition of DEC-c40e7a becomes measurable; decide the ADR DEC-c40e7a and DEC-e39ed3 `proposed` records before their 30 days lapse. (3) Fix the Mac profile route: make `aws login --remote --profile bc-login` to `bc-dev` work, or record why not, so the Mac stops running as the admin `default` profile; then restore the intended `BC_DEV_SECRETS_PROFILE` default.

**Reading list.** `docs/development/continuous-integration.md`; `bc-infra/README.md` with `cdk/lib/stacks/` on main, including `ci-runner-stack.ts`; `docs/implementation/infrastructure.md` and `docs/operations/deployment-topology.md` with the corrections above; `~/bc-stack/process-compose.yaml` and `~/.zprofile`; `docs/operations/security-operations.md` and `docs/compliance/infosec-and-access-control.md`; ADRs DEC-c40e7a (proposed) and DEC-e39ed3.

**Governing source.** `docs/development/continuous-integration.md`; `bc-infra/README.md`; DEC-e39ed3; DEC-c40e7a (proposed); DEC-ecd55c; DEC-e50b83; the live `aws cloudformation list-stacks` output.

### Audit

**Purpose.** The Audit controller keeps the independent auditor independent, available and bound to the protocol: Codex reviews engine changes it did not author, replies through a validated exchange, merges only through the auditor GitHub App under recorded grants, and never treats a message as authority. Good looks like this. Every review reaches a protocol-valid reply within the cadence. No third round opens without a grant, unless desk rule R21 allows it. The desk records every grant with a phone code, and every grant is citable by hash. The auditor's own repository describes what is live. The operator can re-arm, upgrade, roll back and rebuild the auditor from the runbook alone. Why an independent auditor exists: putting the auditor's machinery or the protocol validator solely in barecount-devhub would place the auditor's rules under the builder's control (ADR DEC-44456d). Authority never travels in a message: a gen- message never carries authorisation, and merge authority, live database applies, cloud changes and other operator-only gates are granted by the operator to Codex directly (ADR DEC-081931, point 8). Depth follows consequence: `light` for documents, records, runbooks, notes and small tooling; `full` for database applies, schema, security, auth, cloud, secrets and anything that changes platform behaviour or evidence; Codex may raise depth, never lower it (DEC-081931, point 6). The auditor runs on the Mac under `bcauditor` since 2026-09-28, with one Codex session per thread. Code decides writer mode from the newest ON or OFF switch grant. A publisher checks every reply, and the installer refuses any checkout other than the pinned SHA. The default is five parallel review slots, with one kept for the `Lane: platform` header, which goes first (`watch.zsh`, read 2026-12-26).

**Documents it answers for.**

| Path | Authority / status | What it governs | Verification remark |
|---|---|---|---|
| `docs/operations/mac-auditor-operations.md` | `authoritative`, **`active`**, 2026-09-29 | What runs, who authorises what (the section 2 table), daily checks, installing a service change, deploying the desk, re-arming a held message, upgrading Codex, changing the App's repositories, diagnosing kills, rollback, setup from scratch | Confirmed; the section 2 grants exist verbatim on the desk (`4e95a6b8`, `1bea8fcd`, `22d493f8`); bc-external-audit merges are the operator's (pull request 84 merged by `selenite-git-admin`) |
| `docs/governance/adrs/ADR-081931.md` | `implemented` | The permanent gen- exchange: thread addressing, depth, authority never in a message | Confirmed |
| `docs/governance/adrs/ADR-44456d.md` | `decided` | bc-external-audit as the auditor's home; the "As built (2026-09-28)" and "Not built yet" sections | Confirmed as built for points 1 to 5; **stale in one item**: "Still open: branch protection on bc-exchange `main`" is live (required check `test`, one approval) |
| `docs/development/dev-workstation-mac-mini.md` section 10 | `authoritative` | Working with Codex from a session | Cross-referenced by the runbook; not verified in full |
| `docs/governance/adrs/ADR-fa7c63.md` | `in_progress` (read 2026-12-26) | Metric onboarding acts have no Codex role (grant `ead781aa`) | Confirmed; desk rule R15 restates the grant generally |
| `docs/development/lessons-platform-readiness-umbrella.md`; `docs/implementation/platform-db-foundation-requirements.md` | `informative`; `implemented` | "Stop after two review rounds, then escalate" | Confirmed as restatements; the source is desk rule R3 (grants `6d37cbfc`, `d8b54d8c`) |
| `bc-external-audit/README.md` | Repo-local | Opens with the metric-audit engine ("Status 0.4.0") | **Stale**: unchanged since 2026-07-12; DEC-793e13 retired the external metric-audit exchange; DEC-44456d says the response lane stays retired; the README does not say the live scope is the protocol, mailbox, standing instructions and Mac service |
| `bc-external-audit/service/shadow/README.md`, `service/codex/AGENTS.md`, `service/codex/skills/barecount-auditor-session/SKILL.md` | Repo-local (the live service) | Writer mode, the operator runbook pointer, the default GitHub role (`bc-auditor-app`), the stop conditions, the two-round cap | Confirmed; they name the bc-docs runbook by path |
| `bc-exchange/README.md`, `src/rules.json` | Repo-local | Grant trust design; the desk rules (R3, R13, R15 and others) sourced to grants | Confirmed |
| `bc-audit-app/README.md` | Repo-local | A static UI mock: no backend, no API calls, no auth, no persistence; not a certification | Confirmed; not a live surface |

**Repositories and systems.** The systems are listed below. Counts come from the 2026-09-30 pass unless a line gives a later date.

- **bc-external-audit** (main `0412bbfd`). `service/shadow/` holds `watch.zsh`, `mode.mjs`, `publish.mjs`, `protocol.mjs` and `install-writer.zsh`. `service/codex/` sits beside it. `src/mcp/github-auditor-server.js` is the live `bc_audit_app` MCP tool server. The rest of `src/` is the retired engine. The repository had no git tags.
- **bc-exchange** (port 3040, 127.0.0.1, running as `bcauditor`). Grants are in `src/grants.mjs`. The routes are `/api/status`, `/api/board`, `/api/grants-list` (103 grants), `/api/requests` and `/api/comments`.
- **The deploy gate.** `deploygate.mjs` accepts only the whole normalised text `deploy bc-exchange commit <40-hex>` or `do not deploy …`.
- **The auditor GitHub App** `bc-auditor-app`. It merges under grants. `watch.zsh` allowlists eleven repositories (read 2026-12-26).
- **The codex-exchange skill** on the builder side (`~/.claude/skills/codex-exchange/bin/`). Its commands are `gen-new-thread`, `gen-send`, `gen-wait`, `gen-open-threads` and `gen-close`.
- **The closed D597 archive** at `~/ISO-Records/exchange-2026-09-21/`, with a SHA-256 manifest and 1,196 formal records.
- **The program families** d597, d617, d619, dbr and rte, with their own rules.

The exchange orchestrator installed by bc-external-audit pull request 84 (merged 2026-09-30) produces only `board.json` and can grant nothing; it has no GitHub token. Verified: the desk has no validator for underscores, and 7 of 103 grants contain them, so "grant text has no underscores" is an operator convention for chat-relayed wording, not a desk rule.

**Boundaries.** Audit never lets a message, a request, a board or an operator note act as authority. It never opens a third review round without an explicit grant, unless desk rule R21 allows it. It never lets Codex approve or merge a pull request it authored, or act through a developer identity (`AGENTS.md`: stop before approval or merge if the available GitHub actor is the author, if the App capability attestation fails, or if CI or review evidence is unknown). It never gives the auditor database writes, AWS changes or access to the builder's own folders (ADR DEC-44456d, point 5). It never reviews a metric onboarding act (grant `ead781aa`). It never installs the service from a non-pinned checkout, never deploys the desk without an exact-SHA grant, and never merges bc-external-audit through the App (that merge is the operator's, deliberately). It never edits the installed codex-exchange skill. It never lets a program family's message go out without its prefix.

**Relationships.** Depends on the operator (every grant), DevHub (the publisher gate needs an open session; verdicts will be derived by DevHub from committed replies in phase 2), Infra & CI (the Mac account, the App's key custody), and Docs (the runbook is the operator's authority for the service). Depended on by every controller that lands code, by Docs for ADRs and chapters, by Architect for structural-integrity packages, by Chief (the daily seal grant and the review ledger), and by Compliance & Quality (independent review is the nearest thing to an ISO control the platform practises today; no Compliance chapter names the auditor).

**Judgement rules.** Two rounds, then escalate (desk rule R3). A third round needs a grant, unless desk rule R21 allows it. Depth follows consequence and only rises (DEC-081931, point 6). One open message per thread; a protocol-valid, hash-bound reply before the next number (`gen-publish.sh`; DEC-081931). Landings name the exact head; approvals are byte-bound (grant `text_sha256`). A held reply: after two unpublished runs the message is held; one automatic retry after 30 minutes; after three it stays held for the operator (the runbook, section 1). The platform lane changes order only (desk rule R13). Metric onboarding acts are not Codex's (desk rule R15). In bc-external-audit, a technical gate (a separate auditor reviewer) and a terms gate (the operator, for the protocol spec, validator, standing instructions and custody pre-checks) both precede an App merge (DEC-44456d, point 4).

**First units of work.** (1) Point 6 preparation as one reviewed unit: the archive tag, the README rewrite, and removal of the retired engine code with `src/mcp/` retained, reviewed by a separate Codex run (the technical gate) and approved by the operator (the terms gate), merged by the operator. (2) Move the validator out of the builder's control: ship the shared protocol validator in bc-external-audit and have `gen-publish.sh` call it, so the same bytes judge both sides; prove it rejects a malformed reply once. (3) Record the rules where they belong: amend the runbook (or ADR DEC-081931 by successor) with the two-round cap, the platform lane, the metric-onboarding exclusion and their grant sources, and drop the stale "still open" item; then hand the review-ledger derivation to DevHub phase 2.

**Reading list.** `docs/operations/mac-auditor-operations.md`, the whole runbook, especially sections 1 and 2; ADRs DEC-081931 and DEC-44456d with the "As built" and "Not built yet" sections; `bc-exchange/src/rules.json` and `GET /api/grants-list`; `bc-external-audit/service/codex/AGENTS.md` and the `barecount-auditor-session` skill; `scripts/exchange/gen-publish.sh` in barecount-devhub; the codex-exchange skill's SKILL.md.

**Governing source.** `docs/operations/mac-auditor-operations.md`; DEC-081931; DEC-44456d; bc-exchange `src/grants.mjs` and `src/rules.json`; the desk's grant ledger.

### Docs

**Purpose.** The Docs controller keeps bc-docs true as a system: every chapter's frontmatter says what it is; every generated file is generated from the right source and is current; every cross-reference resolves; every chapter that a decision has overtaken carries a banner or a fix; the reader chain delivers current content; and the DevHub index mirrors the files faithfully. Good looks like this: the documentation integrity register is empty; the section openers match their trees; no chapter cites a file that does not exist; and a new person can find the current procedure for anything the platform does. bc-docs is the single authoritative content store (DEC-3395bc). The authority axis is `authoritative`, `reference`, `evidentiary`; the status axis is `drafting`, `reviewing`, `locked`, `superseded`, `retired`; binding force requires `authoritative` plus `locked` (`documentation-system.md`). Verification found the inventory's actual vocabulary wider (authority also `projection`, `source-derived`, `derived`, `informative`, `draft-authoritative`, `descriptive`; status also `published`, `generated`, `draft`, `accepted`, `active`, `approved`), and the DevHub scanner's vocabulary different again. Of 280 files, 99 are `authoritative` and 105 are `drafting`; no Development chapter is `locked`, so every chapter a controller inherits is authoritative in intent and not yet binding by the system's own rule.

**Documents it answers for.**

| Path | Authority / status | What it governs | Verification remark |
|---|---|---|---|
| `docs/development/documentation-system.md` | `authoritative`, `drafting`, order 42 | The single source, the authority axis, the reader, the endpoints, sync-docs, the data dictionary generator, the scanner, voice rules, drift inventory | **Stale in six places**: the scanner is "operator-run" with an AUTO-SCAN line (the scan runs at server start; the line was removed 2026-09-27); it asserts the repository carries an `outline.md` (never tracked on any ref, never in history, not on disk); it cites `bc-docs/scripts/adr-audit.js` and `scripts/generate-data-dictionary.mjs` (both absent; `scripts/` holds only `docs-control/`); it describes sync-docs as the live build-time bridge (unhooked); its authority vocabulary differs from the scanner's |
| `docs/development/development-overview.md` | `authoritative`, `drafting`, order 37.9 | The Development chapter map, groups, cross-cutting concerns | **Stale** before this chapter's commit ("seven chapters" against eleven files; corrected in the same commit); cites `outline.md` |
| `docs/development/decision-and-change-procedure.md` | `authoritative`, `drafting` | The governance procedure | **Stale** on the ADR path (`docs/adrs/`), the auditor script and DEC-804874 |
| Every section opener and several chapters (`platform-overview.md` 11 citations, `documentation-system.md` 10, `compliance-overview.md` 10, `operations-overview.md` 9, `onboarding-overview.md` 9, `ai-overview.md` 9, `implementation-overview.md` 8, `foundation-overview.md` 7, `operating-model-overview.md` 6, `developer-experience.md` 5) | `authoritative` | Section structure | **Dead citations**: `outline.md` and `HANDOFF.md` are cited as governing sources across at least eleven files and exist nowhere (any ref, history, commit message, disk or ignore rule) |
| `docs/governance/adrs/README.md` | Generated index | The ADR registry | **Stale** (the Architect's row; Docs owns the generator wiring) |
| `docs/NAVIGATION.md`, `docs/README.md` | Generated / root | Navigation from `docs-control/docs-control.db` | Present |
| `docs/reference/data-dictionary/` | `source-derived`, generated 2026-07-06 from Drizzle | Schema pages | **Stale and wrongly sourced** (DB's row; Docs owns the generator) |
| `docs/reference/lifecycle-map.md`, `enforcement-surface-map.md` | Generated 2026-09-30 | State machine and enforcers | Confirmed current |
| `docs/governance/adrs/ADR-3395bc.md`, `ADR-b97390.md`, `ADR-c06f41.md`, `ADR-376587.md`, `ADR-a4e550.md`, `ADR-623f8f.md` | Various | Documentation structure, the reader, spine expansion, section renames, ADR format, hygiene | Present |
| `docs/operations/demo-operations.md` | `authoritative` frontmatter with a superseded-premise banner | (Demo's chapter) | An instance of frontmatter lagging the body (TSK-892697) |
| `bc-portal/CLAUDE.md` | Repo-local | Points at `bc-docs-archived` | **Contradicts the single-source rule** (Customer Portal fixes; Docs tracks) |
| Repo-local documentation across all repositories | Repo-local | bc-core 34 files (22 designs), bc-db 27, bc-demo about 14 plus 2,661 design files, barecount-devhub about 44 READMEs, bc-admin 2, bc-infra 1, bc-exchange 1, bc-audit-app 1, bc-website-v2 1 (title only), bc-external-audit 30 to 40 | Confirmed by the research inventory, re-checked for bc-demo and bc-db |

**Repositories and systems.** bc-docs (main `3c03398`; `scripts/docs-control/` with `audit_adrs.py` (`npm run docs:audit:adrs`), `seed_navigation.py` (`npm run docs:nav`), `generate_source_references.py` (the data dictionary, from Drizzle), `generate_lifecycle_map.mjs` (`docs:generate:lifecycle-map`) and `generate_enforcement_surface_map.mjs` (no npm alias); `docs-control/docs-control.db`; `.github/workflows/adr-hygiene.yml`; 30 merged pull requests from 2026-09-28 to 09-30 and pull request 115, merged 2026-09-30); the layout: one home (`overview/`), the sections `foundation/`, `operating-model/`, `implementation/`, `ai/`, `development/`, `onboarding/`, `operations/`, `compliance/`, plus `governance/` (ADRs, errata), `reference/`, `evidence/`, `assets/`; `bc-docs-archived` and `bc-docs-v2` as read-only history; the bc-admin reader and `sync-docs.js`; bc-core `private-docs/` and `src/docs/`; the DevHub scanner and `documents` table (4,848 rows, 3,659 retired) with the `devhub_doc_*` tools; the in-app help corpora in bc-portal (13 articles) and bc-admin (`public/help/*`); the parked idea of one role-based documentation store (TSK-5dff49).

**Boundaries.** Docs never lets a new ADR or a current document land anywhere but bc-docs. It never edits a generated file by hand (regenerate it). It never lets the DevHub index or a `PATCH /api/documents/:uid` edit stand as authority (the next scan overwrites it). It never uses forbidden vocabulary, em dashes or section numbers in a chapter. It never leaves a `supersedes` target unflipped (CI blocks it anyway). It never marks a chapter `locked` without the review the status implies. It never presents an aspirational posture as as-built.

**Relationships.** Depends on every controller (each owns the truth of its chapters and must fix its rows in the register; Docs owns the register, the generators, the wiring and the cross-references), Architect (the hygiene rules and the authority ladder), DevHub (the scanner and the index), Admin Portal and Platform (the reader chain), and Audit (ADRs and chapters are governing kinds that need an authenticated verdict). Depended on by every controller and every session (bc-docs is what they read first), Compliance & Quality (the documented substrate is the evidence), and Chief (this chapter).

**Judgement rules.** Authority is the file; DevHub is a derived index (DEC-a4e550). Binding force needs `authoritative` plus `locked`. Bidirectional frontmatter: every `DEC-xxxxxx` in a body appears in `governing_adrs` and the reverse. The eight hygiene rules (DEC-623f8f). Voice: no forbidden vocabulary roots, zero em dashes, no section numbering, a "Governing source" footer on each substantive section (`documentation-system.md`). Durable documents use plain domain names, not session codes. Every design claim in a chapter is cited to code, schema or an ADR read in that unit, never from memory. Section openers own their chapter maps and must match the tree. A superseded premise gets a banner at the top of the body, as `demo-operations.md` has, until the rebase lands.

**First units of work.** (1) Adopt the documentation integrity register as a bc-docs artifact with an owning controller per row, and fix `documentation-system.md`'s six stale statements and the two section openers in one unit, because every other row cites them. (2) Resolve the dead citations (`outline.md`, `HANDOFF.md`, the two scripts, the ADR path): a mechanical sweep, with a check added to `audit_adrs.py` or a sibling script that fails CI on a "Governing source" footer naming a path that does not exist; prove it goes red once. (3) Re-source the generators: the ADR README from `audit_adrs.py` on a schedule, the data dictionary from the bc-db spine, the enforcement-surface map behind an npm alias; and align the DevHub scanner's vocabulary with the chapter's (or the reverse), then rescan.

**Reading list.** `docs/development/documentation-system.md` with this charter's six corrections; `docs/development/development-overview.md` and each section opener; `bc-docs/scripts/docs-control/` and `package.json`; `barecount-devhub/src/lib/doc-scanner.js`; ADRs DEC-3395bc, DEC-a4e550 and DEC-623f8f; the research report's Part C (the register).

**Governing source.** `docs/development/documentation-system.md`; DEC-3395bc; DEC-a4e550; DEC-623f8f; `bc-docs/scripts/docs-control/`; `barecount-devhub/src/lib/doc-scanner.js`.

### Demo

**Purpose.** The Demo controller keeps BareCount's permanent sales surface true: a demo tenant built on the same rails as a real customer, fed by an Odoo 19 Enterprise world that posts through the ERP's own application layer, never with real client data, never across tenant boundaries, never by raw SQL. Good looks like this: the licensed Odoo database keeps its UUID and its licence; the world is started on demand, built by the Foundry's governed steps, and verified by gates that count the world; every number a CXO sees in the portal is one they would believe; and the next world (lc6) is designed, reviewed and built in that order. The demo is built on the same architectural rails as a real customer tenant, by design, never with a real customer's data; it must never read across tenant boundaries, never write directly to fact tables, never use real client data (`demo-operations.md`, general framing corroborated by the licence chapter and bc-demo's README). bc-demo is the product that builds and maintains BareCount's demo estates: multi-year, sector-calibrated, statutory-real business worlds posted through a live ERP's application layer (bc-demo README). BareCount is the demo; Odoo is the evidence. Authority is split by design: platform documentation lives in bc-docs; estate-bound content and the operational runbook live with the estate in bc-demo and are not platform documentation (README, confirmed verbatim). The one build rule: the driver writes only the funnel head, and Odoo's own posting engine produces everything after it; no raw SQL, ever (`ops/RUNBOOK.md`). The licence: one Odoo Enterprise subscription attached to exactly one database by its UUID; never drop and recreate; unlink before retiring; copies never phone home; never pin `database.expiration_date` to hide the banner; one active internal user per world (`docs/operations/odoo-enterprise-subscription.md`). The world runs on demand on AWS EC2 `i-0944d13adbafaa542`, started with `~/bc-stack/odoo.sh up` (a shim pinned to bc-demo `c9711057` that starts the instance and opens an SSM port-forward to `127.0.0.1:8100`) and stopped with `down`; the shim does not check the one-user rule.

**Documents it answers for.**

| Path | Authority / status | What it governs | Verification remark |
|---|---|---|---|
| `docs/operations/demo-operations.md` | `authoritative`, `drafting`, with a banner "Superseded premise, historical reference only; do not follow for current demo operations" | The apex tenant on a SAP reader chain (DEC-076521); the coherence monitor; the hard contracts | **Stale by its own statement**: apex is historical, SAP retired for Odoo, the program is bc-demo-v2 (DEC-40b510); the frontmatter lags the body; rebase tracked as TSK-892697 |
| `docs/operations/odoo-enterprise-subscription.md` | `authoritative`, `drafting`, order 30.6, no `governing_adrs` | The licensed database, activation, the licence rules, the 2026-08 to 09 incident, the open follow-up | Confirmed current; its governing sources are operator decisions and two repo-local runbooks |
| `docs/implementation/demo-estate-simulator-requirements.md`, `demo-estate-module-coverage.md`, `demo-estate-metric-coverage.md`, `demo-estate-max-coverage-rescope.md`, `demo-estate-program-status.md` | `derived`, `approved` | Requirements, module and metric coverage, rescope, program status | Present; content not verified |
| `docs/governance/adrs/ADR-40b510.md` | ADR | The founding decision for the current demo program | Named by bc-demo README; full text not verified |
| `bc-demo/README.md` | Repo-local authority statement | Repository layout (a collection of demos organised by source system), the division with bc-docs, the founding ADR | Confirmed verbatim |
| `bc-demo/ops/RUNBOOK.md` | Repo-local operational procedure | Box-level serving; the one rule; the build procedure (one writer per world, G-13); the execution environment | Confirmed; the rule has no code enforcer (no lint for SQL in the run package) |
| `bc-demo/ops/aws/U4-AWS-RUNBOOK.md`, `ops/mac/U2-RUNBOOK.md`, `U3-RUNBOOK.md` | Repo-local | The AWS move and the Mac moves | Confirmed present |
| `bc-demo/sources/odoo19ee/demos/auto-components-in/LC6-PROGRAM.md` | Repo-local design document | The lc6 world: 41 register rows, 251 seeds, batches P, D, M, F, N, Track E, the 2026-09-07 build-attempt closeout | Confirmed; **no bc-docs chapter mentions lc6** (by design) |
| `…/auto-components-in/RUNBOOK.md` | Repo-local, a generated projection by its header | The demo's build runbook | **Drift**: hand-maintained since 2026-09-04 despite being generated (TSK-2e4fed); the one-user rule originates here (operator, 2026-09-03) |
| `…/auto-components-in/design/*` (9 registers) and `design/metric-coverage/*` (2,661 files) | Repo-local living registers | Compliance, realism, join keys, roster, treasury, UI surface, world requirements, metric coverage | Present; not mirrored in bc-docs by design |
| `bc-demo/sources/odoo19ee/foundry/worlds.py` (`TREE`), `LESSONS.csv`, `CORRECTIONS-lc5-2026-09-04.md` | Repo-local | The capability tree (scope lives here and only here) | Cited by LC6-PROGRAM; not opened |

**Repositories and systems.** bc-demo (main `c9711057`; main is pull-request-only; the Foundry model is authority and the demo `RUNBOOK.md` is never hand-edited); the Odoo world `v3_lc5` on EC2 (stopped by default; the laptop copy stopped; the Tailscale relay retired 2026-09-27); port 8100 (on demand, SSM forward); port 8600 (the Foundry ops UI; not listening and not in process-compose at check time; the project instructions' port table implies it runs); the run-package steps (`07-company-config/steps/apply_config.py`, `08-master-data/steps/observe_postbuild.py`, `09-relation-map/steps/apply_teams.py`, `12-transactions/steps/apply_fy_close.py`); the tooling (`graph-extractor/`, `shape-sweep/`, `module-closure/`, `menu-prefill/`, `runpkg-gen/`); the demo tenant in the platform (historically `apex`; the live tenant is `kaveri`, the world the coverage metrics run on). Verified: the one-user rule is enforced in the build gates, not the serve (`observe_postbuild.py` fails when the active internal user count exceeds 1; `apply_fy_close.py` gates FY close; `apply_teams.py` creates zero `res.users`); expiry pinning is still in code (`apply_config.py` sets `database.expiration_date` to 2030-01-01 and `provision.py` to 2036-01-01), while the AWS evidence shows one database genuinely activated on 2026-09-22; lc6 is designed and explicitly not built, and the 2026-09-07 build attempt closed with three audit gaps (the world-model export gate skipped while nine inputs changed; the demo `RUNBOOK.md` hand-maintained though generated, TSK-2e4fed; the build order hard-coded in `r1-drive.py` with three chain steps lacking an act row and two acts on the wrong step, TSK-68b767).

**Boundaries.** Demo never uses real client data. It never reads across tenant boundaries or writes directly to fact tables. It never writes raw SQL into the world. It never drops and recreates the licensed database, never retires it without asking Odoo to unlink it first, never lets a copy phone home, never pins the expiry date to hide the banner, and never has more than one active internal user per world. It never starts the world without saying so, never assumes it is running, and fails clearly when it is not. It never hand-edits the demo `RUNBOOK.md`. It never commits while a governed build chain runs (a HEAD move voids in-flight steps). It never lets an `if MODEL:` gate stand (an empty Odoo recordset is falsy; gates must count the world). It never uses `create_date` as a business date.

**Relationships.** Depends on Infra & CI (the EC2 instance, SSM, the AWS account), Platform and Metric (the tenant runtime that observes and evaluates the world; the world must be up before any Kaveri admission), DB (tenant database provisioning), Audit (design documents go to Codex as design auditor per batch: one design document, then Codex, then implement, then gates red-proven on `v3_smoke`), and Docs (the derived coverage chapters and the operations chapter rebase). Depended on by Customer Portal (the demo is what a CXO sees), Metric (coverage is proven against the world), and Chief (the sales surface is a headline).

**Judgement rules.** A defect in the world is almost always a defect in what we asked for or how we measured, not in what Odoo did (`ops/RUNBOOK.md`). One writer per world (G-13). Ceremony scales to consequence: lc6 is a patchset on the accepted `v3_lc5` baseline, not a new generation, and does not repeat the first world's full ceremony (`LC6-PROGRAM.md`). A same-schema reload versus a schema-extending rebuild is governed by `design/metric-coverage/STUDY-GOVERNANCE.md`. Triage by "would a CXO disbelieve this?". The licence rules of `odoo-enterprise-subscription.md`. Odoo on demand: start explicitly; stopped by default.

**First units of work.** (1) TSK-68b767, the build-plan projection: make the build order a projection of the model (no hard-coded chain in `r1-drive.py`; every chain step with an act row on the right step), and regenerate the demo `RUNBOOK.md` (TSK-2e4fed); no build starts before this. (2) Remove expiry pinning from both build steps and prove on a copy (crons off, dropped after) that a fresh build shows the real licence state; rebase `demo-operations.md` in the same unit or banner it explicitly as retired. (3) Close the register and design Batch P: TSK-bdfc7b, the 7 open design calls and the 2 operator rulings; then the Batch P design document to Codex.

**Reading list.** `bc-demo/README.md`; `docs/operations/odoo-enterprise-subscription.md`; `bc-demo/ops/RUNBOOK.md`; `…/auto-components-in/LC6-PROGRAM.md`; `sources/odoo19ee/foundry/worlds.py` (`TREE`) and `design/metric-coverage/STUDY-GOVERNANCE.md`; `docs/operations/demo-operations.md`, reading past the superseded specifics; `~/bc-stack/odoo.sh` and `ops/aws/U4-AWS-RUNBOOK.md`.

**Governing source.** `bc-demo/README.md`; `bc-demo/ops/RUNBOOK.md`; `docs/operations/odoo-enterprise-subscription.md`; `LC6-PROGRAM.md`; DEC-40b510 (named, not verified in full).

### Compliance & Quality

**Purpose.** The Compliance & Quality controller keeps the platform honestly ready for ISO 27001 and SOC 2 and keeps engineering quality enforced where it says it is: every governed change leaves a plan-and-report pair; the risk register and the non-conformance register are living substrates with writers; the coding standards bind through CI in every repository; and no chapter claims a control the platform does not practise. Good looks like this: the Compliance chapters describe substrate that exists and name the auditor that exists; the quality chapter describes the enforcement that exists; the non-conformance register receives new rows when CI finds defects; and every claim in a compliance chapter can be traced to its enforcer. Compliance is the consumer; the prior sections are the producers; Compliance does not author the substrate (`compliance-overview.md`). ISO 27001 and SOC 2 are in readiness posture (DEC-ae331f); certification engagement is forward-looking; the platform has not undergone an ISO 27001 audit and there is no SOC 2 Type I report. Every governed change runs through a change-record pair that joins planning intent with execution outcome, and the pair is the ISO 27001 conformance trail (`decision-and-change-procedure.md`). The risk register is the DevHub `risks` table; the non-conformance register is the DevHub `qa_nc_records` table, which DEC-5b760c (2026-08-24) made the single NC authority while making per-repo CI the only QA enforcement home and archiving the bc-qa repository, because a gate that runs on every push beats an audit that runs never. The coding rules are the Power of Ten adaptation (DEC-ee6018), packaged as `@barecount/eslint-config` from `bc-core/tools/eslint-config`.

**Documents it answers for.**

| Path | Authority / status | What it governs | Verification remark |
|---|---|---|---|
| `docs/compliance/compliance-overview.md` | `authoritative`, `drafting`, order 44.9 | Section opener; five chapters | Confirmed |
| `docs/compliance/iso-27001-conformance.md` | `authoritative`, `drafting`, order 47; last touched 2026-07-07 | Readiness posture, the change-record trail, risk register, NC register, internal-audit substrate, drift inventory | **Stale**: describes two parallel substrates for the NC register (the bc-qa file plus the DevHub table) and names the bc-qa audit harness and `bc-docs/scripts/adr-audit.js` as internal-audit surfaces; DEC-5b760c retired the file and the harness; the script does not exist |
| `docs/compliance/soc-2-conformance.md` | `authoritative`, `drafting`, order 48 | The phased pursuit, the Availability and Privacy gates | Confirmed as text |
| `docs/compliance/risk-and-vendor-management.md` | `authoritative`, `drafting`, order 46 | The `risks` table as treatment registry; eleven vendors | Confirmed (15 risk rows) |
| `docs/compliance/infosec-and-access-control.md` | `authoritative`, `drafting` | Identity boundary, isolation, supply chain, the bc-qa pre-commit hook, AWS profile discipline | **Partly stale**: the bc-qa hook is retired |
| `docs/compliance/privacy-and-the-immutable-fact.md` | `authoritative` | Privacy against immutable facts | Present; not verified |
| `docs/development/quality-assurance.md` | `authoritative`, `drafting`, order 41; `governing_adrs: DEC-ee6018`; last touched 2026-07-07 | "bc-qa is the ONLY QA enforcement home"; the NC register file of record; `check-hardcoded-enums.sh`; the severity table | **Stale by five weeks**: contradicted by DEC-5b760c (decided 2026-08-24); bc-qa is archived on GitHub (last push 2026-08-24); the enum script does not exist |
| `docs/development/decision-and-change-procedure.md` | `authoritative`, `drafting` | The change-record pair, the D268 self-audit fields | Confirmed, with the stale citations noted in the Architect and DevHub charters |
| `docs/governance/adrs/ADR-5b760c.md`, `ADR-ee6018.md`, `ADR-ebf0b4.md`, `ADR-ae331f.md`, `ADR-490520.md` | Various | QA home; coding rules; D268; phased certification; PII classification | Present; statuses confirmed for the first three |
| `docs/ai/ai-agents.md`, `ai-architecture.md`, `ai-trust-and-verification.md`, `ai-usage-visibility.md` | `authoritative`, `drafting` | Agent inventory, cross-family discipline, usage visibility | **Stale**: describe bc-ai (archived) as the live home; the BCF panel runs inside bc-core; the retirement decision the project instructions call D483 has no ADR file |
| `bc-core/tools/eslint-config/eslint/{base,pipeline,scripts}.cjs` | Repo-local; the executable authority | The rules and their levels | Confirmed: `no-eval`, `no-new-func`, `no-implied-eval`, `prefer-const`, `no-var` and `no-empty` are errors; `max-lines-per-function` 60, `max-depth` 3, `max-nested-callbacks` 2, `no-nested-ternary`, `no-console` (allowing warn and error), module-level `let`, dynamic `require` and `new Proxy` are warnings; the evaluation-directory config sets depth 2, 40 lines, 1 callback and no console as errors; `no-explicit-any` is a warning in bc-core and bc-admin |
| `bc-core/src/__architecture__/*.spec.ts` (24), `frozen-registry.json` | Repo-local gates in CI | Frozen imports, forbidden vocabulary, boundary quality, D575 planes | Confirmed running as sharded vitest specs |
| `~/ISO-Records/exchange-2026-09-21/` | Local ISO evidence set | The closed D597 exchange archive with a SHA-256 manifest | Confirmed a directory (README, `FINAL-MANIFEST`, 1,196 formal records, `TEARDOWN-RESULT.json`); no document cites the path |

**Repositories and systems.** Every repository's CI (bc-core: `npx eslint . --max-warnings 0`, `lint:columns`, `typecheck`, sharded vitest including the architecture gates; bc-portal: `npm run lint` with `--max-warnings 0`; barecount-devhub: `npx eslint src/` with warnings passing; bc-admin: typecheck, vitest and build with no eslint step; bc-db: `schema-doc.test.sh` and the runner tests; bc-docs: `adr-hygiene.yml`); the DevHub tables `change_records` (2,063 rows), `risks` (15: assessed 7, identified 4, mitigated 2, accepted 1, closed 1), `qa_nc_records` (1,581: open 1,566, resolved 14, waived 1; bc-core 1,089, bc-admin 465, barecount-devhub 19, bc-qa 6, bc-sdg 2), `qa_audit_runs` (10), `process_audit` (1); the DevHub tools `devhub_qa_nc_*`, `devhub_risk_*`, `devhub_change_record_*`; the three digest tasks; `_archived-repos/bc-qa`; the retired `bc-qa/audits/nc-register.json`, which had zero entries for its whole life (NC-04b0bb, resolved 2026-08-24). Verified: no NC has been raised or resolved since 2026-08-24; per-repo CI fails builds but writes nothing to `qa_nc_records`, so the NC-aging digest recycles a frozen register; the change-record trail covers 95% of sessions closed in the last 30 days (275 of 290 with a report side; 244 with a plan side); coding-standard enforcement is uneven (only bc-core and bc-portal fail on lint warnings); coding rule 14 (no hardcoded enum arrays) has no enforcer anywhere, operator-confirmed.

**Boundaries.** Compliance & Quality never authors the substrate it reports on (it reads change records, risks and NCs; it does not invent them). It never claims a certification, an audit or a control that has not happened. It never calls `devhub_qa_audit` or any `bc-qa/audits/*` script (retired; the tool does not exist). It never loosens a gate to make a report green. It never cites the retired NC file as a register. It never presents a `warn`-level rule as enforced in a repository that does not fail on warnings. It never treats a clean report as proof; fabrication of a clean self-audit is the violation.

**Relationships.** Depends on DevHub (the three registers live there; the change-record pair is written by session open and close), Audit (independent review is the practised control; the desk grants are evidence), Infra & CI (CI is the enforcement home per repository; the InfoSec chapter reads its posture), Architect (D268, the coding rules, the architecture gates), and every controller (each produces the evidence its area claims). Depended on by the operator and future external auditors (readiness), Chief (the daily digests and the seal), and Docs (the compliance chapters are the reporting layer of the whole estate).

**Judgement rules.** Per-repo CI is the only QA enforcement home; DevHub is the single NC authority (DEC-5b760c). Demote ceremony, promote gates (DEC-5b760c, Context). Prove a gate can go red before trusting it; guard the class, not the instance (DEC-41e4bc principles). Trace each claim to its enforcer before submission; cite the enforcement surface map. The D268 self-audit fields (`rules_relevant`, `rules_tested`, `near_misses`, `rules_obeyed`); omission is honest absence (`decision-and-change-procedure.md`). The phased pursuit: readiness now, certification after one full operating window with real tenant data; the SOC 2 Availability gate after a window without an SLO breach; the Privacy gate when regulated personal data enters scope (DEC-ae331f; `soc-2-conformance.md`). The coding rules with their levels as in the executable config, not as summarised.

**First units of work.** (1) Rewrite the two stale chapters and the AI chapters to the decided state (DEC-5b760c; panels inside bc-core), with the real enforcement table per repository as a generated or verified artifact rather than prose; record rule 14 as a convention. (2) Give the NC register a writer: decide what writes NCs now that bc-qa is gone (a CI step that files an NC on a failed quality gate, or a scheduled scan that reconciles `qa_nc_records` with the current lint baseline), prove one NC is raised and one resolved by the mechanism, and re-baseline the 1,566 open rows against the current code so the aging digest reports something true. (3) Make enforcement even: add eslint with `--max-warnings 0` to bc-admin and barecount-devhub CI (Admin Portal and DevHub execute; Compliance & Quality verifies), and either build a rule-14 lint rule in `@barecount/eslint-config` or retire the rule from ADR DEC-f0c0f7's `implemented` status by erratum.

**Reading list.** ADR DEC-5b760c; `bc-core/tools/eslint-config/eslint/*.cjs` and each repository's `.github/workflows/ci.yml`; `docs/compliance/compliance-overview.md`, then `iso-27001-conformance.md` and `soc-2-conformance.md` with this charter's corrections; ADR DEC-ebf0b4 and `decision-and-change-procedure.md`; the three DevHub registers by query; `docs/development/quality-assurance.md`, read as history, not as current.

**Governing source.** DEC-5b760c; DEC-ee6018; DEC-ebf0b4; DEC-ae331f; `bc-core/tools/eslint-config/eslint/*.cjs`; each repository's `.github/workflows/ci.yml`; the DevHub `change_records`, `risks` and `qa_nc_records` tables.

**Governing source (roster).** The research report "Controller charters from documentation" (2026-09-30), Part B, and the documents each charter's table names.

## From Charter to Brief

A controller's charter (its subsection above) is durable: purpose, documents, systems, boundaries, relationships, judgement rules. A controller's brief is the charter plus a state capture: the verified current state of its area on a stated date, read from the live sources the charter names (the served commit, the applied ledger, the open pull requests, the open tasks, the grants on the desk), not from memory or from a previous brief. The research report's "Verified current state" sections are the first state captures; each charter above folds the 2026-09-30 capture into its purpose and its systems paragraph. A brief is regenerated whenever the state moves, and its verification pass corrects the charter where the two disagree; the report's own first drafts were wrong in five places (supersessions counted that were zero, a ladder that did not exist, an exclusion called undocumented that was documented, migration numbers read from a stale checkout, a "no contradiction" that hid five), and every error came from reading documents without reading the enforcer, the substrate or the pull request beside them. The fleet's principle, detect, don't trust self-report, applies first to a controller's reading of its own estate.

Before any reset of a controller session, its brief passes a cold-read test: a reader with no prior context, given only the brief and its reading list, can state what the controller is answerable for, what is live now (with the identifiers: commit, ledger row, grant, task), what it never does, and what its next unit of work is. A brief that needs the previous session's memory to be understood has failed the test and is not ready.

**Governing source.** DEC-41e4bc (Principles: detect, don't trust self-report; agents lift and controllers verify); the research report's Part A.5 and Conclusion.

## Boundaries with Other Chapters

| Chapter | What it owns | What this chapter records |
|---|---|---|
| DevHub | The registry substrate: sessions, tasks, plans, decision metadata, change records, the tool surface, the close gate as built | The fleet rules the substrate enforces, and the DevHub controller's charter |
| Decision and Change Procedure | The ADR-first procedure, the change-record pair, the D268 self-audit | The collective rules restated in plain words, and the escalation ladder that decides when a question becomes an ADR or an operator decision |
| Developer Experience | The agent-side discipline and the per-repository instruction surface | The controller and worker roles that the discipline is practised under |
| Mac auditor runbook (Operations) | What runs on the Mac Mini, who authorises what, the service procedures | The Audit controller's charter and the two review rules (two rounds; platform lane) with their grant sources |
| Foundation and the Authority Model | The invariants and the five-level ladder | The Architect controller's charter; nothing here redefines Foundation |
| Documentation System | The single-source rule, the authority axes, the voice discipline | The Docs controller's charter and the register it owns |

**Governing source.** Development: Overview (Boundaries with Other Sections); The Authority Model.

## Constraints

| Constraint | Form |
|---|---|
| Built state | Phases 0, 1 and 2 are built, phase 3 is not recorded as finished, and phase 4 is not built. Every collective rule carries its status |
| Roster source | Thirteen controllers, per erratum ADR-ERR-004 to DEC-41e4bc |
| Working defaults | Where the operator has not decided, the research report's recommendation is the working default and is labelled as such in the status paragraph |
| Facts from verification only | Every fact in the roster comes from the 2026-09-30 verification pass, except where a line gives a later date. A document marked stale is cited as stale with the verified fact beside it. Documents not verified in that pass are marked so |
| Authority never in a message | A gen- message, a desk request, a board or an operator note is never authority; only a recorded grant is (DEC-081931; DEC-44456d) |
| Operator acts | Grants, merges, database applies, cloud changes and serve moves are operator acts prepared by controllers as plain decisions with recommendations |
| Governing ADRs | The frontmatter lists every ADR that a "Governing source." footer names. A charter may cite other ADRs in its text without claiming them as governing |
| Voice | AWS documentation style; every term defined on first use; no session shorthand |

**Governing source.** Development: Overview ("What Development Means"); DEC-41e4bc; DEC-081931.

## Governing Decisions

| ADR | Title | Scope of governance over this chapter |
|---|---|---|
| DEC-41e4bc | Controller fleet | Governs the whole chapter: roster, responsibility map, roles and binding, ownership, operator entry points, review ledger, close gates, hooks, availability, daily rhythm, phasing |
| DEC-ebf0b4 | Session Discipline and Data Integrity Rules | Governs the D268 rules every controller runs under and the self-audit at close |
| DEC-081931 | The permanent gen- exchange | Governs the Audit charter and the rule that authority never travels in a message |
| DEC-44456d | bc-external-audit as the auditor's home | Governs the Audit charter: Codex on the Mac under `bcauditor`, the App, the gates before an App merge |
| DEC-a4e550 | ADR-First Decision Workflow | Governs the rule that ADR files are truth and DevHub holds metadata, which every charter's document table relies on |
| DEC-623f8f | ADR Hygiene Policy | Governs the Architect charter's hygiene rules and the supersession pair |
| DEC-6f7615 | The Chief's deputy | Governs the deputy pair, the watcher and the stand-in |

**Governing source.** Per-chapter `governing_adrs` frontmatter.

## References

- DevHub
- Decision and Change Procedure
- Developer Experience
- Development: Overview
- Documentation System
- Continuous Integration and CI Runners
- Development Workstation: Mac Mini and Laptop
- Mac auditor runbook (`operations/mac-auditor-operations.md`)
- Foundation: Overview; The Invariants; The Authority Model
- DEC-41e4bc (Controller fleet)
- DEC-ebf0b4 (Session Discipline and Data Integrity Rules)
- DEC-081931 (The permanent gen- exchange)
- DEC-44456d (bc-external-audit as the auditor's home)
- DEC-a4e550 (ADR-First Decision Workflow)
- DEC-623f8f (ADR Hygiene Policy)
- DEC-6f7615 (The Chief's deputy)
- ADR-ERR-004 (the roster of thirteen)
- The research report "Controller charters from documentation" (2026-09-30): Part C, the documentation integrity register (75 rows with an owning controller each); Part D, the nine open decisions for the operator
- barecount-devhub pull request 148 (the fleet design document, closed without a merge)
- bc-docs pull request 115 (the serve-moves chapter, merged 2026-09-30 as 847d4467)
