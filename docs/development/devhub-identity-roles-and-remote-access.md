---
id: devhub-identity-roles-and-remote-access
order: 38.7
title: "DevHub Identity, Roles and Remote Access"
status: drafting
authority: authoritative
depends_on: [devhub, the-controller-operating-model, dev-workstation-mac-mini, security-operations]
governing_sources:
  - DevHub
  - The Controller Operating Model
  - Development Workstation: Mac Mini and Laptop
  - Security Operations
governing_adrs:
  - DEC-ebf0b4 (Session Discipline and Data Integrity Rules; D268 self-audit at session close)
  - DEC-e50b83 (D046 — Port reservation table)
  - DEC-6be41d (credential map and rotation helper; credentials never in DevHub)
  - DEC-ecd55c (Credentials in AWS Secrets Manager)
  - DEC-44456d (Codex on the Mac under the bcauditor account)
  - DEC-081931 (the permanent gen- exchange family)
errata_referenced: []
v2_sources: []
diagrams: []
---

# DevHub Identity, Roles and Remote Access

> **Status: design, proposed.** Nothing in this chapter is built. It records the design the owner agreed in outline on 2026-12-03, grounded in barecount-devhub at `981d183b` (origin/main), for the owner's review before an ADR is recorded. The proposed ADR wording is the last section.

## Owner summary

1. DevHub today has one shared write key and believes whatever name a caller gives. Anyone nearby reads everything.
2. Each AI actor, and later each person, gets its own key from the operator. DevHub checks it on every change.
3. A permanent log records who did what, and also every refused attempt.
4. Roles limit each actor: Codex reads and replies, the designer lane changes nothing, only the operator approves or locks.
5. No name gets a public DNS record, a public endpoint or its own public certificate. Bots find nothing.
6. People and the Mac use Tailscale: USD 0 for up to 6 users, then USD 8 per user monthly.
7. Every person signs in as themselves and starts read-only. Token issue, secrets and platform writes never leave loopback.
8. Honest limit: the AI actors share one macOS user, so keys give a reliable record, not a wall.
9. Over time three small private AWS boxes replace the Mac, in this order: devhub, auditor, core.
10. The devhub box costs about USD 26 per month, always on, with shared egress. All three come to about USD 90.
11. Codex can run headless on Linux under the plan, with conditions. It stays on the Mac until a proof run passes.
12. Core (bc-core, the database, admin, portal) moves last, under its own design. Restore proofs cost about USD 1.30 per run.
13. SSM stays the admin door. A NAT instance (about USD 6.40) beats VPC endpoints (USD 28.50 or more).
14. The owner decides names, certificate, key custody, the database change, the port, the boxes, budgets and the ADR.

## Current state (grounded at 981d183b)

### The write gate

- `src/lib/write-token.js` holds one shared token. DevHub creates `~/.config/devhub/write-token` on first start (`ensureToken`, lines 38-45).
- The token is 32 random bytes as hex, in a mode-600 file inside a mode-700 folder. DevHub refuses to start if others can read the file (`assertPrivate`).
- `src/index.js:71` mounts `installWriteGate` (lines 102-117) before every route.
- Every request other than GET, HEAD and OPTIONS needs the token. It comes in the `x-devhub-token` header or the `devhub_write` cookie.
- The gate compares the token in constant time (`sameToken`).
- The cookie comes from `/auth/pair` (`write-token.js:103-104`). The operator pastes the token once, and the browser keeps the cookie for a year.
- The cookie is `httpOnly` and `SameSite=Strict`. It counts only when the request's `Origin` host equals its `Host`.
- The MCP server, the scripts under `scripts/` and the memory-write hook all read the same file through `devhubHeaders()`.
- Two callers read the file directly: `scripts/claude-hooks/memory-write-hook.js:20` and `scripts/exchange/gen-publish.sh:38`.
- The file comment states the accepted boundary. The token stops other macOS accounts, such as `ghrunner` and `bcauditor`.
- The same comment says reads stay open to any local caller.
- Seven routes also check a custom `X-DevHub-Action` header, for example `/api/servers/:key/:action`. That header stops cross-site form posts. It says nothing about identity.

### Who the caller is: self-declared

- The MCP server takes its actor from `DEVHUB_ACTOR` or `USER` (`src/mcp-server.js:25`). It sends that name as `actor_name`.
- `~/bc-stack/claude-mcp-setup.sh` sets `DEVHUB_ACTOR` to the operator's name. So every Claude session reports the same actor.
- A unit open (`POST /api/projects/:slug/sessions`, `src/routes/projects.js:161`) takes `actor_name`, `role_code` and `controller_code` from the body.
- `checkSessionOpen` checks their shape and that the controller exists. It does not check who asks. Any token holder can open a unit for any controller.

### The session-to-controller binding

- The `controller` table (`src/lib/controllers.js:44`) has a unique `controller_code` and a `status_code`.
- The `sessions` table carries `role_code`, `controller_code` (a foreign key to `controller`), `claude_session_id` and `task_uid` (lines 57-60).
- A /clear gives a Claude session a new id. The rebind route (`src/routes/controllers.js:116`) then records an append-only `session_rebind` row.
- Two triggers, `trg_session_rebind_continues` and `trg_sessions_claude_session_id_once`, refuse anything but a continuation.
- `src/lib/session-rebind.js` says plainly that a re-bind is the caller's own attestation, the same trust as a unit open.
- This binding is the hook for identity. A credential tied to a controller can require that controller on every write that names a unit.

### The MCP server

- `.mcp.json` starts `/bin/zsh scripts/mcp-server-launch.zsh` as a stdio server. `DEVHUB_URL` defaults to `http://localhost:4000`.
- The launcher sets `BC_DEV_SECRETS_PROFILE` from bc-infra's reader and then runs `node src/mcp-server.js`.
- Every DevHub read and write from the MCP tools goes over HTTP to `DEVHUB_URL`, with `devhubHeaders()` (`src/mcp-server.js:24-44`).
- The MCP server never opens `data/devhub.db` itself. So one HTTP gate covers every MCP write.
- Some tools act outside DevHub, from inside the MCP server, and touch no DevHub route.
- The first is `devhub_get_cognito_token`, through `fetchCognitoIdToken` and the secrets identity (`src/mcp-server.js:18, 101, 2401`).
- The others post to bc-core: the chain-status update call (line 2762) and the metric drive and preflight (`src/lib/metric-drive.js`, `src/lib/metric-preflight.js`).
- These tools stay local because the MCP server is a stdio child of a Claude session on the Mac.

### Bind address, port and the relays

- `src/index.js:61-64` reads `PORT`, default 4000, and `HOST`. With no `HOST`, DevHub listens on every interface.
- On the Mac, `~/bc-stack/process-compose.yaml` sets `HOST=127.0.0.1` and `PORT=4000`.
- `~/bc-stack/install-relays.sh` installs `socat` launch agents for port 4000. They forward the cable address and the Mac's Tailscale address to `127.0.0.1:4000`.
- At reading time (2026-12-03T02:30Z) `com.barecount.relay-ts-4000` was running and `com.barecount.relay-4000` was not.
- Consequence one: every tailnet device reads every DevHub page and GET route with no identity.
- Consequence two: a relayed request arrives from `127.0.0.1`. DevHub cannot tell it from a local one by its source address.

### Codex

- Codex runs as the macOS account `bcauditor`. It cannot read the operator's mode-600 token file.
- Its replies reach DevHub through the bc-exchange desk on `127.0.0.1:3040`.
- `src/lib/desk-identity.js` checks that `bcauditor` owns the listening socket, before and after each read. Only then does DevHub trust a reply.
- Codex is the one actor that an operating-system account already isolates.

### The private network today

Tailscale runs on the Mac with MagicDNS on. It had one peer at reading time (2026-12-03, `tailscale status`, read-only). The relays above use it.

## Design

### Point 1: a per-actor credential, verified on every write

- **Actors.** Each actor has one row: the operator, the Chief, each controller and lane, Codex and the designer lane.
- **System actors.** The bc-driver delivery, the watcher and the check runner each get their own row too. People come later.
- **Controller tie.** An AI actor that acts for a controller carries that `controller_code`.
- **Issue.** The operator issues each credential with a localhost-only command, for example `npm run actor:issue -- <actor_code>`.
- **The secret.** It is 32 random bytes, shown once. The command writes it to `~/.config/devhub/actors/<actor_code>.token` at mode 600.
- **Codex's key** goes into the `bcauditor` home instead.
- **Storage.** DevHub keeps only a lookup prefix and the SHA-256 of the secret. A fast hash suffices because the secret is random, not a password.
- **Present.** The caller sends `x-devhub-token: dha_<prefix>_<secret>`. The shared token keeps working as the owner's admin actor during the move.
- **Verify.** A new gate replaces `installWriteGate`. It finds the credential by prefix and compares the hash in constant time.
- **Refuse.** The gate refuses a revoked or expired credential. It then loads the actor and role and checks the route's class (point 2).
- **Log.** The gate writes one actor-log row for every call it judges, allowed or refused.
- **Name.** The server replaces `actor_name` in every body with the verified actor. A caller can no longer name itself.
- **Tie to the controller.** An actor with a `controller_code` may open units only for that controller.
- **Own units only.** Every write that names a unit must name a unit of that controller. This covers checkpoints, closes and rebinds.
- **No new attestation.** The existing `sessions.controller_code` and `session_rebind` rows carry the binding. The caller attests nothing new.
- **Which key a session uses.** The MCP server reads the key of the controller that `devhub_session_open` names. On one macOS user this is a convention, not a barrier.
- **Rotate and revoke.** A re-issue writes a new credential row and revokes the old one. Revocation sets a column once and never deletes.

### Point 2: roles and route classes

Every route belongs to exactly one class. A role holds grants of whole classes, plus a few named routes. The full table follows below.

