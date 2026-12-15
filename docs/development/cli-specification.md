---
id: cli-specification
order: 46
title: "The bc command line tool: specification"
status: drafting
authority: reference
depends_on: [devhub, decision-and-change-procedure, dev-workstation-mac-mini]
governing_sources:
  - The ruled CLI plan, barecount-devhub branch claude/operator-review-content, artifacts/operator-review/CLI-PLAN-one-page-2026-11-23.md (ruled "All as drafted", 2026-11-23)
  - The CLI blueprint, same branch, artifacts/operator-review/CLI-BLUEPRINT-2026-11-23.md
  - Owner rulings Q6 and Q7 of 2026-12-15, barecount-devhub artifacts/chief/owner-decisions-2026-12-15.md
  - The plan against today's code, barecount-devhub artifacts/chief/prg66-m11-cli-plan-vs-code-2026-12-15.md
governing_adrs: []
errata_referenced: []
v2_sources: []
diagrams: []
---

# The bc command line tool: specification

**Status:** drafting. This page is step 1 of the build order of PRG-66 (task TSK-24831c). No code exists. The owner rules on this page before anyone writes code.

**Read dates.** Each citation has the form `file:line@commit`. The reader took bc-core at `origin/main` 92d4ac70, bc-demo at aa73ac5a and bc-exchange at d8991d8, all on 2026-12-15. Source reading backs every claim about a program. No program ran for this page.

## 1. What the tool is

`bc` is one thin tool. It calls the served engine over HTTP, and it starts the standalone programs of bc-core as they are. It holds no rule of its own. Every refusal comes from the engine or from a program, and the tool only reports it.

- Package `@barecount/bc`, in its own repository `bc-cli`, published through CodeArtifact (owner ruling Q7, 2026-12-15). The build creates the repository when it starts. That is a GitHub act raised with the owner.
- The tool calls requests and built programs only. It never imports engine code and never opens a database connection.
- One command per feature. Names follow `bc <noun> <verb>`.
- It signs in as a person does, with the same Cognito identity and the same roles.
- Each command can say what it would do, offer a trial where the engine has one, give a plain result and name the next step.

## 2. The two kinds of command

| Kind | How the tool acts | Login | Commands |
|---|---|---|---|
| Served | One HTTP call, or the four calls of a command family, to bc-core on port 3100 | The session's Cognito token | Section 5 |
| Standalone program | Starts one built program of a bc-core checkout and waits for it | The program's own database login, loaded by the launcher of bc-core. The tool never holds it | Section 6 |

The split follows owner ruling Q6 (2026-12-15). The five standalone programs stay as they are. Each becomes a named command with an approval mark and keeps its own login. The reason is the least-access rule: the served engine refuses to start while it holds those logins (`src/database/tenant-owner/served-boundary.ts:64` and the refusal text that follows it, `@92d4ac70`).

## 3. Rules common to every command

### 3.1 Environment

Every command names its environment and refuses without one: `--env dev`. 1.0 knows only `dev`. Any other value is refused with `environment_not_supported`. In `dev`, the marks of section 3.3 apply. The plan calls for an allowlist anywhere else, which is out of scope for 1.0 (section 8).

### 3.2 Engine version check

At the start, each command reads `GET /api/health` and takes `commit` and `commit_clean` (`src/health/health.controller.ts:22-34@92d4ac70`). Each command declares the engine commit range it supports. Outside the range the tool stops with exit 20 and the refusal `engine_version_unsupported`. The tool records the commit it read in the act record.

### 3.3 Marks, grants and the identity check

Each command, and each verb of a command family, declares one mark. The mark follows the code at bc-core 92d4ac70, not the name of the command.

| Mark | Meaning | Rule |
|---|---|---|
| `read` | Writes nothing durable. | Runs with a token whose role fits. |
| `trial` | The engine rolls the act back, and its rollback path proves it. | Runs with a token whose role fits. |
| `act` | Any durable write, including an append-only record. | Needs a matched recorded grant (3.3.1) and a real session identity (3.3.2). |

**What carries each mark:**

- `read`: `version demoed`, `demo evaluate` (it writes a local evidence file and no database row), the `status` and `verify` verbs of the command families, and the eligibility `precheck` of 5.4.
- `trial`: the `check` verb of each command family. It runs on a dedicated connection that always rolls back (for example `src/registry/mcf/world-place/place-world-metric-version.command.ts:256@92d4ac70`).
- `trial`: `--trial` on `request-certification` and `certify`. It sends `dryRun: true`. The writers throw a rollback signal on it: request-audit at `src/registry/mcf/mcf-cert-writer.service.ts:2654@92d4ac70` and admit at `:2819`.
- `act`: the `do` verb of every command family (`declare-demoed`, `place-world-metric-version`, `run-metric-authoring-panel`, `write-faq-entry`, `register-certification-roster`, `calibrate-certification-roster`), `request-certification`, `certification-run open`, `panel-decision`, `certify`, and the five programs (`demo admit`, `demo resolve`, `demo prove`, `version carry-proof`).

`place-world-metric-version do` pins a version and copies expected cells. The pin is immutable. `request-audit` moves a version from `approved` to `audit_pending`. It also writes a certificate, an outbox row and transition evidence. Both are acts. The database and route gates stay in force and do not replace this gate.

#### 3.3.1 The grant must bind the act

The exchange desk keeps recorded grants. A recorded grant holds free text and its hash (`src/grants.mjs:140-143@d8991d8`). The desk does not judge whether a later invocation matches the text. The tool judges that, by exact comparison. A command name inside the text is never enough.

**Form of the grant text.** One line per authorized act, in this form. Keys use hyphens, because the desk refuses underscores in grant text. Open question 10 asks the owner to approve this form.

`AUTHORIZE bc <command> | env=<env> | <key>=<value> | ... | valid-until=<UTC time>`

A grant may add `ends=<grant_id>` to end an earlier grant.

**The intended act.** From its own arguments the tool builds the act key: the command, `env`, and the material keys of its row in this table. The table is the only place that names them.

