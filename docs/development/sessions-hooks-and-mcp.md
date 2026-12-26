---
id: sessions-hooks-and-mcp
order: 38.8
title: "Sessions, Hooks and MCP Tooling"
status: drafting
authority: authoritative
depends_on: [devhub, the-controller-operating-model, decision-and-change-procedure, backend-services]
governing_sources:
  - DevHub
  - The Controller Operating Model
  - Decision and Change Procedure
  - Backend Services
governing_adrs:
  - DEC-41e4bc
  - DEC-ebf0b4
  - DEC-98871b
  - DEC-79b62f
  - DEC-47c3fb
  - DEC-e8c6ed
  - DEC-081931
  - DEC-d6f6e1
  - DEC-1918d0
errata_referenced: []
v2_sources: []
diagrams: []
---

# Sessions, Hooks and MCP Tooling

This chapter covers a session in DevHub: how it opens, what its plan must hold, and what its close checks. It then covers the hooks on the Mac and the two Model Context Protocol (MCP) servers.

## Scope

DevHub runs on its AWS box as `devhub.service`, bound to `127.0.0.1:4000`. The Mac reaches it at the same local address through a port forward. The MCP server, the hooks and the memory folder stay on the Mac.

| Subject | Owned by |
|---|---|
| Product shape, database and registries of DevHub | DevHub |
| Controller roster, task transfers and messages | The Controller Operating Model |
| Decisions and the change pair | Decision and Change Procedure |
| Sessions, gates, hooks and MCP servers | This chapter |

**Governing source.** DEC-41e4bc, DEC-d6f6e1, DevHub.

## Session lifecycle

A session is one governed unit of work with a `SES-xxxxxx` uid. It has a role: `controller` or `worker`.

| Step | MCP tool | What DevHub does |
|---|---|---|
| Boot | `devhub_session_boot` | Shows the state of DevHub and any orphaned session |
| Open | `devhub_session_open` | Requires `role_code` and `controller_code`, and returns the uid |
| Plan | `devhub_session_save_plan` | Checks the plan gates, then saves the plan |
| Checkpoint | `devhub_session_checkpoint` | Records progress and checks that the bound task is workable |
| Re-bind | `devhub_session_rebind` | Attaches a new Claude session to the open unit |
| Close | `devhub_session_close` | Runs every close gate, then records the report |

Three rules govern opening:

- One controller has at most one open controller session.
- A worker opens only while its controller has an open controller session, or while the controller is `dormant`.
- A worker binds only an open task that its own controller owns.

The older way to close, a `PATCH` with summary fields, answers HTTP `410`. Only the gated close ends a session.

### Re-binding after a clear or restart

A `/clear` or an app restart gives Claude a new session id, while the DevHub unit stays open. Do not open a second unit.

1. Call `devhub_session_rebind` with the unit's uid.
2. Give the new `claude_session_id`.
3. Give `occasion_code` as `clear` or `other`.

DevHub adds one `session_rebind` event and edits nothing. Later memory writes attach to the unit from that moment. DevHub refuses a closed unit and a unit opened with no Claude id. It also refuses an id that this unit or another open unit already used.

**Governing source.** DEC-41e4bc, DEC-ebf0b4, DevHub.

## Plan gates

Save the plan before any edit. It is the recovery record after a crash. DevHub checks every gate before it writes.

| Gate | Input | Rule |
|---|---|---|
| Task | `task_uid` when the session has none | One open task per session |
| Chapters | `chapters_consulted` or `chapters_none_reason` | Paths exist at `bc-docs` `origin/main`, or the reason holds at least 20 characters |
| Rules | `rules_touched` (`RUL-e8a974`) | A list of `RUL-xxxxxx` uids, or `[]`. Rule codes are refused |
| Foundation | `foundation_fifth_answer` or `foundation_exempt_reason` (`RUL-93d941`) | Exactly one of them, at least 20 characters |
| Reuse | `reuse_search` | A warning when missing. Required when the task carries the tag `batch-d` |
| Program | `program` when the task is unsorted | The task must then be workable (`RUL-34d999`) |