| Class | Meaning |
|---|---|
| read | GET pages and APIs with no side effect beyond starting a stale local scan |
| local-read | GET routes that show where credentials live, host state or AWS inventory; local listener only |
| lane-write | changes a lane makes to its own work: tasks, checkpoints, plans, records, messages |
| operator-only | approvals, locks, state changes, deletes, catalogue edits, bulk loads |
| localhost-only | writes that reach the host, AWS, secrets or the platform; local listener only, for any role |

There are three roles (owner, 2026-12-03). A role says how much an actor may do. A **scope** on the actor's credential narrows a contributor to its own work.

| Role | Who | Grants | Notes |
|---|---|---|---|
| **admin** | the owner only | every class | operator-only acts also need the second factor (see "The isolation limit"). No AI actor is ever admin. |
| **contributor** | the AI actors: the Chief, each controller and lane, Codex, system callers | read, lane-write; local-read for the Chief only | narrowed by scope, below. Approvals, locks, deletes and catalogue edits stay with admin. |
| **viewer** | the team (people), and the Antigravity designer lane | read | the starting role for every person; writes nothing |

Contributor scopes:

| Scope | Applies to | May write |
|---|---|---|
| own-controller | the Chief, each controller and lane | units, tasks, plans, checkpoints, records and messages of its own controller only |
| exchange | the auditor (Codex) | `POST /api/exchange/messages` and `/:uid/ack` only |
| system:&lt;name&gt; | one system caller each (the delivery route, the liveness tick and watcher, rule check results) | its named routes only |

localhost-only routes stay local for every role, admin included.

- The log records every refused call with its reason: `unknown_credential`, `revoked`, `class_not_granted`, `not_own_controller` or `localhost_only`.
- The gate refuses a route missing from the catalogue to every role but the operator.
- A test fails the build when a route has no class.

### Point 3: remote access, private only

The name `devhub.barecount.com` exists for unification only. It must never be publicly reachable or discoverable.

**Rejected outright, one line each:**

- **A public identity-aware front door** (Cloudflare Access, an AWS load balancer with Cognito, AWS Verified Access): rejected, since each leaves a public, scannable endpoint.
- **A private CA, including AWS Private CA:** rejected. The AWS one has a monthly fee, and any private root needs installing on every device.
- **AWS Client VPN with a private Route 53 zone:** rejected. It charges per endpoint-hour and per connection-hour, and exposes a public VPN endpoint.
- **Cloudflare WARP with private network routing:** rejected. It can stay non-public, but adds a vendor, a connector and a client per device.

**Primary choice: the Tailscale tailnet, with Tailscale Serve and Tailscale's own HTTPS certificate.**

- DevHub gets a second listener on a new reserved loopback port, the remote listener.
- `tailscale serve` publishes that port to the tailnet only. `tailscale funnel` is the public variant and stays forbidden.
- People reach DevHub by the tailnet name `<machine>.<tailnet>.ts.net`, through MagicDNS.
- The operator first renames the Mac's tailnet machine to a neutral name, since the certificate carries that name.
- Tailscale issues and renews the certificate with no work from the team.
- The certificate appears in the CT logs under the tailnet's random `ts.net` label. That label names neither BareCount nor barecount.com.
- The name does not resolve or route outside the tailnet. A scanner reading the CT log learns one machine name and has nothing to reach.
- Serve adds `Tailscale-User-Login` and `Tailscale-User-Name` to each request from a person's device (Tailscale KB 1312, read 2026-12-03).
- Serve adds no identity for tagged devices. The remote listener refuses such requests.
- The tailnet policy grants the DevHub port only to a `group:devhub` of named people. Device approval and key expiry stay on.
- Why this over the wildcard: no barecount.com DNS credential on the Mac, no renewal to run, no TLS terminator, and identity headers included.
- The one cost: the browser shows the `ts.net` name, not `devhub.barecount.com`.

**Fallback: one free wildcard certificate for `*.barecount.com` from `Let's Encrypt`, by a DNS-01 challenge.** It applies only if the owner wants the browser to show `devhub.barecount.com`.

- No public A or CNAME record exists for the name.
- Tailscale split DNS sends `barecount.com` lookups from tailnet devices to a small resolver on the Mac.
- That resolver answers only `devhub.barecount.com`, with the Mac's tailnet address.
- The CT logs show only `*.barecount.com`. That reveals nothing new, since barecount.com is the public company domain.
- Renewal every 90 days needs a DNS-edit credential for barecount.com on the Mac. That credential could repoint the public website.
- A stolen wildcard key could impersonate any barecount.com host.
- The fallback also needs a TLS terminator on the tailnet address.
- Identity then comes from the Tailscale local API (`whois`), not from Serve's headers.

**Monthly cost** (source: tailscale.com/pricing, read 2026-12-03):

| Option | Monthly cost |
|---|---|
| Primary: tailnet, Serve, Tailscale certificate | USD 0 on the Personal plan (up to 6 users, unlimited user devices); USD 8 per user per month on the Standard plan. Whether a company team may stay on Personal is unverified; plan on Standard for people beyond the operator. AI actors run on the Mac and are not tailnet users. |
| Fallback: adds the wildcard certificate | Same Tailscale cost; the certificate costs USD 0 |

### Network access is not identity

- The tailnet admits a device to the door. It does not make a caller an actor.
- Read-only start: the remote listener maps `Tailscale-User-Login` to a person actor through `actor.network_login_text`.
- It refuses unknown logins and tagged devices, and allows only the `read` class.
- A program on the Mac could forge that header against the loopback port. It would gain only reads, which local callers already have.
- Before any person gets a write role, DevHub adds its own per-person sign-in on the remote listener.
- That sign-in uses a passkey, which the operator registers for the person and which stays on the person's device.
- The signed-in person must match the tailnet login, or the listener refuses the call.
- Passkeys cost nothing. The library is a new npm dependency and needs the owner's yes.

### Point 4: localhost-only routes, and how DevHub enforces them

Localhost-only means served only by the local listener on `127.0.0.1:4000`, for every role including the operator.

- **MCP-server tools:** `devhub_get_cognito_token`, the chain-status update call, and the metric drive and preflight. None of them is a DevHub route.
- **A guard test** fails the build if any route calls `fetchCognitoIdToken` or posts to bc-core.
- **Credential and secret routes:** the credential probe and the vendor-billing read of billing keys from Secrets Manager.
- **Host and AWS routes:** the AWS inventory read, the S3 backup, server start and stop, and the full machine check.
- **Local file routes:** the code scan, the ISO archive check, the memory-write hook routes, the docs-registry reload and `/auth/pair`.
- **Local-read pages:** `/secrets`, `/access`, `/tools`, `/servers`, `/api/servers`, `/api/machine`, `/machines`, `/storage` and `/vendors`.

These measures enforce it. None of them is the front door.

1. **Separate listeners.** The remote listener is its own Express app and mounts only `read` routes.
2. **Not mounted means 404.** A localhost-only route does not exist on the remote listener at all.
3. **A class check.** Both listeners run the same gate. On the remote listener, it refuses and logs every `local-read` or `localhost-only` route.
4. **No trust in the source address.** Relayed and proxied requests arrive from `127.0.0.1`, so the address proves nothing.
5. **Relays go first.** The operator removes the `socat` relays for port 4000 before remote access opens.
6. **The laptop moves.** It then reaches DevHub through the tailnet door like everyone else.

### Point 5: people start read-only

- Every new person actor starts with the `viewer` role.
- Person write roles come later, and only after the passkey sign-in exists.

### Point 6: later, DevHub on AWS

- The design does not depend on the Mac.
- The section "Hosting" below gives the boxes, their costs and what stays on the Mac.

## Hosting: from the Mac to three small private AWS boxes

Over time the stack leaves the Mac for three small private boxes in ap-south-1. The order is devhub, then auditor, then core.

### The existing pattern: the Odoo box

- `~/bc-stack/odoo.sh` (installed from bc-demo `ops/aws/`) starts and stops one EC2 instance on demand.
- It administers the box only through SSM (`aws ssm send-command`, `start-session` port forwards). No SSH and no open admin port exist.
- `odoo.sh down` confirms the instance stopped and nothing listens on the forwarded port, or it fails.
- Read on 2026-12-03 (`aws ec2 describe-instances`, read-only): the Odoo box is a `t3.medium` with a public IPv4 address.
- That public address is the part the new boxes must not copy. The Odoo world serves a public URL by an earlier owner decision.

### The three boxes

| Box | Runs | Order | Proposed size |
|---|---|---|---|
| devhub | DevHub and its SQLite database | first | `t4g.medium` (2 vCPU, 4 GiB) |
| auditor | Codex as its own Linux user, and the bc-exchange desk | second, only after a Linux proof run | `t4g.medium` (2 vCPU, 4 GiB) |
| core | bc-core, Postgres, Redis, bc-admin, bc-portal | third, under its own design | `t4g.large` (2 vCPU, 8 GiB) at least |

- **Network:** all three sit in private subnets with no public IP. Security groups allow only the box-to-box ports inside the VPC.
- **Admin:** SSM Session Manager only, as on the Odoo box.
- **Docker:** core runs Docker natively on Linux. Colima stays a Mac tool.
- **Disks:** encrypted gp3, a daily EBS snapshot, and the existing S3 copy for `devhub.db`.
- **Core is outline only.** The live database moves with it, so it needs the database protocol, grants, a rollback and its own owner decision.
- **Restore proofs** stay on the Mac, or run on a throwaway larger box (see the cost table).

### Can Codex run headless on a Linux box?

What the Mac shows (read-only, no secrets read, 2026-12-03):

