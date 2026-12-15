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

Every command names its environment and refuses without one: `--env dev`. 1.0 knows only `dev`. Any other value is refused with `environment_not_supported`. In `dev`, the approval marks of section 3.3 apply as a blacklist. Anywhere else the plan calls for an allowlist, which is out of scope for 1.0 (section 8).

### 3.2 Engine version check

At the start, each command reads `GET /api/health` and takes `commit` and `commit_clean` (`src/health/health.controller.ts:22-34@92d4ac70`). Each command declares the engine commit range it supports. Outside the range the tool stops with exit 20 and the refusal `engine_version_unsupported`. The tool records the commit it read in the act record.

### 3.3 Approval marks

Each command declares one mark:

| Mark | Meaning | Commands |
|---|---|---|
| `read` | Writes nothing. Runs freely. | `version demoed`, `demo evaluate`, every `--status` and `--verify` call |
| `trial` | The engine rolls the act back. Runs freely. | Any command run with `--trial` |
| `draft` | Writes a record that does not finish an act. Runs freely in `dev`. | `version declare-demoed`, `version place` and the other command families, `version request-certification`, `version certification-run open` |
| `grant` | Runs only with `--grant <grant_id>`. | `demo admit`, `demo resolve`, `demo prove`, `version carry-proof`, `version panel-decision`, `version certify` |

For a `grant` command the tool reads `GET /api/grants-list` on the exchange desk (`src/server.mjs:429@d8991d8`) and finds the grant by `grant_id`. Three checks follow. The grant must exist. Its recorded text must name this command. Its text hash must equal the hash it records (`src/grants.mjs:140-143@d8991d8`). The tool reports the grant id and the text hash in the act record. A request is never authority. Only a recorded grant is.

The first real run of any new act is the owner's, as the plan rules. The mark only checks that a grant exists. It does not judge whether the act is wise.

### 3.4 The act record

Every act writes one record, even a refused one:

- the command and its arguments, with no secret value
- the session's DevHub unit id (`SES-xxxxxx`), from `BC_SESSION_ID`
- the engine commit and `commit_clean` from section 3.2
- `trial` or `real`
- the grant id and its text hash, for a `grant` command
- the exit code and the plain result

The record is one JSON file in the run folder (section 3.6). The tool writes to no database. Open question 4 asks where records live long term.

### 3.5 Output and exit codes

Default output is plain text: the result, then the next step. With `--json` the whole output is one JSON object. The object has the members `command`, `verb`, `outcome` (`done`, `refused`, `failed`), `reference`, `refusals`, `result` and `next`. These mirror the answer shape of the four-verb command family (`src/common/command/command-answer.ts:45-80@92d4ac70`). A refusal carries `code`, `reason`, `cure` and `rule_owner`.

The tool defines its own exit codes. They are a proposal until the owner rules on open question 1.

| Exit | Meaning |
|---|---|
| 0 | Done, or the trial would pass |
| 10 | Refused by the engine or by a program, with a named code. Nothing was written |
| 20 | Stopped by the tool before the act: no grant, no environment, engine version outside the range, input that does not parse, a program it cannot find |
| 30 | The act failed with nothing named, or a program ended with an unmapped code. The tool says what is left recorded |
| 40 | The act is partly done: a program ended with its "done with a reservation" code (section 6) |

Section 6 gives, for each program, how its own codes map to these.

### 3.6 Run folder and secrets

Each real or trial run writes into `$BC_CLI_RUNS/<command>/<UTC timestamp>/`: the options file the tool built, the program's evidence file, and the act record. A secret is never an argument, never in an options file and never in an act record. The tool prints only variable names and secret names, as the launcher does.

### 3.7 Safe to repeat

An act that is already done says so and does not run twice. For served commands the tool passes an idempotency key where the route takes one (`request-audit` does: `src/registry/mcf/mcf-request-audit.controller.ts:30-38@92d4ac70`) and reads `status` first where a command family has it. The five programs have no idempotency key. The tool refuses a second real run of the same options file in the same run folder. The program's own refusals cover the rest.

