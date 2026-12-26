---
id: auditor-exchange-desk
order: 33.9
title: "The Auditor Exchange Desk"
description: "The local desk (bc-exchange) where sessions post grant requests and the operator records grants with a phone code: requests, approval, signing, the HTTP routes, dry checks, and deployment."
status: drafting
authority: authoritative
depends_on: [the-authority-model, mac-auditor-operations, dev-workstation-mac-mini]
governing_sources:
  - The Authority Model
  - The Independent Auditor
  - "bc-exchange (the desk server, its page and its scripts)"
  - "bc-db tools/runner/live-grant.js (the grant check of the database runner)"
governing_adrs: [DEC-44456d, DEC-081931, DEC-e50b83]
errata_referenced: []
v2_sources: []
diagrams: []
---

# The Auditor Exchange Desk

This chapter explains how a session asks for a grant, how the operator records one, and how a caller checks it. It also covers the desk's own operation. Its readers are the operator and the sessions that post requests.

## What the desk is

The Auditor Exchange desk (`bc-exchange`) is a small web server on the Mac Mini. It runs under the macOS account `bcauditor` and listens on `127.0.0.1:3040` only. In this chapter `~bcauditor` means `/Users/bcauditor`.

The desk reads the auditor's mailbox, `bc-external-audit` on `origin/main`, and never writes to it. It keeps its own records as files, without a database.

| Record | Path |
|---|---|
| Recorded grants, and `ledger.jsonl` | `~bcauditor/grants/` |
| Requests, notes, comments, board and usage history | `~bcauditor/.local/share/bc-exchange/` |
| Phone-code secret and grant-signing key | `~bcauditor/.local/share/bc-exchange/` |

A **request** is a text that a session asks the operator to approve. It is never authority, because any local program can post one.

A **grant** is a text that the operator recorded with a phone code. The auditor treats it as the operator's direct word. Its `grant_id` holds the UTC time and the first eight characters of the text's SHA-256.

**Governing source.** DEC-44456d, DEC-081931, DEC-e50b83 (the port), bc-exchange `src/server.mjs`, `src/grants.mjs`.

## Post a request

A session posts a request to `POST /api/requests` as JSON. The operator decides on the plain-language fields, so they must be accurate and sufficient by themselves.

| Field | Rule |
|---|---|
| `text` | The exact wording of the grant, at most 4000 characters. Required |
| `summary`, `why`, `if_yes`, `if_no` | Plain language. Required. Longer text is cut at 160, 800, 400 and 400 characters |
| `window` | The start time with its time zone offset, or `none`. Required |
| `requestedBy` | The session that asks |
| `thread` | The `gen-` thread, when the request belongs to one |
| `controller_code` | The controller's code in lowercase. It labels the request and is not verified |
| `migrations` | The migration files, commits and objects. Required for a database migration request |

The desk refuses a `window` more than 15 minutes ahead of its own clock (`RUL-71cc95`). It also refuses a time without an offset. It accepts a time in the past.

The desk cuts an overlong plain field without an error. Check the stored fields in the answer.

By convention, a grant text has no underscores. The desk does not enforce this.

### Migration requests

The desk checks the object list of a migration request (`RUL-3fc408`). The check applies when the text asks for a migration or a database window, or names a migration number or file. Each entry has this shape:

```json
{"path": "migrations/0NNN_name.sql", "commit": "<40-hex commit>", "objects": ["..."]}
```

The text must name each migration number and commit. The desk reads each file from its `bc-db` clone and runs the inventory tool of `bc-db`. It refuses a list that differs. It also refuses when the tool is not the reviewed one, whose SHA-256 is pinned in `src/migrations.mjs`.

### The answer

An accepted request returns `201` with its `id`, its `number` and `status: "pending"`. A failed check returns `400` with the reason. A body over the route's limit returns `413`.

**Governing source.** DEC-44456d, bc-exchange `src/grants.mjs`, `src/migrations.mjs`, `src/server.mjs`.

