---
id: desk-grant-signing
order: 38.8
title: "Signed Desk Grants"
status: drafting
authority: authoritative
depends_on: [devhub, the-controller-operating-model, dev-workstation-mac-mini, security-operations]
governing_sources:
  - DevHub
  - The Controller Operating Model
  - Development Workstation: Mac Mini and Laptop
  - Security Operations
governing_adrs:
  - DEC-44456d (Codex on the Mac under the bcauditor account)
  - DEC-081931 (the permanent gen- exchange family)
  - DEC-ecd55c (Credentials in AWS Secrets Manager)
  - DEC-e50b83 (D046 — Port reservation table)
errata_referenced: []
v2_sources: []
diagrams: []
---

# Signed Desk Grants

> **Status: design, proposed.** Nothing in this chapter is built beyond what already sits at origin/main. No key exists. It records the owner's choice of 2026-12-03: the desk signs each recorded grant, and every verifier checks the signature with a pinned public key. The companion chapter is `docs/development/devhub-identity-roles-and-remote-access.md` (bc-docs draft PR 304). The proposed ADR wording is the last section.

Grounded at these heads, read on 2026-12-03:

- barecount-devhub `46e754f0` (origin/main)
- bc-exchange `9081368` (origin/main)
- bc-infra `2629c82` (origin/main), and draft PR 108 at `43b35594`
- bc-core `2e1962ee` (origin/main), and draft PR 1207 at `db24455a`
- bc-external-audit `824216ba` (origin/main)

## Owner summary

1. Today programs trust a grant by reading the desk on the same Mac. Some check who owns port 3040, some only the text hash.
2. From the DevHub box that check cannot run. A signature replaces it.
3. The desk already has signing code (bc-exchange PR 47). No key exists yet, and the served desk predates that code.
4. This design widens what the signature covers: the request, the phone-code fact and the key id.
5. The private key stays in the `bcauditor` account as a mode-600 file, never copied, never backed up. Losing it means a new ceremony.
6. Grants recorded before the ceremony keep working through one pinned list that the owner approves by phone code.
7. Honest limit: anything running as `bcauditor`, Codex included, can read the key, exactly as it can read the phone-code secret today.
8. Cost: USD 0. No new npm package, no AWS service, no database change.

## Today's trust path

### What a recorded grant holds

- The desk records a grant only after a valid phone code (`bc-exchange src/grants.mjs:123-155`).
- The record carries `grant_id`, `text`, `text_sha256`, `recorded_at`, `method` (always `totp`), `totp_counter`, `request_id`, `requested_by` and `thread` (`grants.mjs:140-144`).
- The desk writes each grant to `~/grants/<grant_id>.json` and appends it to `~/grants/ledger.jsonl` in the `bcauditor` account (`grants.mjs:146-148`).
- Recording a grant from a request sets that request's status to `granted` in the same call (`grants.mjs:149-153`).
- `GET /api/grants-list` lists every grant file (`bc-exchange src/server.mjs:352-354`).
- The desk listens on `127.0.0.1:3040` only (`server.mjs:424`). launchd runs it as `bcauditor` (`co.selenite.bcauditor.exchange.plist`).
- The phone code locks for 30 minutes after five wrong codes and refuses a reused code (`bc-exchange src/totp.mjs:8-9, 49-62`).

Live read on 2026-12-03, read-only: the desk holds 802 grants, from `2026-09-28T13:46:16.852Z` to `2026-12-02T15:55:36.903Z`. Every one has method `totp`. One has no request. None carries a signature.

### Every place that reads or verifies a grant

Fourteen places read or carry desk grants or desk answers today. Ten of them decide something from what they read.

