---
title: "Docs scan evidence, 2026-12-25"
description: "The searches and reads behind the completeness and count claims of bc-docs PR 380: each command, its repository commit and its full line count, zeros included."
authority: evidentiary
status: locked
governing_adrs: [DEC-ffee4e, DEC-b390ef, DEC-804874]
date: 2026-12-25
project: bc-docs
---

# Docs scan evidence, 2026-12-25

The docs controller (DevHub unit SES-95cb27) ran these reads on 2026-12-25 for bc-docs PR 380. Each block gives the command as run, the repository commit it read and the full count of matching lines. A count of 0 is the result, not an omission.

## Commits read

| Repository | Commit |
|---|---|
| bc-core | `160bed87f8474a4e54c685ba2fa2c8228c3d77f2` |
| bc-admin | `3bf4ad90f5bbc1486638408b74cc70d016828b22` |
| barecount-devhub | `52cab40a13842c74ede6e45bdf043e9b99665e78` |
| bc-db | `778cbf909a8a4901daf933b804f8c14032b0fbe4` |
| bc-docs (PR 380 head before this note) | `52c5161a1769380efb1dba7d2623908aea94c589` |
| bc-docs PR 352 head | `c72a69e64ed2e0f92e5f64cb688827b79d80a2bb` |

The database reads ran read only against `bc_platform_dev` on 2026-12-25 through the read-only PostgreSQL tool.

## The retired service's routes (AI Agents)

```
$ git -C bc-core grep -n 'suggest/source-verify' 160bed87f8474a4e54c685ba2fa2c8228c3d77f2 -- src
lines: 0
$ git -C bc-core grep -n -E 'ai/suggest' 160bed87f8474a4e54c685ba2fa2c8228c3d77f2 -- src
lines: 0
$ git -C bc-core grep -n -E "@Controller\(['\"]ai" 160bed87f8474a4e54c685ba2fa2c8228c3d77f2 -- src
lines: 0
```

No bc-core controller serves an `ai` route, so none of the retired service's acts, agents or KPI acts has a route in bc-core.

## The registry panel binding (AI Architecture)

```
$ git -C bc-core grep -n -P '\bBCF_PANEL_MODE\b' 160bed87f8474a4e54c685ba2fa2c8228c3d77f2 -- src
lines: 4
src/registry/bcf/panel/registry-authoring-panel.client.spec.ts:5
src/registry/bcf/panel/registry-authoring-panel.client.spec.ts:58
src/registry/bcf/panel/registry-authoring-panel.client.spec.ts:59
src/registry/bcf/panel/registry-authoring-panel.client.spec.ts:60
$ git -C bc-core grep -n -P '\bBCF_PANEL_MODE\b' 160bed87f8474a4e54c685ba2fa2c8228c3d77f2 -- src ':!*.spec.ts'
lines: 0
$ git -C bc-core grep -n -E 'provide: *REGISTRY_AUTHORING_PANEL_CLIENT' 160bed87f8474a4e54c685ba2fa2c8228c3d77f2 -- src ':!*.spec.ts' ':!**/__fixtures__/**'
lines: 1
src/registry/bcf/panel/registry-authoring-panel.module.ts:81
```

The four spec lines test that setting the retired switch leaves the in-process client in place. No other source file names the switch, and the module holds the one binding of the token.

## The AI ledgers (AI Usage Visibility)

```
$ git -C bc-core grep -n 'mcf_m12_panel' 160bed87f8474a4e54c685ba2fa2c8228c3d77f2 -- src
lines: 0
$ git -C bc-core grep -l -E 'ai_run_ledger|ai_call_ledger|aiRunLedger|aiCallLedger' 160bed87f8474a4e54c685ba2fa2c8228c3d77f2 -- src
lines: 11
src/database/schema/ai-telemetry/ai-call-ledger.ts
src/database/schema/ai-telemetry/ai-ledger.spec.ts
src/database/schema/ai-telemetry/ai-run-ledger.ts
src/database/schema/ai-telemetry/index.ts
src/database/schema/ai-telemetry/pg-schema.ts
src/registry/bcf/telemetry/bcf-drizzle-ledger-writer.ts
src/registry/bcf/telemetry/bcf-summary-to-ledger.ts
src/registry/bcf/telemetry/bcf-telemetry-emitter.service.spec.ts
src/registry/bcf/telemetry/bcf-telemetry.dto.ts
src/registry/bcf/telemetry/bcf-telemetry.module.ts
src/registry/bcf/telemetry/bcf-telemetry.types.ts
```

