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

> **Status: design, proposed, revision 2.** Nothing in this chapter is built beyond what already sits at origin/main. No key exists. It records the owner's choice of 2026-12-03: the desk signs each recorded grant, and every verifier checks the signature with a pinned public key. Revision 2 answers the auditor's design review gen-81f917-01 (bc-external-audit `a08ddd81`). The companion chapter is `docs/development/devhub-identity-roles-and-remote-access.md` (bc-docs draft PR 304). The proposed ADR wording is the last section.

Grounded at these heads, read on 2026-12-03:

- barecount-devhub `46e754f0` (origin/main)
- bc-exchange `9081368` (origin/main)
- bc-infra `2629c82` (origin/main), and draft PR 108 at `43b35594`
- bc-core `2e1962ee` (origin/main), and draft PR 1207 at `db24455a`
- bc-db `12a7ec84` (origin/main)
- bc-external-audit `824216ba` (origin/main), and the review reply at `a08ddd81`

## Owner summary

1. Today programs trust a grant by reading the desk on the same Mac. Some check who owns port 3040, some only the text hash.
2. From the DevHub box that check cannot run. A signature replaces it, for grants and for the list of published Codex replies.
3. The desk already has signing code (bc-exchange PR 47). No key exists yet, and the served desk predates that code.
4. This design widens what the signature covers: the request, the phone-code fact and the key id.
5. The private key stays in the `bcauditor` account as a mode-600 file, never copied, never backed up. Losing it means a new ceremony.
6. Grants recorded before the ceremony keep working through one closed list. The setup script builds it at key creation, and the owner approves it by phone code.
7. A grant authorises one act. Each store that acts on a grant records its use durably and refuses a second use.
8. Honest limit: anything running as `bcauditor`, Codex included, can read the key, exactly as it can read the phone-code secret today.
9. Cost: USD 0. No new npm package and no AWS service. Single use needs two database changes, and both need the owner (see "Needs the owner").
10. DevHub stays on the Mac until signed grants and signed reply lists pass a proof on the box.

## Today's trust path

### What a recorded grant holds

- The desk records a grant only after a valid phone code (`bc-exchange src/grants.mjs:123-155`).
- The record carries `grant_id`, `text`, `text_sha256`, `recorded_at`, `method` (always `totp`), `totp_counter`, `request_id`, `requested_by` and `thread` (`grants.mjs:140-144`).
- The desk writes each grant to `~/grants/<grant_id>.json` and appends it to `~/grants/ledger.jsonl` in the `bcauditor` account (`grants.mjs:146-148`).
- Only then does it set the request's status to `granted` (`grants.mjs:149-153`). These are three separate writes with no rollback. A stop between them leaves a recorded grant beside a request that still says `pending`.
- `GET /api/grants-list` lists every grant file (`bc-exchange src/server.mjs:352-354`).
- The desk listens on `127.0.0.1:3040` only (`server.mjs:424`). launchd runs it as `bcauditor` (`co.selenite.bcauditor.exchange.plist`).
- The phone code locks for 30 minutes after five wrong codes and refuses a reused code (`bc-exchange src/totp.mjs:8-9, 49-62`).

Live read on 2026-12-03, read-only: the desk holds 802 grants, from `2026-09-28T13:46:16.852Z` to `2026-12-02T15:55:36.903Z`. Every one has method `totp`. One has no request. None carries a signature.

### Every place that reads or verifies a grant

Fifteen places read or carry desk grants or desk answers today. Eleven of them decide something from what they read.

