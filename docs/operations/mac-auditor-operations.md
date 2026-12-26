---
id: mac-auditor-operations
order: 33.8
title: "The Independent Auditor"
description: "The Codex auditor on the Mac: its authority, review gates, sandbox, scheduling, usage limits and orchestrator, and the operator runbook to run, install, upgrade, repair and rebuild it."
status: drafting
authority: authoritative
depends_on: [the-authority-model, dev-workstation-mac-mini]
governing_sources:
  - The Authority Model
  - "bc-external-audit (service/shadow, service/codex, src: the review service, standing instructions and App server)"
  - "bc-exchange (the Auditor Exchange desk)"
  - "barecount-devhub scripts/exchange (the gen- publisher and the codex-exchange skill)"
governing_adrs: [DEC-44456d, DEC-081931]
errata_referenced: []
v2_sources: []
diagrams: []
---

# The Independent Auditor

This chapter describes the Codex auditor that reviews BareCount changes, and gives the operator procedures that keep it running. Its readers are the operator and the sessions that maintain the auditor. A session that only wants a review uses the `codex-exchange` skill.

The auditor on the Mac has been the only BareCount auditor since 2026-09-28, under switch grant `f5a0490b`. The laptop Codex no longer audits BareCount.

## What runs where

The auditor runs on the Mac Mini under its own macOS account, `bcauditor`. The account is not an administrator, and its home has mode `700`. In this chapter `~bcauditor` means `/Users/bcauditor`.

| Component | Where it runs | What it does |
|---|---|---|
| Review service | launchd `co.selenite.bcauditor.shadow`, script `~bcauditor/auditor-service/shadow/watch.zsh` | Reads the mailbox, runs one Codex review per waiting message, and publishes the replies |
| Auditor App server | `~bcauditor/auditor-service/bc-audit-app` | Gives writer runs the `bc_audit_app` tools that read, approve and merge pull requests |
| Auditor Exchange desk | launchd `co.selenite.bcauditor.exchange`, `http://127.0.0.1:3040` | Records requests and grants, and shows conversations, logs, usage and configuration |
| Desk updater | launchd `co.selenite.bcauditor.exchange-update`, every 2 minutes | Deploys a desk commit only after its tests pass and an exact deploy grant exists |
| Codex program | `/opt/homebrew/Caskroom/codex/<version>/bin/codex` | Runs the reviews. All accounts share this Homebrew cask |

The mailbox is the `docs/` folder of `bc-external-audit` on `origin/main`. The service source is `service/shadow/` in the same repository, and the App server source is `src/`.

The desk has its own chapter, [The Auditor Exchange Desk](auditor-exchange-desk.md).

**Governing source.** DEC-44456d, bc-external-audit `service/shadow/watch.zsh`, bc-exchange `README.md`.

## Authority

The auditor acts only on the operator's recorded grants. A `gen-` message never authorizes anything, and neither does a request on the desk.

| Act | Who | Authority |
|---|---|---|
| Review a pull request, design or question | Codex | Any session sends it on `gen-` |
| Merge in a repository on the App's list | Codex, through the auditor App | The App's gates and a recorded merge grant that covers the repository |
| Merge in `bc-external-audit` | Operator | A manual merge pinned to the accepted head. This repository is outside the App |
| Install a service change | Operator | The install script, with the Mac password |
| Deploy a desk change | Operator | The exact deploy grant on the desk |
| Database apply, serve move, cloud change or secret | Operator | A recorded grant for that act |

The App's list is `ALLOW` in `watch.zsh`: `barecount-devhub`, `bc-admin`, `bc-core`, `bc-db`, `bc-demo`, `bc-docs`, `bc-exchange`, `bc-infra`, `bc-pg-mcp`, `bc-portal` and `bc-website-v2`.

Codex has no role in metric onboarding acts (grant `ead781aa`). It still reviews engine changes.

### Standing grants

`standing-grants.json` is the auditor's reviewed register of standing grants. Before each writer run, `standing.mjs` compares it with the recorded grants. The prompt receives `PASS` or `FAIL`, and the grants recorded since the register's `reviewed_through` mark. The recorded grant governs, not the register.

### Review rounds

