---
id: devhub-disaster-recovery
order: 37.5
title: "DevHub Disaster Recovery"
description: "Owner runbook for recovering the BareCount Mac Mini from Time Machine, S3 backups, GitHub, and bc-infra ops/mac-rebuild."
status: drafting
authority: authoritative
domain: operations
depends_on: [dev-workstation-mac-mini, serve-moves-and-live-windows]
governing_sources:
  - Development Workstation: Mac Mini and Laptop
  - Live Operations
  - bc-infra ops/mac-rebuild (PR 176, open)
  - bc-infra ops/backup
  - bc-infra ops/claude-transcripts
  - bc-infra ops/devhub-box
governing_adrs: []
errata_referenced: []
v2_sources: []
diagrams: []
---

# DevHub Disaster Recovery

This chapter guides the owner through recovering the BareCount Mac Mini (`macmini`) after a disk failure or total machine loss.

The rebuild script lives in `bc-infra` under `ops/mac-rebuild/`. Pull request 176 in `bc-infra` adds that folder and is open, not merged.

A DevHub-lane follow-up will update `ops/mac-rebuild/README.md` and add the rehearsal steps in `REHEARSAL.md`.

DevHub itself runs on AWS EC2 (`bcp-dev-aps1-dvh-box`, `i-0b6db540e8c2f366f`), not on the Mac Mini. Losing the Mac Mini does not lose DevHub.

**Governing source.** Development Workstation: Mac Mini and Laptop, Live Operations, `bc-infra/ops/mac-rebuild/README.md` (PR 176, open).

## What Is Backed Up Where

Separate layers across local disk, AWS S3, AWS EBS, and GitHub protect BareCount data.

| Data | Layer | Destination | Schedule and writer | What is excluded |
|---|---|---|---|---|
| macOS accounts, apps, `~/MyProjects`, `~/bc-stack`, `~/.claude`, `~/ISO-Records` | Local Time Machine | `BareCount Backup`, an encrypted local drive (FileVault on) | Hourly (`3600` seconds) via macOS Time Machine | `/private/var`, `/Users/anant/.colima`, `/Users/anant/Library/Caches` |
| Postgres cluster (`bc-postgres`) | Off-site S3 and local | `s3://barecount-dev-artifacts/mac-mini-pg/` (`ap-south-1`, SSE `AES256`) and `~/bc-stack/backups/pg/` | Nightly `02:00` local (`com.barecount.pg-backup`), plus `com.barecount.pg-backup-catchup` when newest dump is 20 hours old | Ephemeral Redis (`bc-redis`), `source-bench-data`, scratch containers |
| Claude transcripts and project memory (`~/.claude/projects`) | Off-site S3 and DevHub AWS | `s3://barecount-dev-artifacts/claude-sessions/<host>/` (`ap-south-1`, SSE `AES256`, add-only) | Nightly `02:47` local (`com.barecount.claude-transcript-backup`) plus memory-write hook to DevHub | `*.lock`, `*.tmp`, `*.swp`, `*.part`, `*.DS_Store`, symlinks, and all of `~/.claude` outside `projects/` |
| DevHub SQLite database (`data/devhub.db`) | AWS EC2, S3, and EBS | `s3://barecount-dev-artifacts/devhub-backups/` and AWS DLM EBS snapshots | On the AWS box: `node src/backup.js` at session close and on demand, plus daily EBS snapshot at `21:30 UTC` | No verified nightly box timer between closes |
| Pushed Git history | Off-site GitHub | `github.com/selenite-git-admin/*` (active BareCount repositories) | Operator and session pushes | Unpushed commits, stashes, dirty trees, `.env`, `artifacts/d623/`, local worktrees |

### Time Machine Exclusions

Host facts captured on 2026-12-26 confirm `tmutil` excludes `/Users/anant/.colima`, `/Users/anant/Library/Caches`, and `/private/var`.

Excluding `/Users/anant/.colima` omits the entire Colima virtual disk, including `bc-postgres`, `bc-redis`, `source-bench`, and scratch Docker volumes.

Excluding `/private/var` omits local system state under `/private/var`, so `bcauditor` and `bcdesk` LaunchDaemons need verification after Migration Assistant.

Host facts do not record the timestamp of the newest completed Time Machine snapshot because `tmutil latestbackup` requires Full Disk Access.

### Postgres S3 Backup Details