| # | Where | What it decides | What it trusts |
|---|---|---|---|
| 1 | DevHub `src/lib/pin-authority.js:18-33, 75-83, 107-112, 123-139` | the active-program pin and retire (`src/routes/active-program.js:37-64`) | `text_sha256` equals the hash of the text, the caller's hash matches, and `GET /api/requests/<id>` says `granted`. No listener check. No single-use record. |
| 2 | DevHub `src/lib/program-record.js:694-708` | an `operator_approval` row (`src/routes/program.js:47`, MCP `devhub_program_do`) | the same three checks, through `pin-authority`. No listener check. No single-use record (`program-record.js:722-749`). |
| 3 | DevHub `src/lib/review-evidence.js:81-100` | operator verdicts and seals on deliverables (`src/routes/controllers.js:85-89`, MCP `devhub_review_evidence_scan`) | exact template text, and the desk listener owner through `readFromDesk`. |
| 4 | DevHub `src/lib/codex-verdicts.js:109-119` | Codex verdicts from published replies | the desk's `/api/published-replies` list, through `readFromDesk`. A desk answer, not a grant. |
| 5 | DevHub `src/lib/desk-identity.js:35-61` | the listener check that #3 and #4 use | the URL host is `127.0.0.1` (`desk-identity.js:50`), and `netstat` or `ss` names one listener owned by `bcauditor`, the same pid before and after the read. |
| 6 | DevHub `src/lib/desk.js:30-41` | nothing: the `/desk` mirror page (`src/index.js:761`) | display only |
| 7 | DevHub `src/lib/operator-directions.js:22-35` | nothing: the `/operator-directions` page (`src/index.js:824-826`) | display only |
| 8 | DevHub `scripts/governed-act/guard.mjs:91-141` | a governed live act on devhub or bc-core | `ps` finds one desk program of `bcauditor`, `lsof` shows no other listener, `method` is `totp`, the text hash checks out and matches the stated one. Single use by an exclusive act record (`guard.mjs:196-197, 297-300`). |
| 9 | DevHub `scripts/rules/first-load-body.mjs:368` and `scripts/rules/rule-version-body.mjs:270` | nothing: they build a rulebook act body from a grant text file | the operator's copy of the text |
| 10 | bc-core `src/rulebook/rulebook-act.checks.ts:58-70` | a rulebook act | only the caller's text, its hash, the manifest hash and the act kind. It never reads the desk. The request key binds the request hash, not the grant id (`rulebook-act.checks.ts:44-52`). Draft PR 1207 adds the signature check. |
| 11 | bc-infra `ops/reference-host/grant.mjs:8-23` with `ops/reference-host/real.mjs:59-63` | reference-host apply, host-files `do`, `put-back` and `retire` (`ops/host-files/grant.mjs:6-15`), secrets-identity `do` (`ops/secrets-identity/cli.mjs:186`) | `method` is `totp`, the text hash checks out, an exact line. The desk URL is a constant. No listener check. No single-use record. |
| 12 | bc-infra `ops/serve-move/desk.mjs:4-35, 91-101` | serve-move (`ops/serve-move/real.mjs:215`), and reference-runtime for every account but `bcauditor` (`ops/reference-runtime/real.mjs:97`) | `ps` and `lsof` as in #8. Its own header says it cannot tie the port to the pid without root. Single use through a scan of earlier `move.json` files (`ops/serve-move/evidence.mjs:167-176`, `ops/serve-move/checks.mjs:161-162`). |
| 13 | bc-infra `ops/reference-runtime/own-grants.mjs:51-72` | reference-runtime `do` and `undo` when it runs as `bcauditor` (`ops/reference-runtime/apply.mjs:42-47, 56-59`) | the grant file itself. Its header says it cannot prove the desk wrote the file (`own-grants.mjs:18-20`). |
| 14 | bc-infra `ops/reference-runtime/grant.mjs:15-32` | the decision for #12 and #13 in reference-runtime | `method` is `totp`, the text hash, the exact first line, and the used-grant scan. It sees only the four fields `own-grants.mjs:57` keeps. |
| 15 | the auditor: bc-external-audit `service/shadow/prompt.md:31-34` | the auditor treats a recorded grant as the operator's word | the files in `~/grants/`, read directly as `bcauditor` |

The desk also reads its own grants for its rules page (`bc-exchange src/rules.mjs`), its auditor mode (`server.mjs:248`) and its deploy gate (`src/deploygate.mjs:24-33`). Those stay on the Mac inside `bcauditor` and need no change.

### What the readers rely on

- **`text_sha256`** binds nothing by itself. Any reader that accepts a grant from a file or a body, as #9, #10 and #13 do, believes whoever wrote it.
- **`grant_id`** names the grant. It proves nothing about the desk.
- **The phone-code fact** lives in `method: totp` and in the request's status. A reader can check either only by asking the desk.
- **The listener owner** is the only proof that the desk answered. Places #3, #4, #5, #8 and #12 check it, each with a limit its own header states. Places #1, #2, #11 and #13 do not check it at all.
- **From the DevHub box** none of the listener checks can run. The tools `netstat`, `ps` and `lsof` see the box, not the Mac.
- **On the box, `readFromDesk` refuses every read.** It accepts only a desk URL on `127.0.0.1` (`desk-identity.js:50`). Places #3 and #4 would record no operator verdict and no Codex verdict.
- **Reference-runtime drops fields.** `parseGrant` in `own-grants.mjs:51-58` returns only `grant_id`, `text`, `text_sha256` and `method`. A signature, key id, request id or time never reaches the decision in `reference-runtime/grant.mjs`.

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