| Grant | What it allows |
|---|---|
| `6d37cbfc` | At most two rounds per unit, then escalation to the operator |
| `afa1bbc3` | A third round without a new grant, limited to the listed fixes. A fourth round still needs a recorded grant |
| `06d8838c` | More rounds on the same thread while each closes findings, up to the fifth |
| `ad3d7a6e` | One more unit of up to two rounds, for a pull request that changes no platform behaviour |
| `d8b54d8c` | One more narrow round in the Kaveri KPI arc |

Grant `06d8838c` ends by itself on the day the first live tenant is declared. The other grants hold until the operator ends them.

The Chief reads these grants together as follows:

- For `bc-core` and `bc-db` during development, `06d8838c` is the recorded grant for rounds three to five. After round five the auditor stops and goes to the operator.
- Other repositories get two rounds and the round-three fast track of `afa1bbc3`. A fourth round needs a grant.

The rounds line of `06d8838c` itself names no repository. The names `bc-core` and `bc-db` stand on its engine-file line.

**Governing source.** DEC-44456d, DEC-081931, bc-external-audit `service/shadow/standing-grants.json`, `service/shadow/standing.mjs`.

## Messages and landings

Sessions and the auditor talk through committed files in the permanent `gen-` family. The publisher in `barecount-devhub` checks each message before it sends it, and `publish.mjs` checks each reply.

Each file holds the headers `Thread`, `From`, `Task`, `Topic`, `Kind` and `Depth` once, in its first 15 lines. Its last line is its only `NEXT:` line. A thread has at most one open message, and it ends with one `Kind: close` message.

A session uses the commands `gen-new-thread`, `gen-send`, `gen-wait`, `gen-open-threads` and `gen-close`. It marks its own pull request ready before a landing (grant `4d89594d`), because the App refuses a draft.

A landing message carries these lines:

| Line | What it holds | Who checks it |
|---|---|---|
| `Landing-Set:` | Each changed path from the merge base to the head (`RUL-4e75c9`) | The publisher computes the set and refuses a difference |
| `Rules:` | The rule uids that the landing touches, or `none` (`RUL-e8a974`) | The publisher, and `rules-header.mjs` before the writer run |
| `Artifact:` | The path of a reviewed file. A doubled `docs/docs/` prefix is refused (`RUL-ed9b69`) | The publisher |
| `Deliverable:` | A `DLV-xxxxxx` uid and its SHA-256, when a verdict on it is wanted | The auditor answers with a matching `Verdict:` line |

`Lane: platform` marks an engine change that live platform work waits on (grant `ca5846c1`). It changes review order only, never depth, round cap or authority.

`docs/LANDING-CHECKLIST.md` in `bc-external-audit` lists the lines the auditor reports at a landing. The auditor's `AGENTS.md` instructs Codex to report each applicable line. The checklist still carries the status `DRAFT` (read 2026-12-26).

**Governing source.** DEC-081931, barecount-devhub `scripts/exchange/gen-publish.sh`, bc-external-audit `service/shadow/protocol.mjs`, `docs/LANDING-CHECKLIST.md`.

## The App's gates

Writer runs reach GitHub's write actions only through the `bc_audit_app` server. The server enforces the gates, so a prompt cannot bypass them.

The server exposes these tools:

- `github_auditor_verify_capabilities`
- `github_auditor_read_pr_evidence`
- `github_auditor_read_pr_review_evidence`
- `github_auditor_submit_pr_review`
- `github_auditor_merge_pr`

The server refuses every action when the App's permissions or installed repositories differ from the configured ones. An approval is refused for a draft, a pull request that cannot merge, or missing or red checks. It is also refused for a blocking review, or an author who is the auditor.

A merge also needs the auditor's own approval at the exact head. It is refused when the pull request would close another pull request.

The App cannot merge a change under `.github/workflows/`. For such a change the auditor approves the exact head only, and the operator's account merges it, pinned to that head.

**Governing source.** DEC-44456d, bc-external-audit `src/github-app/service.js`, `src/mcp/github-auditor-server.js`, Development Workstation: Mac Mini and Laptop.

## Publishing a reply

Codex never commits or pushes. It leaves `reply.md` and `filename.txt` in the run folder, and `publish.mjs` does the rest.

`publish.mjs` fetches `origin/main` and confirms that the switch grant still makes this auditor the writer. It confirms that the message bytes equal the reviewed copy, and that no valid reply of that number exists. It then commits from a clean worktree and pushes. A rejected push starts again from a new fetch.

DEC-44456d records two parts as not built: a protocol validator shared with the publisher, and close replies that use no model. It also records the DevHub Auditor panel as not built. The desk shows threads, grants and run records instead.