| # | Where | What it decides | What it trusts |
|---|---|---|---|
| 1 | DevHub `src/lib/pin-authority.js:18-33, 75-83, 107-112, 123-139` | the active-program pin and retire (`src/routes/active-program.js:37-64`) | `text_sha256` equals the hash of the text, the caller's hash matches, and `GET /api/requests/<id>` says `granted`. No listener check. |
| 2 | DevHub `src/lib/program-record.js:694-708` | an `operator_approval` row (`src/routes/program.js:47`, MCP `devhub_program_do`) | the same three checks, through `pin-authority`. No listener check. |
| 3 | DevHub `src/lib/review-evidence.js:81-100` | operator verdicts and seals on deliverables (`src/routes/controllers.js:85-89`, MCP `devhub_review_evidence_scan`) | exact template text, and the desk listener owner through `readFromDesk`. |
| 4 | DevHub `src/lib/codex-verdicts.js:109-119` | Codex verdicts from published replies | the desk's `/api/published-replies` list, through `readFromDesk`. A desk answer, not a grant. |
| 5 | DevHub `src/lib/desk-identity.js:35-61` | the listener check that #3 and #4 use | `netstat` or `ss` names one listener owned by `bcauditor`, the same pid before and after the read. |
| 6 | DevHub `src/lib/desk.js:30-41` | nothing: the `/desk` mirror page (`src/index.js:761`) | display only |
| 7 | DevHub `src/lib/operator-directions.js:22-35` | nothing: the `/operator-directions` page (`src/index.js:824-826`) | display only |
| 8 | DevHub `scripts/governed-act/guard.mjs:91-141` | a governed live act on devhub or bc-core | `ps` finds one desk program of `bcauditor`, `lsof` shows no other listener, `method` is `totp`, the text hash checks out and matches the stated one. Single use by an exclusive act record (`guard.mjs:193-197, 307`). |
| 9 | DevHub `scripts/rules/first-load-body.mjs:368` and `scripts/rules/rule-version-body.mjs:270` | nothing: they build a rulebook act body from a grant text file | the operator's copy of the text |
| 10 | bc-core `src/rulebook/rulebook-act.checks.ts:58-70` | a rulebook act | only the caller's text, its hash, the manifest hash and the act kind. It never reads the desk. Draft PR 1207 adds the signature check. |
| 11 | bc-infra `ops/reference-host/grant.mjs:8-23` with `ops/reference-host/real.mjs:59-63` | reference-host apply, host-files `do`, `put-back` and `retire` (`ops/host-files/grant.mjs:6-15`), secrets-identity `do` (`ops/secrets-identity/cli.mjs:186`) | `method` is `totp`, the text hash checks out, an exact line. The desk URL is a constant. No listener check. |
| 12 | bc-infra `ops/serve-move/desk.mjs:4-35, 91` | serve-move (`ops/serve-move/real.mjs:215`) and reference-runtime (`ops/reference-runtime/real.mjs:97`) | `ps` and `lsof` as in #8. Its own header says it cannot tie the port to the pid without root. Single use through `usedGrantIds`. |
| 13 | bc-infra `ops/reference-runtime/own-grants.mjs:1-22` | reference-runtime, when it runs as `bcauditor` | the grant file itself. Its header says it cannot prove the desk wrote the file. |
| 14 | the auditor: bc-external-audit `service/shadow/prompt.md:31-34` | the auditor treats a recorded grant as the operator's word | the files in `~/grants/`, read directly as `bcauditor` |

The desk also reads its own grants for its rules page (`bc-exchange src/rules.mjs`), its auditor mode (`server.mjs:248`) and its deploy gate (`src/deploygate.mjs:24-33`). Those stay on the Mac inside `bcauditor` and need no change.

### What the readers rely on

- **`text_sha256`** binds nothing by itself. Any reader that accepts a grant from a file or a body, as #9, #10 and #13 do, believes whoever wrote it.
- **`grant_id`** names the grant. It proves nothing about the desk.
- **The phone-code fact** lives in `method: totp` and in the request's status. A reader can check either only by asking the desk.
- **The listener owner** is the only proof that the desk answered. Places #3, #4, #5, #8 and #12 check it, each with a limit its own header states. Places #1, #2 and #11 do not check it at all.
- **From the DevHub box** none of the listener checks can run. `netstat`, `ps` and `lsof` see the box, not the Mac.

## The signed grant

### What already exists

bc-exchange PR 47 (`48aace1`, merged in `9081368`) added signing:

- `src/grantsig.mjs:29-34` signs `bc-grant-signature-v1`, `grant_id`, `text_sha256` and `recorded_at`, joined by line feeds.
- The algorithm is Ed25519 through `node:crypto` (`grantsig.mjs:21, 76`). No npm package.
- The key id is the first 16 hex characters of the SHA-256 of the public key's SPKI DER (`grantsig.mjs:37-41`).
- The desk reads the key before it checks the phone code, so a broken key never spends a code (`grants.mjs:135-139`).
- With no key file the desk records grants without a signature (`grantsig.mjs:60-62`).
- `GET /api/grant-signing-key` serves the public half (`server.mjs:357-360`).
- `bin/grant-signing-key-setup.mjs` creates the key once, refuses a second time and never prints the private key.

The served desk does not run this code yet. On 2026-12-03 `GET /api/grant-signing-key` answered `{"error":"not found"}`, the answer for an unknown route, not the route's own "no key yet" message.

### What the signature must also cover

The v1 payload leaves out three facts that verifiers use today:

- **The request.** Places #1 and #2 ask the desk whether the request is `granted`. A signed `request_id` answers that offline, because the desk sets `granted` in the same call that records the grant.
- **The phone-code fact.** Places #8 and #11 check `method: totp`. That field sits outside the v1 signature, so a forger could change it in an otherwise valid record.
- **The key id.** v1 carries `signature_key_id` beside the signature, not inside it.

This design proposes payload v2. No grant carries a v1 signature yet, so the change costs one small bc-exchange change and an update of bc-core draft PR 1207. Keeping v1 remains an option for the owner.

### Payload v2: the exact bytes

The payload is UTF-8 text: nine lines of `name=value`, joined by a single line feed, in this order, with no trailing line feed.

```
bc-grant-signature-v2
key_id=<16 lower-case hex: first 16 of sha256(SPKI DER of the public key)>
grant_id=<the desk grant id: ^\d{4}-\d{2}-\d{2}T\d{2}-\d{2}-\d{2}-\d{3}Z-[0-9a-f]{8}$>
request_id=<the request id, same form as grant_id, or the single character - for a direct grant>
text_sha256=<64 lower-case hex: sha256 of the exact UTF-8 grant text>
recorded_at=<^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\.\d{3}Z$>
method=totp
totp_counter=<decimal, no sign, no leading zero, at most 15 digits>
approver=operator
```

Rules for the bytes:

- The signer and every verifier build the payload from the record's fields with the same regular expressions. A value that fails its pattern refuses the grant. No value can hold a line feed or an `=`, so no field can shift into another.
- The text itself stays outside the payload. `text_sha256` binds it, and every verifier hashes the served text again first.
- `approver=operator` names the holder of the desk's single phone-code enrolment. A second approver would need a second enrolment and a new value.
- The first line separates this kind of signature from any other the desk key makes. A signature over one kind never verifies as another.
- The fields `thread`, `requested_by` and `request_number` stay unsigned. They label a grant and authorise nothing.

Why line text and not JSON: JSON needs a canonical form (key order, escapes, number forms) that both sides must implement alike. Nine fixed lines with fixed patterns leave nothing to disagree on. v1 already uses the same style.

### The signature

- Ed25519 (RFC 8032) through `crypto.sign(null, payload, privateKey)` and `crypto.verify(null, payload, publicKey, sig)` in `node:crypto`. Node 22 has both. No npm package.
- Ed25519 signs deterministically. Signing needs no random numbers at grant time.
- The signature is the base64 of its 64 raw bytes. A verifier refuses any other length or a non-canonical base64 form, as `grantsig.mjs:92-93` already does.

### Where the desk stores and serves it