- **The request.** Places #1 and #2 ask the desk whether the request is `granted`. A signed `request_id` proves something narrower: the desk recorded this grant from that request after a phone code. It does not prove that the later status write finished (`grants.mjs:146-153`). Under this design the signed grant record is the authority. The request status becomes a label, and no verifier reads it.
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
- The **record digest** of a grant is the SHA-256 of its exact payload v2 bytes. Use records and revocation exceptions name a grant by this digest (see "Grant use" and "Loss and compromise").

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

### Desk write order and recovery

The grant record is the authority, so the desk writes it first and repairs everything after it by rolling forward:

1. Write the grant file through a temporary file and a rename, so no reader ever sees half a record.
2. Append the ledger line.
3. Set the request to `granted` with the grant id.

Recovery runs at every desk start and before every new recording:

- A grant file with no ledger line gets its line appended, byte-equal to the file's record.
- A grant whose `request_id` names a request still `pending` sets that request to `granted` with the grant id.
- A pending request that already has a grant refuses a second recording. The desk checks this before it reads the phone code, so the code stays unspent.
- A ledger line with no grant file refuses all recording until the owner looks. The desk never deletes or rewrites either store.

A stop between the writes therefore loses no grant and cannot yield two grants for one request.

### Changes to the desk's refusal rules

- Today a missing key file means unsigned grants (`grantsig.mjs:60-62`). After the ceremony that must refuse instead.
- The setup script writes a marker file, `grant-signing-required`, beside the key. When the marker exists and the key does not, the desk refuses to record and spends no code.
- The desk keeps refusing when the key file has a mode other than 600 or holds a key of another type (`grantsig.mjs:63-68`).

## Signed published-reply lists

DevHub records a Codex verdict only for a reply that the desk lists in `/api/published-replies` (`codex-verdicts.js:109-119`). The desk builds that list from the auditor's own run records (`bc-exchange src/published.mjs:21-37`). On the box `readFromDesk` refuses every read, so this list needs its own proof before DevHub moves.

The design: the desk signs each listed entry with the same key, under a payload kind of its own.

```
bc-published-reply-signature-v1
key_id=<16 lower-case hex>
thread=<^gen-[0-9a-f]{6}$>
number=<^\d{2}$>
name=<^(RESPONSE|PROOF|CLOSURE)-Codex-gen-[0-9a-f]{6}-\d{2}-[A-Za-z0-9._-]+\.md$>
commit=<40 lower-case hex>
sha256=<64 lower-case hex: sha256 of the published reply bytes>
```

- The patterns are those of `published.mjs:10-13`. No value can hold a line feed or an `=`.
- The desk signs each entry when it serves the list. Ed25519 is deterministic, so one entry always carries the same signature under one key.
- The signature means "the desk read this publish record in the auditor's run folder". It does not mean a phone code. The first line keeps the two meanings apart.
- DevHub's Codex-verdict reader verifies every entry against a pinned key that is neither retired nor revoked. The reader drops each entry that fails, with a note. An empty result records nothing, as today.
- DevHub keeps its other checks unchanged: the protocol-valid reply, the `Answers:` line and the SHA-256 of `git show <commit>:docs/<name>`.
- The desk keeps no state for this. No legacy list exists for replies, because the desk signs old entries at serve time like new ones.

Until DevHub enforces this check, it keeps `readFromDesk` for the reply list and stays on the Mac. If DevHub ever ran on the box before then, every Codex verdict and every operator verdict would wait unrecorded. That outcome is a refusal, never a wrong record. Rollout step 11 forbids it.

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
- The owner has recorded the desk grant that authorises the ceremony, as the bc-exchange README requires. That grant carries no signature, so the legacy manifest holds it.

The ceremony:

1. Read `http://127.0.0.1:3040/api/grant-signing-key` and see the "no key yet" message.
2. Stop the desk with the launchd command from the bc-exchange README.
3. Run the setup command from the README with `sudo -u bcauditor`. Type the Mac password yourself.
4. The script builds the legacy manifest, writes the key and the marker, then prints three things.
5. It prints the key id, the manifest SHA-256 and its grant count. It never prints the private key.
6. Write the 16-character key id and the manifest SHA-256 on paper.
7. Start the desk again. Read `/api/grant-signing-key`. The key id must match the paper.
8. The Chief posts the ceremony grant request with the printed values. Check them against the paper.
9. Approve it with a phone code. It is the first signed grant.
10. The Chief verifies its signature read-only and reports the result. Close the Terminal window.