- `/opt/homebrew/bin/codex` is the Homebrew cask build, `codex-cli 0.171.0`.
- The `bcauditor` home is private (mode 700), so this check read neither its configuration nor its sign-in file.
- The operator's notes record that Codex signs in as the `bcauditor` account on a paid ChatGPT plan.
- The same notes record that a headless daemon runs one Codex session per gen- thread, with `codex exec` and then `resume`.

What OpenAI states (read 2026-12-03):

- The Codex CLI page offers a standalone installer "for macOS and Linux" (learn.chatgpt.com/docs/codex/cli).
- The latest release, `rust-v0.173.0` of 2026-12-02, ships `codex-aarch64-unknown-linux-musl` (github.com/openai/codex releases). That build fits a Graviton box.
- For a headless machine on a ChatGPT plan, the auth page recommends `codex login --device-auth` (learn.chatgpt.com/docs/auth).
- Device-code login is in beta. A workspace admin must first allow it in the workspace permissions.
- The same page offers a second route: copy `~/.codex/auth.json` from a machine with a browser.

Verdict:

- **Feasible, with conditions.** Linux on arm64 has a build, and headless sign-in exists for ChatGPT plans.
- **Condition one:** the workspace admin enables device-code login, or the operator copies the sign-in file by hand.
- **Condition two:** the Mac-only parts of the auditor service need a Linux port.
- **Those parts:** the Homebrew upgrade script and its signature check, the launchd daemon, and the desk's macOS socket checks.
- **Until a proof run passes on a box, Codex and the desk stay on the Mac.**

### Sizes and monthly costs

Prices come from the AWS Price List API (`aws pricing get-products`, region ap-south-1, on-demand Linux), read on 2026-12-03. Always on means 730 hours a month. Off-hours means a weekday window of 242 hours (11 hours on 22 weekdays).

| Item | Unit price | Always on | Weekday window |
|---|---|---|---|
| `t4g.small` (2 vCPU, 2 GiB) | USD 0.0112 per hour | USD 8.18 | USD 2.71 |
| `t4g.medium` (2 vCPU, 4 GiB) | USD 0.0224 per hour | USD 16.35 | USD 5.42 |
| `t4g.large` (2 vCPU, 8 GiB) | USD 0.0448 per hour | USD 32.70 | USD 10.84 |
| gp3 volume | USD 0.0912 per GB-month | 30 GB: USD 2.74; 100 GB: USD 9.12 | the same (a stopped box still pays for its disk) |
| EBS snapshots | USD 0.05 per GB-month | 10 GB: USD 0.50; 50 GB: USD 2.50 | the same |
| S3 copy of `devhub.db` | USD 0.025 per GB-month | under USD 0.10 | under USD 0.10 |
| SSM Session Manager | no charge for EC2 | USD 0 | USD 0 |
| Data transfer out | small; not priced here (unverified) | — | — |

| Box | Always on (approximate) | Weekday window (approximate) |
|---|---|---|
| devhub: `t4g.medium`, 30 GB, snapshots | USD 19.60 | USD 8.70 |
| auditor: `t4g.medium`, 30 GB, snapshots | USD 19.60 | USD 8.70 |
| core: `t4g.large`, 100 GB (assumed; set by the database size), snapshots | USD 44.30 | USD 22.50 |
| shared egress: NAT instance (next section) | USD 6.40 | USD 2.60 |
| devhub alone, with egress | USD 26 | USD 11 |
| all three, with egress | USD 90 | USD 42 |
| one restore proof on a throwaway `m7g.2xlarge` (8 vCPU, 32 GiB, USD 0.2333 per hour), about 3 hours, with a 200 GB scratch volume for a day | about USD 1.30 per run | — |

### Egress: a NAT instance or VPC endpoints

The boxes still need outbound traffic: SSM, GitHub, the npm mirror (CodeArtifact), Secrets Manager and, if used, Tailscale.

- **NAT gateway:** USD 0.056 per hour, about USD 41 per month before data. Out on cost.
- **VPC interface endpoints:** USD 0.013 per endpoint-hour, about USD 9.50 per endpoint per month in one zone, plus USD 0.01 per GB.
- **What SSM alone needs:** three endpoints (`ssm`, `ssmmessages`, `ec2messages`), about USD 28.50 per month.
- **What CodeArtifact adds:** two more (`codeartifact.api`, `codeartifact.repositories`), about USD 19 per month. The S3 gateway endpoint costs nothing.
- **What endpoints cannot do:** GitHub has no VPC endpoint. The boxes would still need a NAT for GitHub.
- **NAT instance:** a `t4g.nano` (USD 0.0028 per hour) with one public IPv4 address (USD 0.005 per hour) and an 8 GB disk. About USD 6.40 per month always on.
- **Recommendation: one shared NAT instance.** It has a public IPv4 address but no inbound rule, no DNS name and nothing to serve. The working boxes have no public IP.

### Access for people and the Mac: SSM port forwarding or Tailscale

Box-to-box traffic stays inside the VPC and needs neither option. The question covers people and the Mac.

**SSM Session Manager port forwarding:**

- It costs nothing, IAM records each session, and `odoo.sh` already uses it for port 8100.
- Sessions end after 20 minutes idle by default. The owner can set 1 to 60 minutes (AWS docs, read 2026-12-03).
- Sessions have no maximum duration by default. If set, the maximum is 1 to 1,440 minutes.
- The docs do not say whether port-forward traffic resets the idle timer. Plan for drops.
- The Mac's MCP servers, hooks and every Claude session need a stable link to DevHub.
- **A reconnect wrapper** would be a launchd agent that keeps `aws ssm start-session` open on `127.0.0.1:4000` and restarts it on exit.
- **What the wrapper means:** every drop fails the calls in flight for a few seconds, and the watchdog sees short outages.
- **The wrapper also needs** a valid AWS sign-in on the Mac at all times, so short-lived roles must renew without a person.
- **For people:** each person needs an IAM identity in the AWS account, the AWS CLI and the session plugin.
- **Identity:** every forwarded call reaches DevHub from the box's own loopback, so DevHub's own sign-in must name the person.

**Tailscale on the boxes:**

- It costs USD 0 for up to 6 users on the Personal plan, and boxes count as tagged resources, 50 per plan (tailscale.com/pricing, read 2026-12-03).
- Connections are stable and reconnect by themselves. People sign in with their own SSO account.
- Serve supplies per-person identity headers, and nobody needs an AWS identity.
- It adds one vendor and one account to guard. It also needs outbound traffic through the NAT instance.

**Recommendation: Tailscale for people and the Mac, SSM for administration only.**

- The trade-off: one extra free vendor, against a reconnect wrapper plus an AWS identity for every person.
- SSM stays the admin door and the break-glass path to every box.
- **Fallback:** SSM only, with the reconnect wrapper on the Mac and no people beyond the operator.

### The off schedule against the fleet's dependence on DevHub

What stops while the devhub box is off:

- **Sessions:** boot, open, plan, checkpoint and close all fail with "DevHub unreachable". No controller can open a unit.
- **MCP tools:** every tool that reads or writes DevHub fails. Tasks, plans, messages and deliverables stop.
- **Controller exchange:** messages between controllers and the bc-driver delivery stop.
- **The gen- exchange:** publishing needs an open DevHub session, so landings to Codex stop.
- **The commit hook** (`commit-msg-check.js`) fails open for an unreachable DevHub and records an incident. Commits still land, without the session check.
- **The memory-write hook** writes to its outage log, which DevHub imports later.
- **The watchdog** alerts at 2 minutes and writes its stop flag at 10. Without a schedule it would page every night.
- **The Mac-local tools** keep working: the Cognito token tool, the chain-status call and the metric drive run in the MCP server on the Mac.

The fleet runs at night by design: night-shift audits and the Chief's autonomous queue.

- **Recommendation: the devhub box always on,** about USD 26 per month with egress.
- **Resize path:** a stop, a type change and a start move it to `t4g.large` if memory runs short. The step is reversible.
- **Alternative, if the owner prefers savings:** a weekday window, for example 03:00-15:00 UTC, with an on-demand wake.
- **The wake:** a `devhub.sh up|down|status` on the Mac, modelled on `odoo.sh`, starts the box when a session needs it.
- **The window's cost:** the watchdog must learn the window, and every night session must wake the box first.
- **The core box** can take a window more easily, once night work no longer needs the platform.

### Names across the machines

- **Primary (Tailscale):** each box's tailnet machine name is its role: `devhub`, `auditor`, `core`. One tailnet suffix unifies them.
- **Fallback names:** split DNS answers `devhub.barecount.com`, `auditor.barecount.com` and later `admin` and `app` with private addresses only.
- **Fallback cost:** the wildcard key would then sit on more than one machine.
- **Never:** a public DNS record or a public certificate for a single host name.

### While Codex stays on the Mac

How the devhub box reaches what it needs on the Mac:

- **The desk at :3040:** over the tailnet, through the Mac's `auditor` name and `tailscale serve`.
- **Desk identity:** `src/lib/desk-identity.js` checks the socket owner on the same host, and that check cannot run from the box.
- **Desk identity, replacement:** the desk signs each answer with a key only `bcauditor` holds, and DevHub verifies the signature. That needs its own design.
- **Verdicts:** `src/lib/codex-threads.js` and `src/lib/codex-verdicts.js` already read the committed exchange in bc-external-audit. The box keeps its own clone and fetches from GitHub.
- **Repositories:** code scans, program records and ADR reads need repository clones on the box, fetched from GitHub with a read-only key.
- **The MCP server:** it stays on the Mac, launched by each Claude session, with `DEVHUB_URL` set to the box's name.
- **Hooks:** the commit, memory-write and stop hooks on the Mac read `DEVHUB_URL` too.
- **Memory:** the memory folder stays on the Mac. DevHub can no longer read it directly.
- **Memory, replacement:** the memory-write hook already posts each write. A small Mac reporter, a system actor, posts the folder snapshots that close checks need.
- **Mac host pages:** the servers, schedules, machine health, ISO archives and shared-copies pages describe the Mac.
- **Mac host pages, replacement:** the same Mac reporter posts those facts, or the pages retire. Server start and stop stays a Mac command.
- **Localhost-only acts on the box:** the credential probe, billing read, inventory read and backup would use the box's instance role.
- **That role** needs its own least-privilege design. Until then those acts stay on the Mac.