`~/bc-stack/pg-backup.sh` runs `docker exec bc-postgres pg_dumpall -U barecount | gzip -6` and verifies the archive with `gzip -t` and the dump trailer.

The script uploads both `.sql.gz` and `.sha256` with `--checksum-algorithm SHA256` and confirms each object with `head-object` read-back.

`~/bc-stack/pg-backup.sh` keeps the newest seven local dumps in `~/bc-stack/backups/pg/` and updates `latest.sql.gz` and `latest.sql.gz.sha256` only on local runs.

`~/bc-stack/pg-backup-catchup.sh` invokes `pg-backup.sh` whenever the newest local dump is at least 20 hours old.

`com.barecount.backup-watch` runs `node ops/backup/cli.mjs check` at load and hourly, writes `~/bc-stack/state/backup-wrong.flag` on faults.

### DevHub and Claude Backup Details

On the Mac Mini, `127.0.0.1:4000` is an SSM port forward managed by `com.barecount.devhub-box-forward`.

`com.barecount.devhub-db-migration-push` runs every 600 seconds to report migration probe and served-commit health to DevHub, not to back up DevHub.

`~/bc-stack/host/claude-transcript-backup.zsh` clones `~/.claude/projects`, stores files by SHA-256 under `objects/`, verifies memory and five newest transcripts, then moves `manifests/latest.tsv`.

**Governing source.** `bc-infra/ops/host-files/files/pg-backup.sh`, `bc-infra/ops/host-files/files/pg-backup-catchup.sh`, `bc-infra/ops/host-files/files/claude-transcript-backup.zsh`, `bc-infra/ops/launch-agents/plists/com.barecount.devhub-db-migration-push.plist`, `bc-infra/ops/backup/README.md`, `bc-infra/ops/devhub-box/README.md`, `bc-infra/ops/mac-rebuild/README.md` (PR 176, open).

## What Is Not Off-Site Yet

Everything below exists only on the Mac Mini disk and, except Docker volumes and excluded paths, on the local `BareCount Backup` drive.

Losing both the Mac Mini and the Time Machine drive loses these items permanently until `bc-infra/ops/mac-rebuild/OFFSITE-DESIGN.md` is built.

- `~/ISO-Records`.
- `bcdesk` desk ledger and grants, plus `bcauditor` account data (`/Users/bcauditor/`, `bc-exchange` state, and `/Users/Shared/bc-reference`).
- `~/bc-stack/state`, including custody records, backup records, incident logs, and historical `devhub-*.db` snapshots.
- Non-custody `~/bc-stack/` config and records: `process-compose.yaml`, `mac-ports.yml`, `serve-moves/`, `drop-database/`, `evidence/`, and `archive/retired-host-files/`.
- `~/.claude/` outside `~/.claude/projects/` (`settings.json`, `scheduled-tasks/`, `skills/`, hooks) and `~/.claude.json`.
- Local credential files, keys, and tokens not guaranteed in AWS Secrets Manager: `~/bc-stack/.redis-password`, `~/bc-stack/secrets/`, `~/.aws/`, `~/.ssh/`, `~/.config/gh/`, Keychain, and TOTP seeds.
- The Time Machine encryption password for `BareCount Backup`, which must stay in an offline password manager and physical safe.
- Uncommitted launchd plists: `com.barecount.pg-backup.plist`, `com.barecount.pg-backup-catchup.plist`, and `/Library/LaunchDaemons/co.selenite.bcauditor.*.plist`.
- Non-backed-up Docker volumes: `bc-redis` (`bc-core_redis_data`) and `source-bench` (`source-bench-data`).
- Unpushed Git work, local worktrees (`~/MyProjects/_wt/`, `~/bc-stack/worktrees/`), `~/MyProjects/bc-core/.env`, and `~/MyProjects/barecount-devhub/artifacts/d623/`.
- The family macOS account (`amruta`), which BareCount tools never touch.

`~/bc-stack/.pg-superuser-password` had a copy written to AWS Secrets Manager (`bcp-dev-aps1-sct-pgsu`) on 2026-09-28, with currency unverified.

`~/.config/devhub/write-token` holds the same token bytes stored on the AWS DevHub box at `/var/lib/devhub/write-token`.

Do not sign `gh` out or revoke the existing GitHub OAuth token while the AWS DevHub box relies on its deploy keys.