The desk is stopped from step 2 to step 7, so no grant can be recorded while the manifest is built. After step 7 the marker makes the desk refuse any grant it cannot sign. The manifest therefore holds every unsigned grant that will ever exist.

The ceremony grant text has this shape. By convention a grant text carries no underscore.

```
I pin the desk grant signing key <key id>, Ed25519, SPKI sha256 <64 hex>.
I approve the legacy grant manifest sha256 <64 hex>: <count> grants, the last one <grant id>.
From this grant on, a grant without a valid desk signature is not my word. Anant
```

### Where the public key is pinned

- **barecount-devhub:** `config/desk-grant-keys.json`, read by the DevHub verifier at start.
- **bc-infra:** `ops/desk-grant-keys.json`, read by the shared verifier `ops/desk-grant/verify.mjs` (see "The bc-infra verifier").
- **bc-core:** `src/rulebook/desk-grant-signing-keys.ts`, the file draft PR 1207 already provides.
- **The ADR** records the genesis key id and SPKI SHA-256.
- **The box:** bc-infra's box set-up writes the genesis key id into the DevHub service environment as `DEVHUB_DESK_GENESIS_KEY_ID`. DevHub refuses to start when its pin file names another genesis key.

Each pin goes in by a reviewed pull request. A test in each repo checks that each key id equals the first 16 hex characters of the SHA-256 of its PEM's SPKI DER.

The pin file shape, the same in every repo:

```json
{
  "format": "bc-desk-grant-keys-v2",
  "genesis_key_id": "<16 hex>",
  "keys": [
    {
      "key_id": "<16 hex>",
      "spki_sha256": "<64 hex>",
      "public_key_pem": "-----BEGIN PUBLIC KEY-----\n...\n-----END PUBLIC KEY-----\n",
      "rollover": null,
      "recovery": null,
      "retired_at": null,
      "revoked_at": null,
      "honoured_after_revocation": [
        {
          "grant_id": "<grant id>",
          "record_sha256": "<64 hex: sha256 of the exact payload v2 bytes>",
          "signature": "<base64 of the 64-byte signature>",
          "use_record": "<where its use was recorded before revoked_at: repo, path or table, and the row or file>"
        }
      ]
    }
  ]
}
```

### Rotation

Rotation happens on a fixed period the owner sets, and at any change of who can act as `bcauditor`. The proposed period is twelve months.

1. Run the setup script with a `--next` option. It writes `grant-signing-key.next.pem` and prints the new key id.
2. Pin the new key in every repo with `rollover` still empty. Verifiers refuse its signatures until step 4.
3. Approve a rollover grant, `I rotate the desk grant signing key from <old id> to <new id>. Anant`.
4. The old key signs that grant. Each pin file records its grant id, text and signature in `rollover`.
5. The desk moves the next key into place and deletes the old private key file.
6. Each pin file sets the old key's `retired_at` to the rollover grant's `recorded_at`.

Verifiers check the chain themselves at start. Every key except the genesis key needs a `rollover` grant that an earlier pinned key signed, or a `recovery` entry (see "Loss"). A pull request that adds a key without either fails at start, not only in review.

After rotation a verifier accepts the old key only for grants recorded before `retired_at`. The old public key stays pinned for good, so old grants still verify.

### Loss and compromise

**Loss** (the file or the disk is gone). The marker stays, so the desk refuses to record. No desk grant can authorise the recovery, because the desk cannot record one. The recovery is therefore a separate act of the owner, in person:

1. At the Mac, in Terminal, run the setup script with `--after-loss` as `bcauditor`. Type the Mac password yourself.
2. The script refuses unless the marker exists and the key file does not.
3. It asks for a phone code and checks it with the desk's own phone-code module.
4. That check spends the code and honours the lockout. A wrong code changes nothing.
5. It writes the new key and a recovery record naming the lost key id and the new one.
6. It prints the new key id. Write it on paper beside the lost one.
7. Start the desk. The first grant to record is the recovery grant, signed by the new key.

The recovery grant text has this shape:

```
I replace the lost desk grant signing key <lost key id> with <new key id>, SPKI sha256 <64 hex>. Anant
```

Pinning the new key takes three reviewed changes. The first is an ADR amendment. The second is a pin pull request in each repo that fills the new key's `recovery` entry. The third is the bc-infra change of `DEVHUB_DESK_GENESIS_KEY_ID`. The `recovery` entry holds the recovery grant's id, text and signature. Verifiers accept a `recovery` key only under two conditions. Its recovery grant verifies under that key. Its text names a lost key that the pin file marks retired. The lost key's public half stays pinned with `retired_at` set at the loss, so its grants still verify.

