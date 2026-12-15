---
title: "RL-61 cross-repo source check, local proof, 2026-12-15"
description: "Counts and output, with exact commands, proving the bc-docs CI source check for the Foundation facts reads bc-core at the pinned commit and refuses a drifted snapshot."
authority: evidentiary
status: locked
governing_adrs: [DEC-79b62f]
date: 2026-12-15
project: bc-docs
---

# RL-61 cross-repo source check, local proof, 2026-12-15

Base commit: `f6b6f4dfb40e4542f63eb638b24983e6c21d3f34` (bc-docs main, PR 331). Pinned bc-core commit: `92d4ac70e90c5b14715aaf1d3682ca3087b9459d` (`docs-control/foundation-facts/pin.json`).
Authority: owner grant 984 (`2026-12-15T07-29-40-182Z-8ce80c11`), secret `BCCORE_BCDB_READ_TOKEN`.

What the CI step does: when the secret is present, it checks out bc-core at the pin (token, `persist-credentials: false`, path `.xrepo/bc-core` inside the workspace, because `actions/checkout` refuses a path outside it) and runs `python scripts/docs-control/foundation_facts.py verify-source --bc-core .xrepo/bc-core`. When the secret is absent it prints a warning naming RL-61 and the skipped check. A failed checkout fails the job.

bc-db: no bc-db commit is pinned today. The schema snapshot (`schema-facts.json`) is a catalog read of the live `bc_platform_dev`, not of a bc-db commit, so this change checks out bc-core only. The token also reads bc-db, ready for a pin once one exists.

TypeScript is not available to CI (no registry access, no new dependency), so `verify-source` uses a strict line reader of the `governanceMachine` literal in Python. A2 below shows it agrees with the TypeScript-syntax-tree generator at the pin.

Commands run from the repository root; the bc-core checkout is `~/MyProjects/bc-core`. Output follows verbatim.

## Output

```text
A1 clean:
foundation-facts verify-source: OK (bc-core 92d4ac70, 9 edges, sha256 matches)
rc=0

A2 full generator (node, TypeScript syntax tree) at the pin vs committed snapshot:
identical

A3 existing check:
foundation-facts: OK (13 sections, 7 families)
rc=0

B planted breach: code-facts.json line 32 (review -> approved edge target) changed to draft
        "to_state_code": "approved"
        "to_state_code": "draft"
source-drift: contract_family_machine differs from governanceMachine at the pinned commit
foundation-facts verify-source: REFUSED (1 finding(s)) at bc-core 92d4ac70
rc=1

C restored (git diff of snapshot empty):
foundation-facts verify-source: OK (bc-core 92d4ac70, 9 edges, sha256 matches)
rc=0

D bc-core checkout absent or unreadable:
foundation-facts: source error: cannot read src/registry/contracts/contract.service.ts at 92d4ac70e90c5b14715aaf1d3682ca3087b9459d in /nonexistent: Co
rc=2 (the shell's exit status was lost in the pipe; the same refusal printed rc=2 on the first run)
```

Commands: A1 and C `python3 scripts/docs-control/foundation_facts.py verify-source --bc-core ~/MyProjects/bc-core`; A2 `node scripts/docs-control/foundation_facts_code.mjs --bc-core ~/MyProjects/bc-core --ref 92d4ac70e90c5b14715aaf1d3682ca3087b9459d | diff - docs-control/foundation-facts/code-facts.json`; A3 `python3 scripts/docs-control/foundation_facts.py check`; B the same verify-source after `sed -i.bak '32s/"approved"/"draft"/' docs-control/foundation-facts/code-facts.json`, restored by moving the .bak back; D verify-source with `--bc-core /nonexistent`.