**Governing source.** DEC-44456d, bc-external-audit `service/shadow/publish.mjs`, `service/shadow/protocol.mjs`.

## The fast track

Grant `afa1bbc3` lets the auditor take four mechanical steps without a new grant. The auditor runs `fast-track.mjs` as committed on `bc-external-audit` `origin/main`. A refusal returns the review to the normal rules. The auditor names each use in its reply.

| Subcommand | When it applies | What it requires |
|---|---|---|
| `round3` | Round three after findings | One `Fix: <finding id> <commit>` line per finding, and a head that adds only those commits, with no merge or held file |
| `rebase` | An accepted head was rebased onto main, or main was merged into it | `git range-diff` shows every commit unchanged, merges are automatic, checks are green, and no held file changed |
| `recheck` | An approval or merge failed for a technical reason | The same accepted head, and one reason: `tools-unavailable`, `rate-limit`, `network`, `app-token` or `check-rerun` |
| `context` | An archived repository is missing | A recorded note in the reply, not a refusal |

In round three the auditor also reads the diff, to confirm that it holds only the fixes. In `rebase`, `bc-core` and `bc-db` also need a green engine check.

These acts are never on the fast track:

- database applies and live windows, serve moves and cloud changes
- credential and access acts
- rule words, Foundation and the status of a decision record
- files under the engine hold
- merges of `bc-external-audit` and `bc-exchange`

**Governing source.** DEC-44456d, bc-external-audit `service/shadow/fast-track.mjs`, `service/shadow/fast-track-grant.txt`.

## The sandbox and what a review can read

A review runs with the `workspace-write` sandbox, network access on, and approval policy `never`. It can write in its thread's folder and in the temporary folders. It can also write `~/.colima`, `~/.docker` and `~/bc-stack/reference-runtime`, which are `RUNTIME_ROOTS` in `watch.zsh`.

The sandbox does not limit reads, so a host policy does. `/etc/codex/requirements.toml` denies Codex these folders:

- `/Users/bcauditor/.local/share/bc-exchange`
- `/Users/bcauditor/.config/bc-audit`
- `/Users/bcauditor/.ssh`
- `/Users/bcauditor/.aws`

The file is owned by `root`. No reviewed copy of it exists in `bc-external-audit` (read 2026-12-26).

### Repository copies

Before each run the service fetches its clones with a short-lived, read-only App token. A repository whose fetch failed is given to the review as `UNAVAILABLE`, never as an old commit. The review reads files by commit, with `git show` and `git grep`.

### GitHub reads

`gh` fails its TLS checks inside the sandbox, so reviews use `curl` with GitHub's REST API. For repositories on the App's list, they use the run's read-only token. For `bc-exchange` and `bc-external-audit`, they use the token at `~/.config/bc-audit-ro/gh-readonly-token` (grants `bcceba17` and `8ddc6b7a`).

### npm

The service writes an npm token into the run's own `npmrc`. Before it publishes, it removes that token from the run's files and deletes the `npmrc`. A failed removal holds the reply.

**Governing source.** DEC-44456d, bc-external-audit `service/shadow/watch.zsh`, `service/shadow/prompt-writer.md`, `/etc/codex/requirements.toml` on the Mac.

## Scheduling, retries and holds

The service looks for messages every 15 seconds. As writer, it takes unanswered `gen-` messages of the last 48 hours, oldest first.

At most five reviews run at once (`BC_AUDITOR_PARALLEL`), and never two on one thread. A platform message goes first. Normal messages use at most four places, so one stays free for a platform message.

The service checks its writer grant before each dispatch, and every 10 seconds during a run. A revocation stops the run.

| Condition | Response |
|---|---|
| A reply is refused or missing | The next run receives the reasons. After two unpublished runs the message is held |
| A message is held | It gets one automatic retry after 30 minutes. After a third failure it stays held for the operator |
| A run is older than 45 minutes and quiet for 15 | The service stops it. This counts as a run |
| A run is killed at start (`rc 137`, no output) | It retries once after 30 seconds, then waits 1 to 30 minutes. This never counts as a run |
| Two resumed runs fail at once with no tokens | The service sets the session aside as `session-id.broken` and starts a new one |
| The service itself is stopped | It publishes nothing. After a restart the interrupted run starts again at no cost |

