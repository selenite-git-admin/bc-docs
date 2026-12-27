---
id: serve-moves-and-live-windows
order: 33.7
title: "Live Operations"
status: drafting
authority: authoritative
depends_on: [the-invariants, upgrade-and-migration, dev-workstation-mac-mini, decision-and-change-procedure]
governing_sources:
  - The Invariants (Invariant III, Invariant VI)
  - The Definition of Operations
  - bc-infra ops commands and manifests
  - bc-db governed migration runner and window kit
  - barecount-devhub dev-release and governed-act kits
governing_adrs:
  - DEC-4c1396 (bc-db is the sole platform schema authoring and apply path)
  - DEC-164830 (DB Change Protocol: explicit approval for every schema change)
  - DEC-44456d (the auditor on the Mac; grants recorded in bc-exchange)
  - DEC-081931 (the permanent gen- exchange)
  - DEC-69bde7 (the rulebook)
errata_referenced: []
v2_sources: []
diagrams: []
---

# Live Operations

This chapter tells operators and sessions how to change, protect and watch the live BareCount platform in `dev`.

## What Live Operations Covers

This section defines the environment words, where each service runs, and who authorizes a live act.

`bc-infra/ops/environments/environments.json` declares `dev`, `stg` and `prod`. Only `dev` exists. `stg` and `prod` are not built.

**Live** is not an environment. It is the served platform inside one: the services on their fixed ports and the databases they use. A **disposable copy** is a restored copy of the databases on other ports, made for one check and then destroyed.

| Service | Address | Where it runs |
|---|---|---|
| `bc-core` | `127.0.0.1:3100` | Mac Mini, under `process-compose` |
| `bc-admin` | `127.0.0.1:3010` | Mac Mini, under `process-compose` |
| `bc-portal` | `127.0.0.1:3000` | Mac Mini, under `process-compose` |
| PostgreSQL | `127.0.0.1:5435` | Mac Mini, in Docker |
| Redis | `127.0.0.1:6379` | Mac Mini, in Docker |
| DevHub | `127.0.0.1:4000` | AWS box, reached through `com.barecount.devhub-box-forward` |

**A live act needs a recorded grant.** The operator records it in `bc-exchange` with a phone code. A request, a merge or an auditor clearance is never that authority.

| Live act | Authority it needs |
|---|---|
| Serve move of `bc-core` | Its own grant, or the standing dev-release grant, plus an auditor clearance |
| Serve move of `bc-admin` | The standing dev-release grant and an auditor clearance |
| Migration apply or its return | An apply grant for that window |
| Governed runbook | Its own grant that names the runbook hash |
| Drop of a database | Its own single-use grant |
| Change to a launch agent | Its own grant, carried out by the operator |
| Backup take or restore proof | Standing ruling, grant `2026-11-18T14-11-21-285Z-ca66e1ef` |

Merging code deploys nothing. Read-only commands such as `status` and `check` need no grant.

**Governing source.** The Definition of Operations, DEC-44456d, DEC-081931.

## Serve Moves with ops/serve-move

This section explains how `bc-infra/ops/serve-move/cli.mjs` switches the served `bc-core` build.

The command replaced the scripts of serve moves 7 to 9. Twin build trees and the rehearsal with a forced failure are retired.

| Verb | What it does |
|---|---|
| `status` | Reads what runs and whether the supervisor file agrees with it |
| `check` | Runs every pre-move check and sends nothing |
| `do` | Checks again, records, moves, verifies, and returns to the previous build on a failed verification |
| `verify` | Confirms that the running build is the named one |

Only `do` can change the supervisor. There is no `return` verb. A later way back is a second `do` that names the previous build and needs its own authority.

A live `do` needs `--live` and the real supervisor socket `~/bc-stack/pc.sock`. It refuses a symlinked socket and a Node `--inspect` flag. It also identifies the connected peer before it sends a byte.

### Grant and Clearance

The command reads the grant itself from `http://127.0.0.1:3040/api/grants-list`. It first requires exactly one `bcauditor` desk server, and the same one after the read. This does not prove that port 3040 belongs to that server.

The first non-empty line of a one-act grant is exactly this text:

```text
AUTHORIZE serve move | service=<service> | commit=<40 hex> | manifest=<64 hex> | from=<40 hex>
```

- The grant was recorded with a phone code, and its text matches the stated SHA-256.
- No line holds a negating word such as `NOT`, `WITHDRAWN`, `REVOKED` or `EXCEPT`. The exact held-file exception line is exempt.
- The grant is unused. A run uses it up when it writes `move.json` under `~/bc-stack/serve-moves`.

The clearance is a file `docs/RESPONSE-Codex-<name>.md` on the local `origin/main` of `bc-external-audit`. The command does not fetch, so fetch first.

- It carries one `Disposition: EXECUTION CLEARED`, with matching `Cleared commit:` and `Cleared manifest:` lines.
- The newest commit on that `origin/main` is at most 24 hours old. The tool does not measure the age of the file itself.

A grant can retire the separate clearance only with the exact `RETIRE_LINE` and a verified live first run. No such grant existed when read on 2026-11-18.

### Run a One-Act Move

Announce the start and the end of the window. Keep it quiet: no other service start, stop or restart, no authoring panel run and no evaluation. Stop at the first failed gate.

Record both grants and both clearances, for the move and for its return, before the move. Set these variables first:

| Variable | Value |
|---|---|
| `P`, `E`, `A`, `D` | Clean checkouts of `bc-infra`, `bc-core`, `bc-external-audit` and `bc-db` |
| `S` | `~/bc-stack/pc.sock` |
| `C`, `M`, `T` | New commit, its manifest hash and its new worktree path |
| `C0`, `M0`, `T0` | The same three values of the served build |

1. Build the new tree and compute its manifest hash:

   ```zsh
   git -C $E worktree add --detach $T $C
   cd $T && npm ci && npm run build
   cp -p $T0/.env $T/.env
   node -e "import('$P/ops/serve-move/manifest.mjs').then(m=>m.manifestHash('$T/dist')).then(console.log)"
   ```

2. Set the shared options and confirm the served build:

   ```zsh
   ST=(--service bc-core --port 3100 --socket $S)
   F=(--service bc-core --port 3100 --socket $S --engine-repo $E --commit $C --manifest $M --new-root $T --schema-repo $D)
   node $P/ops/serve-move/cli.mjs status $ST
   node $P/ops/serve-move/cli.mjs verify $ST --commit $C0 --manifest $M0 --expected-role bc_platform_runtime
   ```

3. Run the check, which sends nothing:

   ```zsh
   node $P/ops/serve-move/cli.mjs check $F --grant-id <grant id> --grant-sha256 <text sha256> \
     --clearance-repo $A --clearance-path docs/RESPONSE-Codex-<name>.md --clearance-sha256 <sha256> \
     --fixed-read-url http://127.0.0.1:3100/<the read> --fixed-read-token-env <VARIABLE>
   ```

4. Run the move with every option of the check:

   ```zsh
   node $P/ops/serve-move/cli.mjs do --live $F <every option of check> \
     --i-am-the-operator-window <grant id> --soak-ms 3000
   ```

5. Verify the new build:

   ```zsh
   node $P/ops/serve-move/cli.mjs verify $ST --commit $C --manifest $M --expected-role bc_platform_runtime
   ```

Never edit the evidence folder, the served tree or the previous tree. Keep the previous tree until the next move is verified.

### Exit Codes

| Exit code | Meaning |
|---|---|
| `0` | Moved and verified, or the read-only verb passed |
| `10` | Refused at the check, `verify` failed, or `status` found a wrong state |
| `11` | Error or signal before the first update, with nothing changed |
| `12` | Verification failed, and the previous build was returned and observed serving |
| `40` | Halt: the return did not succeed, and nothing more was sent |
| `41` | Unexpected error after the first update, so the service state is unknown |
| `42` | Moved and verified, but the after-record was not written |
| `43` | Moved and verified, but the supervisor file was not rewritten |

After any exit other than `0`, run `status` first. The running build it reports is the truth. Repairs after a halt are the operator's acts.

A new attempt after exit `12` or `40` needs a new grant and a new clearance. The dev-release procedure is stricter: a refused act is never sent again under the same grant.