### 3.8 Trial

Every command accepts `--trial`. Where the engine has no dry run, the tool refuses `--trial` with the code `no_trial_in_engine` and exit 20. That is an engine gap to be filed. The tool never fakes a trial.

## 4. Login in detail

### 4.1 Served commands

The session needs a Cognito access token. Today a session gets one from the DevHub tool `devhub_get_cognito_token`, as a person with the demo tenant user. The plan calls for a session identity of its own, with named roles and never an administrator. That is a credential act of the owner (open question 3). Until then the tool reads the token from `BC_TOKEN` and refuses to start without it. Every served route needs a declared role. The roles used here are `mcf_publisher` and `mcf_author`.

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

Two programs have no launcher name: the admission program (`demo-so-admission-cli`, login `DEMO_LOADER_DATABASE_URL`) and the proof-currency attestation program (`demoed-bridge-attest-cli`). The launcher lists the loader login among the demo credential variables (`scripts/dev-secrets/demo-logins.mjs:53-57@92d4ac70`), but no secret or command entry loads it. The tool cannot give admission its login without either a new launcher entry or an operator-set variable. This is open question 2.

The programs that boot the full served graph (`demo-dry-eval`, the bridge) also need the served keys, such as `DATABASE_URL`. The launcher's header documents the way: nest a default-mode run outside it (`scripts/with-dev-secrets.mjs:22-23@92d4ac70`). The tool builds that nesting and does not read either secret.

## 5. Served commands

The tool maps each command to existing routes. The reader took the routes from source and called none.

### 5.1 `bc version declare-demoed`

- **Calls:** command family `declare-demoed-version` with four routes: `GET /api/commands/declare-demoed-version/status`, `POST .../check`, `POST .../do` and `GET .../verify` (`src/registry/mcf/demoed-declaration/declare-demoed-version.command.controller.ts:37,47,63,80@92d4ac70`).
- **Inputs:** `--version <metric contract version uid>` plus the body fields of `DeclareDemoedVersionDto`, passed as a JSON file (`--body file.json`). The actor is never a field. The engine takes it from the identity.
- **Mark and login:** `draft`. The token needs `mcf_publisher`.
- **`--trial`:** runs `check`, which writes nothing.
- **Outputs:** the `do` answer. `reference` is the declaration uid. The tool then calls `verify` and shows its result.
- **Exit:** 0 done. 10 on a 409 with refusals. 20 on a 400 or a 403. 30 on any other status.
- **Refusals** the route names (`...controller.ts:23-27`): `declaration_version_unknown`, `declaration_package_not_frozen`, `declaration_package_hash_mismatch`, `declaration_version_state`, `declaration_world_unknown`, `declared_cells_not_answer_sheet`, `declaration_already_exists` and the rest of that list.
- **Example:**

```
bc version declare-demoed --env dev --version 5e1c0000-0000-4000-8000-000000000001 \
  --body declaration.json --trial
```
The tool calls `check`, prints `allowed: true` and the next step "run again without --trial". A second run without `--trial` calls `do`, then `verify`, and prints the declaration uid.

### 5.2 `bc version request-certification`