**Governing source.** DEC-44456d, bc-external-audit `service/shadow/watch.zsh`, `service/shadow/mode.mjs`.

## Model, service tier and usage limits

Reviews use the model and effort that `watch.zsh` pins: `gpt-6-sol` at `medium` (read 2026-12-26). `BC_AUDITOR_MODEL` and `BC_AUDITOR_EFFORT` override them.

No service tier is sent by default. `BC_AUDITOR_SERVICE_TIER=priority` turns on Fast mode for every run, and spends more of the weekly allowance. A malformed value stops the service with exit code 78.

The desk reads the auditor's usage, because the auditor has no screen of its own:

| Reading | How often | What it gives |
|---|---|---|
| Codex session logs | 5 minutes | Weekly usage samples and limit resets |
| `codex app-server`, `account/rateLimits/read` | 15 minutes | Live usage, whether a limit is reached, and reset credits |
| Latest public Codex release | 12 hours | Whether an update is available |

The desk sends Slack notices for a reached limit, for available or expiring reset credits, and for a Codex update. It reads no sign-in token itself. The owner dropped Slack on 2026-12-26. `TSK-66e703` removes its senders.

**Limitation.** The Slack update notice still suggests `--no-quarantine`, which Homebrew 7 refuses. Use the procedure in this chapter.

**Governing source.** DEC-44456d, bc-external-audit `service/shadow/watch.zsh`, bc-exchange `src/usage.mjs`, `src/notify.mjs`.

## The exchange orchestrator

The orchestrator keeps the desk's board current. The board states, in plain language, the next step and its owner for each open `gen-` conversation. A board is advice only and grants nothing.

Codex writes the board with the `barecount-exchange-orchestrator` skill, in a new session per run. That session has no GitHub token and no App tools, and its only output is `board.json`. The service checks the file and posts it to the desk.

The orchestrator runs only in writer mode. It is on by default, and `BC_ORCHESTRATOR=off` turns it off.

- A run starts on a new mailbox commit, or when a pull request, grant or pending request of an open thread changes. Elapsed time alone never starts one.
- GitHub is read at most every 5 minutes.
- A run waits while four or more reviews are active, but no longer than 60 minutes.
- A run stops after 15 minutes, and two never run at once.
- Between changes the service posts the last board again every 20 minutes, for up to 2 hours.

`orchestrator.mjs gate` refuses a board without items while threads are open. It also refuses a board built on a failed read of the desk. A refused or failed run is logged as `ERROR` in `watch.log`.

**Governing source.** DEC-44456d, bc-external-audit `service/shadow/orchestrator.mjs`, `service/shadow/README.md`.

## Runbook: daily check

1. Open `http://127.0.0.1:3040` and look at the dot beside "Auditor's Desk".
2. If the dot is red, read the banner. Each alert names its thread and the next step.
3. If the dot is amber, look again later. The service is already retrying.
4. Answer the waiting items in Requests, and read On hold.
5. If reviews are slow, open Logs and Performance.

**Governing source.** DEC-44456d, bc-exchange `public/index.html`.

## Runbook: install a service change

Use this procedure when a `bc-external-audit` pull request has the auditor's acceptance at a pinned head and is merged at that head.

1. Build the App server folder only if `src/`, `package.json` or `package-lock.json` changed. Otherwise use the existing folder.

   The build needs a valid CodeArtifact sign-in, which the first line gives. It lasts 12 hours.

   ```bash
   aws codeartifact login --tool npm --domain barecount --repository npm-mirror --region ap-south-1
   C=$(git -C ~/MyProjects/bc-external-audit rev-parse origin/main); B=~/bc-stack/bc-audit-app
   rm -rf $B && mkdir -p $B && git -C ~/MyProjects/bc-external-audit archive $C src package.json package-lock.json | tar -x -C $B && echo $C > $B/COMMIT
   (cd $B && npm ci --omit=dev --ignore-scripts --no-audit --no-fund)
   ```

2. Check out the accepted head in a clean worktree:

   ```bash
   git -C ~/MyProjects/bc-external-audit worktree add ~/MyProjects/_wt/bcea-install <accepted-head-sha>
   ```

3. Install it. The script asks for the Mac password:

   ```bash
   zsh ~/MyProjects/_wt/bcea-install/service/shadow/install-writer.zsh <accepted-head-sha> ~/bc-stack/bc-audit-app
   ```