| Command | Material keys (all required) |
|---|---|
| `version declare-demoed` | `version`, `world`, `body-sha256` |
| `command place-world-metric-version do` | `version`, `world`, `supersedes` (a pin id or `none`), `body-sha256` |
| `command run-metric-authoring-panel do` | `queue`, `maker-source`, `allow-retry`, `body-sha256` |
| `command write-faq-entry do` | `act`, `home`, `member-version`, `version`, `body-sha256` |
| `command register-certification-roster do` | `calibration-evidence-ref`, `production-target`, `body-sha256` |
| `command calibrate-certification-roster do` | `harness-commit`, `corpus-sha256`, `service-sha256`, `body-sha256` |
| `version request-certification` | `version`, `cohort`, `rationale-sha256` |
| `version certification-run open` | `version`, `package-snapshot-digest`, `closure-root`, `methodology-digest`, `gate-policy-version` |
| `version panel-decision` | `version`, `run`, `basis` |
| `version certify` | `version`, `rationale-sha256` |
| `demo admit` | `reader`, `world-binding`, `demo-world-version`, `flavor`, `tenant`, `start-period`, `end-period`, `lineage` |
| `demo resolve` | `database`, `world`, `world-binding`, `canonical-contract-id`, `tenant` |
| `demo prove` | `database`, `metric`, `world`, `engine-build`, `scope-sha256`, `tenant`, `reader` |
| `version carry-proof` | `version`, `database`, `pin` (a pin ref or `pending`), `rationale-sha256` |

For a command that takes a body file, the tool copies the keys that name body fields from the file by field name. It never judges them. `body-sha256` then binds every other field of the body. Section 3.3.3 gives the audit of each row against its code.

An optional argument that the caller leaves out has the value `none`. The tool sends the defaults of a program explicitly, so the key names the value the program uses. Values are exact: uuids and hashes in lower case, no trailing space. `body-sha256`, `scope-sha256` and `rationale-sha256` are the sha256 of the file's bytes or of the rationale text.

**The matching rule.** The tool accepts a grant only when every step holds. The first failing step names the refusal and ends the check.

1. **Integrity.** The sha256 of the recorded text equals its recorded hash. When the desk publishes a signing key (`GET /api/grant-signing-key`, `src/server.mjs:433@d8991d8`), the signature must verify. An unsigned grant is refused in that case. Refusal: `grant_integrity`.
2. **Parse.** Only lines that begin `AUTHORIZE bc ` count. Fields are split on ` | `. Each field after the command is `key=value` with one `=` and a non-empty value. Four faults make the grant ambiguous. They are a repeated key, a wildcard (`*` or `any`), a list (a comma) and a line that does not parse. Refusal: `grant_ambiguous`.
3. **Command.** The command name equals the intended command, character for character. A grant with several `AUTHORIZE` lines for the intended command is ambiguous.
4. **Keys.** The key set equals the material keys of the table plus `env` and `valid-until`, and optionally `ends`. A missing key is `grant_scope_missing`. A key outside the set is `grant_ambiguous`.
5. **Values.** Each value equals the intended value, byte for byte, and `env` equals `--env`. Otherwise `grant_scope_mismatch`, naming the key, the granted value and the intended value.
6. **Time.** `valid-until` must be an RFC 3339 UTC time later than the tool's clock. The grant's `recorded_at` must not be later than the clock. Otherwise `grant_expired`.
7. **Not ended.** No recorded grant carries `ends=` with this grant's id. Otherwise `grant_ended`.
8. **Exactly one.** With `--grant <grant_id>` the tool checks that grant only. Without it the tool checks every recorded grant and needs exactly one that passes. None is `grant_absent`. Two or more is `grant_ambiguous`, and the tool lists the ids and picks none.

A refusal of this check is exit 20 and nothing runs. The desk keeps no use count, so a grant authorizes the act key until `valid-until`. The act record shows each use. Open question 10 asks about single-use grants.

**The matched scope goes into the act record.** The record holds the grant id and the text hash. It also keeps the command, each matched key with its value, and `valid-until`.

**Example.** An operator records a grant for version X:

`AUTHORIZE bc version certify | env=dev | version=5e1c0000-0000-4000-8000-000000000001 | valid-until=2026-12-17T18:00:00Z`

A session runs `bc version certify --env dev --version 5e1c0000-0000-4000-8000-000000000002 --grant <grant_id>` for version Y. Step 5 refuses it:

`grant_scope_mismatch: version: granted 5e1c0000-0000-4000-8000-000000000001, intended 5e1c0000-0000-4000-8000-000000000002` (exit 20, nothing runs).

The same grant passes for version X while the clock is before `valid-until`. After that time it fails at step 6.

#### 3.3.2 The identity must be a verified session identity

A decoded token proves nothing. The tool never reads a name from a token it has not verified. Before any `act`, the tool sends the token to the engine and reads the answer: `GET /api/auth/me` returns the user the engine's own verifier produced (`src/auth/auth.controller.ts:17-23@92d4ac70`). The engine, not the tool, then checks each of these (`src/auth/strategies/cognito-jwt.strategy.ts:77-132@92d4ac70`, the same strategy that `src/auth/verify-bearer-token.ts:1-27@92d4ac70` reuses for command-line tools of bc-core):

- the signature against the pool's keys at `<issuer>/.well-known/jwks.json`, with the algorithm fixed to RS256
- the issuer, which must name the configured pool
- the expiry
- `token_use`, which must be `id`
- the audience or client, which must be the admin client or the portal client
- for the admin client, membership of the platform group

`bc-cli` has no copy of this verifier. It cannot import engine code (owner ruling Q7), and a second verifier could drift from the first. The cost is one call to the engine before each act.

The tool then classifies the verified user. A verified identity is a session identity when two things hold. Its `email` starts with the session-login prefix (open question 3 proposes `bcs-`). Its `roles` list holds the role the command needs, for example `mcf_publisher`. The prefix only classifies an identity that the engine has already verified. It is never evidence by itself.

**Worked example of a crafted token.** Someone builds a token whose payload says `"email": "bcs-chief@example"` and signs it with their own key, or leaves it unsigned. The tool sends it to `GET /api/auth/me`. The engine fails the signature check and answers 401 (`token_verification_failed`). The tool exits 20 with `identity_not_verified`, and nothing runs. A genuine ID token of the demo tenant user passes verification but fails the classification, so the tool exits 20 with `no_session_identity`.

**What this proves for the five programs.** The programs hold database logins and never receive the token. The tool verifies the identity once, before it starts the program. It writes the verified user id, the email and the `BC_SESSION_ID` unit id into the act record. For the bridge, the tool sets `actor` from that verified email. The proof stops at the tool. A person who starts a program directly, outside the tool, skips it, and the program does not check the token. The page therefore claims attribution of acts run through the tool, and no more. Section 9 question 3 asks whether the programs should take a verified identity themselves.