If DevHub cannot read `bc-docs` `origin/main`, a plan that lists chapters is refused.

**Governing source.** DEC-41e4bc, DEC-79b62f, DEC-47c3fb.

## The gated close

`devhub_session_close` carries the summary, the report and the self-audit in one call. DevHub gathers the evidence first, then judges every gate. A refusal answers HTTP `409` and names every failure together. When all gates pass, one transaction records the report, the commits, the memory snapshot and the end of the session.

| Gate | What refuses the close |
|---|---|
| Report | A missing report field, or a claimed commit without the session's `Session:` line |
| Collision | A commit already recorded under another session |
| Deliverables | A durable changed file that is not registered, or that has no accepting verdict |
| Exchange threads | An open `gen-` thread that `next` does not name |
| Required checks | A failed required check on the last push of a branch, unless `next` names it as `repo:check` (`RUL-a75fde`) |
| Self-audit | An unknown key, or an override under 40 characters |
| Role | No bound task, a controller without a self-audit, or a worker without summary, state and next |
| Chapters | The same check as in the plan |
| Chain status | A `blocked` verdict that the session caused (`RUL-9c3716`) |
| Memory | A memory copy that does not match the Mac, or an unattributed change (`RUL-ab8110`) |
| Owed work | A controller's open task that carries a due time |
| Messages | A controller's delivered message without an acknowledgement |

The report needs `summary_text`, `files_changed`, `commits`, `verification`, `decisions_made`, `risks_identified`, `followup_tasks`, `incidents` and `rollback_path`.

Four behaviors matter in practice:

- **Only pushed commits are visible.** The box reads its own clones. A required clone that is missing or cannot be fetched refuses the close.
- **The commit hook is not installed on the box.** The close skips that one check and records a named warning.
- **`defer_unsatisfied` is narrow.** It covers a registered deliverable that still waits for a verdict. An unregistered file still refuses. The deferral is recorded in the report, is not a verdict, and creates no task.
- **Chain blocks are attributed.** A block caused by another session, or by the nightly run, does not count. A block with no known cause does.

### Overrides

Only three overrides exist. Each needs at least 40 characters and is recorded verbatim. Each creates one `planned` task when it is used. An override records a violation. It does not make the behavior correct.

| Override | Used when | Task owner |
|---|---|---|
| `chain_status_override` in `self_audit_json` | Chain blocks remain, or the chain read refuses | The closing controller |
| `foundation_gate_override` in `self_audit_json` | Whenever it is given | `architect` |
| `threads_override_text` | Unnamed threads remain, or the thread tool is absent or fails | `chief` |

**Governing source.** DEC-41e4bc, DEC-98871b, DEC-79b62f, DEC-e8c6ed, DEC-081931.

## Change records

DevHub keeps one `CHG-xxxxxx` change record per session or task. It is the ISO 27001 pair of plan and report.

| Side | Written by | When |
|---|---|---|
| Plan | `devhub_session_save_plan` | The plan save writes the gate answers. A second call adds the objective and approach |
| Report | `devhub_session_close` | Inside the close transaction, with the self-audit, overrides and programs |

If the second plan call fails, the tool prints only a warning, and the record lacks the objective. Read the tool's answer and save the plan again. A direct write through `devhub_change_record_save` passes the same plan guards. Each write is logged in the activity log.

**Governing source.** DEC-98871b, DEC-79b62f, Decision and Change Procedure.

## Program rules on tasks, plans and commits

Every new task names its program. The value takes one of three forms:

- `PRG-nn/Mx.y` names a milestone.
- `PRG-nn` is allowed when exactly one milestone of that program is in progress.
- `outside: <kind>: <reason>` names work outside the programs. The kinds are `fix`, `upkeep`, `request` and `later`.

| Rule | Applies to | Effect |
|---|---|---|
| `R11` | A new task | Refused without `program` |
| `R12` | A move to `wip` | Refused while the task is unsorted |
| `R13` | A plan save | Refused on an unsorted task without `program` |
| `R14` | A program save | Refuses numbers given by the caller, because DevHub assigns them |
| `R18` | A task under a milestone | Refuses `wip` under an outline milestone, and open tasks under a closed one |
| `R19` | An `outside:` value | Refuses an unknown kind, or a reason under 10 characters |
| `R20` (`RUL-34d999`) | Plans, checkpoints and commits | The task must be workable |