- **Calls:** `POST /api/mcf/metric-contract-versions/:mcvUid/request-audit` (`src/registry/mcf/mcf-request-audit.controller.ts:105-106@92d4ac70`).
- **Inputs:** `--version <uid>`, `--cohort <code>` (required), `--rationale <text>`, `--idempotency-key <key>` (the tool generates one when absent).
- **Mark and login:** `draft`. The token needs `mcf_publisher`.
- **`--trial`:** sends `dryRun: true`. The engine rolls the act back and answers with `trial: true`.
- **Outputs:** the typed result. `computable: true` is success. `computable: false` is a refusal with a disposition code, and the version did not move.
- **Exit:** 0 for `computable: true`. 10 for `computable: false` and for a 422. 20 for a 400 or 403. 30 for a 409 lost race, with the next step "read the version's state and retry".
- **Example:** `bc version request-certification --env dev --version <uid> --cohort B1 --trial` prints "would move the version to audit_pending, nothing recorded".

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
- **Mark and login:** `draft`. The token needs `mcf_publisher`, held literally.
- **`--trial`:** the route has no dry run. The tool calls `GET .../certification-eligibility` (`...reproof.controller.ts:74-75`) and reports it, and says so. That is a read of the same gate, not a trial of the act (open question 7).
- **Outputs:** `runUid`, `basis`, `reasons`. 201 is success.
- **Exit:** 0 on 201. 10 when the version is not eligible. 20 for a missing field or a 403. 30 otherwise. The engine maps no status to an ineligible version. The tool reports the status and message it receives. It exits 10 only when the body names reasons.
- **Example:** `bc version certification-run open --env dev --version <uid> ...` prints the run uid and the next step "run bc version panel-decision with the run uid".

### 5.5 `bc version panel-decision`

- **Calls:** `POST .../:mcvUid/certification-runs/:runUid/panel-decision` (`src/registry/mcf/mcf-certification-panel-decision.controller.ts:44-46@92d4ac70`). The route runs the audit panel, which calls model vendors.
- **Inputs:** `--version <uid>`, `--run <runUid>`, `--grant <id>`.
- **Mark and login:** `grant`. The token needs `mcf_publisher`.
- **`--trial`:** none in the engine. Refused with `no_trial_in_engine`.
- **Outputs:** the persisted panel decision. On a vendor failure the tool reports what the engine left recorded.
- **Exit:** 0 on 201. 10 on a named refusal. 20 for no grant or a 403. 30 on a vendor failure.
- **Example:** `bc version panel-decision --env dev --version <uid> --run <run> --grant 2026-12-16T...-1a2b3c4d` checks the grant, calls the route and prints the decision.

### 5.6 `bc version certify`

- **Calls:** `POST .../:mcvUid/admit` (`src/registry/mcf/mcf-admit.controller.ts:64-65@92d4ac70`). The route `readmit-corrected` (`:126-127`) stays out of 1.0.
- **Inputs:** `--version <uid>`, `--grant <id>`, and the fields of the admit body.
- **Mark and login:** `grant`. The token needs `mcf_publisher`.
- **`--trial`:** sends `dryRun: true`. The engine runs the act and every gate in a transaction it rolls back (`mcf-admit.controller.ts:51,75,97`).
- **Outputs:** the admit result. Certified is the end of the lifecycle. The gap review of 2026-11-28 (G20) dropped the plan's release command.
- **Exit:** 0 done or trial passes. 10 on a named refusal. 20 for a 400, a 403 or no grant.
- **Example:** `bc version certify --env dev --version <uid> --trial` needs no grant, prints each gate that passed, and exits 0.

### 5.7 The command families

Five more four-verb families exist, each with the same four routes and the same answer shape: `place-world-metric-version` (role `mcf_publisher`), `run-metric-authoring-panel` (role `mcf_author`), `write-faq-entry`, `register-certification-roster` and `calibrate-certification-roster` (role `mcf_publisher`). Sources: `src/registry/mcf/world-place/place-world-metric-version.command.controller.ts:30`, `src/registry/mcf/metric-authoring/metric-panel-run.command.controller.ts:25,36`, `src/registry/mcf/faq-entry/write-faq-entry.command.controller.ts:29`, `src/registry/mcf/audit-panel/audit-panel-roster.command.controller.ts:22,27` and `.../audit-panel-calibration.command.controller.ts:23,28`, all `@92d4ac70`.