The unit id comes from `BC_SESSION_ID`, which the tool cannot verify. The record shows it as declared.

Until the owner creates the session identity, no `act` can run, and only `read` and `trial` commands are usable. The identity is a prerequisite inside 1.0. The first real run of any new act is the owner's, as the plan rules.

#### 3.3.3 Audit of every act's inputs against its code

The rule: an input that can change what the act writes or reads must sit in the key. The table names each input that cannot, with the reason. The reader checked each row against bc-core 92d4ac70.

| Command | Inputs the code accepts | Result |
|---|---|---|
| `version declare-demoed` | body fields `metric_contract_version_uid`, `demo_world_version_code`, `cells`, `rationale_text`, `expected_package_signature_hash` (`src/registry/mcf/demoed-declaration/declare-demoed-version.command.ts:59-72`) | Added `world`. `body-sha256` binds the cells, the rationale and the hash. |
| `command place-world-metric-version do` | `world_label_code`, `metric_contract_version_uid`, `supersedes_metric_pin_id`, `authority_ref_text`, `idempotency_key` (`...place-world-metric-version.command.ts:60-72`) | All bound. The authority text rides in `body-sha256`. The idempotency key replays a recorded receipt and does not change the act, so it stays outside. |
| `command run-metric-authoring-panel do` | `intake_queue_uid`, `maker_source` (`paid` or `supplied`), `allow_retry`, `supplied_maker` (`metric-panel-run.command.ts:63-67`) | Added `queue`, `maker-source`, `allow-retry`. `body-sha256` binds the supplied maker. `paid` spends vendor calls, so `maker-source` matters. |
| `command write-faq-entry do` | `act_code`, `home_code`, `entry_kind_code`, `audience_code`, `member_version_uid`, `member_content_hash`, the cited fields, `metric_contract_version_uid` (`write-faq-entry.command.ts:63-96`) | Added `act`, `home`, `member-version`, `version`. `body-sha256` binds the rest. |
| `command register-certification-roster do` | `calibration_evidence_ref`, `productionApply.target`, `productionApply.rationale` (`audit-panel-roster.command.ts:44-56`) | Added `calibration-evidence-ref` and `production-target` (`none` when absent). `body-sha256` binds the rationale. |
| `command calibrate-certification-roster do` | `corpus_file`, `service_file`, `harness_commit`, `capability_enabled`, `allowlist`, `asserted_scratch_guard` (`audit-panel-calibration.command.ts:47-67`) | Added `harness-commit`, `corpus-sha256`, `service-sha256`. `body-sha256` binds the flags and the list. |
| `version request-certification` | `cohortCode`, `rationaleText`, `idempotencyKey`, `dryRun` (`mcf-request-audit.controller.ts:48-55`) | Added `rationale-sha256`, because the text goes into the certificate. The key and `dryRun` stay outside: the key only replays, and `dryRun` makes the call a trial. |
| `version certification-run open` | the four digests and versions (`mcf-reproducibility-reproof.controller.ts:97-130`) | All four are in the key. Nothing else is accepted. |
| `version panel-decision` | `basis` (`EXACT_SNAPSHOT`, `EXACT_REPROOF` or `REPRODUCIBLE`) (`mcf-certification-panel-decision.controller.ts:60-70`) | Added `basis`. It decides which exactness arm the panel records. |
| `version certify` | `idempotencyKey`, `rationaleText`, `dryRun` (`mcf-admit.controller.ts:39-52`) | Added `rationale-sha256`. |
| `demo admit` | `--reader`, `--world-binding`, `--flavor`, `--demo-world-version`, `--tenant`, `--start-period`, `--end-period`, `--lineage` (`demo-so-admission-cli.ts:40,65-80`) | All eight are in the key. The program has no expected-database check, so the database comes only from its login. This is an engine gap to file. |
| `demo resolve` | `expectedPlatformDb`, `demoWorldVersion`, `worldBindingId`, `canonicalContractName` or `canonicalContractId`, `tenantSlug`, `evidenceOutPath` (`demo-resolve-cli.ts:84-93`) | The key holds the contract by id only. A name resolves to an id at run time (`:135-141`), so the tool refuses a name with `use_id`. `tenant` carries the default `demo` (`:150`). The evidence path is output only. |
| `demo prove` | `expectedPlatformDb`, `metricContractUid`, `demoWorldVersion`, `engineBuildId`, `scope`, `evidenceOutPath`, `tenantSlug`, `readerId` (`demo-commit-cli.ts:79-88`) | Added `tenant` (default `demo`) and `reader` (default `demo-commit-service`). Both reach `dryEvaluateMetricForPeriod` (`demo-commit.service.ts:103-104,347-348,425-428`). The tool sends both values explicitly. |
| `version carry-proof` | `mcvUid`, `demoProofPinRef` or `completePending`, `actor`, `rationale`, `confirmDatabase`, `receiptOutPath` (`demoed-evidence-bridge-cli.ts:31-39`) | Added `rationale-sha256`. `actor` comes from the verified identity (3.3.2), so it is no grant input. |

**State read at run time is not an argument.** The key cannot name three reads:

- `demo prove` reads the metric pin.
- `carry-proof` completes the pins it finds when `pin` is `pending`.
- `panel-decision` runs the registered roster.

The evidence file shows each read. A grant cannot cover state that changes after its date.

**Outputs.** `evidenceOutPath` and `receiptOutPath` choose only where a file lands. The tool sets them inside the run folder.

### 3.4 The act record

Every act writes one record, even a refused one:

- the command and its arguments, with no secret value
- the session's DevHub unit id (`SES-xxxxxx`), from `BC_SESSION_ID`
- the engine commit and `commit_clean` from section 3.2
- `trial` or `real`
- for an `act`, the grant id, its text hash, the matched command, the matched keys with their values and `valid-until`
- the session login name and the unit id
- `durable_write`: `true` when the call committed any row, including a refusal's disposition (section 3.5)
- the exit code and the plain result

The record is one JSON file in the run folder (section 3.6). The tool writes to no database. Open question 4 asks where records live long term.

### 3.5 Output and exit codes

Default output is plain text: the result, then the next step. With `--json` the whole output is one JSON object. The object has the members `command`, `verb`, `outcome` (`done`, `refused`, `failed`), `reference`, `refusals`, `result` and `next`. These mirror the answer shape of the four-verb command family (`src/common/command/command-answer.ts:45-80@92d4ac70`). A refusal carries `code`, `reason`, `cure` and `rule_owner`.

