---
id: continuous-integration
order: 40.5
title: "Continuous Integration, Guards and Runner Hosts"
status: drafting
authority: authoritative
depends_on: [build-and-release, quality-assurance, dev-workstation-mac-mini, devhub]
governing_sources:
  - Build and Release
  - Quality Assurance
  - "barecount-devhub scripts/ci/macbook-runner/README.md (the MacBook runner kit and its runbook)"
  - "bc-core governance/README.md and bc-db governance/README.md (the engine guards)"
governing_adrs: [DEC-081931, DEC-44456d, DEC-5b760c, DEC-53dc2d, DEC-24e06e, DEC-ee6018, DEC-6be41d, DEC-e0a8ca, DEC-623f8f, DEC-4c1396]
errata_referenced: []
v2_sources: []
diagrams: []
---

# Continuous Integration, Guards and Runner Hosts

This chapter covers continuous integration (CI): what each repository checks, how the guards hold engine files, and which host runs each check. In this chapter a "check" is one named unit of a GitHub Actions workflow.

## What CI enforces

Each repository's own CI is the only quality-assurance enforcement home. The central audit repository `bc-qa` is retired. A rule counts as enforced only when a database, runtime or CI location has a refusal test. That test must be green in the owning repository's CI at its latest `main` run. No person authors that state.

Three conventions hold across the workflows:

- **Registry access.** Workflows that install npm packages assume an AWS role through GitHub OpenID Connect (OIDC). They then sign in to the CodeArtifact mirror. No registry password is stored in a repository.
- **Concurrency.** In the main CI workflows of `bc-core`, `bc-db`, `barecount-devhub`, `bc-admin`, `bc-portal` and `bc-infra`, a new push to a pull request cancels the older run. Runs on `main` are never cancelled that way.
- **Red vectors.** Several checks plant a breach and fail when the breach passes (`RUL-24a898`).

**Governing source.** DEC-5b760c, DEC-53dc2d, DEC-ee6018.

## Workflows and required checks per repository

The required checks below were read from GitHub branch protection on 2026-12-26. They are settings, not files, so read them again before relying on this table. The command is `gh api repos/<owner>/<repo>/branches/main/protection/required_status_checks`.

| Repository | Workflows | Required on `main` |
|---|---|---|
| `bc-core` | `ci.yml`, `engine-guard.yml`, `offload.yml`, `stale-branches.yml` | `quality-gate`, `engine-hold`, `code-rule-baseline` |
| `bc-db` | `ci.yml`, `engine-hold.yml` | `quality-gate`, `engine-hold` |
| `barecount-devhub` | `ci.yml`, `deploy.yml` | `quality-gate` |
| `bc-admin` | `ci.yml` | `build` |
| `bc-portal` | `ci.yml` | `quality-gate` |
| `bc-docs` | `adr-hygiene.yml` | `adr-hygiene` |
| `bc-infra` | `ci-validate.yml`, `cd-prepare.yml`, `cd-execute.yml` | `validate` |
| `bc-exchange` | `ci.yml` | `test` |
| `bc-external-audit` | `service-ci.yml`, `no-shallow-fetch.yml`, `one-copy.yml` | None: `main` is not protected |
| `bc-demo` | Not covered in this chapter | `test`, `build-gates` |

In `bc-docs`, the check `rulebook-round-trip` runs beside `adr-hygiene` but is not required, so its failure does not block a merge.

**Governing source.** DEC-5b760c, Quality Assurance.

## What each workflow checks

**`bc-core`.** The `quality-gate` check succeeds only when all of these succeed. A skipped or cancelled check counts as a failure.

| Check | What it runs |
|---|---|
| `static-analysis` | One-copy scan (`RUL-1aad88`), ESLint with zero warnings, `npm run lint:columns`, the grant-drift gate and its tests, typecheck |
| `vitest-shard` | The unit suite in three shards, each with its own PostgreSQL service |
| `e6b-db-integration` | Database-backed proof and lineage suites against a disposable PostgreSQL service |
| `platform-from-zero` | The platform database built from zero at a pinned `bc-db` commit, with the rulebook restored from a pinned `bc-docs` export |
| `tenant-first-life` | One tenant born and retired on two disposable PostgreSQL clusters |

The last two fail when the secret `BCDB_READ_TOKEN` is absent. The architecture tests under `src/__architecture__/` run inside `vitest-shard`. One of them, `proof-lane-required.spec.ts`, holds every proof-lane check to being judged by `quality-gate`. The weekly `stale-branches.yml` run reports branches with no open pull request and no commit for 21 days. It deletes nothing.