One generic rule covers them: `bc command <name> status|check|do|verify`. `check` is the trial. `do` runs `check` first on the engine side. The mark is `draft` for `place-world-metric-version` and `write-faq-entry`, and `grant` for the two roster commands and the panel run, because the panel run calls vendors. The tool reads the role from the route's own description and holds no copy of it. Whether each family also gets a named alias (`bc version place`) is open question 6.

Example: `bc command place-world-metric-version check --env dev --body placement.json` prints `allowed: false` with each refusal's `code`, `reason` and `cure`, and exits 10.

## 6. Standalone programs

The tool starts each program through the launcher where the launcher has a name for it. It builds the options file or the flags, starts the program and waits. It then reads the evidence file and maps the program's exit code. Every evidence path points inside the run folder.

All five end the way their own code says. The tool reports the program's last stderr lines in the result and never invents a cause.

### 6.1 `bc demo admit`

- **Program:** `dist/database/demo-loader/demo-so-admission-cli.js` of a built bc-core checkout (`src/database/demo-loader/demo-so-admission-cli.ts:1-28@92d4ac70`).
- **Invocation:** flags only, with no options file: `--reader <uuid> --world-binding <uuid> [--flavor <uuid>] [--demo-world-version <code>] [--tenant <slug>] [--start-period <s>] [--end-period <s>] [--lineage <code>]` (`:40`). The default lineage is `synthetic_demo_world` (`:39`).
- **What it does:** reads the source through the registered reader, checks the world's connection, records the run and seals the Source Objects of one admission. It writes to the demo plane.
- **Mark and login:** `grant`. Login `bc_demo_loader`, variable `DEMO_LOADER_DATABASE_URL`, read only by `demo-loader-database.config.ts`. The launcher has no entry for it (section 4.2).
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
The tool checks the grant and starts the program. It prints "admitted and sealed, 0 rejections", the evidence lines and the next step "run bc demo resolve".

### 6.2 `bc demo resolve`

- **Program:** `dist/demo-resolve/demo-resolve-cli.js` (`src/demo-resolve/demo-resolve-cli.ts:1-15@92d4ac70`), launcher name `demo-resolve`.
- **Invocation:** one argument, `<opts.json>` (`:11,173-176`). Options: `expectedPlatformDb`, `demoWorldVersion`, `worldBindingId` (all required), and `canonicalContractName` or `canonicalContractId` (one required), `tenantSlug`, `evidenceOutPath` (`:84-93,117-124`). The tool exposes `--database`, `--world`, `--world-binding`, `--canonical-contract`, `--tenant`.
- **What it does:** it resolves the pinned canonical contract on the demo plane through the one canonical resolver. The demo producer commits each Canonical Object. It never evaluates a metric and never emits a proof (`:8-9`).
- **Mark and login:** `grant`. Logins `bc_demo_resolver` and `bc_demo_runtime`, held only by this program (`demo-resolver-database.config.ts:4-9`).
- **`--trial`:** none. Refused with `no_trial_in_engine`.
- **Outputs:** the evidence file (`executed_utc`, `platform_db`, `demo_world_version`, `world_binding_id`, `canonical_contract_id`, `result`) and one `DEMO RESOLVE DONE` line with read, written, skipped and failed counts (`:105-112,164`).
- **Exit mapping:** program 0 is tool 0. Program 1 is tool 10 when the message names a refusal and tool 30 otherwise. The program has no code 2. A run with failed objects (`cosFailed` above zero) still exits 0 in the program. The tool reads the evidence file and reports 40.
- **Refusals** (`:116-142`): `opts.<field> is required`, `opts.canonicalContractName or opts.canonicalContractId is required`, `demo-resolve refuses a production platform DB`, `platform DB is '<x>' but opts.expectedPlatformDb is '<y>'`, and `canonical contract '<name>' resolves to <n> non-archived contracts`.
- **Example:** `bc demo resolve --env dev --database bc_platform_dev --world lc5-v1 --world-binding 3c9d... --canonical-contract "Customer invoice" --grant <id>` prints the four counts and the evidence path.