## Check a grant text before posting it

A grant that its own consumer refuses is useless, even after the operator approves it. Run the text through the code that will read it, before posting the request.

For a database window, that code is `judgeGrant` in `bc-db/tools/runner/live-grant.js` (`RUL-3d2bd5`). It is a pure function. It returns `null` when the grant may be used, or the reason for refusal.

`judgeGrant` refuses a grant unless each of these holds:

- Exactly one recorded grant has the stated id, and its `method` is `totp`.
- The SHA-256 of its text equals both the recorded and the stated hash.
- No line holds a negating word, such as `not`, `never`, `except`, `cancel`, `revoke`, `void` or `withdraw`. Only the line `AUTHORIZE serve move held-file exception |` is exempt.
- Exactly one line starts with `AUTHORIZE one live apply window |`, and it names one `bc-db kit commit=<40 hex>`.
- The runner's checkout is clean and at that commit, and `--git-ref` is that commit.
- If a served commit is stated, the `AUTHORIZE serve move | service=bc-core |` line names it as `from=`.

To check a draft, save the text in a file and run this in a `bc-db` checkout. It reads no database and no desk:

```bash
cd ~/MyProjects/bc-db
node -e '
const { createHash } = require("node:crypto");
const { judgeGrant } = require("./tools/runner/live-grant.js");
const [file, kit, served] = process.argv.slice(1);
const text = require("node:fs").readFileSync(file, "utf8").trim();
const sha = createHash("sha256").update(text, "utf8").digest("hex");
const grants = [{ grant_id: "dry-check", method: "totp", text, text_sha256: sha }];
console.log(judgeGrant({ grants, grantId: "dry-check", grantSha: sha, head: kit, dirty: false, gitRef: kit, servedCommit: served }) ?? "ok");
' <absolute path of the text file> <kit commit> <served commit>
```

It prints `ok` or the reason for refusal. Leave out the served commit when the grant has no serve-move line.

The dry check covers the wording only. It assumes a clean checkout at the kit commit. It does not look for a later grant that withdraws this one, and neither does `judgeGrant` in a real run.

### The check in a real run

The runner calls the same function before its first write. A declared scratch database needs no grant. The live database never counts as scratch. For any other target, the caller names the grant with `--grant-id` and `--grant-sha256`. The variables `BC_LIVE_GRANT_ID` and `BC_LIVE_GRANT_SHA256` do the same.

A failed read counts as a refusal. Run directly, `live-grant.js` prints `REFUSED (RL-71)` with the reason and exits `1`.

Other acts have their own checks. A serve move needs the exact line that `ops/serve-move` in `bc-infra` builds, as the first non-empty line of the grant.

**Governing source.** DEC-44456d, bc-db `tools/runner/live-grant.js`, bc-infra `ops/README.md`.

## Approve a request

The desk page shows the plain-language fields first, with the first line of the wording and a code box. The full wording opens on a click.

1. Read the plain-language fields and, for a migration, the desk's own object list.
2. Open the full wording if the plain fields leave a doubt.
3. Enter the 6-digit code from the authenticator app.
4. Confirm that the request leaves the open list and shows a `grant_id`.

The page sends the code by itself 2 seconds after the sixth digit. Enter or Approve sends it at once.

The desk records the stored request text. It ignores any text that the browser sends with an approval. The operator can also type a grant directly on the page, without a request.

### The phone code

A code works once. The desk accepts the current 30-second code or an adjacent one. After five wrong codes it refuses every code for 30 minutes.

### The signature

The desk signs each grant with an Ed25519 key when `grant-signing-key.pem` exists (`RUL-138d4e`). The signature covers `grant_id`, `text_sha256` and `recorded_at`. Without the key file, the desk records grants unsigned. If the key file is unreadable or is not in mode `0600`, the desk refuses the approval and the code stays unused.

`bc-core` verifies the signature before it writes a rulebook act. It trusts only the keys pinned in `src/rulebook/desk-grant-signing-keys.ts`.