What still runs on the Mac after the devhub move:

- Codex and the desk, as `bcauditor`, until the auditor box passes its proof run.
- Every Claude session, with its MCP server, and the hooks.
- The Cognito token tool, the chain-status call and the metric drive, inside the MCP server.
- bc-core, bc-admin, bc-portal, Postgres and Redis, until the core box.
- Restore proofs, unless a throwaway box runs them.
- The watchdog, which then probes the box's `/health`, and the Mac reporter.

## The isolation limit

- All AI actors except Codex run as one macOS user.
- Every Claude session can read every file in `~/.config/devhub/actors/`. A lane could use the Chief's or the operator's key.
- Per-actor keys therefore give attribution, not isolation. They record honest work and stop honest mistakes, but not a misbehaving agent.

Isolation would need one of these:

- **Separate macOS accounts per actor class,** as Codex has under `bcauditor`. Each account holds only its own key file.
- That is the real wall. Its cost is one Claude installation and login per account.
- **Keychain items with access control** help little here. Every Claude session runs the same signed binaries, so a per-app rule cannot separate sessions.
- **A second factor the agents cannot hold,** for operator-only acts: the bc-exchange phone code already used for grants.
- The design requires that code on every operator-only route. Approvals and locks then stay with the operator even though the key file does not.

## Route classification

- **Source:** origin/main `981d183b` (read 2026-12-03).
- **Method:** every `app.<method>(` and `router.<method>(` with a literal path in `src/index.js`, `src/lib/write-token.js` and `src/routes/*.js`.
- **Prefixes:** each router's mount prefix comes from `src/index.js:393-415, 502, 508`. Two more GET rows cover the routes registered in loops.
- **GET totals at that commit (read 2026-12-03):** 172 GET routes, of which 163 read and 9 local-read.
- **Write totals at that commit (read 2026-12-03):** 141 write routes, of which 95 lane-write, 34 operator-only and 12 localhost-only.
- **Status of the classes:** proposals for the owner. The operator-only list in particular is a judgement.

**`index.js` (pages)**

| Method | Path | Where | Class | Note |
|---|---|---|---|---|
| GET | `/health` | `src/index.js:139` | read |  |
| GET | `/artifacts` | `src/index.js:459` | read |  |
| GET | `/repos` | `src/index.js:472` | read |  |
| GET | `/iso` | `src/index.js:480` | read |  |
| GET | `/jobs` | `src/index.js:489` | read |  |
| GET | `/rules` | `src/index.js:496` | read |  |
| GET | `/rules/gaps` | `src/index.js:497` | read |  |
| GET | `/rules/contradictions` | `src/index.js:498` | read |  |
| GET | `/rules/lock-manifest` | `src/index.js:500` | read |  |
| GET | `/rules/:uid` | `src/index.js:501` | read |  |
| GET | `/glossary` | `src/index.js:505` | read |  |
| GET | `/glossary/lock-manifest` | `src/index.js:506` | read |  |
| GET | `/glossary/:uid` | `src/index.js:507` | read |  |
| GET | `/backups` | `src/index.js:509` | read |  |
| GET | `/guards` | `src/index.js:510` | read |  |
| GET | `/guards/checks` | `src/index.js:514` | read | starts a stale code scan |
| GET | `/hotspots` | `src/index.js:527` | read | may start a stale code scan |
| GET | `/ownership` | `src/index.js:539` | read |  |
| GET | `/responsibilities` | `src/index.js:540` | read |  |
| GET | `/apis` | `src/index.js:550` | read |  |
| GET | `/data` | `src/index.js:559` | read | starts a stale code scan |
| GET | `/codebase` | `src/index.js:587` | read |  |
| GET | `/machines` | `src/index.js:598` | local-read | AWS inventory; starts the inventory read when stale |
| GET | `/storage` | `src/index.js:599` | local-read | AWS inventory; starts the inventory read when stale |
| GET | `/tools` | `src/index.js:605` | local-read | lists dev pool users (Cognito) |
| GET | `/services` | `src/index.js:611` | read |  |
| GET | `/vendors` | `src/index.js:612` | local-read | vendor billing and where vendor keys live |
| GET | `/ci-runner` | `src/index.js:623` | read |  |
| GET | `/` | `src/index.js:676` | read |  |
| GET | `/project/:slug` | `src/index.js:691` | read |  |
| GET | `/project/:slug/sessions` | `src/index.js:700` | read |  |
| GET | `/search` | `src/index.js:703` | read |  |
| GET | `/decisions` | `src/index.js:708` | read |  |
| GET | `/documents` | `src/index.js:730` | read |  |
| GET | `/sessions` | `src/index.js:745` | read |  |
| GET | `/fleet` | `src/index.js:752` | read |  |
| GET | `/desk` | `src/index.js:761` | read |  |
| GET | `/reviews` | `src/index.js:769` | read |  |
| GET | `/screens` | `src/index.js:777` | read |  |
| GET | `/screens/:uid` | `src/index.js:783` | read |  |
| GET | `/liveness` | `src/index.js:791` | read |  |
| GET | `/unit` | `src/index.js:799` | read |  |
| GET | `/codex` | `src/index.js:808` | read |  |
| GET | `/usage` | `src/index.js:815` | read |  |
| GET | `/operator-directions` | `src/index.js:824` | read |  |
| GET | `/tasks` | `src/index.js:831` | read |  |
| GET | `/plans` | `src/index.js:839` | read |  |
| GET | `/servers` | `src/index.js:855` | local-read | server control page |
| GET | `/workflows` | `src/index.js:875` | read |  |
| GET | `/devguide` | `src/index.js:880` | read |  |
| GET | `/workflows/modules/:id` | `src/index.js:886` | read |  |
| GET | `/workflows/features/:code` | `src/index.js:892` | read |  |
| GET | `/risks` | `src/index.js:898` | read |  |
| GET | `/qa` | `src/index.js:903` | read |  |
| GET | `/change-records` | `src/index.js:908` | read |  |
| GET | `/change-records/:uid` | `src/index.js:912` | read |  |
| GET | `/project/:slug/plans` | `src/index.js:917` | read |  |
| GET | `/project/:slug/plans/:uid` | `src/index.js:934` | read |  |
| GET | `/parking` | `src/index.js:960` | read |  |
| GET | `/mcp, /access, /secrets` | `src/index.js:663` | local-read | /access and /secrets show where credentials live; /mcp is a plain read |
| GET | `retired page redirects (RETIRED_PAGES)` | `src/index.js:969` | read |  |

**`index.js` (API)**

| Method | Path | Where | Class | Note |
|---|---|---|---|---|
| GET | `/api/server-status` | `src/index.js:155` | read |  |
| GET | `/api/boot` | `src/index.js:162` | read |  |
| POST | `/api/tasks/batch` | `src/index.js:232` | lane-write |  |
| GET | `/api/tasks` | `src/index.js:288` | read |  |
| GET | `/api/tasks/search` | `src/index.js:321` | read |  |
| GET | `/api/tasks/:uid` | `src/index.js:346` | read |  |
| PATCH | `/api/tasks/:uid` | `src/index.js:356` | lane-write |  |
| POST | `/api/tasks` | `src/index.js:365` | lane-write |  |
| GET | `/api/docs-registry` | `src/index.js:389` | read |  |
| POST | `/api/docs-registry/reload` | `src/index.js:390` | localhost-only | re-reads files on disk |
| GET | `/api/driver/worklist` | `src/index.js:418` | read |  |
| GET | `/api/sessions/:claude_session_id/pending` | `src/index.js:419` | read |  |
| GET | `/api/sessions/:claude_session_id/checkpoint-count` | `src/index.js:420` | read |  |
| POST | `/api/backup` | `src/index.js:426` | localhost-only | S3 write under the ambient AWS identity |
| GET | `/api/backups` | `src/index.js:434` | read |  |
| GET | `/api/machine` | `src/index.js:441` | local-read | host health of the Mac |
| POST | `/api/machine/full-check` | `src/index.js:444` | localhost-only | runs host checks |
| GET | `/api/claude-artifacts` | `src/index.js:454` | read |  |
| PUT | `/api/claude-artifacts` | `src/index.js:455` | lane-write |  |
| GET | `/api/shared-copies` | `src/index.js:464` | read |  |
| POST | `/api/iso/archives/verify` | `src/index.js:483` | localhost-only | reads ISO archives on disk |
| POST | `/api/code-scan/:repo` | `src/index.js:570` | localhost-only | spawns a scan child |
| POST | `/api/aws-inventory/refresh` | `src/index.js:600` | localhost-only | calls AWS |
| POST | `/api/vendor-billing/refresh` | `src/index.js:615` | localhost-only | reads billing keys from Secrets Manager |
| GET | `/api/db-migrations` | `src/index.js:637` | read |  |
| GET | `/api/vendor-health` | `src/index.js:648` | read |  |
| GET | `/api/ci-main` | `src/index.js:654` | read |  |
| GET | `/api/search` | `src/index.js:706` | read |  |
| GET | `/api/servers` | `src/index.js:859` | local-read | stack state for the control page |
| POST | `/api/servers/:key/:action` | `src/index.js:864` | localhost-only | starts/stops stack services |

**`lib/write-token.js`**