The other repositories:

- **`bc-db`.** `quality-gate` judges `unit-tests`, `baseline-runner`, `backup-adoption`, `tenant-fleet` and `capture-fixtures`. The last four pull the PostgreSQL image pinned by digest in `versions/contract.json`.
- **`barecount-devhub`.** One Linux `quality-gate` runs lint, the committed-secrets scan, the rule gates and the MCP tools-list guard. It also runs the exchange publisher, MacBook runner and unit tests. The macOS check was removed on 2026-12-08. A push that changes only `artifacts/` does not run CI.
- **`bc-admin`.** `build` runs the one-copy scan, the rule-code gate, typecheck, lint with zero warnings, component tests and `npx vite build`.
- **`bc-portal`.** `quality-gate` runs the one-copy, rule-code and shallow-fetch gates, then lint, typecheck, build and tests. It also proves that a run finding zero test files fails.
- **`bc-docs`.** `adr-hygiene` covers supersession pairs, rule citations, frontmatter, navigation, erratum ids, writing rules and the generated Foundation facts (`RUL-6a041f`). A daily run at 01:30 UTC compares those facts with `bc-core` and `bc-db` on `main`. `rulebook-round-trip` restores the published rulebook export into PostgreSQL and calculates every digest again.
- **`bc-infra`.** `ops-tests` runs the operations and CI launcher tests, and cannot request an OIDC token. The required `validate` check always runs, and fails unless `ops-tests` succeeded. It then runs lint (`RUL-8b5e29`), the CDK tests, `cdk synth` and `cdk diff --method=template`. A resource replacement in the diff fails the check.
- **`bc-exchange`.** `test` runs syntax checks, the one-copy, shallow-fetch and rule-code gates, and `npm test`.
- **`bc-external-audit`.** `service-ci.yml` runs the auditor service tests only when listed paths change. The other two workflows have no path filter.

Two repositories also deploy from GitHub:

- **DevHub.** `deploy.yml` starts after a green CI run for a push to `main`, when the variable `DEVHUB_DEPLOY_ENABLED` is `true`. It asks the DevHub box to run one Systems Manager document with the commit id. It skips a commit when `main` holds newer code. It never deploys the platform and never runs a migration.
- **Infrastructure.** `cd-prepare.yml` creates CloudFormation change sets with `--no-execute`. After review, `cd-execute.yml` runs exactly those change sets. Both are started by hand.

**Governing source.** DEC-5b760c, DEC-ee6018, DEC-24e06e, DEC-e0a8ca, DEC-623f8f.

## Shrink-only baselines

A shrink-only baseline records the breaches that existed when a gate started. A new breach fails. A baseline entry that is no longer true also fails in most of these gates, until the baseline is lowered.

| Gate | Where it runs |
|---|---|
| Code-rule counts, `governance/code-rule-baseline.json` | `bc-core`, in `engine-guard.yml` |
| Column names, `scripts/lint-column-names.baseline.json` | `bc-core` |
| ESLint warning ceilings, `--max-warnings` | `barecount-devhub` and `bc-infra`. The number in the lint command may only fall |
| Rule codes used as keys (`RUL-68dadb`) | All repositories in the table above except `bc-external-audit` and `bc-demo` |
| Secrets-read debt against the base commit (`RUL-b5b012`) | `bc-db`, `barecount-devhub`, `bc-infra` |
| Prohibited terms and writing rules (`RUL-824c8b`, `RUL-3be17f`, `RUL-4f482f`, `RUL-f77784`, `RUL-2060cc`) | `bc-docs` chapters, and `barecount-devhub` views |

Three further gates carry no breach baseline in CI:

- **One copy of each rule's text (`RUL-1aad88`).** Outside `bc-docs`, the scan code comes from a pinned `bc-docs` commit. Only the rule fingerprints follow `bc-docs` `main`.
- **No shallow fetch into a shared object store (`RUL-b51e3d`).** `bc-core` and `barecount-devhub` hold it inside their test suites.
- **No control bytes in tracked text (`RUL-f78dc9`).** `bc-docs` and `barecount-devhub` run it as a named step.

The code-rule counter is a shared action, `barecount-devhub/.github/actions/code-rule-counts`. It reads and parses the target directory and runs nothing from it. It counts the files that fail each of the eleven DevHub code rules listed by `scripts/ci/code-rule-counts.js`.

Its `compare` command exits `0` when every count equals its baseline. It exits `1` when a count is above or below, or when a rule went uncounted without a recorded reason. It exits `3` when no rule fails but the baseline was raised or lost a rule.