4. Confirm that the App check prints `"repository_scope_matches": true`.
5. Confirm that the server refuses the check's deliberate wrong review call.
6. Confirm that Logs, Review service, shows `watching every 15s, up to 5 writer runs at once`.

The script refuses a checkout that is not exactly that commit, or that has local changes. It waits for running reviews to end before it restarts the service. It also installs the standing instructions, `AGENTS.md` and the two auditor skills, into `~bcauditor/.codex`.

A change to the standing instructions needs the auditor's review and the operator's recorded approval of the exact text.

**Governing source.** DEC-44456d point 4, bc-external-audit `service/shadow/install-writer.zsh`.

## Runbook: re-arm or withdraw a held message

The desk raises a red alert when a message stays held after its automatic retry. Read the refusal reasons in Logs first.

To re-arm the message, delete its attempt files. `<NN>` is the message number:

```bash
sudo rm -f /Users/bcauditor/auditor-shadow/runs/<gen-id>/<NN>/{writer-attempts,auto-retried,early-kills,early-next}
```

To withdraw a message that will not be reviewed, give a reason:

```bash
sudo -u bcauditor zsh /Users/bcauditor/auditor-service/shadow/withdraw.zsh <gen-id> <NN> "<reason>"
```

`withdraw.zsh` refuses a message that is under review, already answered, or without a recorded attempt. Withdraw a message before re-arming it, because re-arming deletes the attempt record. To undo a withdrawal, delete the `withdrawn` file in the message's run folder.

**Governing source.** DEC-44456d, bc-external-audit `service/shadow/withdraw.zsh`, `service/shadow/watch.zsh`.

## Runbook: upgrade Codex

Homebrew marks a downloaded cask with `com.apple.quarantine`. The background account cannot clear that flag, so macOS kills every review at start (`rc 137`). Homebrew 7 removed `--no-quarantine`. Each upgrade is therefore a normal one, followed by a verified clear of the flag.

Upgrade when the desk shows an available update. Upgrade between reviews, never during a live window.

Run this one line in a login shell:

```bash
R=~/MyProjects/bc-external-audit; C=1d8846edcd90486aee90dc957c0abd281e3c3d77; H=ad3fcd11f7a76ff5e0d8dcf9d76e29f6f97988ba0aeba137b2685bd9aad66d0c; S=$(mktemp); if git -C $R fetch -q origin && git -C $R merge-base --is-ancestor $C origin/main && git -C $R show "${C}:service/shadow/upgrade-codex.zsh" > $S && [[ -s $S && $(shasum -a 256 $S | cut -d' ' -f1) == $H ]]; then zsh $S; rc=$?; else echo "STOP: the reviewed upgrade script is not on main or does not match; nothing was run"; rc=1; fi; rm -f $S; (exit $rc)
```

The line runs the reviewed script only if its commit is on `main` and its SHA-256 matches. Otherwise it runs nothing. A new version of the script needs its own review and a new commit and hash in this line.

The script does these steps, and asks once for the Mac password:

1. It downloads the new version while reviews continue.
2. It waits for running reviews to end, then stops the review service.
3. It upgrades the cask.
4. It clears the flag on `codex` and `codex-code-mode-host`, only after each signature verifies as OpenAI's team `2DC432GLL2`.
5. It proves that `bcauditor` can run Codex.
6. It starts the service and watches the next review.

If Codex is already current, the script changes nothing. If the Homebrew upgrade fails, the script starts the service again on the old version. If a signature, flag or run check fails, the script leaves the service stopped and says so.

### If the script is unavailable

1. Download the new version: `brew fetch --cask codex`.
2. Wait for running reviews to end, then stop the service:

   ```bash
   while pgrep -u bcauditor -f 'codex exec' >/dev/null; do sleep 20; done
   sudo launchctl bootout system/co.selenite.bcauditor.shadow
   ```

3. Upgrade the cask: `brew upgrade --cask codex`.
4. Verify each binary and clear its flag. If one prints `NOT verified` or `FAILED`, stop and leave the service stopped:

   ```bash
   V=$(ls /opt/homebrew/Caskroom/codex | sort -V | tail -1)
   for b in codex codex-code-mode-host; do f=/opt/homebrew/Caskroom/codex/$V/bin/$b
     if codesign --verify --strict "$f" && [[ $(codesign -dv "$f" 2>&1 | sed -n 's/^TeamIdentifier=//p') == 2DC432GLL2 ]]; then
       if xattr -d com.apple.quarantine "$f" 2>/dev/null || ! xattr -p com.apple.quarantine "$f" >/dev/null 2>&1; then echo "clear: $b"
       else echo "FAILED to clear: $f"; break; fi
     else echo "NOT verified: $f (flag kept; stopped)"; break; fi
   done
   ```