After a verified move, the command rewrites the build lines of `~/bc-stack/process-compose.yaml`. A returned or halted move leaves that file untouched.

The first live move and its return ran on 2026-11-18. The written sequence for restarting the whole supervisor is derived and has not been run. It is the operator's last resort.

**Governing source.** The Definition of Operations, DEC-44456d, DEC-081931.

## Pre-Move Checks

This section lists what `check` and `do` confirm before any supervisor update. One failure refuses the move.

| Subject | What must hold |
|---|---|
| Commit | Full commit and manifest hashes, with the commit on the local `origin/main` |
| CI | One push-to-main run of `ci.yml` for that commit, with every declared check green |
| New tree | A clean linked worktree at the commit, with `dist/main.js` and the stated manifest hash |
| Settings | The `.env` key names equal the served ones |
| Database addresses | No database address key in `.env`, `.env.local` or the parent `.env` |
| Previous build | Its tree is intact and matches its supervisor pins |
| Served server | It answers ready and names its database login |
| Fixed read | Two HTTP `200` reads of `--fixed-read-url` on `127.0.0.1` give the same digest |
| Held engine files | No held file differs, or the authority names the exact count and list |
| Applied schema | Every platform migration on the local `bc-db` `origin/main` is accounted for in the live ledger |
| Supervisor file | It agrees with the supervisor's memory and can be rewritten |
| Served secret | One AWS read through the new tree's loader succeeds and shows key names only |
| Authority | The grant and the clearance pass |
| Evidence | The evidence folder is readable and outside every repository |

A one-act grant names held files in its held-file exception line. A standing clearance names them in `Cleared engine paths:`. A read error at either commit refuses the move.

The schema check accepts the ledger kinds `applied`, `adopted` and `excepted` with the file's own hash. It does not compare tenant migrations.

**Governing source.** The Definition of Operations, DEC-4c1396, DEC-44456d.

## Dev-Release Standing Mode and One-Act Kits

This section explains how a release without a database change runs under one standing grant.

The standing grant covers `bc-core` and `bc-admin` moves until the first live tenant. A migration apply is never under it.

The `ops/serve-move` command accepts the standing grant for `bc-core` only. It refuses in these cases:

- A later phone-code grant starts with `END dev release mode`, or speaks of the first live tenant.
- `bc_platform_dev` holds, or ever held, a tenant of class `customer`.
- The local `bc-db` `origin/main` differs from GitHub `main`.
- The previous standing move is not settled, or its evidence folder is not intact.

One standing clearance covers one move forward and one move back. It adds the lines `Cleared from:`, `Cleared way back:`, `Cleared engine paths:` and `Standing grant:`.

A migration merged after the forward move and not yet applied blocks the way back.

The kit is `barecount-devhub/scripts/ops/dev-release/`. Run its commands in a login shell from that folder:

| Task | Command |
|---|---|
| Read-only run | `zsh forward.zsh <pins> pre` |
| Release | `zsh forward.zsh <pins> live` |
| Check the way back of `bc-core` | `zsh back.zsh <run folder of forward live> pre` |
| Way back of `bc-core`, once | `zsh back.zsh <run folder of forward live> live` |
| Check a `bc-admin` release | `zsh admin-move.zsh <pins> before` |
| Release `bc-admin` alone | `zsh admin-move.zsh <pins> do` |
| Way back of `bc-admin` | `zsh admin-move.zsh <pins> back` |

`forward.zsh` ran against the live stack with a green result on 2026-12-26. No live run folder of `back.zsh` existed on that date.

The kit refuses a clearance file whose own last commit is 24 hours old or more. This is stricter than the `ops/serve-move` bound.

No separate tool guards a `bc-admin` move. The script `admin-move.zsh` itself refuses a dependency change, a pending migration, an unclean main and a used clearance.

### One-Act Kit

Use the one-act kit when a move cannot use the standing grant, such as a retry after a refusal.

Record two grants before the move: one for the move and one for its return. Each opens with the authorize line and names the kit commit in its `Procedure:` line. Each direction has its own clearance.