**Governing source.** `bc-infra/ops/mac-rebuild/README.md` (PR 176, open), `bc-infra/ops/mac-rebuild/OFFSITE-DESIGN.md` (PR 176, open), `bc-infra/ops/devhub-box/README.md`.

## Replacement Hardware

The owner ruled on 2026-12-26 that recovery does not use the MacBook. His words are in DevHub checkpoint 1123 on session SES-5d4982:

> recovery should not concern MacBook. If Mini dies we have to buy at least Mini of same capacity, right? This set up wont run on a 8/256 GB MacBook.

| Part | Requirement |
|---|---|
| Machine | A replacement Mac Mini of at least the same capacity |
| Capacity class | M2 Pro, 16 GB memory, 512 GB disk |

The Chief recommends a 1 TB disk. That is a recommendation and not part of the owner's ruling.

**Governing source.** DevHub checkpoint 1123 on session SES-5d4982.

## Recovery Steps in Order

Follow the primary sequence below when `BareCount Backup` survives.

Migration Assistant restores `~/MyProjects`, `~/bc-stack`, `~/.claude`, and `~/ISO-Records`, while `rebuild.zsh` checks every piece and restores Postgres.

### Migration Assistant From Time Machine

1. Boot macOS on the replacement Mac Mini and open Migration Assistant.
2. Connect `BareCount Backup` and enter the Time Machine encryption password from the offline safe.
3. Restore the `anant`, `amruta`, `bcauditor`, and `bcdesk` accounts, applications, and settings.
4. Confirm hostname `macmini`, SSH for `anant` only, and power settings.

```zsh
sudo pmset -a sleep 0 autorestart 1
```

5. Start Tailscale as a boot service, sign in if prompted, and verify `100.64.129.39`.

```zsh
sudo brew services start tailscale
tailscale ip -4
```

6. Re-apply macOS firewall rules.

```zsh
~/bc-stack/firewall.sh
```

7. Confirm `bcauditor` and `bcdesk` exist, `bc-exchange` answers on `127.0.0.1:3040`, and `/Users/Shared/bc-reference` passes check.

```zsh
id bcauditor && id bcdesk
node ~/MyProjects/bc-infra/ops/reference-host/cli.mjs check
```

### Rebuild Checker and S3 Database Restore

`rebuild.zsh` defaults to check-only mode and changes nothing without `--do <step>`.

1. Run the rebuild checker to list everything still missing, especially Colima and Postgres.

```zsh
~/MyProjects/bc-infra/ops/mac-rebuild/rebuild.zsh
```

2. Start Colima and enable its login service.

```zsh
~/MyProjects/bc-infra/ops/mac-rebuild/rebuild.zsh --do colima
brew services start colima
```

3. Start fresh empty `bc-postgres` and `bc-redis` containers.

```zsh
~/bc-stack/up.sh
```

4. Compare `pg_dumpall-<stamp>.sql.gz` files in `~/bc-stack/backups/pg/` and `s3://barecount-dev-artifacts/mac-mini-pg/` to identify the newest dump.
5. Download the newest `.sql.gz` and `.sha256` pair into `~/bc-stack/backups/pg/` when S3 holds a newer dump.
6. Check the chosen dump against its sidecar and restore that exact file with `--dump`.

Replace `STAMP` with the stamp of the chosen dump. The block restores only when the dump, its sidecar and the checksum pass.

```zsh
DUMP="$HOME/bc-stack/backups/pg/pg_dumpall-STAMP.sql.gz"
[[ -f "$DUMP" && -f "$DUMP.sha256" ]] &&
[[ "$(shasum -a 256 "$DUMP" | cut -d' ' -f1)" == "$(cut -d' ' -f1 "$DUMP.sha256")" ]] &&
"$HOME/MyProjects/bc-infra/ops/mac-rebuild/rebuild.zsh" --do postgres-restore --dump "$DUMP" ||
{ echo "STOP: dump missing, checksum wrong, or restore failed"; false; }
```

Without `--dump`, `find_newest_dump()` in `rebuild.zsh` returns `latest.sql.gz` first when present and can restore older data.

The cluster must be empty, so a wrong restore cannot simply be repeated without recreating an empty volume.

With `--dump <file>` (valid only with `--do postgres-restore`), `rebuild.zsh` bypasses `find_newest_dump()` and requires `<file>.sha256` beside `<file>`.