A program task is workable while it is `wip` and its milestone is in progress in an active program. An outside task is workable while it is open, except for the kind `later`. Sort an old task with `devhub_task_program`, which takes up to 50 tasks in one all-or-nothing call.

### What a commit message must hold

```text
Session: SES-xxxxxx
Task: TSK-xxxxxx / TSK-yyyyyy
```

The global `commit-msg` hook checks both lines:

1. The session is open and has a saved plan (`RUL-414788`, `RUL-2ad76f`).
2. In a repository of the `selenite-git-admin` account, each named task is workable.

A clean automatic merge of two parents needs no `Task:` line. The hook refuses when DevHub answers with an error or an unreadable body. When DevHub cannot be reached, the hook accepts only a session that it proved before. It records each such case in `~/bc-stack/state/commit-incidents.jsonl`.

The code also holds a commit-work reservation tied to milestone anchors. It is switched off: `ANCHOR_REQUIRED` is `false` in `src/lib/program-anchor.js`, read on 2026-12-26.

**Governing source.** DEC-41e4bc, DEC-ebf0b4.

## The DevHub MCP server

`barecount-devhub/.mcp.json` registers one server, `barecount-devhub`. It starts on the Mac through `scripts/mcp-server-launch.zsh` and calls DevHub over HTTP. Claude must be opened at the repository root, because the server does not start from a subdirectory.

The launcher takes these steps:

1. It exits with code `127` when `node` is not on the `PATH`.
2. It keeps `BC_DEV_SECRETS_PROFILE` when the variable is already set.
3. Otherwise it reads the name with `ops/secrets-identity/reader.mjs` from the `bc-infra` checkout.
4. It starts `src/mcp-server.js`.

The reader has 3 seconds. If it fails, the server still starts without the variable. Tools that need a secret then fail before any AWS call.

| Behavior | Detail |
|---|---|
| Unknown fields | Refused by the tool schema before the handler runs (`RUL-85295a`) |
| Stopped tools | Tools listed in `src/lib/stopped-tools.js` are not offered |
| Time limits | 30 seconds for a normal call, 120 for a close, 300 for the pull-request landing scan |

### The write gate

DevHub leaves reads open and checks every write. An unauthenticated write answers HTTP `401`. An unknown field answers HTTP `400` and names the field (`RUL-85295a`).

| Caller | Credential |
|---|---|
| Tools and scripts | The `x-devhub-token` header, read from `~/.config/devhub/write-token` |
| A browser | A cookie from one pairing at `/auth/pair`, accepted only from the same origin |

The token file must have mode `0600`. The server creates a missing token at its first start. It refuses to start when others can read the file. Never copy the token into a script, a chat or a repository.

**Governing source.** DEC-d6f6e1, DEC-41e4bc, DevHub.

## The PostgreSQL MCP server

`bc-pg-mcp` gives sessions read access to PostgreSQL. It is read-only by default, in its own private repository. Backend Services documents its seven tools and its three-layer guard, so this chapter does not repeat them.

- It is not registered in `barecount-devhub/.mcp.json`. No file in `barecount-devhub` or `bc-infra` declares its registration on the Mac.
- `close-repos.json` lists it under `checks_only`. Its required checks can refuse a close, but its clone is not required.
- Use it for reads. A schema change goes through a `bc-db` migration, and a data change goes through a governed route.

**Governing source.** DEC-1918d0, Backend Services.

## Hooks on the Mac

The hooks are installed from committed `origin/main` bytes by `scripts/host/install-user-hooks.sh`. The script is a dry run by default. Each installation is the operator's act, and each has a rollback option. Never edit an installed copy.