**Governing source.** DEC-53dc2d, DEC-24e06e, DEC-ee6018, DEC-e0a8ca.

## The engine guard

The engine guard holds the files that decide stored values. A pull request that changes a held file is refused unless it adds one exception record for that change.

The guards run on `pull_request_target`, so GitHub takes their definition from the base branch. Each command runs a file from `base/`. The proposed tree in `proposed/` is read only as data. A pull request therefore cannot weaken the guard that judges it.

| Repository | What is held |
|---|---|
| `bc-core` | The roots in `governance/engine-value-surface.json`, every non-test file they reach by value imports, and the `also_held` paths |
| `bc-db` | `migrations/`, `rollback/`, `baseline/`, `releases/`, `tools/runner/` and two scripts in `tools/cloud/` |
| Both | The guard's own files, existing exception records and the `quality-gate` block of `ci.yml` |

In `bc-core`, the surface is computed on both trees, so a new file that a held file imports is held. A `*.module.ts` file is held, but its imports are not followed. A raise of a code-rule baseline count is held too. That is why `code-rule-baseline` accepts the result `raised`: the `engine-hold` check judges the raise.

Both guards refuse a pull request that lists 3000 or more changed files, because GitHub cuts the list there.

### How to clear a held change

1. Commit the code change and push the pull request.
2. Read the refusal. It prints the exact record block, computed at the head.
3. Request an operator grant on the exchange desk whose text holds the printed `authorize_line`.
4. Add one new record file with the grant id and grant hash.
5. Leave every held file unchanged after `code_commit`.

The record goes in `governance/engine-value-exceptions/` in `bc-core` and `governance/engine-hold-exceptions/` in `bc-db`. Its fields are `grant_id`, `grant_text_sha256`, `code_commit`, `held_files`, `reason` and `authorize_line`. The `reason` holds at least 40 characters. For a rename, both names are listed, and the old name carries `"deleted"`.

### Limits of the guard

CI proves that a record is present and exact. It cannot read the desk, so the auditor confirms the grant at the landing. The `bc-core` guard does not see the content of contracts or formulas in the database. An import with a computed path is not seen.

**Governing source.** DEC-44456d, DEC-4c1396, DEC-53dc2d.

## Runner routing

`bc-core`, `bc-db` and `barecount-devhub` start `ci.yml` with a small check named `pick-runner`. The repository variable `CI_RUNNER_MODE` selects the first choice. It was `ec2` on all three repositories when read on 2026-12-26.

| `CI_RUNNER_MODE` | First choice | When that fails |
|---|---|---|
| `ec2` | The run's own EC2 machines | The automatic rules below |
| `self-hosted` | The MacBook, also for `pick-runner` and `quality-gate` | Nothing: checks wait for the MacBook |
| Unset or another value | The automatic rules below | `ubuntu-latest` |

`barecount-devhub` has no MacBook branch. It uses EC2 in `ec2` mode and `ubuntu-latest` otherwise.

Under the automatic rules, `bc-core` and `bc-db` use the MacBook only when all three conditions hold. Any error means `ubuntu-latest`.

1. A runner with the label `bc-ci` is online, in up to three tries ten seconds apart.
2. Fewer than `MAX_QUEUED` (4) MacBook checks wait in the repository's other active runs.
3. None of them has waited longer than `MAX_WAIT` (600 seconds).

Four facts shape the result:

- **What stays off the MacBook.** `quality-gate` runs on `ubuntu-latest` in `bc-core` and `bc-db`, except in `self-hosted` mode. The `bc-db` checks `baseline-runner` and `capture-fixtures` need an x86 machine. They use EC2 or `ubuntu-latest` in every mode, because the version contract pins the x86 database engine.
- **No wait for boot.** In `ec2` mode, `pick-runner` emits the labels at once and does not wait for the machines. The checks queue until the machines are online. If a machine fails to boot after a successful launch, its check stays queued.
- **Known limits of the queue read.** It reads one page of 50 running and 50 queued workflow runs, so a large backlog can be undercounted. Two runs that choose at the same moment can both see a short queue.
- **Routing tests.** `.github/ci-tests/pick-runner/run-tests.sh` tests the extracted routing step in `bc-core` and `bc-db`. No workflow in either repository calls it, so run it by hand after a routing change.

### A check that stays queued

A check already sent to a host does not move when that host goes away.