- The grant record gains `signature`, `signature_alg` (`ed25519`), `signature_key_id` and `signature_payload` (`v2`). The desk adds them before it writes the file and the ledger line, as `grants.mjs:145` already does.
- The grant file and `ledger.jsonl` keep their append-only behaviour. The ledger line carries the signature too.
- `GET /api/grants-list` serves the signed records unchanged.
- New read route `GET /api/grants/<grant_id>`: one signed record, so a caller can fetch and present exactly one grant.
- `GET /api/grant-signing-key` keeps serving the current public key. New read route `GET /api/grant-signing-keys` lists every key the desk has used, with its key id and SPKI SHA-256. The list is a convenience. Verifiers trust only their pinned copy.

### Changes to the desk's refusal rules

- Today a missing key file means unsigned grants (`grantsig.mjs:60-62`). After the ceremony that must refuse instead.
- The setup script writes a marker file, `grant-signing-required`, beside the key. When the marker exists and the key does not, the desk refuses to record and spends no code.
- The desk keeps refusing when the key file has a mode other than 600 or holds a key of another type (`grantsig.mjs:63-68`).

## Key custody

### Where the private key lives

Three options, compared:

| Option | What it gives | What it costs |
|---|---|---|
| A file, mode 600, in the `bcauditor` data folder (`~/.local/share/bc-exchange/grant-signing-key.pem`) | the code at origin/main already does this. The phone-code secret `totp.secret` sits in the same folder (`server.mjs:257`). | any program of `bcauditor` can read it. FileVault is off (read 2026-12-03), so a removed disk exposes it. |
| The macOS keychain of `bcauditor` | encryption at rest while the keychain stays locked | the desk runs from launchd with no login. Its keychain stays locked unless its password sits somewhere the desk can read, which brings back the file. Node cannot sign inside the keychain, so the key bytes still reach memory. |
| AWS KMS asymmetric key | the private key never leaves AWS, and an IAM change stops all signing at once | a long-lived AWS credential in `bcauditor`, a network call at every grant, and grants stop when AWS is unreachable. About USD 1 per key per month, plus request charges of a few cents at desk volumes. Check the AWS price page and Ed25519 support before choosing. |

The Secure Enclave keeps keys that never leave the chip, but it supports only P-256 and needs a signed native helper. CloudHSM costs about USD 1,000 per month. Neither fits now.

**Recommendation: the file.** It matches the code that exists, it matches the phone-code secret's custody, and it costs nothing. Two additions:

- **Turn on FileVault** on the Mac. It costs nothing and protects both secrets at rest.
- **Never back up the private key.** No Time Machine destination exists (read 2026-12-03). If one appears, exclude the data folder. Recovery from loss is a new key, not a restore (see below).

### The key ceremony

The owner runs it in person, at the Mac, in the Terminal app, never in a Claude window. Before it:

- The reviewed bc-exchange commit with payload v2 runs on the desk (rollout step 3).
- The owner has recorded the desk grant that authorises the ceremony, as the bc-exchange README requires.
- The Chief has built the legacy grant manifest (below) read-only, and posted its SHA-256 in the ceremony grant request.

The ceremony:

1. Read `http://127.0.0.1:3040/api/grant-signing-key` and see the "no key yet" message.
2. Run the setup command from the bc-exchange README with `sudo -u bcauditor`. Type the Mac password yourself.
3. The script prints the public key and the key id. It never prints the private key.
4. Write the 16-character key id on paper. Paper is the anchor outside every machine.
5. Read `/api/grant-signing-key` again. The key id must match the paper.
6. Approve the ceremony grant on the desk with a phone code. Its text quotes the key id and the manifest SHA-256.
7. That grant is the first signed grant. The Chief verifies its signature read-only and reports the result.
8. Close the Terminal window.

The ceremony grant text has this shape. By convention a grant text carries no underscore.

```
I pin the desk grant signing key <key id>, Ed25519, SPKI sha256 <64 hex>.
I approve the legacy grant manifest sha256 <64 hex>: <count> grants, the last one <grant id>.
From this grant on, a grant without a valid desk signature is not my word. Anant
```

### Where the public key is pinned