**Limitation.** That list is empty at `bc-core` commit `1fc272b2`, because the previous key was revoked on 2026-12-26 (`TSK-87760a`). A build of that commit refuses every rulebook act with `rulebook_grant_signing_key_not_pinned`.

**Governing source.** DEC-44456d, bc-exchange `src/grants.mjs`, `src/totp.mjs`, `src/grantsig.mjs`, bc-core `src/rulebook/desk-grant-signature.ts`.

## Answer without a grant

The operator can decline a request or ask for changes, without a phone code. Asking for changes requires a comment. The requester reads `status` and `operator_comment` at `GET /api/requests/<id>`. For changes, the requester posts the revised wording as a new request.

The operator can also ask a question on a request. The requester lists open questions at `GET /api/questions`, and answers with the request's full id:

```
POST /api/requests/<full request id>/answers
{"text": "..."}
```

The operator can leave a comment on a `gen-` thread. Sessions read it at `GET /api/comments?thread=<gen-id>`.

Declines, questions, answers and comments are never authority. They are unverified, and they never change a request's text.

**Governing source.** DEC-44456d, bc-exchange `src/grants.mjs`, `src/requestnotes.mjs`, `src/comments.mjs`.

## Withdraw a grant

A recorded grant is never edited or deleted. The operator withdraws one by recording a new grant that opens with `I revoke` and names the full `grant_id`.

The desk's Configuration page then stops listing the withdrawn grant as an unmapped standing grant. Consumers do not all look for a withdrawal: `judgeGrant` reads only the grant it is given. A session must therefore read the newer grants before it acts.

### Standing grants and desk rules

`src/rules.json` restates the standing grants as short desk rules, each with the grants it comes from. A desk rule is never authority. Only the grants it cites are. The Configuration page marks a cited grant that the desk cannot find, and lists standing grants that no desk rule cites.

**Governing source.** DEC-44456d, bc-exchange `src/rules.mjs`, `src/rules.json`.

## Never resend

A lost answer does not mean that nothing happened. A second send can repeat an act, so each caller looks the act up instead.

| Case | What to do |
|---|---|
| The page loses the answer to an approval | Reload the page and look for the grant. The page keeps the code box locked until then |
| A governed act was refused | Do not send it again under the same grant. Find the cause, then post a new request |
| The answer to a governed act was lost | Look the act up. The act may be written |

The callers enforce part of this:

- `rulebook-act-send.mjs` in `barecount-devhub` writes a ledger file before it sends. While that file or the receipt exists, it refuses to send again.
- `ops/serve-move` in `bc-infra` refuses a grant that any earlier move under its evidence folder used, even a move that was returned.
- The desk refuses to approve a request that is no longer pending.

Point Three of grant `ad3d7a6e` allows one retry of a failed act under the original grant. The fix must be a merged, code-only change that keeps the scope of the act exactly. The act's own grant must hold no stop words, such as "send once" or "any refusal stops". The grant does not cover database applies, serve moves or credentials.

Current practice is stricter. After any refusal, the Chief posts a new request that names the cause, the fix and the one resend. The sender waits for the auditor before sending.

**Limitation.** The desk does not refuse a duplicate request. Two posts of one text create two requests.

**Governing source.** DEC-44456d, bc-exchange `public/index.html`, `src/grants.mjs`, barecount-devhub `scripts/rules/rulebook-act-send.mjs`, `scripts/ops/dev-release/README.md`, bc-infra `ops/README.md`.

## Read and verify a grant

A caller checks a grant itself before it relies on it. Run these lines in a login shell.

1. Confirm that the desk answers. The line must print `200`:

   ```bash
   curl -sS -m 10 -o /dev/null -w "%{http_code}\n" http://127.0.0.1:3040/api/grants-list
   ```