1. Confirm that the machine or the MacBook runner is really absent.
2. Obtain a recorded operator grant that names the run.
3. Cancel the run.
4. Re-run all checks, so that `pick-runner` decides again.

The option "Re-run failed jobs" keeps the old routing. A grant for one run does not cover another.

### Offload runs

`bc-core/.github/workflows/offload.yml` runs the checks of a pushed branch on EC2 without a pull request. It is started by hand and has no fallback host. It does not satisfy a required check.

```bash
gh workflow run offload.yml --ref <branch> -f suite=static -f request=<id>
gh run list --workflow offload.yml --branch <branch>
```

The suite `static` runs lint, column names and typecheck. The suite `full` runs the unit tests in three shards.

**Governing source.** DEC-44456d, Build and Release.

## The EC2 runner stack

The CDK stack `CiRunnerStack` in `bc-infra` gives each run its own single-use machines in `ap-south-1`. Each machine runs one check and then terminates. This has been the default since 2026-09-30. An always-on EC2 machine was rejected on cost. A machine image with a permanent runner identity was rejected, so every registration is single-use.

### How a run gets its machines

1. `pick-runner` assumes a role whose only right is to invoke the launcher.
2. It sends its GitHub OIDC token, and nothing else, to the launcher function.
3. The launcher verifies the token and confirms with GitHub that the run is active.
4. It reserves the whole set of slots in one transaction, or none.
5. It registers one single-use runner per slot and launches one machine for it.

A failure part-way removes the runners, terminates the machines and releases the slots. A caller cannot choose counts or machine types: `cdk/lambda/ci-runner/config.mjs` fixes them.

| Repository | Workflow | Machines per run |
|---|---|---|
| `bc-core` | `ci.yml` | 7 ARM64 |
| `bc-core` | `offload.yml` | 3 ARM64 |
| `bc-db` | `ci.yml` | 4 ARM64 and 2 x86 |
| `barecount-devhub` | `ci.yml` | 1 ARM64 |
| `bc-demo` | `offload.yml` | 1 ARM64 |

A slot is a machine, not a named check: any routed check of the run may take any matching machine. `bc-core` routes seven checks, counting each shard, and `proof-lane-required.spec.ts` refuses an eighth. Raising the number starts with a reviewed change to `config.mjs`.

### Limits and market

| Setting | Value | Set in |
|---|---|---|
| Machines at once | 64 | `cdk/cdk.json` |
| Launches per day | 5000 | `cdk/cdk.json` |
| First market | On demand, then spot on a capacity error | `cdk/lib/stacks/ci-runner-stack.ts` |
| Idle shutdown | 15 minutes without a check | `userdata.mjs` |
| Hard shutdown | 120 minutes | `userdata.mjs` |
| Sweeper termination | 150 minutes | `sweeper.mjs` |
| Monthly budget | 200 USD, email alerts only | `scripts/ci-runner/create-budget.sh` |

On demand comes first because spot reclaims took machines away in the middle of a check. The launcher tries every zone for one machine type before the next type. The budget covers all EC2 use in the region. It alerts at 80 and 100 percent of actual spend and at 100 percent of forecast spend. It does not stop launches.

The machines sit in their own network, with public subnets, no NAT gateway and no route to the platform network. The security group admits nothing. It lets out only HTTPS, HTTP and DNS. A machine has no AWS role. Its encrypted disk is deleted with it. The GitHub token that registers runners lives only in Secrets Manager. It never reaches a machine.

The sweeper function runs every 5 minutes. It releases the slots of finished machines and fails reservations older than 10 minutes. It terminates overdue machines and deletes leftover offline runner registrations. It then logs the number of registered, online and busy runners per repository.

### Operating it

| Need | How |
|---|---|
| Find the machines | EC2 console, tag `bc-ci` = `ephemeral` |
| Turn EC2 off | Delete the variable `CI_RUNNER_MODE`. New runs use the automatic rules |
| Build a machine image | `scripts/ci-runner/build-ami.sh arm64` or `amd64`, in `bc-infra` |
| Prove an image | `scripts/ci-runner/verify-ami.sh <arch> <image id>`, before `cdk.json` pins it |
| Change the stack | A `bc-infra` pull request, an auditor review, and an operator grant for the deployment |

The owner renews the runner-registration token with `ci-launcher-pat.zsh`, under a recorded desk grant (`TSK-249896`). The script belongs to `barecount-devhub` under `artifacts/chief/desk-split/`. It replaces the secret and restarts the launcher and sweeper functions. An expired token makes the launcher fail, and runs then use the automatic rules.