It verifies the `.sha256` digest, `gzip -t`, and the dump trailer, and refuses a non-empty cluster.

It skips the single `CREATE ROLE barecount;` line in the roles section and passes `PGOPTIONS="-c default_transaction_read_only=off"` to `psql`.

The restored cluster receives a new `system_identifier`, so `~/bc-stack/health.sh` flags that check until a reviewed `bc-infra` PR updates it.

### Git Verification and Final Rebuild Checks

Migration Assistant already restored `~/MyProjects`, including unpushed branches and worktrees.

1. Fetch `origin` in the repositories under `~/MyProjects/` to pull commits pushed after the last Time Machine backup.
2. Verify host files, login-shell secrets identity, launch agents, and backup status.

```zsh
node ~/MyProjects/bc-infra/ops/host-files/cli.mjs check
node ~/MyProjects/bc-infra/ops/secrets-identity/cli.mjs check
node ~/MyProjects/bc-infra/ops/launch-agents/cli.mjs check
node ~/MyProjects/bc-infra/ops/backup/cli.mjs check
```

3. Run the full host health check, DevHub forward check, and app-server status check.

```zsh
~/bc-stack/health.sh
curl -s 127.0.0.1:4000/health
~/bc-stack/servers.sh ps
```

4. Re-run `rebuild.zsh` with no flags and confirm every step passes.

```zsh
~/MyProjects/bc-infra/ops/mac-rebuild/rebuild.zsh
```

### Bare-Metal Rebuild Without Time Machine

When `BareCount Backup` is also lost, follow `bc-infra/ops/mac-rebuild/README.md` Section 5 and `rebuild.zsh` step by step.

In that bare-metal path, Git cloning (`rebuild.zsh --do clones`) runs before `bc-stack` setup and before `postgres-restore`.

1. Run `rebuild.zsh --list` to inspect the ordered steps.
2. Finish macOS setup, Homebrew install from `https://brew.sh`, `nvm` install, AWS credentials, `gh auth login`, and DevHub write token copy.
3. Run the safe setup steps in order: `clt`, `homebrew`, `node`, `clones`, `bc-stack`, and `colima`.

```zsh
~/MyProjects/bc-infra/ops/mac-rebuild/rebuild.zsh --do clt
~/MyProjects/bc-infra/ops/mac-rebuild/rebuild.zsh --do homebrew
~/MyProjects/bc-infra/ops/mac-rebuild/rebuild.zsh --do node
~/MyProjects/bc-infra/ops/mac-rebuild/rebuild.zsh --do clones
~/MyProjects/bc-infra/ops/mac-rebuild/rebuild.zsh --do bc-stack
~/MyProjects/bc-infra/ops/mac-rebuild/rebuild.zsh --do colima
```

4. Restore `bcauditor`, `bcdesk`, `bc-exchange`, custody host files, login-shell secrets hook, and launch agents under desk grants.
5. Start empty containers with `~/bc-stack/up.sh`, then identify and download the newest `pg_dumpall-<stamp>.sql.gz` and `.sha256` from `s3://barecount-dev-artifacts/mac-mini-pg/`.
6. Check the chosen dump against its sidecar and restore that exact file with `--dump`.

Replace `STAMP` with the stamp of the chosen dump. The block restores only when the dump, its sidecar and the checksum pass.

```zsh
DUMP="$HOME/bc-stack/backups/pg/pg_dumpall-STAMP.sql.gz"
[[ -f "$DUMP" && -f "$DUMP.sha256" ]] &&
[[ "$(shasum -a 256 "$DUMP" | cut -d' ' -f1)" == "$(cut -d' ' -f1 "$DUMP.sha256")" ]] &&
"$HOME/MyProjects/bc-infra/ops/mac-rebuild/rebuild.zsh" --do postgres-restore --dump "$DUMP" ||
{ echo "STOP: dump missing, checksum wrong, or restore failed"; false; }
```

Always pass `--dump <file>` instead of relying on `latest.sql.gz`, because the cluster must be empty and a wrong restore cannot simply be repeated.

7. Restore `~/.claude/projects` from `s3://barecount-dev-artifacts/claude-sessions/<host>/` using the manifest loop in `bc-infra/ops/claude-transcripts/README.md`.