Five of the eleven files declare the tables and six belong to the registry panel's telemetry writer. None of them reads the tables for any other purpose.

```
bc_platform_dev, read only:
select conrelid::regclass::text, conname, pg_get_constraintdef(oid) from pg_constraint
 where conrelid::regclass::text like 'ai_telemetry.%' and contype = 'c' and pg_get_constraintdef(oid) ilike '%m12%';
rows: 1
ai_telemetry.ai_run_ledger  chk_ai_run_ledger_run_kind  CHECK ((run_kind = ANY (ARRAY['abc_replay', 'mcf_m12_panel',
  'bcf_authoring_panel', 'cas_evaluation', 'cee_plan', 'bcf_enrichment_batch', 'mcf_m14_activation_eval', 'other_advisory'])))
```

The run kind check allows `mcf_m12_panel`, and no bc-core source names it.

## The L-node gate (AI Gates, AI Overview, AI Trust and Verification)

```
bc_platform_dev, read only:
select table_schema, table_name from information_schema.tables where table_name like '%l\_node%';
rows: 0
$ git -C bc-core grep -n -E 'l_node' 160bed87f8474a4e54c685ba2fa2c8228c3d77f2 -- src
lines: 1
src/registry/mcf/mcv-chain-status.service.ts:4 (a header comment naming the retired artifacts)
```

DEC-b390ef records the drop in its register: "tables dropped Runtime Spine R3/R6" (the row for DEC-bebaec and DEC-804874).

## The tenant chapter ids (TSK-572e4f)

```
$ git -C bc-docs grep -n -P '^id: *tenant-(onboarding|provisioning)\s*$' 52c5161a1769380efb1dba7d2623908aea94c589 -- docs
lines: 2
docs/implementation/tenant-onboarding.md:2:id: tenant-provisioning
docs/onboarding/tenant-onboarding.md:2:id: tenant-onboarding
$ git -C bc-docs grep -n -P '(depends_on|related|see_also|supersedes|superseded_by).*\btenant-onboarding\b' 52c5161a1769380efb1dba7d2623908aea94c589 -- docs
lines: 0
$ git -C barecount-devhub grep -n -E 'implementation/tenant-onboarding|id=tenant-onboarding' 52cab40a13842c74ede6e45bdf043e9b99665e78 -- src scripts
lines: 0
$ git -C bc-admin grep -n -E 'implementation/tenant-onboarding|docs/.*tenant-onboarding' 3bf4ad90f5bbc1486638408b74cc70d016828b22 -- src scripts
lines: 0
$ git -C bc-core grep -n -E 'implementation/tenant-onboarding|docs/.*tenant-onboarding' 160bed87f8474a4e54c685ba2fa2c8228c3d77f2 -- src
lines: 0
```

Each id is now held by one chapter, and no frontmatter field, DevHub, bc-admin or bc-core source resolves the old id of the implementation chapter.

## The writing rules with PR 352

```
$ (bc-docs worktree at PR 352 head c72a69e64ed2e0f92e5f64cb688827b79d80a2bb,
   with git diff 259047cbd94ccf86825815ee58826ec974741077 52c5161a1769380efb1dba7d2623908aea94c589 -- docs applied)
$ python3 scripts/docs-control/check_writing_rules.py
check_writing_rules: 846 files read; 25505 findings; 0 new, 0 stale; 31958 RL-103-review warning(s)
```

An earlier run on an older PR 352 head showed two stale entries. The landing message gen-6849f2-01 quoted that older run, and this result replaces it.