**Governing source.** DEC-081931, DEC-44456d, Build and Release.

## The MacBook fallback runner

A spare 8 GB M1 MacBook can run the ARM64 checks of `bc-core` and `bc-db`. The kit and its runbook are in `barecount-devhub/scripts/ci/macbook-runner/`. This section holds the model, and the kit's `README.md` holds the steps.

### How a check runs there

1. The hidden account `ghrunner` clones a fresh virtual machine from a sealed image.
2. The worker proves the network and firewall boundary, on the host and inside the machine.
3. The worker requests a single-use registration and passes it to the machine on standard input.
4. The machine runs one check.
5. The worker deletes the machine and proves that the registration is gone.

If a proof fails, the worker registers nothing, and new runs go elsewhere. There is one worker slot per repository, `bc-core-w1` and `bc-db-w1`. More slots were tried on 2026-09-29 and removed. Smaller machines ran out of memory in ESLint, and two machines of 3 GiB each made checks about three times slower.

### Operating it

| Action | How |
|---|---|
| On | Switch it on, plugged in, lid open, other user sessions logged out |
| Stop | `bash activate.sh stop`, only when no check runs there. It must print `STOPPED CLEAN` |
| Start | `bash activate.sh`. It refuses while a worker outside `SLOTS` is installed |
| Prove the isolation | `bash verify.sh`. It registers nothing |
| Change the kit or `SLOTS` | Stop, then `install.sh`, `verify.sh` and `activate.sh` from the new kit |
| Remove | `bash uninstall.sh`. It halts unless every registration and machine is proved gone |
| Logs | `sudo tail -f /Users/ghrunner/ci/logs/<slot>-worker.log` |

**A stop cuts a running check.** GitHub then shows the check as running until it times out, up to 6 hours. It refuses to delete the busy runner, so the stop reports `NOT CLEAN`. Wait for the timeout, or force-cancel that run under an operator grant that names it. Then run the stop again.

### Isolation rules that must hold

- No self-hosted runner runs on the development Mac Mini. That host holds tokens and a reachable database superuser, and pull-request code would run beside them.
- The MacBook stays on Wi-Fi only, never on the development cable network and never on Tailscale.
- A virtual machine can otherwise reach every listener on its host's loopback address. The firewall rule for `ghrunner` closes that path, and every check proves it first.
- The registration token stays in the home folder of `ghrunner` with mode `0600`. It never enters a virtual machine.

**A change to the kit** needs a `barecount-devhub` pull request and an auditor review on a `gen-` thread. It then needs an operator grant that names the exact head. New safety behavior brings a test that fails without it.

`install.sh` retires a worker that is no longer in `SLOTS`. It removes the worker's launch file only after it proves the worker stopped and its registrations gone.

**Governing source.** DEC-081931, DEC-44456d, Quality Assurance.

## Reading results and runner health

Judge a run by its recorded conclusion, never by the last lines of `gh run watch`.

```bash
gh run view <id> --json conclusion
gh run view <id> --log-failed
```

| Question | Where to look |
|---|---|
| Which host did a run choose, and why? | The log of `pick-runner`, on the line that starts with `jobs run on:` |
| Which code rule moved? | The step summary of `code-rule-baseline`, which holds the counts |
| Did the DevHub deployment succeed? | The step summary of `deploy.yml` |
| Are the runner hosts healthy? | The CI runner page under Systems in DevHub |
| How many runners are registered? | The sweeper's log, field `ec2Runners` |

Two separate scripts supply the DevHub page. `scripts/ci-runner-collector.js` reads GitHub with a read-only token from Secrets Manager. `scripts/ci-ec2-probe.js` assumes a read-only role for 15 minutes. Each prints one line of JSON that never holds a credential.

**Governing source.** DEC-6be41d, DevHub, Quality Assurance.

## Failure modes

| Symptom | Cause | Action |
|---|---|---|
| "CodeArtifact login" fails | The shared OIDC role lacks the permission | Correct the role in AWS. Do not bypass the registry |
| "Configure AWS via OIDC" fails | The role does not trust the repository | Add the repository to the trust policy through a reviewed change |
| `platform-from-zero` fails at its first step | `BCDB_READ_TOKEN` is absent | The operator restores the secret |
| `pick-runner` logs `EC2 refused` | A limit, an expired token or no capacity in either market | Read the reason in the log. The run continues on a fallback host |
| `code-rule-baseline` fails as stale | The change fixed breaches | Lower the baseline in the same pull request |

**Governing source.** DEC-5b760c, DEC-44456d.