The tool defines its own exit codes. They are a proposal until the owner rules on open question 1.

| Exit | Meaning |
|---|---|
| 0 | Done, or the trial would pass |
| 10 | Refused by the engine or by a program, with a named code. Nothing was written, with one exception below |
| 20 | Stopped by the tool before the act: no matched grant, no verified session identity, no environment, engine version outside the range, input that does not parse, a program it cannot find |
| 30 | The act failed with nothing named, or a program ended with an unmapped code. The tool says what is left recorded |
| 40 | The act is partly done: a program ended with its "done with a reservation" code (section 6) |

**The exception to exit 10.** A real `request-audit` call that answers `computable: false` commits a durable preflight disposition (`src/registry/mcf/mcf-cert-writer.service.ts:2502,2576@92d4ac70`). The version stays where it is. A row is still written. A trial rolls that row back (`:2528`). The tool sets `durable_write: true` in the act record and says so in the result.

Section 6 gives, for each program, how its own codes map to these.

### 3.6 Run folder and secrets

Each real or trial run writes into `$BC_CLI_RUNS/<command>/<UTC timestamp>/`: the options file the tool built, the program's evidence file, and the act record. A secret is never an argument, never in an options file and never in an act record. The tool prints only variable names and secret names, as the launcher does.

### 3.7 Safe to repeat

An act that is already done says so and does not run twice. For served commands the tool passes an idempotency key where the route takes one (`request-audit` does: `src/registry/mcf/mcf-request-audit.controller.ts:48-55@92d4ac70`) and reads `status` first where a command family has it. The five programs have no idempotency key. The tool refuses a second real run of the same options file in the same run folder. The program's own refusals cover the rest.

### 3.8 Trial

The tool allows `--trial` only when a rollback path leaves nothing behind. That path is the `check` verb, or a `dryRun` flag that the engine honors with a rollback signal. Where the engine has none, the tool refuses `--trial` with `no_trial_in_engine` and exit 20. That is an engine gap to be filed. The tool never fakes a trial.

A read of the same gate is a `precheck`, never a trial. `bc version certification-run open --precheck` is the one case (5.4). It carries the mark `read`, and its output says "precheck, not a trial".

## 4. Login in detail

### 4.1 Served commands

The session needs a Cognito ID token in `BC_TOKEN`. An access token is refused by the engine, because only an ID token carries the roles (`cognito-jwt.strategy.ts:104-106@92d4ac70`). Today a session can get one from the DevHub tool `devhub_get_cognito_token`, as the demo tenant user. That token serves `read` and `trial` commands only. An `act` needs the verified session identity of 3.3.2, which is a credential act of the owner (open question 3). The tool refuses to start without a token. Every served route needs a declared role. The roles used here are `mcf_publisher` and `mcf_author`.

### 4.2 Standalone programs

The launcher of bc-core starts one program with only its own logins:

`node scripts/with-dev-secrets.mjs --demo-login <name> [program arguments]` (`scripts/with-dev-secrets.mjs:17-24@92d4ac70`)

The launcher takes the AWS profile from `BC_DEV_SECRETS_PROFILE` only and stops with exit 78 before any AWS call when it is unset (`scripts/with-dev-secrets.mjs:8-10@92d4ac70`). It refuses a demo login variable that is already in the environment (`scripts/dev-secrets/demo-logins.mjs:131@92d4ac70`). It starts `node dist/<program>` of its own checkout, so the checkout must be built. The tool takes the checkout path from `BC_CORE_PATH` and refuses without it.

The launcher knows four names (`scripts/dev-secrets/demo-logins.mjs:42-47@92d4ac70`):

| Launcher name | Program | Logins it loads |
|---|---|---|
| `demo-resolve` | `dist/demo-resolve/demo-resolve-cli.js` | `DEMO_RESOLVER_DATABASE_URL`, `DEMO_DATABASE_URL` |
| `demo-dry-eval` | `dist/boundary/e3-demo-plane-dry-eval-cli.js` | `DEMO_DATABASE_URL` |
| `demo-commit` | `dist/boundary/demo-commit-cli.js` | `DEMO_PROVER_DATABASE_URL`, `DEMO_DATABASE_URL` |
| `demoed-bridge` | `dist/registry/mcf/demoed-evidence-bridge-cli.js` | `DEMOED_BRIDGE_WRITER_DATABASE_URL`, `DEMO_DATABASE_URL` |

Two programs have no launcher name: the admission program (`demo-so-admission-cli`, login `DEMO_LOADER_DATABASE_URL`) and the proof-currency attestation program (`demoed-bridge-attest-cli`). The launcher lists the loader login among the demo credential variables (`scripts/dev-secrets/demo-logins.mjs:53-57@92d4ac70`), but no secret or command entry loads it. The tool cannot give admission its own login through the launcher. So `bc demo admit` is unavailable in the tool. It refuses with `launcher_entry_absent` and exit 20 until a governed bc-core change adds the entry. An operator who sets the variable by hand takes a separate manual path outside the tool. That path is not the own-login launcher this page specifies. This is open question 2.

The programs that boot the full served graph (`demo-dry-eval`, the bridge) also need the served keys, such as `DATABASE_URL`. The launcher's header documents the way: nest a default-mode run outside it (`scripts/with-dev-secrets.mjs:22-23@92d4ac70`). The tool builds that nesting and does not read either secret.

## 5. Served commands

The tool maps each command to existing routes. The reader took the routes from source and called none.

### 5.1 `bc version declare-demoed`

- **Calls:** command family `declare-demoed-version` with four routes: `GET /api/commands/declare-demoed-version/status`, `POST .../check`, `POST .../do` and `GET .../verify` (`src/registry/mcf/demoed-declaration/declare-demoed-version.command.controller.ts:37,47,63,80@92d4ac70`).
- **Inputs:** `--version <metric contract version uid>` plus the body fields of `DeclareDemoedVersionDto`, passed as a JSON file (`--body file.json`). The actor is never a field. The engine takes it from the identity.
- **Mark and login:** `check` is a `trial`. `status` and `verify` are `read`. `do` is an `act` that needs a matched grant (keys `version`, `world`, `body-sha256`) and a verified session identity. The token needs `mcf_publisher`.
- **`--trial`:** runs `check`, which the engine rolls back.
- **Outputs:** the `do` answer. `reference` is the declaration uid. The tool then calls `verify` and shows its result.
- **Exit:** 0 done. 10 on a 409 with refusals. 20 on a 400 or a 403. 30 on any other status.
- **Refusals** the route names (`...controller.ts:23-27`): `declaration_version_unknown`, `declaration_package_not_frozen`, `declaration_package_hash_mismatch`, `declaration_version_state`, `declaration_world_unknown`, `declared_cells_not_answer_sheet`, `declaration_already_exists` and the rest of that list.
- **Example:**