| Task | Command |
|---|---|
| Read-only run | `zsh forward-oneact.zsh <pins> pre` |
| Move | `zsh forward-oneact.zsh <pins> live` |
| Check the way back | `zsh back-oneact.zsh <run folder> pre` |
| Way back | `zsh back-oneact.zsh <run folder> live` |

The kit also refuses when the GitHub quota has no room. It needs more than 1500 requests left and at least 600 seconds to the reset.

**Governing source.** The Definition of Operations, DEC-44456d, DEC-081931, DEC-69bde7.

## Database Apply Windows

This section covers how a merged migration reaches the live databases.

A platform schema change is one `bc-db` forward migration. It is claimed, written, approved, reviewed, merged, proven on a restored copy, applied in a window and recorded.

- A migration merges only with, or after, the engine code that needs it.
- It is applied in the same window in which that code is served.
- A merged migration that is not yet applied has a line in `bc-db/docs/migrations-awaiting-apply.md`.
- Number order is not a rule. ADR DEC-bd6894, which proposed it, was withdrawn on 2026-11-16.

### The Governed Runner

`bc-db/tools/runner/runner.js` is the only apply path. It writes the change and its ledger row in one transaction by default.

A migration that declares `transactional: false` runs under a session lock. It records its phases in `infrastructure.schema_migration_nontxn` and is repaired forward.

On the tenant plane (`--ledger-schema admin`), migrations after `0003` declare `plane: runner`. They run as `bc_tenant_owner` and must match their `-- object:` manifest.

`apply` and `record-exception` enforce `RUL-3d2bd5`. They write only to a declared scratch cluster that is not the live one, or under a phone-code grant.

The grant carries exactly one line of this form:

```text
AUTHORIZE one live apply window | database=<name> | migrations=<list> | ledger events=<range> | bc-db kit commit=<40 hex>
```

The runner checkout must be clean at that commit, and `--git-ref` must equal it. The runner refuses more negating words than `ops/serve-move` does, `never` and `cancel` among them.

Before a platform apply outside a scratch cluster, the runner runs `tools/ledger-schema/check.cjs` for `RUL-d07892`. Any schema that no ledger row explains refuses the apply.

### The Window Kit

`bc-db/docs/dbcp/window-kit` runs one window of one release. Its README lists the variables that each command needs.

| Command | Use |
|---|---|
| `zsh docs/dbcp/window-kit/window.zsh <release> probe` | Reads live only, with `bc-core` running |
| `zsh docs/dbcp/window-kit/window.zsh <release> live` | Applies the release, with `bc-core` stopped |
| `zsh docs/dbcp/window-kit/return.zsh <release> probe` | Reads whether the way back is open |
| `zsh docs/dbcp/window-kit/return.zsh <release> live` | Takes back every applied member, newest first |

A live window takes a backup, restores it and compares it before the first write. It then applies each member and compares the whole catalog, the row counts and the gates.

| Exit code | Meaning |
|---|---|
| `0` | Green |
| `3` | Wrong use |
| `10` | Not started, with nothing written |
| `20` | Stopped after a write |
| `30` | Halt, with the outcome unknown |

After exit `20` or `30`, `bc-core` stays stopped and the grant names what follows. `return.zsh live` needs a recorded grant too. A window runs once, and a second try needs a changed kit, a review and a new grant.

The owner chose a slimmer form for `dev` windows on 2026-12-24 (owner decision 34). The window grant covers only the apply, and `bc-core` is served right after under the standing grant.

The slim form keeps the owner's yes for each migration, one review, the restore proof, the backup and the rollback files. It holds until Platform 1.0. Production keeps the full form.

Today the grant still carries a `bc-core` serve-move line that names the served build as `from=<served build>`. The runner refuses a grant without it.

**Pending.** `bc-db` pull request 414 is open. It lets an apply-only grant name the served build as `served=<40 hex>` on its apply line. Do not use that form before the pull request merges.

### Related Database Commands

- `node ops/schema-compare/cli.mjs check --bc-db <checkout>` compares merged migrations, the live ledger and the awaiting-apply register. It changes no database.
- `ops/drop-database/cli.mjs` drops one non-tenant database under a grant that names its OID and cluster. It refuses `bc_platform_dev`, `postgres`, `template*` and `tbc_*`.

