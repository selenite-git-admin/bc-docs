---
uid: DEC-b16c85
title: "Clean start of the platform database: a new database with the kept knowledge, the old one whole as the archive"
status: implemented
date: 2026-12-16
project: bc-docs
domain: platform
subdomain: platform-database
focus: what the platform database holds when real onboarding begins, and where its history is read
---

*Recorded in DevHub as D726 (unit SES-4a8cad, task TSK-e3a38e). The owner decides it with the bc-exchange grant that names this decision and the sha256 of this file; the file merges only under that grant, and DevHub holds the grant id. Until it is merged, this is a proposal.*

## Context

The live platform database still holds the trial period: canonical, observation and metric contracts in formats that rules now refuse, and the demo objects made under them. New work has to step around those rows. Deleting them is not possible: Foundation says that historical state is preserved indefinitely, and every version stays addressable (Invariant III).

## Decision

1. **One swap of names.** A new database gets the schema of the live one and only the kept rows. It then takes the live name. The old database gets the name `bc_platform_archive`. No row is deleted or changed.
2. **What is kept, by rule.** The knowledge that onboarding reads, with every version and its certificate and panel run:
   - the Rulebook, the Glossary, and the business concept registry;
   - the source catalog, the source contracts and the admission contracts;
   - the Metric Directory, the metric seed candidates and the reference values;
   - reference data, configuration, the migration ledger, and the external auditor's chain of trust.
3. **What stays only in the archive, by rule.** The observation, canonical and metric contracts of the trial period, and every row that names one. Also demo objects, closed tenants, logs, and unfinished panel reviews. A review that is still wanted is submitted again.
4. **The list that applies the rule.** One file in bc-db names each table and its reason: `tools/clean-start/keep-list.tsv`. The grant of the swap binds its sha256. A table without a line stops the swap.
5. **The archive.** It stays a database in the same cluster, so each nightly backup holds it. The three read logins can read it: `bc_capture_ro`, `bc_auditor_reader` and `bc_rulebook_reader`. No ordinary login can write to it. The superuser can, as on the live database. The digest list of the swap shows any such write. One dump with its sha256 stays on the Mac and is never deleted. Only a later decision of the owner can drop the archive.
6. **An id that the live database does not hold.** It is read in the archive. Counters continue from their old values, so no new row takes an old number.

## Foundation

A design act (DEC-c48b0f) at storage. It serves Invariant III: the old state stays whole, readable and unaltered. Nothing is evaluated again (Invariant V). Every reference between kept rows resolves in the new database (Invariant IV). Some notes in kept rows mention a panel run, or a canonical or metric contract, of the trial period by name. That name resolves in the archive. No invariant changes.

## Consequences

- Onboarding of observation, canonical and metric contracts starts from empty tables.
- The platform database baseline (PRG-69) is unaffected: the schema, its owners and grants, and the migration ledger are the same before and after.
- The swap back is safe only until the first governed write in the new database. After that, a correction goes forward.

*Status reconciled 2026-12-24 (DEC-623f8f Amendment 1): implemented. The clean start ran on 2026-12-17 under desk request 1043. pg_database lists bc_platform_dev and bc_platform_archive. Read at bc-core f754bf41 and bc-db 337f5de8, with the migration ledger and the rulebook read on 2026-12-24.*