### 6.3 `bc demo evaluate`

- **Program:** `dist/boundary/e3-demo-plane-dry-eval-cli.js` (`src/boundary/e3-demo-plane-dry-eval-cli.ts:1-33@92d4ac70`), launcher name `demo-dry-eval`.
- **Invocation:** one argument, `<opts.json>` (`:29,452-454`). Options: `expectedPlatformDb`, `evidenceOutPath` (required, `:407-409`), and `demoWorldVersion`, `metricContractUid`, `tenantSlug`, `readerId`, `candidateOnly` (`:69-78`).
- **What it does:** it dry-evaluates one metric on the demo plane for each legal entity and as-of date the world declares. It compares each computed cell with the custody value to the cent. It writes no snapshot and no run row (`:13`). With `candidateOnly` it records the evaluated population without custody (`:31-32`).
- **Mark and login:** `read`. It uses `bc_demo_runtime` through the launcher. It boots the full served graph, so it needs the served keys too (section 4.2).
- **`--trial`:** not applicable. The program is always dry.
- **Outputs:** the evidence file with `mode`, `cells` and `overall` (`PASS` or `FAIL`, `:432-442`), one line per cell, and `overall=` on stderr.
- **Exit mapping:** program 0 is tool 0. Program 2 means FAIL (`:449`) or a candidate run that did not compute every cell (`:401`) and is tool 10 with the failing cells listed. Program 1 is tool 10 for a named `dry-eval refused` message and tool 30 otherwise.
- **Defaults to avoid:** if `metricContractUid` and `demoWorldVersion` are absent, the program silently uses the AR Balance metric and the world `ar-balance-demo` (`:63-66,410-411`). The tool never relies on this. It always sends both values and refuses to start without them, exit 20.
- **Refusals** (`:190-198,214-216,269-299,379-380`): `no governed custody for ...`, `no fiscal period resolved for ...`, `legal entity ... is not a governed demo legal entity`, `dry-eval refuses a production platform DB`.
- **Example:** `bc demo evaluate --env dev --database bc_platform_dev --world lc5-v1 --metric <mc uid>` prints one line per cell and `overall=PASS`.

### 6.4 `bc demo prove`

- **Program:** `dist/boundary/demo-commit-cli.js` (`src/boundary/demo-commit-cli.ts:1-15@92d4ac70`), launcher name `demo-commit`.
- **Invocation:** one argument, `<opts.json>` (`:10,141-143`). Options: `expectedPlatformDb`, `metricContractUid`, `demoWorldVersion`, `engineBuildId`, a non-empty `scope` of `{legalEntityCode, asOfDate}`, and optional `evidenceOutPath`, `tenantSlug`, `readerId` (`:79-88,108-115`).
- **What it does:** dry-evaluates the governed scope, builds the proof payload and emits one immutable proof act as the prover login. The program refuses a scope that does not cover the full governed grid (`:12-13`).
- **Mark and login:** `grant`. Logins `bc_demo_prover` and `bc_demo_runtime` (`demo-prover-database.config.ts:4-9`).
- **`--trial`:** none. The read-only precursor is `bc demo evaluate`, and `bc demo prove` names it in its next step. Refused with `no_trial_in_engine`.
- **Outputs:** the evidence file (`executed_utc`, `platform_db`, `metric_contract_uid`, `demo_world_version`, `run_id`, `cells`) and one `DEMO PROOF EMITTED` line (`:132-134`).
- **Exit mapping:** program 0 is tool 0. Program 1 is tool 10 when stderr carries `REFUSED <code>` (`:147-148`) and tool 30 otherwise. The program has no code 2.
- **Refusals** (`:103-113`): `demo-commit refuses a production platform DB`, `opts.<field> is required`, `opts.scope must be a non-empty array`, plus the proof expected-value refusals with their code and cure.
- **Example:** `bc demo prove --env dev --database bc_platform_dev --world lc5-v1 --metric <mc uid> --engine-build <id> --scope scope.json --grant <id>` prints the run id and the cell count.