**Governing source.** DEC-4c1396, DEC-164830, DEC-44456d, DEC-69bde7.

## Governed Runbooks

This section covers a live act that is neither a serve move nor a migration.

`barecount-devhub/scripts/governed-act/run.mjs` enforces `RUL-3d2bd5` for a runbook that targets `devhub` or `bc-core`:

```zsh
node scripts/governed-act/run.mjs --service devhub --grant-id GRANT_ID --grant-sha256 GRANT_TEXT_SHA256 --runbook RUNBOOK
```

The grant opens with `AUTHORIZE governed live act | service=<service> | commit=<40 hex> | runbook=<sha256>`. The runbook names the same service and commit, and holds exactly one act script.

The guard compares the running commit from the service health address and requires `commit_clean: true`. It then runs the script in `/` with a fixed environment. A refusal exits `78`. Records are under `~/bc-stack/governed-acts`.

- The guard covers only acts started through it.
- The runbook hash does not bind files that the script reads.
- Live use from the operator account needs the owner's explicit acceptance, because the guard cannot tie port 3040 to the desk.

**Governing source.** DEC-44456d, DEC-69bde7.

## Disk Maintenance and Backups

This section covers disk space on the Mac Mini and the PostgreSQL backups.

### Disk Space

`node ops/disk-sweep/cli.mjs` in `bc-infra` prints a plan and removes nothing. It acts only with `--apply`, and never touches main checkouts, containers, volumes or tagged images.

| Mode | What `--apply` removes |
|---|---|
| Default | Merged, clean and unprotected worktrees under `~/MyProjects/_wt`, unchanged for 6 hours |
| Default | `node_modules` unchanged for 72 hours in worktrees that stay |
| Default | Dangling Docker images, and Docker build cache older than 72 hours |
| `--stale-worktrees` | Linked worktrees unchanged for more than 7 days, also outside `_wt` |

A stale worktree that is dirty or not on `origin` is saved first as a patch under `~/ISO-Records/worktree-patches-<date>/`. The patch is read back before the removal.

**Caution:** the stale mode does not save ignored files. They are deleted with the worktree.

`ops/colima-cleanup/cleanup.mjs` lists unused Docker volumes and images and writes an approval template. It deletes only with `apply --approval <file> --execute`, after the owner has signed that file.

It keeps attached and named volumes, the platform's own data volumes, and the pinned PostgreSQL and Redis images.

### Backups

The nightly `pg-backup.sh` runs at 02:00. It dumps the cluster, uploads to `s3://barecount-dev-artifacts/mac-mini-pg/`, confirms the uploaded digest and keeps the newest 7 dumps locally.

An hourly catch-up agent takes a backup when the newest dump is 20 hours old or more, or missing.

| Command | Use |
|---|---|
| `node ops/backup/cli.mjs status` | Shows the newest backup and proof |
| `node ops/backup/cli.mjs check` | Fails when the newest backup is over 26 hours old, or the last proof over 7 days |
| `node ops/backup/cli.mjs do take` | Takes a backup now |
| `node ops/backup/cli.mjs do restore-proof pg_dumpall-<stamp>.sql.gz` | Restores a dump in a disposable container and compares it |
| `node ops/backup/cli.mjs verify` | Verifies a recorded run |

`ops/backup` reads no grant in code. The operator ruled that takes and disposable-container proofs need no new grant. The Chief runs them and reports each one.

**Governing source.** The Definition of Operations, DEC-44456d.

## Launch Agents and Supervisor Custody

This section lists the `com.barecount.*` launch agents and explains what custody proves.

`node ops/launch-agents/cli.mjs status` and `check` only read. There is no `do` verb. Loading, unloading or changing an agent is a separately granted operator act. A command to start, stop or restart the supervisor is not built.

For each pinned agent, `check` gives four separate verdicts, and none proves another:

- The plist is committed.
- The plist on the host has the pinned SHA-256 and mode `0644`.
- `/bin/launchctl print` shows the agent loaded.
- Each host file it names is in the custody of `ops/host-files`.