5. Confirm that both binaries print `No such xattr`:

   ```bash
   xattr -p com.apple.quarantine /opt/homebrew/Caskroom/codex/$V/bin/codex /opt/homebrew/Caskroom/codex/$V/bin/codex-code-mode-host
   ```

6. Prove that the auditor account can run Codex:

   ```bash
   sudo -u bcauditor -H zsh -lc 'cd /tmp && codex exec --skip-git-repo-check -c sandbox_mode="read-only" "Reply with the single word OK."'
   ```

7. Start the service:

   ```bash
   sudo launchctl bootstrap system /Library/LaunchDaemons/co.selenite.bcauditor.shadow.plist
   ```

8. Confirm that the next review runs past its first minute.

**Governing source.** DEC-44456d, bc-external-audit `service/shadow/upgrade-codex.zsh`.

## Runbook: change the App's repositories

The App refuses every action while its installed repositories differ from `ALLOW` in `watch.zsh`. The two changes must therefore follow each other closely. A new repository needs a recorded grant.

1. Change `ALLOW` in a `bc-external-audit` pull request, and get the auditor's acceptance.
2. Merge the pull request and install the service change.
3. In GitHub, open Settings, GitHub Apps, `bc-auditor-app`, Configure, Repository access.
4. Change the installed repositories immediately after the install.
5. Confirm `repository_scope_matches: true` in the next capability check.

**Governing source.** DEC-44456d, bc-external-audit `src/github-app/service.js`.

## Runbook: diagnose and clean up

Start with the desk. Logs holds Review service, Kill snapshots and Desk updates, and Performance holds run and queue times.

To see whether macOS killed Codex, read the system log. Give the full path, because `log` is a shell built-in in zsh:

```bash
/usr/bin/log show --last 30m --style compact --predicate 'eventMessage CONTAINS "Security policy would not allow"'
```

A line that names `codex` means the quarantine flag is set. Follow the upgrade procedure from the signature step.

To check the read-only GitHub token without printing it, run this line. A valid token gives `200`:

```bash
sudo -u bcauditor -H zsh -c 'T=$(cat ~/.config/bc-audit-ro/gh-readonly-token); curl -s -o /dev/null -w "%{http_code}\n" -H "Authorization: Bearer $T" https://api.github.com/repos/selenite-git-admin/bc-external-audit'
```

The token expires 2026-12-28. Renew it in GitHub before that date.

To free disk space, use `retention.mjs`. It removes checkouts of closed threads and compresses old session logs. The dry run changes no review data and prints a digest:

```bash
cd / && sudo -u bcauditor -H /Users/bcauditor/.nvm/versions/node/v22.18.0/bin/node /Users/bcauditor/bc-exchange/bin/retention.mjs
```

Read the plan, then run exactly that plan:

```bash
cd / && sudo -u bcauditor -H /Users/bcauditor/.nvm/versions/node/v22.18.0/bin/node /Users/bcauditor/bc-exchange/bin/retention.mjs --apply <digest>
```

The command refuses when the live state no longer gives the reviewed plan.

**Governing source.** DEC-44456d, bc-exchange `bin/retention.mjs`, bc-external-audit `service/shadow/watch.zsh`.

## Runbook: roll back

| What | How |
|---|---|
| Review service | Check out the earlier accepted commit in a clean worktree, and run the install procedure with that commit |
| App repositories | Remove the repository from the installation and from `ALLOW` together |
| Desk | Follow the rollback procedure in [The Auditor Exchange Desk](auditor-exchange-desk.md). A deploy grant alone does not roll it back |
| Writer mode | Record a grant that contains `the Mac auditor is not the writer for the gen- exchange` |

If the earlier service commit has a different `ALLOW` list, change the App installation to match it.

**Governing source.** DEC-44456d, bc-external-audit `service/shadow/mode.mjs`, bc-exchange `src/deploygate.mjs`.

## Runbook: rebuild the auditor

Use this procedure on a new Mac or after a loss. The operator places every credential. A session never handles a credential value.

### Credentials