- **barecount-devhub:** `config/desk-grant-keys.json`, read by the DevHub verifier at start.
- **bc-infra:** `ops/desk-grant-keys.json`, read by `ops/reference-host/grant.mjs` and `ops/serve-move/desk.mjs`.
- **bc-core:** `src/rulebook/desk-grant-signing-keys.ts`, the file draft PR 1207 already provides.
- **The ADR** records the genesis key id and SPKI SHA-256.
- **The box:** bc-infra's box set-up writes the genesis key id into the DevHub service environment as `DEVHUB_DESK_GENESIS_KEY_ID`. DevHub refuses to start when its pin file names another genesis key.

Each pin goes in by a reviewed pull request. A test in each repo checks that each key id equals the first 16 hex characters of the SHA-256 of its PEM's SPKI DER.

The pin file shape, the same in every repo:

```json
{
  "format": "bc-desk-grant-keys-v1",
  "genesis_key_id": "<16 hex>",
  "keys": [
    {
      "key_id": "<16 hex>",
      "spki_sha256": "<64 hex>",
      "public_key_pem": "-----BEGIN PUBLIC KEY-----\n...\n-----END PUBLIC KEY-----\n",
      "rollover": null,
      "retired_at": null,
      "revoked_at": null,
      "honoured_after_revocation": []
    }
  ]
}
```

### Rotation

Rotation happens on a fixed period the owner sets, and at any change of who can act as `bcauditor`. The proposed period is twelve months.

1. Run the setup script with a `--next` option. It writes `grant-signing-key.next.pem` and prints the new key id.
2. Pin the new key in every repo with a `rollover` entry still empty. Verifiers refuse its signatures until step 4.
3. Approve a rollover grant, `I rotate the desk grant signing key from <old id> to <new id>. Anant`.
4. The old key signs that grant. Each pin file records its grant id, text and signature in `rollover`.
5. The desk moves the next key into place and deletes the old private key file.
6. Each pin file sets the old key's `retired_at` to the rollover grant's `recorded_at`.

Verifiers check the chain themselves at start. Every key except the genesis key needs a `rollover` grant that an earlier pinned key signed. A pull request that adds a key without one fails at start, not only in review.

After rotation a verifier accepts the old key only for grants recorded before `retired_at`. The old public key stays pinned for good, so old grants still verify.

### Loss and compromise

- **Loss** (the file or the disk is gone): the desk refuses to record, because the marker remains. The owner runs a new ceremony. No rollover signature is possible, so the new key becomes a second genesis by owner grant, ADR amendment and bc-infra change. The lost key's public half stays pinned with `retired_at` set at the loss, so its grants still verify.
- **Compromise** (someone else may hold the key): set `revoked_at` on that key in every pin file. A verifier then refuses every signature by that key, whatever `recorded_at` says, because a thief can write any time. The owner may list grants to keep honouring in `honoured_after_revocation`, each as grant id and text SHA-256, approved by a grant under the new key.
- **Who calls a compromise:** the owner, or the Chief on evidence, by desk request. A revocation pull request is never wrong to land early. It only stops grants.

## Verification rules for DevHub on the box

### One verifier, the same everywhere

DevHub gains one module, proposed as `src/lib/desk-grant.js`. Places #1, #2, #3 and #8 call it. The bc-infra copy of the rules goes in `ops/reference-host/grant.mjs`. The bc-core draft PR 1207 holds the v1 form and needs the v2 update. The rules, in order, each failing closed:

1. **Shape.** Every field of the payload matches its pattern. Refusal `desk_grant_malformed`.
2. **Text.** `sha256(text)` equals `text_sha256`. Refusal `desk_grant_text_mismatch`.
3. **Signature present.** A grant without `signature` goes to rule 8. Any other missing signature field refuses with `desk_grant_unsigned`.
4. **Known key.** `signature_key_id` names a pinned key. Refusal `desk_grant_key_unknown`.
5. **Key state.** The key has no `revoked_at` unless the grant appears in `honoured_after_revocation`. A retired key covers only grants recorded before `retired_at`. Refusals `desk_grant_key_revoked` and `desk_grant_key_retired`.
6. **Signature.** Ed25519 verifies over the payload v2 bytes. Refusal `desk_grant_signature_invalid`.
7. **Fixed values.** `method` is `totp`, `approver` is `operator`, `signature_alg` is `ed25519`. Refusal `desk_grant_malformed`.
8. **Legacy.** A grant without a signature passes only when its exact line appears in the pinned legacy manifest. Refusal `desk_grant_unsigned`.
9. **The act.** The existing checks follow unchanged: the exact `AUTHORIZE` line, the template, single use.