```
bc version declare-demoed --env dev --version 5e1c0000-0000-4000-8000-000000000001 \
  --body declaration.json --trial
```
The tool calls `check`, prints `allowed: true` and the next step "run again without --trial, with a grant for this version and body". The real run needs a matched grant. It calls `do`, then `verify`, and prints the declaration uid.

### 5.2 `bc version request-certification`

- **Calls:** `POST /api/mcf/metric-contract-versions/:mcvUid/request-audit` (`src/registry/mcf/mcf-request-audit.controller.ts:105-106@92d4ac70`).
- **Inputs:** `--version <uid>`, `--cohort <code>` (required), `--rationale <text>`, `--idempotency-key <key>` (the tool generates one when absent).
- **Mark and login:** `--trial` is a `trial`. The real call is an `act`: it moves the version from `approved` to `audit_pending` and writes a certificate, an outbox row and transition evidence. It needs a matched grant (keys `version`, `cohort`, `rationale-sha256`) and a verified session identity. The token needs `mcf_publisher`.
- **`--trial`:** sends `dryRun: true`. The engine rolls the act back and answers with `trial: true`.
- **Outputs:** the typed result. `computable: true` is success. `computable: false` is a refusal with a disposition code, and the version did not move.
- **Exit:** 0 for `computable: true`. 10 for `computable: false` and for a 422. A real `computable: false` commits a durable preflight disposition (section 3.5), and the act record says so. 20 for a 400 or 403. 30 for a 409 lost race, with the next step "read the version's state and retry".
- **Example:** `bc version request-certification --env dev --version <uid> --cohort B1 --trial` prints "would move the version to audit_pending, nothing recorded". Without `--trial` and without a matched grant it exits 20 with `grant_absent`.

### 5.3 `bc version demoed`