| Method | Path | Where | Class | Note |
|---|---|---|---|---|
| GET | `/auth/pair` | `src/lib/write-token.js:103` | local-read | token pairing form; replaced by sign-in remotely |
| POST | `/auth/pair` | `src/lib/write-token.js:104` | localhost-only | issues the browser write cookie |

**`routes/active-program.js`**

| Method | Path | Where | Class | Note |
|---|---|---|---|---|
| GET | `/api/active-program` | `src/routes/active-program.js:32` | read |  |
| POST | `/api/active-program/pin` | `src/routes/active-program.js:37` | operator-only | pins the program |
| POST | `/api/active-program/retire` | `src/routes/active-program.js:51` | operator-only | retires the program |

**`routes/activity.js`**

| Method | Path | Where | Class | Note |
|---|---|---|---|---|
| GET | `/api/activity` | `src/routes/activity.js:8` | read |  |
| POST | `/api/activity` | `src/routes/activity.js:22` | lane-write |  |

**`routes/adr.js`**

| Method | Path | Where | Class | Note |
|---|---|---|---|---|
| POST | `/api/adr/audit-snapshot` | `src/routes/adr.js:13` | lane-write |  |
| GET | `/api/adr/audit-snapshot` | `src/routes/adr.js:53` | read |  |
| POST | `/api/adr/orphan-triage` | `src/routes/adr.js:67` | lane-write |  |
| GET | `/api/adr/orphan-triage` | `src/routes/adr.js:102` | read |  |

**`routes/api-registry.js`**

| Method | Path | Where | Class | Note |
|---|---|---|---|---|
| POST | `/api/api-registry/scan` | `src/routes/api-registry.js:24` | lane-write |  |
| GET | `/api/api-registry` | `src/routes/api-registry.js:46` | read |  |
| GET | `/api/api-registry/consumers` | `src/routes/api-registry.js:53` | read |  |
| GET | `/api/api-registry/blast` | `src/routes/api-registry.js:85` | read |  |
| GET | `/api/api-registry/stats` | `src/routes/api-registry.js:111` | read |  |
| GET | `/api/api-registry/cross-cutting` | `src/routes/api-registry.js:131` | read |  |

**`routes/audits.js`**

| Method | Path | Where | Class | Note |
|---|---|---|---|---|
| GET | `/api/audits` | `src/routes/audits.js:7` | read |  |
| GET | `/api/audits/:uid` | `src/routes/audits.js:26` | read |  |
| POST | `/api/audits` | `src/routes/audits.js:36` | lane-write |  |
| PATCH | `/api/audits/:uid` | `src/routes/audits.js:54` | lane-write |  |
| POST | `/api/audits/:uid/findings` | `src/routes/audits.js:69` | lane-write |  |
| PATCH | `/api/audits/:uid/findings/:id` | `src/routes/audits.js:84` | lane-write |  |
| PATCH | `/api/audits/:uid/findings` | `src/routes/audits.js:99` | lane-write |  |

**`routes/change-records.js`**

| Method | Path | Where | Class | Note |
|---|---|---|---|---|
| GET | `/api/change-records` | `src/routes/change-records.js:42` | read |  |
| GET | `/api/change-records/:uid` | `src/routes/change-records.js:82` | read |  |
| GET | `/api/change-records/by-ref/:refUid` | `src/routes/change-records.js:99` | read |  |
| POST | `/api/change-records` | `src/routes/change-records.js:116` | lane-write |  |
| PATCH | `/api/change-records/:uid` | `src/routes/change-records.js:167` | lane-write |  |

**`routes/controllers.js`**

| Method | Path | Where | Class | Note |
|---|---|---|---|---|
| GET | `/api/controllers` | `src/routes/controllers.js:22` | read |  |
| GET | `/api/ownership/summary` | `src/routes/controllers.js:33` | read |  |
| POST | `/api/ownership/backfill` | `src/routes/controllers.js:44` | operator-only | bulk ownership |
| GET | `/api/task-transfers` | `src/routes/controllers.js:47` | read |  |
| POST | `/api/task-transfers` | `src/routes/controllers.js:52` | lane-write |  |
| POST | `/api/task-transfers/:uid/decide` | `src/routes/controllers.js:55` | operator-only | decides a transfer (receiving controller today) |
| POST | `/api/responsibility-map/load` | `src/routes/controllers.js:58` | operator-only | loads the map |
| GET | `/api/who-owns` | `src/routes/controllers.js:61` | read |  |
| POST | `/api/deliverables` | `src/routes/controllers.js:69` | lane-write |  |
| GET | `/api/deliverables/:uid` | `src/routes/controllers.js:72` | read |  |
| POST | `/api/deliverables/:uid/reviews` | `src/routes/controllers.js:78` | lane-write |  |
| POST | `/api/deliverables/:uid/rehome` | `src/routes/controllers.js:81` | lane-write |  |
| POST | `/api/review-evidence/scan` | `src/routes/controllers.js:85` | lane-write |  |
| POST | `/api/seal-lists/:day` | `src/routes/controllers.js:92` | operator-only | seals a day |
| POST | `/api/tasks/:uid/owed` | `src/routes/controllers.js:95` | lane-write |  |
| POST | `/api/tasks/:uid/owed/discharge` | `src/routes/controllers.js:99` | lane-write |  |
| GET | `/api/liveness` | `src/routes/controllers.js:102` | read |  |
| POST | `/api/liveness/watcher` | `src/routes/controllers.js:107` | lane-write | watcher (system actor) |
| POST | `/api/liveness/tick` | `src/routes/controllers.js:109` | lane-write | watcher (system actor) |
| POST | `/api/liveness/wakes` | `src/routes/controllers.js:111` | lane-write |  |
| POST | `/api/liveness/wakes/:uid/outcome` | `src/routes/controllers.js:113` | lane-write |  |
| POST | `/api/sessions/:uid/rebind` | `src/routes/controllers.js:116` | lane-write | own unit only |
| POST | `/api/liveness/wakes/:uid/ack` | `src/routes/controllers.js:117` | lane-write | also the auditor role |
| POST | `/api/liveness/stand-ins` | `src/routes/controllers.js:119` | lane-write |  |
| POST | `/api/liveness/stand-ins/:uid/handback` | `src/routes/controllers.js:124` | lane-write |  |
| POST | `/api/liveness/stand-ins/:uid/handback-ack` | `src/routes/controllers.js:126` | lane-write |  |
| GET | `/api/sessions/:uid` | `src/routes/controllers.js:129` | read |  |
| POST | `/api/memory-writes` | `src/routes/controllers.js:136` | localhost-only | memory-write hook on this Mac |
| POST | `/api/memory-writes/import-outage-log` | `src/routes/controllers.js:138` | localhost-only | memory-write hook replay |

**`routes/credentials.js`**

| Method | Path | Where | Class | Note |
|---|---|---|---|---|
| POST | `/api/credentials/probe` | `src/routes/credentials.js:11` | localhost-only | the credential probe |

**`routes/decisions.js`**

| Method | Path | Where | Class | Note |
|---|---|---|---|---|
| POST | `/api/decisions/allocate-code` | `src/routes/decisions.js:20` | lane-write |  |
| POST | `/api/decisions/reconcile-codes` | `src/routes/decisions.js:33` | operator-only | renumbering repair |
| GET | `/api/decisions` | `src/routes/decisions.js:58` | read |  |
| POST | `/api/decisions` | `src/routes/decisions.js:95` | lane-write |  |
| GET | `/api/decisions/:uid/content` | `src/routes/decisions.js:222` | read |  |
| PATCH | `/api/decisions/:uid` | `src/routes/decisions.js:308` | operator-only | status change to decided needs the operator; text edits may stay lane |

**`routes/documents.js`**

| Method | Path | Where | Class | Note |
|---|---|---|---|---|
| GET | `/api/documents` | `src/routes/documents.js:18` | read |  |
| GET | `/api/documents/:uid` | `src/routes/documents.js:69` | read |  |
| POST | `/api/documents` | `src/routes/documents.js:81` | lane-write |  |
| POST | `/api/documents/batch` | `src/routes/documents.js:111` | lane-write |  |
| PATCH | `/api/documents/:uid` | `src/routes/documents.js:154` | lane-write |  |
| POST | `/api/documents/:uid/refs` | `src/routes/documents.js:182` | lane-write |  |
| POST | `/api/documents/scan` | `src/routes/documents.js:200` | lane-write |  |
| GET | `/api/documents/validate/staleness` | `src/routes/documents.js:212` | read |  |

**`routes/exchange.js`**

| Method | Path | Where | Class | Note |
|---|---|---|---|---|
| POST | `/api/exchange/messages` | `src/routes/exchange.js:14` | lane-write | also the auditor role |
| GET | `/api/exchange/messages/:uid` | `src/routes/exchange.js:17` | read |  |
| POST | `/api/exchange/messages/:uid/ack` | `src/routes/exchange.js:23` | lane-write | also the auditor role |
| POST | `/api/exchange/messages/:uid/close` | `src/routes/exchange.js:26` | lane-write |  |
| POST | `/api/exchange/messages/:uid/delivery` | `src/routes/exchange.js:29` | lane-write | bc-driver (system actor) |
| GET | `/api/exchange/controllers/:code/inbox` | `src/routes/exchange.js:32` | read |  |
| GET | `/api/exchange/controllers/:code/inbox-view` | `src/routes/exchange.js:35` | read |  |
| POST | `/api/exchange/controllers/:code/close-overtaken` | `src/routes/exchange.js:38` | lane-write |  |

**`routes/glossary.js`**