Consequences for today's code:

- `requireGranted` and `fetchRequestStatus` (`pin-authority.js:36-50, 107-112`) retire. A signed `request_id` proves the grant.
- `readFromDesk` stops guarding grant reads on the box. It keeps guarding `/api/published-replies` on the Mac until those replies carry a signature too.
- A caller may present the signed grant record in the request body instead of DevHub fetching it. The verdict is the same, and a desk outage no longer blocks a pin or an approval.
- The display pages #6 and #7 show a mark per grant: signed and valid, legacy, or refused.

### How DevHub on the box reaches the desk

- The desk keeps listening on `127.0.0.1` only.
- On the Mac, `tailscale serve` maps the desk's read paths only, under the `auditor` name: `/api/grants-list`, `/api/grants/`, `/api/grant-signing-keys` and `/api/published-replies`.
- The write paths (`/api/requests`, `/api/grants`) stay on the Mac's loopback. The tailnet never reaches the phone-code form.
- The transport needs no trust. A forged answer carries no valid signature.

### Grants recorded before signing

There are two ways to honour the 802 grants recorded before the ceremony:

- **Re-sign them** at the ceremony with the new key, from the desk's own files.
- **Pin a list** of them, approved once by the owner's phone code.

**Choice: the pinned list.** The reasons:

- A signature should mean "the desk recorded this grant after a phone code, at this moment". A re-signature of an old file means only "this file existed at the ceremony". Two meanings under one key invite misreading.
- Re-signing uses the private key 802 times in one sitting, from a script, outside the recording path. The pinned list never uses it.
- The list lives in git. A reviewer can read every line, and the auditor can rebuild it independently from its own copy of `~/grants/`.
- The owner approves the list's SHA-256 in the ceremony grant, which is itself the first signed grant. The legacy set therefore chains to the new key.

The manifest:

- File: `config/desk-grant-legacy-manifest.txt` in barecount-devhub, with a byte-identical copy in bc-infra.
- One line per grant recorded before the ceremony grant, sorted by `grant_id`, UTF-8, each line ending in a line feed.
- Line form: `grant_id TAB request_id-or-dash TAB text_sha256 TAB recorded_at TAB method`.
- No later change may add a line to the list. A test pins the file's SHA-256 to the value in the ceremony grant.

A legacy grant still passes every act check after rule 8. Single-use records keep refusing grants that an act already used.

## Threats

### A Claude session on the Mac

All Claude sessions run as the operator's macOS account, not as `bcauditor`.

What the design stops:

- **Reading the key.** The operator's account cannot open `/Users/bcauditor/bc-exchange` (permission refused on 2026-12-03). The desk creates its folders with mode 700 (`grants.mjs:39`) and the key file with mode 600.
- **Minting a grant.** Posting a request is open to anyone on the Mac, but recording needs a phone code. Five wrong codes lock the desk for 30 minutes.
- **Faking the desk.** A program on another port, or on 3040 while the desk is down, can answer with any text. It cannot sign. Every verifier refuses its answers.
- **Writing a grant file or a request body.** Places #9, #10 and #13 accept text from a file or a body today. With the signature they refuse invented text.
- **Adding a key by pull request.** The new key needs a rollover grant signed by a pinned key, so verifiers refuse it at start. Replacing the genesis key needs a bc-infra change too, and the box refuses a mismatch.

What it does not stop:

- **The Mac password.** The operator's account is a macOS administrator. A program that holds the password, or root, can read every file of `bcauditor`. Claude sessions must never hold it, and no `NOPASSWD` sudo rule may exist for the operator's account.
- **Social engineering.** A request with misleading plain-language fields can still win a real phone code. The owner reads the exact wording, as today.