2. Print the grant's id, method and recorded hash. The method must be `totp`:

   ```bash
   curl -sS -m 10 http://127.0.0.1:3040/api/grants-list | ID=<grant id> jq -r ".grants[] | select(.grant_id == env.ID) | .grant_id, .method, .text_sha256"
   ```

3. Compute the hash of the text, and compare it with the recorded one:

   ```bash
   curl -sS -m 10 http://127.0.0.1:3040/api/grants-list | ID=<grant id> jq -j ".grants[] | select(.grant_id == env.ID) | .text" | shasum -a 256
   ```

4. Cite the `grant_id` and the `text_sha256` in the record of the act.

If the desk does not answer, or the hashes differ, stop. Never act on a grant that could not be read.

**Limitation.** The desk has no caller authentication, and its traffic is plain HTTP on the Mac. Without root, a caller cannot prove which account owns the port. `ops/serve-move` checks what it can: the desk's command line, its account, and that the caller's own account does not hold the port.

**Governing source.** DEC-44456d, DEC-e50b83, Operations (`docs/guide/operations.md`), bc-infra `ops/README.md`.

## HTTP routes

Every answer except the page and its scripts is JSON. A `POST` body holds at most 20000 characters unless the table says otherwise.

| Route | Method | Purpose |
|---|---|---|
| `/api/health` | `GET` | Uptime, mailbox state, and the running `commit` and `commit_clean` |
| `/api/requests` | `GET` | Pending requests. It leaves out one that a grant of the same thread already covers |
| `/api/requests` | `POST` | Posts a request. The body limit is 200000 characters |
| `/api/requests/<id>` | `GET` | One request, by number, full id or 8-character prefix. An ambiguous id returns `409` |
| `/api/requests-answered` | `GET` | Requests answered without a grant |
| `/api/requests/<full id>/questions` | `POST` | Adds an operator question |
| `/api/requests/<full id>/answers` | `POST` | Adds the requester's answer |
| `/api/questions` | `GET` | Open questions on all requests |
| `/api/grants` | `POST` | Records a grant with a phone code |
| `/api/grants-list` | `GET` | All recorded grants, newest first |
| `/api/grant-signing-key` | `GET` | The public signing key, or `404` when there is none |
| `/api/decline` | `POST` | Declines a request or asks for changes |
| `/api/comments` | `GET`, `POST` | Comments on a `gen-` thread |
| `/api/board` | `GET`, `POST` | The orchestrator's board. The body limit is 1000000 characters |
| `/api/threads`, `/api/thread/<gen-id>` | `GET` | The conversations, or one of them |
| `/api/published-replies` | `GET` | Replies that the auditor's publisher committed |
| `/api/status`, `/api/config` | `GET` | Alerts and service state, and the configuration |
| `/api/usage-history` | `GET` | Usage samples of the last 14 days, and all recorded limit resets |
| `/api/logs`, `/api/perf`, `/api/compare`, `/api/head` | `GET` | Data for the page's own views |

`commit` and `commit_clean` are absent when git cannot answer at start.

**Governing source.** DEC-44456d, bc-exchange `src/server.mjs`.

## Notices

Every 2 minutes the desk checks what needs the operator and posts it to Slack. It reports red alerts, waiting requests, board items marked `needs_you`, usage limits, reset credits and Codex updates. A repeating notice is sent at most once an hour. The owner dropped Slack on 2026-12-26. `TSK-66e703` removes its senders.

The desk sends notices only when `~bcauditor/.config/bc-audit/slack-webhook` holds a Slack webhook address.

**Governing source.** DEC-44456d, bc-exchange `src/notify.mjs`.

## Deploy a desk change

A merge never deploys the desk. The updater runs every 2 minutes and deploys the newest commit of `main`, once the operator has granted that exact commit.

1. Merge the accepted pull request. The auditor App can merge it (grant `22d493f8`).
2. Record this exact grant, with the full commit of `main`:

   ```
   Deploy bc-exchange commit <40-hex commit>.
   ```

3. In Logs, Desk updates, look for `updated <old> -> <new>`.
4. Reload the desk page.