| Method | Path | Where | Class | Note |
|---|---|---|---|---|
| GET | `/api/glossary` | `src/routes/glossary.js:17` | read |  |
| GET | `/api/glossary/lock-manifest` | `src/routes/glossary.js:18` | read |  |
| GET | `/api/glossary/prohibited` | `src/routes/glossary.js:20` | read |  |
| POST | `/api/glossary` | `src/routes/glossary.js:21` | lane-write |  |
| GET | `/api/glossary/:ref` | `src/routes/glossary.js:22` | read |  |
| PATCH | `/api/glossary/:uid` | `src/routes/glossary.js:23` | operator-only | edits a term |
| POST | `/api/glossary/:uid/usages` | `src/routes/glossary.js:24` | lane-write |  |
| POST | `/api/glossary/:uid/usage-removals` | `src/routes/glossary.js:25` | lane-write |  |
| POST | `/api/glossary/:uid/comments` | `src/routes/glossary.js:26` | lane-write |  |
| POST | `/api/glossary/:uid/state` | `src/routes/glossary.js:27` | operator-only | locks a term |
| POST | `/api/glossary/:uid/rule-links` | `src/routes/glossary.js:28` | lane-write |  |
| POST | `/api/glossary/:uid/rule-unlinks` | `src/routes/glossary.js:29` | lane-write |  |

**`routes/housekeeping.js`**

| Method | Path | Where | Class | Note |
|---|---|---|---|---|
| GET | `/api/housekeeping/claude-tasks` | `src/routes/housekeeping.js:71` | read |  |

**`routes/mcp-registry.js`**

| Method | Path | Where | Class | Note |
|---|---|---|---|---|
| POST | `/api/mcp-registry/scan` | `src/routes/mcp-registry.js:18` | lane-write |  |
| GET | `/api/mcp-registry` | `src/routes/mcp-registry.js:34` | read |  |
| GET | `/api/mcp-registry/stats` | `src/routes/mcp-registry.js:55` | read |  |
| GET | `/api/mcp-registry/:tool_name` | `src/routes/mcp-registry.js:84` | read |  |

**`routes/metric-workflows.js`**

| Method | Path | Where | Class | Note |
|---|---|---|---|---|
| POST | `/api/metric-workflows` | `src/routes/metric-workflows.js:45` | lane-write |  |
| GET | `/api/metric-workflows` | `src/routes/metric-workflows.js:70` | read |  |
| GET | `/api/metric-workflows/:uid` | `src/routes/metric-workflows.js:83` | read |  |
| POST | `/api/metric-workflows/:uid/advance` | `src/routes/metric-workflows.js:91` | lane-write |  |
| POST | `/api/metric-workflows/:uid/abandon` | `src/routes/metric-workflows.js:119` | lane-write |  |

**`routes/onboarding.js`**

| Method | Path | Where | Class | Note |
|---|---|---|---|---|
| GET | `/api/onboarding/candidates` | `src/routes/onboarding.js:36` | read |  |
| GET | `/api/onboarding/candidates/:uid` | `src/routes/onboarding.js:60` | read |  |
| POST | `/api/onboarding/candidates` | `src/routes/onboarding.js:69` | lane-write |  |
| POST | `/api/onboarding/candidates/:uid/advance` | `src/routes/onboarding.js:93` | lane-write |  |
| POST | `/api/onboarding/candidates/:uid/block` | `src/routes/onboarding.js:148` | lane-write |  |
| PATCH | `/api/onboarding/candidates/:uid` | `src/routes/onboarding.js:172` | lane-write |  |
| GET | `/api/onboarding/stats` | `src/routes/onboarding.js:195` | read |  |
| POST | `/api/onboarding/import` | `src/routes/onboarding.js:231` | operator-only | bulk import |
| GET | `/api/onboarding/blockers` | `src/routes/onboarding.js:262` | read |  |
| POST | `/api/onboarding/blockers` | `src/routes/onboarding.js:269` | lane-write |  |
| PATCH | `/api/onboarding/blockers/:code` | `src/routes/onboarding.js:287` | lane-write |  |

**`routes/plans.js`**

| Method | Path | Where | Class | Note |
|---|---|---|---|---|
| GET | `/api/projects/:slug/plans` | `src/routes/plans.js:16` | read |  |
| GET | `/api/projects/:slug/plans/:uid` | `src/routes/plans.js:44` | read |  |
| POST | `/api/projects/:slug/plans` | `src/routes/plans.js:64` | lane-write |  |
| PATCH | `/api/projects/:slug/plans/:uid` | `src/routes/plans.js:114` | lane-write |  |
| POST | `/api/projects/:slug/plans/:uid/versions` | `src/routes/plans.js:170` | lane-write |  |
| GET | `/api/projects/:slug/plans/:uid/versions` | `src/routes/plans.js:197` | read |  |
| GET | `/api/projects/:slug/plans/:uid/versions/:version_seq` | `src/routes/plans.js:210` | read |  |
| POST | `/api/projects/:slug/plans/:uid/references` | `src/routes/plans.js:225` | lane-write |  |
| DELETE | `/api/projects/:slug/plans/:uid/references/:id` | `src/routes/plans.js:260` | operator-only | deletes a row |
| POST | `/api/projects/:slug/plans/:uid/submit-for-review` | `src/routes/plans.js:270` | lane-write | own plan only |
| POST | `/api/projects/:slug/plans/:uid/approve` | `src/routes/plans.js:289` | operator-only | approval |
| GET | `/api/projects/:slug/plans/:uid/approvals` | `src/routes/plans.js:321` | read |  |

**`routes/pr-landings.js`**

| Method | Path | Where | Class | Note |
|---|---|---|---|---|
| POST | `/api/pr-landings/scan` | `src/routes/pr-landings.js:10` | lane-write |  |

**`routes/process-audits.js`**

| Method | Path | Where | Class | Note |
|---|---|---|---|---|
| GET | `/api/process-audits` | `src/routes/process-audits.js:7` | read |  |
| GET | `/api/process-audits/:uid` | `src/routes/process-audits.js:33` | read |  |
| POST | `/api/process-audits` | `src/routes/process-audits.js:46` | lane-write |  |

**`routes/program.js`**

| Method | Path | Where | Class | Note |
|---|---|---|---|---|
| GET | `/api/program/status` | `src/routes/program.js:26` | read |  |
| POST | `/api/program/check` | `src/routes/program.js:38` | lane-write |  |
| POST | `/api/program/records` | `src/routes/program.js:47` | lane-write |  |
| GET | `/api/program/verify` | `src/routes/program.js:61` | read |  |

**`routes/projects.js`**

| Method | Path | Where | Class | Note |
|---|---|---|---|---|
| GET | `/api/projects` | `src/routes/projects.js:18` | read |  |
| POST | `/api/projects` | `src/routes/projects.js:25` | operator-only | registers a project |
| GET | `/api/projects/:slug` | `src/routes/projects.js:40` | read |  |
| PATCH | `/api/projects/:slug` | `src/routes/projects.js:48` | operator-only | project settings |
| GET | `/api/projects/:slug/tasks` | `src/routes/projects.js:73` | read |  |
| POST | `/api/projects/:slug/tasks` | `src/routes/projects.js:102` | lane-write |  |
| PATCH | `/api/projects/:slug/tasks/:uid` | `src/routes/projects.js:127` | lane-write |  |
| GET | `/api/projects/:slug/sessions` | `src/routes/projects.js:142` | read |  |
| GET | `/api/projects/:slug/sessions/latest` | `src/routes/projects.js:151` | read |  |
| POST | `/api/projects/:slug/sessions` | `src/routes/projects.js:161` | lane-write |  |
| GET | `/api/projects/:slug/sessions/:idOrUid` | `src/routes/projects.js:184` | read |  |
| PATCH | `/api/projects/:slug/sessions/:idOrUid` | `src/routes/projects.js:200` | lane-write |  |
| POST | `/api/projects/:slug/sessions/:idOrUid/close` | `src/routes/projects.js:239` | lane-write |  |
| POST | `/api/projects/:slug/sessions/:idOrUid/checkpoints` | `src/routes/projects.js:263` | lane-write |  |
| GET | `/api/projects/:slug/sessions/:idOrUid/checkpoints` | `src/routes/projects.js:294` | read |  |

**`routes/qa.js`**

| Method | Path | Where | Class | Note |
|---|---|---|---|---|
| GET | `/api/qa/audits` | `src/routes/qa.js:16` | read |  |
| GET | `/api/qa/audits/:uid` | `src/routes/qa.js:31` | read |  |
| POST | `/api/qa/audits` | `src/routes/qa.js:41` | lane-write |  |
| GET | `/api/qa/audits/:uid/report` | `src/routes/qa.js:69` | read |  |
| GET | `/api/qa/nc` | `src/routes/qa.js:88` | read |  |
| GET | `/api/qa/nc/stats` | `src/routes/qa.js:109` | read |  |
| POST | `/api/qa/nc` | `src/routes/qa.js:130` | lane-write |  |
| PATCH | `/api/qa/nc/:uid` | `src/routes/qa.js:139` | lane-write |  |

**`routes/risks.js`**

| Method | Path | Where | Class | Note |
|---|---|---|---|---|
| GET | `/api/risks` | `src/routes/risks.js:19` | read |  |
| GET | `/api/risks/:uid` | `src/routes/risks.js:51` | read |  |
| POST | `/api/risks` | `src/routes/risks.js:63` | lane-write |  |
| PATCH | `/api/risks/:uid` | `src/routes/risks.js:91` | lane-write |  |
| DELETE | `/api/risks/:uid` | `src/routes/risks.js:131` | operator-only | deletes a row |

**`routes/rules.js`**