- **Calls:** `GET /api/mcf/metric-contract-versions/:mcvUid/demoed-claim` (`src/registry/mcf/demoed-evidence-bridge.controller.ts:83-84@92d4ac70`).
- **Inputs:** `--version <uid>`.
- **Mark and login:** `read`. The token needs `platform_admin`, `operator` or `mcf_publisher`.
- **Outputs:** `claimLevelCode` `DEMOED` with the record uid and date, or `NOT_DEMOED_AT_VERSION` with `refusalCode`.
- **Exit:** 0 for `DEMOED`. 10 for `NOT_DEMOED_AT_VERSION`, because it is a refusal inside a 200 answer (the route's own description says so). 20 for a 400 or 403.
- **Example:** `bc version demoed --env dev --version <uid>` prints "NOT_DEMOED_AT_VERSION: no qualifying record of this exact version" and exits 10.

### 5.4 `bc version certification-run open`

- **Calls:** `POST /api/mcf/metric-contract-versions/:mcvUid/certification-runs` (`src/registry/mcf/mcf-reproducibility-reproof.controller.ts:97-99@92d4ac70`).
- **Inputs:** `--version <uid>`, `--package-snapshot-digest`, `--closure-root`, `--methodology-digest`, `--gate-policy-version` (all four required by the route).
- **Mark and login:** `act`: it opens a certification run. It needs a matched grant (all five keys of the table) and a session identity. The token needs `mcf_publisher`, held literally.
- **`--trial`:** the route has no dry run, so the tool refuses `--trial` with `no_trial_in_engine`.
- **`--precheck`:** the tool calls `GET .../certification-eligibility` (`...reproof.controller.ts:74-75`), a read-only call. It carries the mark `read` and labels its output "precheck, not a trial". It does not prove that opening the run would succeed (open question 7).
- **Outputs:** `runUid`, `basis`, `reasons`. 201 is success.
- **Exit:** 0 on 201. 10 when the version is not eligible. 20 for a missing field or a 403. 30 otherwise. The engine maps no status to an ineligible version. The tool reports the status and message it receives. It exits 10 only when the body names reasons.
- **Example:** `bc version certification-run open --env dev --version <uid> ...` prints the run uid and the next step "run bc version panel-decision with the run uid".

### 5.5 `bc version panel-decision`

- **Calls:** `POST .../:mcvUid/certification-runs/:runUid/panel-decision` (`src/registry/mcf/mcf-certification-panel-decision.controller.ts:44-46@92d4ac70`). The route runs the audit panel, which calls model vendors.
- **Inputs:** `--version <uid>`, `--run <runUid>`, `--grant <id>`.
- **Mark and login:** `act`. It needs a matched grant (keys `version`, `run`, `basis`) and a verified session identity. The body is `basis`. The token needs `mcf_publisher`.
- **`--trial`:** none in the engine. Refused with `no_trial_in_engine`.
- **Outputs:** the persisted panel decision. On a vendor failure the tool reports what the engine left recorded.
- **Exit:** 0 on 201. 10 on a named refusal. 20 for no grant or a 403. 30 on a vendor failure.
- **Example:** `bc version panel-decision --env dev --version <uid> --run <run> --grant 2026-12-16T...-1a2b3c4d` checks the grant, calls the route and prints the decision.

### 5.6 `bc version certify`

- **Calls:** `POST .../:mcvUid/admit` (`src/registry/mcf/mcf-admit.controller.ts:64-65@92d4ac70`). The route `readmit-corrected` (`:126-127`) stays out of 1.0.
- **Inputs:** `--version <uid>`, `--grant <id>`, and the fields of the admit body.
- **Mark and login:** `--trial` is a `trial`. The real call is an `act` that needs a matched grant (keys `version`, `rationale-sha256`) and a verified session identity. The token needs `mcf_publisher`.
- **`--trial`:** sends `dryRun: true`. The engine runs the act and every gate in a transaction it rolls back (`mcf-admit.controller.ts:51,75,97`).
- **Outputs:** the admit result. Certified is the end of the lifecycle. The gap review of 2026-11-28 (G20) dropped the plan's release command.
- **Exit:** 0 done or trial passes. 10 on a named refusal. 20 for a 400, a 403 or no grant.
- **Example:** `bc version certify --env dev --version <uid> --trial` needs no grant, prints each check that passed, and exits 0. The same command without `--trial` and with a grant for another version exits 20 with `grant_scope_mismatch` (section 3.3.1).

### 5.7 The command families

Five more four-verb families exist, each with the same four routes and the same answer shape: `place-world-metric-version` (role `mcf_publisher`), `run-metric-authoring-panel` (role `mcf_author`), `write-faq-entry`, `register-certification-roster` and `calibrate-certification-roster` (role `mcf_publisher`). Sources: `src/registry/mcf/world-place/place-world-metric-version.command.controller.ts:30`, `src/registry/mcf/metric-authoring/metric-panel-run.command.controller.ts:25,36`, `src/registry/mcf/faq-entry/write-faq-entry.command.controller.ts:29`, `src/registry/mcf/audit-panel/audit-panel-roster.command.controller.ts:22,27` and `.../audit-panel-calibration.command.controller.ts:23,28`, all `@92d4ac70`.

One generic form covers them: `bc command <name> status|check|do|verify`. `status` and `verify` are `read`. `check` is a `trial`. The engine always rolls its transaction back. `do` is an `act` for all six families, with the keys of 3.3.1. Placement pins a version immutably and needs an authority reference naming standing grant ead781aa in its body (`src/registry/mcf/world-place/place-world-metric-version.command.ts:68-69@92d4ac70`). The tool never fills that reference. The caller supplies it in the body file, and the body hash binds it to the grant. The panel run also calls vendors. The tool reads the role from the route's own description and holds no copy of it. Whether each family also gets a named alias (`bc version place`) is open question 6.

Example: `bc command place-world-metric-version check --env dev --body placement.json` prints `allowed: false` with each refusal's `code`, `reason` and `cure`, and exits 10.

## 6. Standalone programs

The tool starts each program through the launcher where the launcher has a name for it. It builds the options file or the flags, starts the program and waits. It then reads the evidence file and maps the program's exit code. Every evidence path points inside the run folder.

All five end the way their own code says. The tool reports the program's last stderr lines in the result and never invents a cause.

### 6.1 `bc demo admit`

- **Program:** `dist/database/demo-loader/demo-so-admission-cli.js` of a built bc-core checkout (`src/database/demo-loader/demo-so-admission-cli.ts:1-28@92d4ac70`).
- **Invocation:** flags only, with no options file: `--reader <uuid> --world-binding <uuid> [--flavor <uuid>] [--demo-world-version <code>] [--tenant <slug>] [--start-period <s>] [--end-period <s>] [--lineage <code>]` (`:40`). The default lineage is `synthetic_demo_world` (`:39`).
- **What it does:** reads the source through the registered reader, checks the world's connection, records the run and seals the Source Objects of one admission. It writes to the demo plane.
- **Mark and login:** `act` (matched grant and verified session identity). Login `bc_demo_loader`, variable `DEMO_LOADER_DATABASE_URL`, read only by `demo-loader-database.config.ts`. The launcher has no entry for it, so the command is unavailable until one exists (section 4.2).
- **`--trial`:** none. The program has no dry run, so the tool refuses with `no_trial_in_engine`.
- **Outputs:** one JSON line to stderr at the start and one at the end (`:110-117`), with the reader's execution summary.
- **Exit mapping** (program codes at `:27`):

| Program | Meaning | Tool |
|---|---|---|
| 0 | admitted and sealed | 0 |
| 2 | admitted with record rejections | 40 |
| 1 | work error | 10 when the stderr names a refusal, otherwise 30 |
| 3 | cleanup failed or timed out | 30 |

- **Refusals** (`:57-70`): `unknown option`, `<flag> requires a value`, `--reader is required`, `--world-binding is required`, and each uuid that does not parse. The program also refuses before any fetch when the demo plane's connection check fails (`:8-9`).
- **Example:**

```
bc demo admit --env dev --reader 7a1f... --world-binding 3c9d... --grant <grant_id>
```
Today the tool refuses this call with `launcher_entry_absent`. Once the launcher has the entry, the tool checks the grant and starts the program. It prints "admitted and sealed, 0 rejections", the evidence lines and the next step "run bc demo resolve".

### 6.2 `bc demo resolve`

- **Program:** `dist/demo-resolve/demo-resolve-cli.js` (`src/demo-resolve/demo-resolve-cli.ts:1-15@92d4ac70`), launcher name `demo-resolve`.
- **Invocation:** one argument, `<opts.json>` (`:11,173-176`). Options: `expectedPlatformDb`, `demoWorldVersion`, `worldBindingId` (all required), and `canonicalContractName` or `canonicalContractId` (one required), `tenantSlug`, `evidenceOutPath` (`:84-93,117-124`). The tool exposes `--database`, `--world`, `--world-binding`, `--canonical-contract-id` and `--tenant`. It refuses a canonical contract name (`use_id`), because the program resolves a name to an id at run time.
- **What it does:** it resolves the pinned canonical contract on the demo plane through the one canonical resolver. The demo producer commits each Canonical Object. It never evaluates a metric and never emits a proof (`:8-9`).
- **Mark and login:** `act` (matched grant and verified session identity). Logins `bc_demo_resolver` and `bc_demo_runtime`, held only by this program (`demo-resolver-database.config.ts:4-9`).
- **`--trial`:** none. Refused with `no_trial_in_engine`.
- **Outputs:** the evidence file (`executed_utc`, `platform_db`, `demo_world_version`, `world_binding_id`, `canonical_contract_id`, `result`) and one `DEMO RESOLVE DONE` line with read, written, skipped and failed counts (`:105-112,164`).
- **Exit mapping:** program 0 is tool 0. Program 1 is tool 10 when the message names a refusal and tool 30 otherwise. The program has no code 2. A run with failed objects (`cosFailed` above zero) still exits 0 in the program. The tool reads the evidence file and reports 40.
- **Refusals** (`:116-142`): `opts.<field> is required`, `opts.canonicalContractName or opts.canonicalContractId is required`, `demo-resolve refuses a production platform DB`, `platform DB is '<x>' but opts.expectedPlatformDb is '<y>'`, and `canonical contract '<name>' resolves to <n> non-archived contracts`.
- **Example:** `bc demo resolve --env dev --database bc_platform_dev --world lc5-v1 --world-binding 3c9d... --canonical-contract-id 91b2... --grant <id>` prints the four counts and the evidence path.

### 6.3 `bc demo evaluate`

- **Program:** `dist/boundary/e3-demo-plane-dry-eval-cli.js` (`src/boundary/e3-demo-plane-dry-eval-cli.ts:1-33@92d4ac70`), launcher name `demo-dry-eval`.
- **Invocation:** one argument, `<opts.json>` (`:29,452-454`). Options: `expectedPlatformDb`, `evidenceOutPath` (required, `:407-409`), and `demoWorldVersion`, `metricContractUid`, `tenantSlug`, `readerId`, `candidateOnly` (`:69-78`).
- **What it does:** it dry-evaluates one metric on the demo plane for each legal entity and as-of date the world declares. It compares each computed cell with the custody value to the cent. It writes no snapshot and no run row (`:13`). With `candidateOnly` it records the evaluated population without custody (`:31-32`).
- **Mark and login:** `read`. It writes only a local evidence file. It uses `bc_demo_runtime` through the launcher. It boots the full served graph, so it needs the served keys too (section 4.2).
- **`--trial`:** not applicable. The program is always dry.
- **Outputs:** the evidence file with `mode`, `cells` and `overall` (`PASS` or `FAIL`, `:432-442`), one line per cell, and `overall=` on stderr.
- **Exit mapping:** program 0 is tool 0. Program 2 means FAIL (`:449`) or a candidate run that did not compute every cell (`:401`) and is tool 10 with the failing cells listed. Program 1 is tool 10 for a named `dry-eval refused` message and tool 30 otherwise.
- **Defaults to avoid:** if `metricContractUid` and `demoWorldVersion` are absent, the program silently uses the AR Balance metric and the world `ar-balance-demo` (`:63-66,410-411`). The tool never relies on this. It always sends both values and refuses to start without them, exit 20.
- **Refusals** (`:190-198,214-216,269-299,379-380`): `no governed custody for ...`, `no fiscal period resolved for ...`, `legal entity ... is not a governed demo legal entity`, `dry-eval refuses a production platform DB`.
- **Example:** `bc demo evaluate --env dev --database bc_platform_dev --world lc5-v1 --metric <mc uid>` prints one line per cell and `overall=PASS`.

### 6.4 `bc demo prove`

- **Program:** `dist/boundary/demo-commit-cli.js` (`src/boundary/demo-commit-cli.ts:1-15@92d4ac70`), launcher name `demo-commit`.
- **Invocation:** one argument, `<opts.json>` (`:10,141-143`). Options: `expectedPlatformDb`, `metricContractUid`, `demoWorldVersion`, `engineBuildId`, a non-empty `scope` of `{legalEntityCode, asOfDate}`, and optional `evidenceOutPath`, `tenantSlug` and `readerId` (`:79-88,108-115`). The last two reach the dry evaluation, so the tool always sends them: `--tenant` (default `demo`) and `--reader` (default `demo-commit-service`), and both sit in the grant key.
- **What it does:** dry-evaluates the governed scope, builds the proof payload and emits one immutable proof act as the prover login. The program refuses a scope that does not cover the full governed grid (`:12-13`).
- **Mark and login:** `act` (matched grant and verified session identity). Logins `bc_demo_prover` and `bc_demo_runtime` (`demo-prover-database.config.ts:4-9`).
- **`--trial`:** none. The read-only precursor is `bc demo evaluate`, and `bc demo prove` names it in its next step. Refused with `no_trial_in_engine`.
- **Outputs:** the evidence file (`executed_utc`, `platform_db`, `metric_contract_uid`, `demo_world_version`, `run_id`, `cells`) and one `DEMO PROOF EMITTED` line (`:132-134`).
- **Exit mapping:** program 0 is tool 0. Program 1 is tool 10 when stderr carries `REFUSED <code>` (`:147-148`) and tool 30 otherwise. The program has no code 2.
- **Refusals** (`:103-113`): `demo-commit refuses a production platform DB`, `opts.<field> is required`, `opts.scope must be a non-empty array`, plus the proof expected-value refusals with their code and cure.
- **Example:** `bc demo prove --env dev --database bc_platform_dev --world lc5-v1 --metric <mc uid> --engine-build <id> --scope scope.json --grant <id>` prints the run id and the cell count.

### 6.5 `bc version carry-proof`

- **Program:** `dist/registry/mcf/demoed-evidence-bridge-cli.js` (`src/registry/mcf/demoed-evidence-bridge-cli.ts:1-22@92d4ac70`), launcher name `demoed-bridge`. The HTTP route for the same act refuses by design with `bridge_authoring_cli_only` (`src/registry/mcf/demoed-evidence-bridge.controller.ts:38-57@92d4ac70`).
- **Invocation:** one argument, `<opts.json>` (`:20,89-91`). Options: `mcvUid`, one of `demoProofPinRef` or `completePending: true`, `actor`, `rationale` (40 characters or more), `confirmDatabase`, `receiptOutPath` (`:31-39`).
- **What it does:** it records the Demoed result of a proof pin, as one transaction with named refusals. With `completePending` it completes every compared pin of the version that has no result yet (`:14-18`). The producer login of the bridge writer writes its record.
- **Mark and login:** `act` (matched grant and verified session identity). Logins `bc_demoed_bridge_writer` and `bc_demo_runtime`. The program takes the writer URL out of its environment before it composes the served graph (`:65-67`).
- **`--trial`:** none. Refused with `no_trial_in_engine`.
- **Outputs:** the receipt file with each pin's outcome (`recorded`, `reconciled` or `refused`) and the list `pinsWithoutResult` (`:80`).
- **Exit mapping:** program 0 is tool 0. Program 2 means a refused pin or a pin left without a result (`:81`). The tool reports 10 when a refusal code is present and 40 when pins remain. Program 1 is tool 30, including the check that `confirmDatabase` matches the connected database (`:72-73`).
- **Refusals** (`:63,73`): `opts.receiptOutPath and opts.confirmDatabase are required`, `connected to <x>, opts.confirmDatabase says <y>`, `bridge_writer_absent` when the login is absent, and each `DemoedBridgeRefusal` code, printed as `REFUSED <code>`.
- **Actor:** the program takes `actor` from the options file. Served commands take it from the identity. The tool sets `actor` from the session's identity and refuses an `--actor` that differs (open question 5).
- **Example:** `bc version carry-proof --env dev --version <uid> --complete-pending --rationale "<40 or more characters>" --grant <id>` prints each pin's outcome and "0 pins without a result".

The sibling program `demoed-bridge-attest-cli` attests that a bridge's proof is still current (`src/registry/mcf/demoed-bridge-attest-cli.ts:1-18@92d4ac70`). It is not one of the five. It has no command in 1.0 (open question 2).

## 7. What a session does, in order

For one metric version on the demo world: `bc demo admit`, `bc demo resolve`, `bc demo evaluate`, `bc version declare-demoed`, `bc demo prove`, `bc version carry-proof`, `bc version demoed`, `bc version request-certification`, `bc version certification-run open`, `bc version panel-decision`, `bc version certify`. Each command names the next one in its result. A `bc next` command that reads the same list is out of scope for 1.0 and listed in section 8.

## 8. Out of scope for 1.0

- **The command list generated from the board.** The plan calls for it. The board's doors are not all on it yet. 1.0 uses this page as the list. Generation is a later step.
- **The allowlist for any environment but `dev`.**
- **Acts through a person's login.** 1.0 includes the verified session identity of 3.3.2 as a prerequisite of every `act`. Until the owner creates it, 1.0 ships only `read` and `trial` commands. Nothing here lets an act run under a person's token.
- **`bc next`, a non-interactive prompt mode beyond `--json`, and shell completion.**
- **`bc demo check`.** No engine door exists for it (plan against code, section 3).
- **`bc tenant enable-metric`.** The reader found no route.
- **`bc tenant evaluate` and `bc tenant value`.** Routes exist (`src/boundary/metric-evaluation-orchestrator.controller.ts:36-41` and `src/tenant-views/beyond-metrics.controller.ts:45@92d4ac70`). The tenant databases are due for removal (TSK-18aa5c), so the tenant leg waits (open question 8).
- **`bc world serve`, `stop` and `status`.** They are a host script on the Mac (`~/bc-stack/odoo.sh`), not an engine door.
- **`bc world sheet` (work out, hand over, verify).** The owner closed the hand-over. The login lost its right to the routine (bc-db 0100), and the hand-over tool is gone (`ops/answer-sheet/README.md:3@aa73ac5`). Expected values now come only from a locked reference placed through `place-world-metric-version`. The plan's sheet commands are retired.
- **`bc version release`.** Dropped by the gap review of 2026-11-28 (G20).
- **The 11 existing operator commands.** The owner decides each one's fate in the program (2026-11-21). This page does not decide them.
- **The correction routes** (`readmit-corrected`, supersede, withdraw, abandon) and the batch commands of batches E and F, which do not exist yet.
- **Moving the five programs into the served engine.** Ruled out by Q6.

## 9. Open questions for the owner

Each has an example and a recommendation.

1. **Exit codes.** The plan names "the kits' 0, 3, 10, 20, 30". The reader did not find the kit text, so section 3.5 proposes five codes of its own. Example: a refused admission would exit 10, and a program that ended with record rejections would exit 40. **Recommendation:** accept the table in section 3.5 and drop the reference to the kit.
2. **Admission and attestation have no launcher entry.** Example: `bc demo admit` needs `DEMO_LOADER_DATABASE_URL`. The launcher loads only four logins. A session cannot start admission through the launcher. **Recommendation:** raise a bc-core change that adds `demo-admit` and `demoed-attest` to the launcher map, each with its own secret, through the auditor. Until it lands, `bc demo admit` stays unavailable in the tool (`launcher_entry_absent`). The attestation program stays out of 1.0.
3. **The session identity and its proof.** Example: today a request-audit from a session would name the demo tenant user. **Recommendation:** create a session login whose email starts `bcs-`, with the roles `mcf_publisher` and `mcf_author`. The tool proves it through `GET /api/auth/me`, so the engine's own verifier does the work, and refuses every `act` without it. Also decide whether the five programs should take a verified identity themselves. As they stand they trust the tool, and a direct start skips the proof. Until the identity exists, only `read` and `trial` commands run.
4. **Where the act records live long term.** Example: a `bc demo prove` record is one JSON file. It sits in the run folder and leaves with the machine. **Recommendation:** keep files in 1.0 and let the session register each one as a DevHub deliverable. A shared table needs a database yes and waits.
5. **Who the actor is on the bridge.** Example: the options file of `bc version carry-proof` holds `actor`, so a caller could name another person. **Recommendation:** the tool sets it from the session identity and refuses any other value. A later engine change should read it from the program's own login.
6. **Aliases for the command families.** Example: `bc command place-world-metric-version do` against `bc version place`. **Recommendation:** ship only the generic form in 1.0. Add named aliases for the first path's commands once the board has doors for them.
7. **The precheck of `certification-run open`.** Example: the route has no dry run, so `--trial` is refused and `--precheck` reads the eligibility gate only. **Recommendation:** keep the precheck, labelled as not a trial. The route also has no refusal status for an ineligible version (`mcf-reproducibility-reproof.controller.ts:97-115`). File that as an engine gap with a named code.
8. **Does the tenant leg stay in the first path.** Example: `bc tenant value` on the demo tenant after the tenant databases go. **Recommendation:** leave it out of 1.0 and decide when TSK-18aa5c lands.
9. **Gaps in the programs themselves.** Four of the five have no dry run. The dry evaluation also defaults silently to the AR Balance metric (section 6.3). Example: a run of `bc demo evaluate` with no metric would evaluate AR Balance. **Recommendation:** the tool always sends explicit values, as specified. File each gap as one engine task. Change nothing in the programs here.

10. **The grant text form.** Example: `AUTHORIZE bc version certify | env=dev | version=<uid> | valid-until=2026-12-17T18:00:00Z`, with hyphenated keys and no use count. **Recommendation:** approve the form and the matching rule of 3.3.1, and decide whether each grant is single use. If single use, the desk must record each use, which is a bc-exchange change through the auditor. Without it, keep valid-until short (one day).

## 10. Build order after this page

1. The owner rules on section 9.
2. The owner approves the creation of the repository `bc-cli`, a GitHub act.
3. The thin tool with the served commands of section 5, each with one probe that a wrong input is refused.
4. The standalone programs of section 6, after question 2.
5. The session identity and the grant check of 3.3, before any `act`. The thin tool of step 3 ships its `read` and `trial` commands first.