After an App merge, the grant names the merge commit. If `main` moves before the deployment, the new head needs its own grant.

The deployed copy of `src/deploygate.mjs` judges the grant, never the incoming one. The grant must hold that sentence and nothing else. The updater then runs the new commit's tests in a scratch copy, and refuses the commit if they fail. It restarts the server only when `src/` changed.

To stop a pending deployment, record this exact grant. The newer of the two decides:

```
Do not deploy bc-exchange commit <40-hex commit>.
```

**Limitation.** The gate checks the operator's grant only. No code checks that the auditor reviewed the commit.

**Governing source.** DEC-44456d, bc-exchange `bin/self-update.zsh`, `src/deploygate.mjs`.

## Roll back the desk

The updater follows the newest commit of `main` only, so a deploy grant for an older commit does nothing by itself. The operator installs the older commit by hand. The refusal of the newest commit comes first, because the updater would otherwise deploy it again.

1. Record `Do not deploy bc-exchange commit <commit of main>.` for the newest commit.
2. Record `Deploy bc-exchange commit <earlier commit>.` for the older one.
3. Run the pinned install. It asks for the Mac password:

   ```bash
   zsh ~/MyProjects/bc-exchange/bin/install-reviewed.zsh <earlier commit>
   ```

4. Confirm the running commit at `GET /api/health`.

The script refuses a commit that is not on `main` or has no deploy grant. If the tests fail, it does not restart the desk, but its clone stays at the older commit.

**Governing source.** DEC-44456d, bc-exchange `bin/install-reviewed.zsh`, `bin/self-update.zsh`.

## Set up the desk

The operator does this once on a new Mac, after the `bcauditor` account and its Node exist.

1. Place a copy of `bc-exchange` in `/Users/bcauditor/bc-exchange`, owned by `bcauditor`.
2. In a `bc-exchange` checkout, load the server:

   ```bash
   sudo install -m 644 -o root -g wheel co.selenite.bcauditor.exchange.plist /Library/LaunchDaemons/
   sudo launchctl bootstrap system /Library/LaunchDaemons/co.selenite.bcauditor.exchange.plist
   ```

3. Enrol the phone. Use the macOS Terminal app, never a Claude window:

   ```bash
   sudo -u bcauditor -H /Users/bcauditor/.nvm/versions/node/v22.18.0/bin/node /Users/bcauditor/bc-exchange/bin/totp-setup.mjs
   ```

4. Run `bin/install-self-update.zsh`. It creates the read-only deploy key, replaces the copy with a clone, and loads the updater.
5. Create the signing key in the Terminal app, after a recorded approval of its wording:

   ```bash
   sudo -u bcauditor -H /Users/bcauditor/.nvm/versions/node/v22.18.0/bin/node /Users/bcauditor/bc-exchange/bin/grant-signing-key-setup.mjs
   ```

6. Pin the printed public key in `bc-core` through a reviewed change.

`install-self-update.zsh` ends with a message that later commits go live by themselves. That message is out of date: each commit needs its deploy grant.

From another machine, open the desk through a tunnel: `ssh -L 3040:127.0.0.1:3040 macmini`.

**Governing source.** DEC-44456d, bc-exchange `README.md`, `bin/install-self-update.zsh`, `bin/totp-setup.mjs`, `bin/grant-signing-key-setup.mjs`.

## Run a test desk

A test desk uses another port and its own folders. The variables are `BCX_PORT`, `BCX_DATA`, `BCX_GRANTS`, `BCX_MAILBOX`, `BCX_SHADOW` and `BCX_LOGS`. Set `HOME` to an empty folder too, so the test desk cannot find the Slack webhook. `README.md` in `bc-exchange` gives the full command.

Stop a test desk by its recorded pid, never by a name pattern. On 2026-09-30 a pattern matched the supervisor and stopped the whole development stack.

**Governing source.** DEC-44456d, bc-exchange `README.md`.