**Compromise** (someone else may hold the key).

- Only the owner declares a compromise. The Chief or the auditor may raise one by a desk request with the evidence. The revocation pull requests land on the owner's word.
- The owner gives that word by a direct desk grant. If the desk itself is in doubt, the owner merges the revocation pull requests in person.
- Revocation sets `revoked_at` on that key in every pin file. A verifier then refuses every signature by that key, whatever `recorded_at` says, because a thief can write any time.
- The owner may keep honouring a grant through `honoured_after_revocation`, approved by a grant under the new key. Each entry pins the record digest and the exact signature, as the shape above shows.
- A verifier accepts the entry only when three checks hold. The presented record rebuilds to payload v2 bytes with exactly that digest. The signature string is identical. Ed25519 verifies under the revoked key.
- A changed request id, recording time, phone-code counter or any other signed field changes the digest, so a re-signed variant fails. Every other signature by that key stays refused.
- An entry may name only a grant whose use record, with its record digest, predates the suspected compromise time. The reviewer of the exception compares the pinned digest with that use record and with the desk ledger line. Both live outside the reach of anyone who holds only the key.
- A grant with no such use record cannot be an exception. The owner approves it again under the new key.

## Verification rules

### One verifier per repo, the same rules everywhere

DevHub gains one module, proposed as `src/lib/desk-grant.js`. Places #1, #2, #3 and #8 call it. bc-infra gains one module, `ops/desk-grant/verify.mjs`, described below. The bc-core draft PR 1207 holds the v1 form and needs the v2 update. The rules, in order, each failing closed:

1. **Whole record.** The verifier receives the record exactly as the desk served or wrote it, every field kept. A caller that copies only some fields fails its test.
2. **Shape.** Every field of the payload matches its pattern. Refusal `desk_grant_malformed`.
3. **Text.** `sha256(text)` equals `text_sha256`. Refusal `desk_grant_text_mismatch`.
4. **Signature present.** A grant without `signature` goes to rule 9. Any other missing signature field refuses with `desk_grant_unsigned`.
5. **Known key.** `signature_key_id` names a pinned key. Refusal `desk_grant_key_unknown`.
6. **Key state.** A revoked key passes only through a matching `honoured_after_revocation` entry, by record digest and signature. A retired key covers only grants recorded before `retired_at`. Refusals `desk_grant_key_revoked` and `desk_grant_key_retired`.
7. **Signature.** Ed25519 verifies over the payload v2 bytes. Refusal `desk_grant_signature_invalid`.
8. **Fixed values.** `method` is `totp`, `approver` is `operator`, `signature_alg` is `ed25519`. Refusal `desk_grant_malformed`.
9. **Legacy.** A grant without a signature passes only when its exact line appears in the pinned legacy manifest. Refusal `desk_grant_unsigned`.
10. **The act.** The existing act checks follow unchanged: the exact `AUTHORIZE` line, the template, the manifest hash.
11. **Use.** The store reserves the grant for this act durably before the first change (see "Grant use"). Refusal `desk_grant_used`.

Consequences for today's code:

- `requireGranted` and `fetchRequestStatus` (`pin-authority.js:36-50, 107-112`) retire. The signed grant record is the authority, and the request status is only a label (see "Desk write order and recovery").
- `readFromDesk` stops guarding grant reads and the reply list once DevHub enforces signatures on both. Until then it keeps guarding both on the Mac.
- A caller may present the signed grant record in the request body instead of DevHub fetching it. The verdict is the same, and a desk outage no longer blocks a pin or an approval.
- The display pages #6 and #7 show a mark per grant: signed and valid, legacy, or refused.

### The bc-infra verifier

bc-infra has three deciding readers, and all three move to one shared module:

| Reader | Today | Under this design |
|---|---|---|
| `ops/reference-host/grant.mjs:8-23`, used by reference-host, host-files and secrets-identity | full records from `real.mjs:59-63`, no signature check | calls `verify.mjs` first, then its own line check |
| `ops/serve-move/checks.mjs:148-162`, records from `serve-move/desk.mjs:91-101` | full records, listener check by `ps` and `lsof` | calls `verify.mjs` first, then its own checks |
| `ops/reference-runtime/grant.mjs:15-32`, records from `serve-move/desk.mjs` or `own-grants.mjs:64-72` | `own-grants.mjs:57` keeps four fields and drops the signature, key id, request id and time | `parseGrant` returns the whole parsed record, and `grant.mjs` calls `verify.mjs` first |