| Method | Path | Where | Class | Note |
|---|---|---|---|---|
| GET | `/api/rules` | `src/routes/rules.js:17` | read |  |
| GET | `/api/rules/gaps` | `src/routes/rules.js:18` | read |  |
| GET | `/api/rules/exceptions` | `src/routes/rules.js:25` | read |  |
| GET | `/api/rules/lock-manifest` | `src/routes/rules.js:26` | read |  |
| GET | `/api/rules/for-workflow/:code` | `src/routes/rules.js:27` | read |  |
| POST | `/api/rules/check-results` | `src/routes/rules.js:28` | lane-write | CI or check runner (system actor) |
| GET | `/api/rules/:ref` | `src/routes/rules.js:29` | read |  |
| PATCH | `/api/rules/:uid` | `src/routes/rules.js:30` | operator-only | edits a rule |
| POST | `/api/rules/:uid/comments` | `src/routes/rules.js:31` | lane-write |  |
| GET | `/api/rules/:uid/exceptions` | `src/routes/rules.js:32` | read |  |
| POST | `/api/rules/:uid/exceptions` | `src/routes/rules.js:33` | operator-only | grants an exception |
| POST | `/api/rules/:uid/exceptions/:id/end` | `src/routes/rules.js:34` | operator-only | ends an exception |
| POST | `/api/rules/:uid/amend` | `src/routes/rules.js:35` | operator-only | amends a locked rule |
| POST | `/api/rules/:uid/state` | `src/routes/rules.js:36` | operator-only | locks a rule |
| POST | `/api/rules/:uid/workflow-links` | `src/routes/rules.js:37` | operator-only | rule scope |

**`routes/schema-compare-record.js`**

| Method | Path | Where | Class | Note |
|---|---|---|---|---|
| GET | `/api/schema-compare-record` | `src/routes/schema-compare-record.js:11` | read |  |

**`routes/screen-registry.js`**

| Method | Path | Where | Class | Note |
|---|---|---|---|---|
| GET | `/api/screen-registry/stats` | `src/routes/screen-registry.js:51` | read |  |
| GET | `/api/screen-registry/coverage` | `src/routes/screen-registry.js:108` | read |  |
| GET | `/api/screen-registry` | `src/routes/screen-registry.js:135` | read |  |
| GET | `/api/screen-registry/dependencies/search` | `src/routes/screen-registry.js:172` | read |  |
| GET | `/api/screen-registry/:uid` | `src/routes/screen-registry.js:193` | read |  |
| POST | `/api/screen-registry` | `src/routes/screen-registry.js:208` | lane-write |  |
| PATCH | `/api/screen-registry/:uid` | `src/routes/screen-registry.js:231` | lane-write |  |
| DELETE | `/api/screen-registry/:uid` | `src/routes/screen-registry.js:276` | operator-only | deletes a row |
| GET | `/api/screen-registry/:uid/apis` | `src/routes/screen-registry.js:289` | read |  |
| POST | `/api/screen-registry/:uid/apis` | `src/routes/screen-registry.js:296` | lane-write |  |
| PATCH | `/api/screen-registry/:uid/apis/:id` | `src/routes/screen-registry.js:314` | lane-write |  |
| DELETE | `/api/screen-registry/:uid/apis/:id` | `src/routes/screen-registry.js:337` | operator-only | deletes a row |
| GET | `/api/screen-registry/:uid/data-needs` | `src/routes/screen-registry.js:347` | read |  |
| POST | `/api/screen-registry/:uid/data-needs` | `src/routes/screen-registry.js:354` | lane-write |  |
| PATCH | `/api/screen-registry/:uid/data-needs/:id` | `src/routes/screen-registry.js:372` | lane-write |  |
| DELETE | `/api/screen-registry/:uid/data-needs/:id` | `src/routes/screen-registry.js:395` | operator-only | deletes a row |
| GET | `/api/screen-registry/:uid/tests` | `src/routes/screen-registry.js:405` | read |  |
| POST | `/api/screen-registry/:uid/tests` | `src/routes/screen-registry.js:412` | lane-write |  |
| PATCH | `/api/screen-registry/:uid/tests/:id` | `src/routes/screen-registry.js:430` | lane-write |  |
| DELETE | `/api/screen-registry/:uid/tests/:id` | `src/routes/screen-registry.js:453` | operator-only | deletes a row |
| GET | `/api/screen-registry/:uid/children` | `src/routes/screen-registry.js:463` | read |  |
| POST | `/api/screen-registry/:uid/children` | `src/routes/screen-registry.js:481` | lane-write |  |
| PATCH | `/api/screen-registry/:uid/children/:childUid` | `src/routes/screen-registry.js:503` | lane-write |  |
| DELETE | `/api/screen-registry/:uid/children/:childUid` | `src/routes/screen-registry.js:526` | operator-only | deletes a row |
| POST | `/api/screen-registry/:uid/dependencies` | `src/routes/screen-registry.js:543` | lane-write |  |
| POST | `/api/screen-registry/:uid/dependencies/bulk` | `src/routes/screen-registry.js:559` | lane-write |  |
| DELETE | `/api/screen-registry/:uid/dependencies/:depId` | `src/routes/screen-registry.js:581` | operator-only | deletes a row |
| DELETE | `/api/screen-registry/:uid/dependencies` | `src/routes/screen-registry.js:591` | operator-only | deletes a row |
| POST | `/api/screen-registry/:uid/capture` | `src/routes/screen-registry.js:599` | lane-write |  |
| POST | `/api/screen-registry/:uid/children/:childUid/capture` | `src/routes/screen-registry.js:621` | lane-write |  |

**`routes/ui-kit.js`**

| Method | Path | Where | Class | Note |
|---|---|---|---|---|
| GET | `/ui-kit` | `src/routes/ui-kit.js:7` | read |  |

**`routes/workflows.js`**

| Method | Path | Where | Class | Note |
|---|---|---|---|---|
| GET | `/api/workflows` | `src/routes/workflows.js:20` | read |  |
| GET | `/api/workflows/adrs` | `src/routes/workflows.js:23` | read |  |
| GET | `/api/workflows/services` | `src/routes/workflows.js:26` | read |  |
| GET | `/api/workflows/codes` | `src/routes/workflows.js:30` | read |  |
| POST | `/api/workflows/codes` | `src/routes/workflows.js:33` | operator-only | allocates catalogue codes |
| GET | `/api/workflows/modules` | `src/routes/workflows.js:45` | read |  |
| GET | `/api/workflows/modules/:id` | `src/routes/workflows.js:48` | read |  |
| PATCH | `/api/workflows/modules/:id` | `src/routes/workflows.js:51` | operator-only | catalogue |
| PATCH | `/api/workflows/apps/:app_code` | `src/routes/workflows.js:54` | operator-only | catalogue |
| PATCH | `/api/workflows/features/:code` | `src/routes/workflows.js:58` | operator-only | catalogue |
| GET | `/api/workflows/features/:code` | `src/routes/workflows.js:61` | read |  |
| GET | `/api/workflows/:code` | `src/routes/workflows.js:68` | read |  |
| PATCH | `/api/workflows/:code` | `src/routes/workflows.js:71` | operator-only | catalogue |

## The database change (needs the owner's yes)

- **Where:** DevHub's own SQLite database (`data/devhub.db`), not the platform database.
- **Code home:** a new `src/lib/actor-schema.js`, called from `migrate()` in `src/db.js`, like `migrateRules`.
- **Naming, as read at `981d183b`:** singular snake_case tables, a `<table>_id` integer key, and a `uid` for records people cite.
- **Columns:** `_code` columns with `CHECK` lists, `_flag` booleans, and `_at` timestamps defaulting to `CURRENT_TIMESTAMP`.
- **Time and deletion:** `archived_at` for soft delete, and `effective_from` / `effective_to` for time ranges.
- **Indexes:** named `idx_<table>_<cols>`.
- **Append-only guard:** triggers `trg_<table>_no_update` and `trg_<table>_no_delete` that raise an abort.
- **Precedent:** the same guard pattern appears in `src/lib/phase2-schema.js:10` and `src/lib/exchange-schema.js:54-61`.

| Table | Columns (all `NOT NULL` unless marked nullable) | Guards |
|---|---|---|
| `actor_role` | `actor_role_id`, `role_code` UNIQUE, `display_name`, `description_text`, `created_at`, `archived_at` (nullable) | seeded: operator, chief, controller, lane, auditor, designer, system, reader |
| `actor` | `actor_id`, `uid` (`ACT-xxxxxx`) UNIQUE, `actor_code` UNIQUE, `display_name`, `kind_code` CHECK (operator, person, ai_controller, ai_lane, auditor, designer, system), `controller_code` (nullable, FK `controller`), `os_account_name` (nullable), `network_login_text` (nullable, UNIQUE), `status_code` CHECK (active, suspended, retired), `created_at`, `archived_at` (nullable) | identity columns immutable by trigger; no delete |
| `actor_role_assignment` | `actor_role_assignment_id`, `actor_id` FK, `role_code` FK `actor_role`, `effective_from`, `effective_to` (nullable), `granted_by_actor_id` FK `actor`, `reason_text` | append-only except `effective_to`, set once; at most one open row per actor (partial unique index) |
| `actor_credential` | `actor_credential_id`, `uid` (`CRD-xxxxxx`) UNIQUE, `actor_id` FK, `token_prefix_text` UNIQUE, `token_sha256` UNIQUE, `issued_at`, `issued_by_actor_id` FK `actor`, `expires_at` (nullable), `revoked_at` (nullable), `revoked_reason_text` (nullable) | identity columns immutable; `revoked_at` and its reason set once; no delete |
| `route_catalogue` | `route_catalogue_id`, `method_code` CHECK (GET, POST, PATCH, PUT, DELETE), `path_pattern_text`, `route_class_code` CHECK (read, local_read, lane_write, operator_only, localhost_only), `source_ref_text`, `effective_from`, `effective_to` (nullable) | UNIQUE (`method_code`, `path_pattern_text`, `effective_from`); a reclass ends one row and adds another |
| `role_class_grant` | `role_class_grant_id`, `role_code` FK, `route_class_code`, `effective_from`, `effective_to` (nullable) | same pattern |
| `role_route_grant` | `role_route_grant_id`, `role_code` FK, `route_catalogue_id` FK, `effective_from`, `effective_to` (nullable) | the named exceptions (auditor exchange routes, system routes) |
| `actor_log` | `actor_log_id`, `logged_at`, `listener_code` CHECK (local, remote), `actor_id` (nullable, FK), `actor_credential_id` (nullable, FK), `session_id` (nullable, FK `sessions`), `network_login_text` (nullable), `method_code`, `path_text`, `route_catalogue_id` (nullable, FK), `outcome_code` CHECK (allowed, refused), `refusal_code` (nullable), `response_status_number` (nullable) | `trg_actor_log_no_update`, `trg_actor_log_no_delete`; indexes `idx_actor_log_actor_id_logged_at`, `idx_actor_log_outcome_code_logged_at` |
| `actor_passkey` (later, with person write roles) | `actor_passkey_id`, `actor_id` FK, `credential_id_text` UNIQUE, `public_key_text`, `sign_count_number`, `registered_at`, `revoked_at` (nullable) | no delete |