### Programs running as bcauditor, Codex included

- Codex runs as `bcauditor` (DEC-44456d). Its sandbox stops it writing the grants folder (`bc-infra ops/reference-runtime/own-grants.mjs:18-20`), but reading stays open.
- So the auditor can read the signing key. It can already read `totp.secret` in the same folder and record a grant today.
- The signature therefore adds no new exposure here, and removes none.
- The real fix is separate accounts: the desk alone in one, Codex in another. That happens by itself when the auditor moves to its own box (bc-docs draft PR 304, "Hosting"). An earlier split would need a new macOS account for the desk.

### A compromised DevHub box

- The box holds only public keys. It cannot mint a grant that bc-core, bc-infra or the Mac accept.
- It can lie inside DevHub: accept an unsigned grant, or change DevHub's own records. No signature stops that.
- The damage stays checkable. DevHub records `grant_id` and `grant_text_sha256` with every act it bases on a grant (`pin-authority.js:171-177`, `program-record.js:728-730`). Anyone can fetch the signed record from the desk's ledger and verify it again offline.

### Replay of a grant for a different act

- The signature binds the grant to its exact text. It does not bind the grant to one use.
- The text binds the act. Every deciding reader demands an exact line that names its target: `AUTHORIZE active-program pin | program=… | commit=…` (`pin-authority.js:90-93`), `AUTHORIZE governed live act | service=… | commit=… | runbook=…` (`guard.mjs:145`), the manifest SHA-256 and act kind (`rulebook-act.checks.ts:58-70`).
- Single use comes from each reader's own record:
  - the exclusive act record in `guard.mjs:193-197, 307`
  - `usedGrantIds` in bc-infra serve-move
  - the unique `grant_id` of `attested_seal_grant` in DevHub
  - bc-core's act code per kind (`rulebook-act.checks.ts:45-47`)
- `program-record.js` keeps no single-use record for approvals. A grant line names one phase, function and step, so a second use repeats the same approval. Adding a single-use check there stays open as a follow-up.
- The payload's first line separates grant signatures from any other kind of desk signature.

### Desk downtime

- No new grant can exist while the desk is down. That matches today.
- Every grant recorded before the outage verifies offline from its signed record and the pinned key.
- DevHub listing pages and the review-evidence scan show the desk as unreachable and record nothing, as today.
- Pins and approvals work when the caller presents the signed record.

### What the design does not change

- Who may approve: the holder of the phone code.
- What a grant means: the exact text.
- The desk's own pages, rules and deploy gate on the Mac.

## Rollout, in small reversible steps

Each step names its undo, how the auditor checks it and how the owner checks it.

1. **Record the decision.** The owner reads this chapter and the ADR follows. Undo: none needed.
2. **Payload v2 in bc-exchange.** One pull request: payload v2, the marker file, `--next`, and two read routes. Auditor: landing review with a forged-record probe. Undo: revert, since no key exists.
3. **Serve it on the desk.** The operator runs `bin/install-reviewed.zsh` under a deploy grant. Owner: `/api/grant-signing-key` shows the "no key yet" message. Undo: install the previous commit.
4. **Verifiers in log-only mode.** DevHub and bc-infra verify every grant they read and only log the result. Auditor: landing reviews. Undo: switch logging off.
5. **The key ceremony,** as above. Owner: the paper key id matches the desk. Auditor: rebuilds the legacy manifest from `~/grants/` and confirms its SHA-256.
6. **Pin the key.** One pull request each in barecount-devhub, bc-infra and bc-core PR 1207, with the manifest. Auditor: key id against the ceremony grant. Undo: revert the pins.
7. **Watch the log** for an agreed period, proposed at seven days. Every new grant must verify. Owner: reads one summary line per day.
8. **Enforce on the Mac,** DevHub still there. Undo: back to log-only.
9. **bc-core enforces** with PR 1207 merged and served by its own serve move. Undo: the serve-move return.
10. **DevHub moves to the box** under bc-infra PR 108's runbook. The verifier enforces there from the first start. Owner: a pin with a presented grant succeeds, one with a forged grant refuses.
11. **Later:** signed published replies, then `readFromDesk` and the `ps` and `lsof` checks retire. Each retirement is its own small landing.