Rules for the bc-infra module:

- `verify.mjs` applies rules 1 to 9 above with the pins in `ops/desk-grant-keys.json` and the legacy manifest copy.
- `own-grants.mjs` keeps every check it has today: folder and file ownership, mode, one link and bounded size. It stops copying fields.
- After enforcement, the header's limit in `own-grants.mjs:18-20` closes for signed grants. A file that the desk did not write carries no valid signature.
- The tests run in each of the three readers, through the real reader path. Each of these must refuse:
  - a forged record
  - a record with the signature stripped
  - a record with a changed request id, time or counter
  - an unsigned record outside the manifest
- The `reference-runtime` test drives the `bcauditor` path through `own-grants.mjs`, not only the HTTP path.

### How DevHub on the box reaches the desk

- The desk keeps listening on `127.0.0.1` only.
- On the Mac, `tailscale serve` maps the desk's read paths only, under the `auditor` name: `/api/grants-list`, `/api/grants/`, `/api/grant-signing-keys` and `/api/published-replies`.
- The write paths (`/api/requests`, `/api/grants`) stay on the Mac's loopback. The tailnet never reaches the phone-code form.
- The transport needs no trust. A forged answer carries no valid signature, for grants and for reply entries alike.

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

- The setup script builds it at key creation, with the desk stopped (ceremony steps 2 to 7). No unsigned grant can be recorded after that moment, because the marker refuses it.
- File: `config/desk-grant-legacy-manifest.txt` in barecount-devhub, with a byte-identical copy in bc-infra.
- One line per grant file present at key creation, sorted by `grant_id`, UTF-8, each line ending in a line feed.
- Line form: `grant_id TAB request_id-or-dash TAB text_sha256 TAB recorded_at TAB method`.
- No later change may add a line to the list. A test pins the file's SHA-256 to the value in the ceremony grant.
- The auditor rebuilds it from its own read of `~/grants/` after the ceremony. Every unsigned grant file must appear in it, and every line must have a recording time before the ceremony grant's. A missing or extra line stops enforcement until the owner decides.

A legacy grant still passes every act check after rule 9. The use records still refuse a grant that an act already used.

## Grant use

### The policy per act

The signature binds a grant to its text. It does not limit how often a reader acts on it. The policy is: **one grant, one act**, unless a row below says otherwise. Each store enforces it with a durable reservation, written in the same transaction or exclusive create as the act's own record, before the first change.