- No table uses a JSON column.
- Each table stays at most 20 columns wide, as DevHub's rule requires.
- DevHub never stores the secret itself. `actor_log` never holds a request body.
- The log grows with every write and every remote read. The existing DevHub backup covers it.
- New GET routes `/api/actors` and `/api/actor-log` show the records. Anything that names a credential is local-read.

## Rollout, in small reversible steps

Each step has a switch, an environment setting on the DevHub service, and an undo.

1. **Record the decision.** The owner reads this chapter. The ADR follows, and the database change gets its yes.
2. **Tables and catalogue, logging only.** Create the tables. Seed the roles and the route catalogue from the table above.
3. **Seed the operator.** The owner's admin actor holds the hash of today's shared token.
4. **Log, do not decide.** The gate still decides as today and only adds `actor_log` rows. Undo: switch logging off.
5. **Per-actor keys.** Issue keys to the Chief, each controller and lane, the system callers and Codex.
6. **Attribution.** The MCP server and scripts send the new keys. The gate accepts them and the shared token.
7. **Verified names.** The gate replaces `actor_name` with the verified actor. Undo: the shared token still works.
8. **Enforce roles locally,** one role at a time: designer, auditor, system, lanes, controllers, then the Chief.
9. **Per-role undo.** Each role can switch back to log only.
10. **The second factor** on operator-only routes, through the bc-exchange phone code. Undo: switch it off.
11. **The private door, operator only.** Add the remote listener on its reserved port and run `tailscale serve`.
12. **Tailnet set-up.** Rename the tailnet machine and add the `group:devhub` rule.
13. **Remove the relays** for port 4000. Undo: turn off `tailscale serve` and reinstall the relays.
14. **First person, read-only.** Create the person actor with the `viewer` role and their tailnet login.
15. **Invite the person** to the tailnet. Undo: suspend the actor and remove them from the group.
16. **Retire the shared token** once the log shows no use for an agreed period. Undo: re-issue an operator credential.
17. **Later:** passkey sign-in, then write roles for people. Later still, the move to AWS.

## Risks

- **Lock-out.** A gate fault or a lost operator key stops every write.
- **Lock-out guard.** Keep a break-glass operator credential on the Mac, issued at step 5, and the per-role "log only" switch.
- **False confidence.** Any agent on the shared macOS user can read another key file.
- **Where the record holds.** The record stays trustworthy for Codex, and for operator-only acts behind the second factor.
- **Header forgery.** A program on the Mac can send `Tailscale-User-Login` to the loopback port.
- **Forgery limit.** That gains only reads while people hold the read role only. The passkey sign-in closes the gap before any person writes.
- **Catalogue drift.** The gate refuses a new route with no class to all but the operator, and the build fails.
- **Judgement calls.** The operator-only list may be too wide or too narrow. The log-only period shows refusals before they bite.
- **Tailscale as a dependency.** The tailnet account becomes a key to DevHub. It needs strong sign-in and two named admins.
- **Tailscale outage.** Remote access stops. Local work goes on.
- **The CT entry for the tailnet name.** Acceptable, as argued above. Renaming the machine first keeps it neutral.
- **Log growth.** The SQLite file grows and its backups grow with it. Watch the size from step 2.
- **The laptop loses the relays** at step 13. It must join the tailnet door first.
- **Desk trust across machines.** After the move, DevHub cannot check the desk's socket owner. Until the signing key exists, desk answers count as unverified.
- **AWS box egress.** The NAT instance is a single point for outbound traffic. If it stops, the boxes lose SSM, GitHub and Tailscale.
- **Codex device-code login is in beta.** OpenAI may change it. The fallback is the copied sign-in file.

## Needs the owner

1. **DNS:** no public record for `devhub.barecount.com`, ever. Private resolution only, inside the tailnet.
2. **Name:** the primary uses the MagicDNS `ts.net` name. The fallback adds split DNS for `devhub.barecount.com`.
3. **Certificate:** Tailscale's own certificate (primary), or one free `Let's Encrypt` wildcard `*.barecount.com` by DNS-01 (fallback).
4. **Fallback cost:** the wildcard puts a barecount.com DNS-edit credential on the Mac.
5. **Tailnet account:** a company owner with two admins.
6. **Tailscale plan:** USD 0 on Personal for up to 6 users, or USD 8 per user per month on Standard.
7. **Credential custody:** the operator issues and rotates every key with a localhost-only command.
8. **Key storage:** keys live in `~/.config/devhub/actors/`, and Codex's key in the `bcauditor` home.
9. **Rotation:** every 90 days and at any suspected leak. The owner also names the break-glass key's place.
10. **The second factor** for operator-only acts: reuse the bc-exchange phone code.
11. **The database yes** for the tables above, in DevHub's database.
12. **A new reserved port** for the remote listener, in the DEC-e50b83 port table.
13. **A new npm dependency** for passkeys, when person write roles come.
14. **Removing the `socat` relays** for port 4000. The laptop moves to the tailnet door.
15. **The AWS boxes:** yes or no to the devhub box first, `t4g.medium` always on, about USD 26 per month with egress.
16. **The later boxes:** the auditor box after a Linux proof run, then core under its own design. All three cost about USD 90 per month.
17. **The schedule:** always on for devhub (recommended), or a weekday window with an on-demand wake, about USD 11 per month.
18. **Access:** Tailscale for people and the Mac (recommended), or SSM port forwarding only, with a reconnect wrapper.
19. **Egress:** one shared `t4g.nano` NAT instance with a public IPv4 address and no inbound rule. The working boxes have none.
20. **Codex sign-in on Linux:** the workspace admin allows device-code login, or the operator copies the sign-in file.
21. **Desk identity across machines:** a signing key held by `bcauditor`, designed separately.
22. **The ADR decision** on the wording below.

## Proposed decision (for the ADR)

The ADR has no uid and no D-number yet. The allocator assigns both when the ADR gets its record.

- **Title:** DevHub actor identity, role-scoped routes and private-only remote access
- **Status:** proposed
- **Subdomain / focus:** development / DevHub access control

**Context.**

- DevHub gates writes with one shared token (`src/lib/write-token.js`).
- Reads stay open to every local caller and, through the `socat` relays, to every tailnet device.
- Callers name themselves through `actor_name` and `controller_code`.
- The team is growing and wants remote access under `devhub.barecount.com`, with no public exposure.

**Decision.**

1. Every actor that writes to DevHub holds its own operator-issued credential. DevHub stores only its hash.
2. Actors include the operator, the Chief, each controller and lane, Codex, the designer lane, system callers and people.
3. DevHub verifies the credential on every write and replaces any caller-given name with the verified actor.
4. An append-only actor log records every allowed and refused call.
5. A controller-bound credential acts only on that controller's units, tasks and plans.
6. Every route has one class: read, local-read, lane-write, operator-only or localhost-only.
7. Roles hold grants of classes. A route without a class is refused to all but the operator.
8. Only the operator approves, locks, deletes or changes state. Those acts also need the bc-exchange phone code.
9. Remote access is private only: no public DNS record, no public endpoint, no public sign-in page.
10. People reach DevHub inside the Tailscale tailnet through Tailscale Serve, with Tailscale's certificate.
11. Tailscale Funnel stays forbidden.
12. The fallback is a free `Let's Encrypt` wildcard `*.barecount.com` by DNS-01, with split DNS.
13. Private CAs, AWS Client VPN and public identity-aware front doors are out.
14. Network access is not identity. Each remote request maps to a named person actor.
15. People start read-only. Person write roles need DevHub's own passkey sign-in first.
16. Credential probes, Cognito token issue, secrets reads, host and AWS acts and platform writes stay on loopback.
17. Separate listeners and a class check enforce that, never the source address.
18. Per-actor keys on one macOS user give attribution, not isolation.
19. Isolating a class of actors needs its own macOS account, as Codex has.
20. Three private AWS boxes in ap-south-1 may replace the Mac, in order: devhub, auditor, core.
21. The boxes have no public IP. SSM administers them, and Tailscale serves people and the Mac.
22. One NAT instance gives the boxes outbound traffic. Core moves only under its own design.
23. Codex stays on the Mac until it passes a proof run on a Linux box.

**Consequences.**

- DevHub gains one schema area: actors, credentials, roles, the route catalogue and the actor log.
- The shared token retires after a log-only period.
- The `socat` relays for port 4000 go away.
- The port table gains one reserved port.
- Tailscale costs USD 0 per month on the free plan for up to 6 users, else USD 8 per user per month.
- A later move of DevHub to one private AWS box keeps the same door, at about USD 26 per month always on.
- The auditor and core boxes follow later, about USD 90 per month for all three.
- Codex and the bc-exchange desk stay on the Mac under `bcauditor` until a Linux proof run passes.