`agents.json` pins five agents. An unpinned `com.barecount.*` agent appears as a note and is not judged. All twelve agents below were loaded when read on 2026-12-26.

| Label | Pinned | Role |
|---|---|---|
| `com.barecount.process-compose` | Yes | Keeps the supervisor script alive after a non-zero exit |
| `com.barecount.devhub-watchdog` | Yes | Runs the outage watchdog every 30 seconds |
| `com.barecount.backup-watch` | Yes | Checks the backups every hour |
| `com.barecount.claude-transcript-backup` | Yes | Backs up session transcripts at 02:47 each night |
| `com.barecount.devhub-db-migration-push` | Yes | Posts the migration ledger state to DevHub every 600 seconds |
| `com.barecount.pg-backup` | No | Runs the nightly backup at 02:00 |
| `com.barecount.pg-backup-catchup` | No | Runs the hourly backup catch-up |
| `com.barecount.mac-health` | No | Reports Mac health every 300 seconds |
| `com.barecount.devhub-box-forward` | No | Keeps the forward to DevHub on the AWS box |
| `com.barecount.shallow-watchdog` | No | Repairs shallow repositories every 300 seconds |
| `com.barecount.relay-ts-5435` | No | Relays PostgreSQL to the private Tailscale address |
| `com.barecount.relay-ts-6379` | No | Relays Redis to the private Tailscale address |

The supervisor script adopts a supervisor that already runs. When an orphan `node` listener holds port 3000, 3010, 3100 or 4000, it writes `~/bc-stack/state/supervisor-refusing` and exits `3`.

**Governing source.** The Definition of Operations, DEC-44456d.

## Host Watchdogs and Mac Health Reporting

This section describes the probes that report outages, backup faults and pressure on the Mac.

| Probe | What it watches | What it does |
|---|---|---|
| `devhub-watchdog.js` | DevHub at `127.0.0.1:4000/health` | Alerts after 2 minutes and writes `~/bc-stack/state/devhub-stop.flag` after 10 |
| `devhub-watchdog.js` | `bc-core` at `127.0.0.1:3100/api/health/ready` | Alerts after 2 minutes and never writes the stop flag |
| `devhub-watchdog.js` | `~/bc-stack/state/supervisor-refusing` | Alerts after 2 minutes |
| `backup-watch.js` | The answer of `ops/backup` `check` | Writes `~/bc-stack/state/backup-wrong.flag` and alerts |
| `shallow-watchdog.sh` | Nine shared repositories, by its list on 2026-12-26 | Runs `git fetch --unshallow` unless a git lock is present |

Alerts go to Slack only when the webhook file exists on the host.

`ops/mac-health/report.mjs` reads disk space, Colima use, memory pressure, agent status and backup ages. DevHub keeps only the latest report. The address `/mac` redirects to `/machines?tab=mac`.

To see the report without sending it, run `node ops/mac-health/report.mjs --print` in `bc-infra`.

**Governing source.** The Definition of Operations, DEC-69bde7.

## Records and Boundaries

This section names where the evidence of each act is kept and which chapter owns the neighbouring subjects.

| Act | Record |
|---|---|
| Serve move | `~/bc-stack/serve-moves` |
| Dev-release run | `~/bc-stack/evidence/dev-release` |
| Apply window | `~/bc-stack/evidence/<release>` and the migration ledger |
| Governed runbook | `~/bc-stack/governed-acts` |
| Database drop | `~/bc-stack/drop-database` |
| Backup and restore proof | `~/bc-stack/state/backup` |

These are operational records, not Evidence Objects. A wrong governed object is never edited. A new version follows it.

- [Mac Auditor Operations](mac-auditor-operations.md) covers the auditor service and the desk.
- [Upgrade and Migration](upgrade-and-migration.md) covers schema evolution in general.
- [Runtime Runbook](runtime-runbook.md) covers the daily service commands.

Metric onboarding acts are outside this chapter. They run under the operator's grants and the platform's own gates, and the auditor does not review them (grant `2026-09-29T08-34-38-377Z-ead781aa`).

**Governing source.** The Invariants, The Definition of Operations, DEC-44456d.