| Act | Store | Enforced today | Required |
|---|---|---|---|
| active-program pin and retire (#1) | DevHub database | nothing. The binding goes to the `activity` table as text (`pin-authority.js:171-177`). | a row in a new DevHub table `desk_grant_use`, `grant_id` unique, inserted in the same transaction as the pin or retire. Needs the owner. |
| program-record `operator_approval` (#2) | DevHub database | nothing. `program_record.grant_id` has no unique index (`program-record.js:36-55`). The check at `program-record.js:694-708` passes a second request with the same grant, and `record` inserts it (`program-record.js:738-749`). | a row in `desk_grant_use`, inserted inside the transaction at `program-record.js:745-748`. Needs the owner. |
| operator verdicts and seals (#3) | DevHub database | a verdict grant records once per deliverable (`deliverable_review` unique evidence index). A seal grant records once (`attested_seal_grant.grant_id` unique, `review-evidence.js:68-69`). | unchanged. A verdict template names one deliverable at one hash, so a repeat scan records nothing new. |
| governed live act (#8) | act record files | exclusive create of `<grant id>.act.json` (`guard.mjs:196-197, 297-300`) | unchanged. The record adds the record digest. |
| serve-move and reference-runtime (#12, #13, #14) | evidence folders | a scan of earlier `move.json` files (`serve-move/evidence.mjs:167-176`), then a later write. Two runs at once can both pass the scan. | an exclusive create of `<evidence root>/grant-use/<grant id>.json`, holding the record digest and the act, before the first change. The scan stays as a second net. |
| reference-host apply, host-files `do`, `put-back` and `retire`, secrets-identity `do` (#11) | none | nothing. A grant can repeat its act. | the same exclusive create in each command's evidence root. This changes behaviour today, so it needs the owner. |
| bc-core rulebook act (#10) | `rulebook.rule_act` | the request key is unique (`bc-db migrations/0102_rulebook.sql:173`). The grant id has only a plain index (`0102_rulebook.sql:174`). The checks bind the request key to the request hash, not to the grant (`rulebook-act.checks.ts:44-52`). | a bc-db forward migration that adds a unique index on `rule_act.operator_grant_id`. bc-core (PR 1207) also checks that the body's `operator_grant_id` equals the signed record's. A retry with the same request key keeps its stored answer. Needs the owner. |

The proposed DevHub table, for the owner's decision:

| Column | Type | Rule |
|---|---|---|
| `desk_grant_use_id` | integer | primary key |
| `grant_id` | text | not null, unique |
| `record_sha256` | text | not null, 64 hex, the record digest |
| `act_kind_code` | text | not null: `active_program_pin`, `active_program_retire` or `program_approval` |
| `act_ref_text` | text | not null: the row or binding the act wrote |
| `session_id` | integer | foreign key to `sessions` |
| `used_at` | datetime | not null |

Tests in each store: a second, distinct request carrying the same signed grant refuses with `desk_grant_used`. A retry of the same request where the store allows one (bc-core's request key) returns the first answer and writes nothing.

### Replay of a grant for a different act

- The text binds the act. Every deciding reader demands an exact line that names its target: `AUTHORIZE active-program pin | program=… | commit=…` (`pin-authority.js:90-93`), `AUTHORIZE governed live act | service=… | commit=… | runbook=…` (`guard.mjs:145`), the manifest SHA-256 and act kind (`rulebook-act.checks.ts:58-70`).
- The use record stops a second use for the same act. The act's line stops use for another act.
- The payload's first line separates grant signatures from reply-list signatures and any later kind.

## Threats

### A Claude session on the Mac

All Claude sessions run as the operator's macOS account, not as `bcauditor`.

What the design stops:

- **Reading the key.** The operator's account cannot open `/Users/bcauditor/bc-exchange` (permission refused on 2026-12-03). The desk creates its folders with mode 700 (`grants.mjs:39`) and the key file with mode 600.
- **Minting a grant.** Posting a request is open to anyone on the Mac, but recording needs a phone code. Five wrong codes lock the desk for 30 minutes.
- **Faking the desk.** A program on another port, or on 3040 while the desk is down, can answer with any text. It cannot sign. Every verifier refuses its answers, grants and reply entries alike.
- **Writing a grant file or a request body.** Places #9, #10 and #13 accept text from a file or a body today. With the signature they refuse invented text.
- **Adding a key by pull request.** The new key needs a rollover grant or an owner recovery grant. Verifiers refuse any other key at start. Replacing the genesis key needs a bc-infra change too, and the box refuses a mismatch.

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
- The damage stays checkable. DevHub records the grant id and the record digest with every act it bases on a grant (`desk_grant_use`). Anyone can fetch the signed record from the desk's ledger and verify it again offline.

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
2. **bc-exchange.** One pull request: payload v2, the marker, `--next`, `--after-loss`, manifest building, signed reply lists, write order and recovery, read routes. Its README gains the desk's stop and start commands. Auditor: landing review with forged-record probes. Undo: revert, since no key exists.
3. **Serve it on the desk.** The operator runs `bin/install-reviewed.zsh` under a deploy grant. Owner: `/api/grant-signing-key` shows the "no key yet" message. Undo: install the previous commit.
4. **Use records.** The DevHub table and the bc-infra reservations land and enforce at once. They need no key. Auditor: landing reviews with the second-request test. Undo: revert.
5. **bc-db and bc-core use records.** The unique grant index migration and its bc-core check, under their own gates. Undo: the migration's rollback.
6. **Verifiers in log-only mode.** DevHub verifies grants and reply entries, bc-infra all three readers. Only logging. Auditor: landing reviews. Undo: switch logging off.
7. **The key ceremony,** as above. Owner: the paper values match the desk. Auditor: rebuilds the legacy manifest and confirms its SHA-256.
8. **Pin the key.** One pull request each in barecount-devhub, bc-infra and bc-core PR 1207, with the manifest. Auditor: key id against the ceremony grant. Undo: revert the pins.
9. **Watch the log** for an agreed period, proposed at seven days. Every new grant and reply entry must verify. Owner: reads one summary line per day.
10. **Enforce on the Mac,** DevHub still there, for grants and reply lists. bc-core enforces with PR 1207 served. Undo: back to log-only.
11. **Box proof, before DevHub serves there.** Details below. Owner: reads the result. Undo: nothing changed.
12. **DevHub moves to the box** under bc-infra PR 108's runbook. The verifier enforces there from the first start. Owner: a pin with a presented grant succeeds, one with a forged grant refuses.
13. **Later:** `readFromDesk` and the `ps` and `lsof` checks retire. Each retirement is its own small landing.

The box proof of step 11 runs the box's DevHub build against the desk over the tailnet, writing nothing:

- DevHub admits a real reply that the auditor published after step 10.
- A forged reply list refuses: a changed SHA-256, a key that is not pinned, and a stripped signature.
- A real signed grant verifies. A forged grant and a stripped grant refuse.

DevHub moves only when all of them hold. Until then it stays on the Mac, where `readFromDesk` keeps working.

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
13. **New, revision 2: the DevHub table `desk_grant_use`.** A DevHub database change, under the Database Change Protocol.
14. **New, revision 2: the bc-db migration** with a unique index on `rulebook.rule_act.operator_grant_id`. A platform database change.
15. **New, revision 2: single use for reference-host, host-files and secrets-identity.** Today a grant can repeat these acts. Recommended: one grant, one act.
16. **New, revision 2: one key, two signature kinds.** The first payload line keeps grants and reply entries apart. Recommended. The other choice is a second key with its own ceremony.
17. **New, revision 2: recovery after loss** by the owner's phone code in the setup script, as designed above.

Items 13 and 14 change the owner's earlier "no database change" reading of this design. Nothing changes in either database until the owner says yes to the exact change.

### Owner decisions (2026-12-03)

The owner agreed every recommendation of items 1 to 12 in chat on 2026-12-03. That covers payload v2, the mode-600 key file in `bcauditor`, FileVault on and no backup of the private key. It also covers the pinned legacy manifest, rotation every twelve months and the owner alone declaring a compromise. It covers `tailscale serve` of the read paths only, the desk account split at the auditor's move and seven days log-only.

Still open: the ceremony date and wording (item 7), the deploy grants (item 11) and the ADR itself (item 1). The new items 13 to 17 are open too.

These are chat decisions, not recorded authority. The auditor did not treat them as authority (gen-81f917-01), and this design does not either. They count once recorded through the desk and the ADR.

Revision 2 aligns the compromise caller with the owner's decision. Only the owner declares a compromise, and others may only raise one.

## Proposed decision (for the ADR)

The ADR has no uid and no D-number yet. The allocator assigns both when the ADR gets its record.

- **Title:** Signed desk grants: Ed25519 signatures verified against pinned keys
- **Status:** proposed
- **Subdomain / focus:** development / operator grants

**Context.**

- Programs trust a desk grant today by reading the desk on the same Mac and checking the owner of port 3040.
- Some readers check nothing beyond the text hash, and bc-core's rulebook route never reads the desk.
- Several stores let one grant authorise a second act.
- DevHub moves to a private AWS box, where no listener check can run. The desk and Codex stay on the Mac under `bcauditor`.

**Decision.**

1. The desk signs every grant it records with Ed25519, through `node:crypto`, with no new npm package.
2. The signed bytes are payload v2. It binds the key id, grant id, request id and text SHA-256.
   It also binds the recording time, method, phone-code counter and approver.
3. The desk stores the signature in the grant file and the append-only ledger, and serves it with the grant.
4. The desk writes the grant record first and repairs the ledger and request status by rolling forward.
5. The desk signs each entry of its published-reply list under a separate payload kind.
6. The private key lives only in the `bcauditor` account, as a mode-600 file, never copied and never backed up.
7. A key ceremony with the owner present creates it. The owner keeps the key id on paper.
8. Every verifier pins the public keys by a reviewed change: barecount-devhub, bc-infra and bc-core.
9. The ADR records the genesis key id. Each later key needs a rollover grant or an owner recovery after loss.
10. Verifiers refuse an unsigned grant, a bad signature, an unknown key or a revoked key.
    They refuse a retired key for grants recorded after its retirement.
11. A revoked key's grant passes only through an exception that pins its record digest and signature.
12. Grants recorded before the ceremony pass only through a closed legacy manifest, built at key creation.
13. Once a key exists, the desk refuses to record a grant it cannot sign.
14. One grant authorises one act. Each store reserves the grant durably before the act changes anything.
15. DevHub moves to the box only after signed grants and signed reply lists pass a proof there.

**Consequences.**

- DevHub, bc-core and bc-infra verify grants anywhere and offline, from the record alone.
- Invented grant text in a file or a request body no longer passes.
- The desk's read paths may cross the tailnet, because the transport needs no trust.
- Programs running as `bcauditor` can still read the key, as they can read the phone-code secret. Separate accounts close that.
- Losing the key stops new grants until the owner's recovery.
- Single use adds one DevHub table and one bc-db unique index.
- Cost: USD 0 per month.