```zsh
aws s3 cp s3://barecount-dev-artifacts/claude-sessions/MacMini/manifests/latest.tsv restore-manifest.tsv --profile default --region ap-south-1
while IFS=$'\t' read -r digest size path; do mkdir -p "restored/$(dirname "$path")" && aws s3 cp "s3://barecount-dev-artifacts/claude-sessions/MacMini/objects/$digest" "restored/$path" --only-show-errors --profile default --region ap-south-1; done < restore-manifest.tsv
cd restored && awk -F '\t' '{ print $1 "  " $3 }' ../restore-manifest.tsv | shasum -a 256 -c --quiet
```

8. Set `"cleanupPeriodDays": 3650` in `~/.claude/settings.json`, install the `codex-exchange` skill, and run `~/bc-stack/claude-mcp-setup.sh`.

### DevHub AWS Box Restore

Losing the Mac Mini does not affect DevHub on AWS.

If the AWS DevHub database itself fails, restore it through an MFA AWS Console Session Manager shell per `bc-infra/ops/devhub-box/README.md`.

1. Stop `devhub` with `sudo systemctl stop devhub` and move `data/devhub.db*` aside.
2. Copy the chosen backup from `s3://barecount-dev-artifacts/devhub-backups/` to `data/devhub.db`.
3. Verify integrity with `sqlite3 data/devhub.db 'PRAGMA integrity_check;'` and confirm `ok`.
4. Fix ownership with `chown devhub:devhub`, start `devhub`, and verify `curl -s 127.0.0.1:4000/health`.

**Governing source.** `bc-infra/ops/mac-rebuild/README.md` (PR 176, open), `bc-infra/ops/mac-rebuild/rebuild.zsh` (PR 176, open), `bc-infra/ops/claude-transcripts/README.md`, `bc-infra/ops/devhub-box/README.md`.

## Rehearsal on the Mac Mini

Regular restore checks run on the Mac Mini itself against disposable targets, leaving live data untouched.

A DevHub-lane follow-up is placing the full rehearsal procedure in `bc-infra/ops/mac-rebuild/REHEARSAL.md`.

### Scheduled Postgres Restore Proof

`com.barecount.backup-restore-proof` runs `/Users/anant/bc-stack/host/backup-restore-proof.mjs` daily at `04:15` local.

When the newest proven record in `~/bc-stack/state/backup/` is at least 118 hours old, it picks the newest regular `pg_dumpall-<stamp>.sql.gz` file, never `latest.sql.gz`.

It updates detached worktree `~/bc-stack/worktrees/bc-infra-backup-proof` to `origin/main` and runs `node ops/backup/cli.mjs do restore-proof <file>`.

That verb restores into a disposable `--network none` `postgres:17.11-alpine` container, checks every database and table row count, verifies read-only defaults, and confirms container removal.

### On-Demand Checks on the Mini

Run these read-only or disposable checks on the Mac Mini during rehearsal:

1. Run the offline backup health check.

```zsh
node ~/MyProjects/bc-infra/ops/backup/cli.mjs check
```

2. Pick the newest regular `pg_dumpall-<stamp>.sql.gz` file by timestamp, not `latest.sql.gz`, and run a disposable restore proof.

Replace `STAMP` with the stamp of that file.

```zsh
DUMP="$HOME/bc-stack/backups/pg/pg_dumpall-STAMP.sql.gz"
node "$HOME/MyProjects/bc-infra/ops/backup/cli.mjs" do restore-proof "$DUMP"
```

3. Verify the remote Claude manifest and restore all memory files plus one transcript into a temporary folder.

```zsh
~/bc-stack/host/claude-transcript-backup.zsh --verify
~/bc-stack/host/claude-transcript-backup.zsh --restore-check
```

4. Run the non-destructive rebuild checker across all ordered steps.

```zsh
~/MyProjects/bc-infra/ops/mac-rebuild/rebuild.zsh
```

### Limits of the Mini Checks

`ops/backup do restore-proof` checks the local dump file, not a fresh download from S3.

It verifies database names, table row counts, and read-only defaults, not byte-for-byte rows, role passwords, or `bc-core` startup.

`claude-transcript-backup.zsh --restore-check` has no scheduled launchd agent today and runs only when invoked by hand.

**Governing source.** `bc-infra/ops/host-files/files/backup-restore-proof.mjs`, `bc-infra/ops/backup/README.md`, `bc-infra/ops/host-files/files/claude-transcript-backup.zsh`, `bc-infra/ops/mac-rebuild/rebuild.zsh` (PR 176, open).