| Hook | Runs on | Effect |
|---|---|---|
| `commit-msg-check.js` | Every git commit | Checks the `Session:` and `Task:` lines |
| `session-start-reminder.js` | Session start, resume, clear and compaction | Prints reminders, waiting messages and active programs |
| `blueprint-inject.js` | Each prompt | Prints the pinned blueprint of the active program, for pinned controllers |
| `memory-write-hook.js` | `Write`, `Edit` and `Bash` | Sends memory changes to DevHub, and never blocks |
| `devhub-stop-hook.js` | End of a turn | Stops the turn while work is owed |
| `refuse-shared-checkout-switch.js` | `Bash` | Refuses a branch switch in a shared or serve checkout (`RUL-1526a8`) |
| `refuse-blanket-git-add.js` | `Bash` | Refuses `git add` of everything, and `git commit -a` (`RUL-a30144`) |
| `refuse-pattern-kill.js` | `Bash` | Refuses `pkill`, `killall` and stack-wide stops (`RUL-e4d37c`) |

**The stop hook** blocks for an unacknowledged message, for owed work that is due, and for a `wip` task with no checkpoint in 25 minutes. An explicit wait clears the quiet-task case. That wait is an owed task or an open outgoing message with a due time in the future. The hook lets the turn end when DevHub cannot be reached.

**The three refusing hooks** read the shell command only. They do not look inside a script that the command starts. Input that they cannot read passes. To restart one service, use `servers.sh restart <name>`, which is allowed.

**Governing source.** DEC-41e4bc, DEC-ebf0b4.

## Memory copy and attribution

Claude's memory folder stays on the Mac. DevHub keeps an append-only copy of it, so that every memory change belongs to a session (`RUL-ab8110`).

- **A `Write` or `Edit`** sends the file's hash and content, up to 2 MiB.
- **A `Bash` command** is captured only when it uses `rm`, `unlink` or `mv` on a memory path. Any other shell write appears later as an unattributed change. Change memory only with `Write` and `Edit`.
- **When DevHub cannot be reached,** the hook logs the change in `~/bc-stack/state/memory-writes.jsonl`.

DevHub attaches a write to the one session bound to that Claude id at that time. A write that matches no session, or more than one, becomes an unattributed change. An open one refuses every session close. The Chief attributes it from an open controller session, with a reason of at least 10 characters.

### Repairing the copy

Run the sync on the Mac, from the `barecount-devhub` root. Without `--apply` it only reports.

```bash
node scripts/claude-hooks/memory-sync.js
node scripts/claude-hooks/memory-sync.js --apply
```

The sync marks the copy as not ready, replays the outage log, and uploads the differences. It marks the copy as finished only when both inventories match. A memory file over 2 MiB cannot be copied, so the sync stays incomplete and closes stay refused until the file is smaller.

**Governing source.** DEC-41e4bc, DEC-ebf0b4.

## Constraints and failure modes

| Condition | Effect | Recovery |
|---|---|---|
| The port forward or DevHub is down | MCP tools fail. The commit hook accepts only proved sessions | Restore the launch agent `com.barecount.devhub-box-forward`, then run the memory sync |
| The memory copy does not match | The close refuses and names both hashes | Run the memory sync with `--apply`, then close again |
| An unattributed memory change is open | Every close refuses | The Chief attributes the change |
| The thread tool is absent or fails | The close refuses | Repair the tool, or use `threads_override_text` |
| The thread tool passes 15 seconds | The close continues with a warning | Check the open threads by hand |
| `bc-core` cannot be reached at close | The close continues with a warning | Check chain status when `bc-core` returns |
| `bc-core` answers HTTP `400` or an unreadable list | The close refuses | Correct the request, or use `chain_status_override` |
| The launcher logs a reader failure | The server runs without a secrets identity | Repair the reader, then reconnect the server with `/mcp` |
| A client has no valid write token | Writes answer HTTP `401` | The operator restores the token file |
| `anchor unavailable` is printed at a prompt | The blueprint could not be read | Re-bind the unit when the Claude id has changed |

The setting `DEVHUB_CHAIN_UNREACHABLE=refuse` turns the warning for an unreachable `bc-core` into a refusal. It is optional on the box and not set by default.

**Governing source.** DEC-41e4bc, DEC-d6f6e1, DEC-e8c6ed.