### 6.5 `bc version carry-proof`

- **Program:** `dist/registry/mcf/demoed-evidence-bridge-cli.js` (`src/registry/mcf/demoed-evidence-bridge-cli.ts:1-22@92d4ac70`), launcher name `demoed-bridge`. The HTTP route for the same act refuses by design with `bridge_authoring_cli_only` (`src/registry/mcf/demoed-evidence-bridge.controller.ts:38-57@92d4ac70`).
- **Invocation:** one argument, `<opts.json>` (`:20,89-91`). Options: `mcvUid`, one of `demoProofPinRef` or `completePending: true`, `actor`, `rationale` (40 characters or more), `confirmDatabase`, `receiptOutPath` (`:31-39`).
- **What it does:** it records the Demoed result of a proof pin, as one transaction with named refusals. With `completePending` it completes every compared pin of the version that has no result yet (`:14-18`). The producer login of the bridge writer writes its record.
- **Mark and login:** `grant`. Logins `bc_demoed_bridge_writer` and `bc_demo_runtime`. The program takes the writer URL out of its environment before it composes the served graph (`:65-67`).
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
- **A session identity of its own.** 1.0 signs in with an existing role (section 4.1).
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
2. **Admission and attestation have no launcher entry.** Example: `bc demo admit` needs `DEMO_LOADER_DATABASE_URL`. The launcher loads only four logins. A session cannot start admission unless the operator sets the variable by hand. **Recommendation:** raise a bc-core change that adds `demo-admit` and `demoed-attest` to the launcher map, each with its own secret, through the auditor. Until it lands, `bc demo admit` is operator-run and the tool refuses it without the variable. The attestation program stays out of 1.0.
3. **The session identity.** Example: a session today signs in as the demo tenant user, so each act names that user. **Recommendation:** create a session login with the roles `mcf_publisher` and `mcf_author` before the first real act through the tool. Until then run only `read`, `trial` and `draft` commands.
4. **Where the act records live long term.** Example: a `bc demo prove` record is one JSON file. It sits in the run folder and leaves with the machine. **Recommendation:** keep files in 1.0 and let the session register each one as a DevHub deliverable. A shared table needs a database yes and waits.
5. **Who the actor is on the bridge.** Example: the options file of `bc version carry-proof` holds `actor`, so a caller could name another person. **Recommendation:** the tool sets it from the session identity and refuses any other value. A later engine change should read it from the program's own login.
6. **Aliases for the command families.** Example: `bc command place-world-metric-version do` against `bc version place`. **Recommendation:** ship only the generic form in 1.0. Add named aliases for the first path's commands once the board has doors for them.
7. **The trial of `certification-run open`.** Example: the route has no dry run, so `--trial` could only read the eligibility gate. **Recommendation:** allow it and say so in the output. The route also has no refusal status for an ineligible version (`mcf-reproducibility-reproof.controller.ts:97-115`). File that as an engine gap with a named code.
8. **Does the tenant leg stay in the first path.** Example: `bc tenant value` on the demo tenant after the tenant databases go. **Recommendation:** leave it out of 1.0 and decide when TSK-18aa5c lands.
9. **Gaps in the programs themselves.** Four of the five have no dry run. The dry evaluation also defaults silently to the AR Balance metric (section 6.3). Example: a run of `bc demo evaluate` with no metric would evaluate AR Balance. **Recommendation:** the tool always sends explicit values, as specified. File each gap as one engine task. Change nothing in the programs here.

## 10. Build order after this page

1. The owner rules on section 9.
2. The owner approves the creation of the repository `bc-cli`, a GitHub act.
3. The thin tool with the served commands of section 5, each with one probe that a wrong input is refused.
4. The standalone programs of section 6, after question 2.
5. The session identity and the grant check, before any real act of a session.