## Needs the owner

1. **The ADR** on the wording below.
2. **Payload:** v2 as designed (recommended), or v1 as merged in bc-exchange PR 47.
3. **Custody:** the mode-600 file in `bcauditor` (recommended), the keychain, or AWS KMS at about USD 1 per month.
4. **FileVault on** for the Mac (recommended, USD 0).
5. **No backup of the private key.** Recovery is a new ceremony (recommended).
6. **Old grants:** the pinned legacy manifest (recommended), or honour none and re-ask any standing grant still needed.
7. **The ceremony:** a date, in person, and the ceremony grant wording.
8. **Rotation:** every twelve months (proposed), and who may declare a compromise.
9. **Desk reach from the box:** `tailscale serve` of the read paths only (recommended), or presented grants only.
10. **The desk account split:** at the auditor's move to its own box (recommended), or now.
11. **Deploy grants:** the bc-exchange install, and the bc-core serve move for PR 1207.
12. **The log-only period** before enforcement, proposed at seven days.

No database change: the design stores the signature in the desk's files and pins keys in code. DevHub's database gains no table or column.

### Owner decisions (2026-12-03)

The owner agreed every recommendation above in chat on 2026-12-03: payload v2; the mode-600 key file in `bcauditor`; FileVault on; no backup of the private key; the pinned legacy manifest for old grants; rotation every twelve months, with the owner alone able to declare a compromise; `tailscale serve` of the read paths only; the desk account split when the auditor moves to its own box; seven days log-only before enforcement. Still open: the ceremony date and the ceremony grant wording (item 7), the deploy grants (item 11) and the ADR itself (item 1). These are chat decisions; they become authority when recorded through the desk and the ADR.

## Proposed decision (for the ADR)

The ADR has no uid and no D-number yet. The allocator assigns both when the ADR gets its record.

- **Title:** Signed desk grants: Ed25519 signatures verified against pinned keys
- **Status:** proposed
- **Subdomain / focus:** development / operator grants

**Context.**

- Programs trust a desk grant today by reading the desk on the same Mac and checking the owner of port 3040.
- Some readers check nothing beyond the text hash, and bc-core's rulebook route never reads the desk.
- DevHub moves to a private AWS box, where no listener check can run. The desk and Codex stay on the Mac under `bcauditor`.

**Decision.**

1. The desk signs every grant it records with Ed25519, through `node:crypto`, with no new npm package.
2. The signed bytes are payload v2. It binds the key id, grant id, request id and text SHA-256.
   It also binds the recording time, method, phone-code counter and approver.
3. The desk stores the signature in the grant file and the append-only ledger, and serves it with the grant.
4. The private key lives only in the `bcauditor` account, as a mode-600 file, never copied and never backed up.
5. A key ceremony with the owner present creates it. The owner keeps the key id on paper.
6. Every verifier pins the public keys by a reviewed change: barecount-devhub, bc-infra and bc-core.
7. The ADR records the genesis key id. Each later key needs a rollover grant signed by an earlier pinned key.
8. Verifiers refuse an unsigned grant, a bad signature, an unknown key or a revoked key.
   They refuse a retired key for grants recorded after its retirement.
9. Grants recorded before the ceremony pass only through a closed legacy manifest, approved by its SHA-256 in the ceremony grant.
10. Once a key exists, the desk refuses to record a grant it cannot sign.
11. Single use and act binding stay with each verifier.
12. The listener checks retire for grants once every verifier enforces signatures.

**Consequences.**

- DevHub, bc-core and bc-infra verify grants anywhere and offline, from the record alone.
- Invented grant text in a file or a request body no longer passes.
- The desk's read paths may cross the tailnet, because the transport needs no trust.
- Programs running as `bcauditor` can still read the key, as they can read the phone-code secret. Separate accounts close that.
- Losing the key stops new grants until a new ceremony.
- Cost: USD 0 per month.