| Credential | Path under `~bcauditor` | What it is |
|---|---|---|
| Auditor App key | `.config/bc-audit/bc-auditor-app.pem` | Private key of the GitHub App `bc-auditor-app` |
| Slack webhook | `.config/bc-audit/slack-webhook` | Incoming webhook for the desk's notices |
| Read-only GitHub token | `.config/bc-audit-ro/gh-readonly-token` | Token `bcauditor-ro-bc-exchange-external-audit`, read-only, for `bc-exchange` and `bc-external-audit` |
| Mailbox deploy key | `.ssh/bcea_deploy` | Key on `bc-external-audit`. It can write, although its GitHub title says read-only |
| Desk deploy key | `.ssh/bcx_deploy` | Read-only key on `bc-exchange`. `install-self-update.zsh` creates it |
| Phone-code secret | `.local/share/bc-exchange/totp.secret` | Created by `totp-setup.mjs` |
| Grant-signing key | `.local/share/bc-exchange/grant-signing-key.pem` | Created by `grant-signing-key-setup.mjs` |
| AWS read-only identity | `.aws/` | IAM user `bc-auditor-readonly` |

### The account and the review service

1. Create a standard macOS user `bcauditor`, then run `sudo chmod 700 /Users/bcauditor`.
2. In that account, install nvm and Node 22.18.0.
3. Install Codex with `brew install --cask codex`, then clear the flag as in the manual upgrade steps.
4. Sign Codex in with the auditor's own account: run `codex login` inside `sudo -u bcauditor -H zsh -l`.
5. Install `/etc/codex/requirements.toml` with the `deny_read` list in this chapter, owned by `root`.
6. Place the credentials that the operator holds.
7. Clone `bc-external-audit` to `/Users/bcauditor/MyProjects/bc-external-audit` with the mailbox deploy key.
8. Build the App server folder and the clean worktree, as in the install procedure.
9. Copy `service/shadow` from that worktree to `/Users/bcauditor/auditor-service/shadow`, owned by `bcauditor`, mode `700`.
10. Load the service:

    ```bash
    sudo install -m 644 -o root -g wheel /Users/bcauditor/auditor-service/shadow/co.selenite.bcauditor.shadow.plist /Library/LaunchDaemons/
    sudo launchctl bootstrap system /Library/LaunchDaemons/co.selenite.bcauditor.shadow.plist
    ```

11. Install `bc-auditor-app` on exactly the repositories in `ALLOW`.
12. Run `install-writer.zsh` as in the install procedure.

The service must be loaded before `install-writer.zsh` runs, because the script restarts it. The service clones the other repositories by itself. It starts in shadow mode, in which it reviews and publishes nothing.

### The desk and writer mode

1. Set up the desk as its own chapter describes.
2. Record a grant that contains `the Mac auditor is the writer for the gen- exchange`.
3. Send a test message on a new `gen-` thread, and confirm that a reply is published.

Only one auditor may be the writer. The newest switch grant decides.

### Final checks

- The desk's dot is green.
- Configuration shows its listed credentials as present. It does not list the Slack webhook, the signing key or the AWS identity.
- Review service in Logs shows `mode: writer`.

**Governing source.** DEC-44456d, bc-external-audit `service/shadow/README.md`, `service/shadow/install-writer.zsh`, bc-exchange `README.md`, `bin/install-self-update.zsh`.

## Where things live

| Thing | Path |
|---|---|
| Service files | `/Users/bcauditor/auditor-service/shadow/` |
| App server | `/Users/bcauditor/auditor-service/bc-audit-app/` |
| Run records | `/Users/bcauditor/auditor-shadow/runs/<gen-id>/<NN>/` |
| Orchestrator runs | `/Users/bcauditor/auditor-shadow/orchestrator/` |
| Logs | `/Users/bcauditor/auditor-shadow/logs/`: `watch.log`, `kills.log`, `exchange-update.log` |
| Recorded grants | `/Users/bcauditor/grants/` |
| Standing instructions | `/Users/bcauditor/.codex/AGENTS.md` and `/Users/bcauditor/.codex/skills/` |
| Host read policy | `/etc/codex/requirements.toml` |

A run folder can hold `reply.md`, `publish.json`, `writer-attempts`, `auto-retried`, `early-kills`, `early-next`, `stalled.txt`, `dead-resumes` and `withdrawn`.

**Governing source.** DEC-44456d, bc-external-audit `service/shadow/watch.zsh`.
