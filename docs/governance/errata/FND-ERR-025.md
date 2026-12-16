---
id: FND-ERR-025
title: "Foundation places the Business Concept Registry above the canonical boundary; it is a shared authoring dictionary that may hold a reference-only link to the source catalog"
status: closed
authority: authoritative
affected: The Contract Grammar ("Source agnosticism above the canonical boundary", the list in its first sentence; Vocabulary section, "The registry is a dictionary for authoring"); DEC-47c3fb Decision 5 (the words "the concept registry" in the list of declarations above the boundary) and R5 (read through that list); RL-01 (rule text and technical scope)
temporary_governance:
  - DEC-ef91cc (decided 2026-12-16, grant 1008; amends DEC-47c3fb Decision 5 and R5)
  - the owner's ruling of 2026-12-16, "registry as shared dictionary, amend foundation", not yet in the rulebook (DEC-b7d985 R2)
  - until this erratum closes, the in-force text of The Contract Grammar, DEC-47c3fb and RL-01 governs, and a departure carries a Foundation-gate override (DEC-79b62f item 5)
target_resolution: applied in the same landing as this erratum, on the owner's recorded grant; DEC-ef91cc, which amends DEC-47c3fb Decision 5 and R5, is decided under that grant, and the rulebook act that amends RL-01 follows under its own recorded grant (RL-130)
opened: 2026-12-16
---

# FND-ERR-025 — The Business Concept Registry is a shared dictionary, not a declaration above the canonical boundary

*Drafted for the Chief (unit SES-4a8cad), task TSK-604c8d (RL-01). Landed with DEC-ef91cc (D724) in pull request 333 and closed under the owner's recorded grant: desk request 1008, grant id `2026-12-16T03-07-37-441Z-4c057c20`, text sha256 `4c057c20558578ca9eb2411089f7e4d163ca54fd080293523ad478320bd691cd`. FND-ERR-025 was the next free number; the number check is under "Evidence of the reads", E4.*

## Contradiction summary

The owner, 2026-12-16, in chat: "registry as shared dictionary, amend foundation".

| What the in-force text says | What the owner ruled |
|---|---|
| The Contract Grammar, "Source agnosticism above the canonical boundary": "Above the canonical boundary (metric contracts, the metric directory, the Business Concept Registry, intervention contracts), no declaration references a source-bound object". DEC-47c3fb Decision 5 says the same with "the concept registry". | The registry is on neither side. It is a shared dictionary that observation contracts (source side) and canonical and metric contracts (canonical side) are authored against. The boundary list keeps metric contracts, the Metric Directory and intervention contracts. |
| RL-01: "the Business Concept Registry ... must never refer to a source system, a source field or a source code, directly or indirectly". Its technical scope leaves `concept_registry.concept_source_reference` "still to be classified as evidence or breach". | A concept and its versions never name a source-bound object. One reference-only, advisory table, `concept_registry.concept_source_reference`, may relate a concept to a field of the source catalog (`source.source_field`, the platform's product catalog per source system version), for authoring. Example: Open Invoice relates to SAP x.x, Odoo y.y, Oracle z.z. |
| The Vocabulary section: no evaluation, scheduled run or proof reads the registry (DEC-5b01b8). | Unchanged, and widened for this table: no evaluation, scheduled run, proof, contract (observation, canonical, metric, intervention) or Metric Directory object reads `concept_source_reference`. The read ban is machine-checked. Adding a source writes no new concept version. |

Invariant II is unaffected: it orders the four authoritative object types (`the-invariants.md`, Invariant II, Statement). The registry is grammar vocabulary, not an authoritative object (`the-object-model.md`, the taxonomy row for the Business Concept Registry). DEC-ddc13e (D500) introduced the table as "SOFT, advisory, design-time" with "EVALUATION NEVER READS IT" as its first invariant; this erratum keeps that and adds the read ban for contracts and the Metric Directory.

## Implementation behavior

Read-only, platform database `bc_platform_dev`, 2026-12-16 02:46:31 UTC, through the read-only `bc-postgres` tool. The queries and their full counts are under "Evidence of the reads":

- `concept_registry.concept_source_reference` holds 0 rows (E1). Its CHECK `concept_source_reference_advisory_chk` keeps `is_advisory = true`.
- Of the 155 views and materialized views in the database, one names it in its definition: `metric_directory.v_member_concept_coverage` (column `has_soft_ref`). Of the 3746 routines, none names it (E2). `metric_directory.v_member_realizability` reads that view (its `soft_ref_concepts` count and the `needs_source` verdict).
- bc-core origin/main `d27a443d`, `src/registry/metric-directory/metric-directory.service.ts`: `listMemberRealizability` (lines 1533 to 1546) reads `v_member_realizability`, and `getMemberRealizability` (lines 1549 to 1552) reads `v_member_concept_coverage`.

Under the ruling these reads are a breach: a Metric Directory object reads the table. The table itself, its foreign key to `source.source_field` and the authoring writer (`src/registry/concept-registry/source-reference/`) are allowed.

## Evidence of the reads

Each count or completeness claim above carries its command, its full count, and the commit or dated read (RL-66).

**E1, row count.** Database `bc_platform_dev`, 2026-12-16 02:46:31 UTC. Result: 1 row, `count = 0`.

```sql
select count(*) from concept_registry.concept_source_reference;
```

**E2, catalog search.** Same database and read. The search covers every schema and has no row limit. Results in order: 155 views and materialized views searched; 1 matching, `metric_directory.v_member_concept_coverage`; 1 view naming that view, `metric_directory.v_member_realizability`; 3746 routines searched; 0 matching. A routine that builds the name at run time would not be found by this search.

```sql
select count(*) from pg_class where relkind in ('v','m');
select oid::regclass from pg_class where relkind in ('v','m')
  and pg_get_viewdef(oid) ilike '%concept_source_reference%';
select oid::regclass from pg_class where relkind in ('v','m')
  and pg_get_viewdef(oid) ilike '%v_member_concept_coverage%';
select count(*) from pg_proc;
select oid::regprocedure from pg_proc where prosrc ilike '%concept_source_reference%'
  or coalesce(pg_get_function_sqlbody(oid),'') ilike '%concept_source_reference%';
```

**E3, bc-core search.** Commit `d27a443d`. Result: 11 files. Six are under `src/registry/concept-registry/source-reference/` or are its schema file; the others are the schema index, `src/app.module.ts`, two `src/__architecture__/` snapshots and one comment in `src/registry/source-catalog/retirement/catalog-retirement.service.ts`. None is a generator.

```sh
git grep -l -i -E 'concept_source_reference|conceptSourceReference' d27a443d -- \
  src scripts ':!*__fixtures__*'
```

**E4, number check.** bc-docs, 2026-12-16 02:53 UTC. The three searches print, in order: the 24 files FND-ERR-001 to FND-ERR-024 of origin/main `2254b11`; one line from the open pull requests, this file in pull request 333; one line from the origin branches, this file on this branch. No `not read` line is printed, so each open pull request's file list was read.

```sh
git fetch --prune origin
git ls-tree --name-only 2254b11 docs/governance/errata/ | grep FND-ERR-
P='errata/FND-ERR-(02[5-9]|0[3-9][0-9]|[1-9][0-9]{2})'
for n in $(gh pr list --state open --limit 1000 --json number -q '.[].number'); do
  F=$(gh api --paginate "repos/selenite-git-admin/bc-docs/pulls/$n/files?per_page=100" \
    -q ".[] | \"PR $n \" + .filename") || echo "PR $n not read"
  echo "$F" | grep -E "$P"; done
for b in $(git for-each-ref --format='%(refname)' refs/remotes/origin | grep -v '/HEAD$'); do
  git ls-tree -r --name-only $b docs/governance/errata | grep -E "$P" | sed "s#^#$b #"; done
```

**E5, the places below.** bc-docs `2254b11`. Result: 25 rows, each read. The search excludes evidence records, errata and the archive, which are history. Item 3 below was found by reading the registry chapter, not by this search.

```sh
git grep -n -i -E 'concept_source_reference|concept-registry/source-references|above the canonical boundary|Link a concept to a source field' \
  2254b11 -- docs ':!docs/evidence' ':!docs/governance/errata' ':!docs/archive'
```

## Temporary governance

Until this erratum closes, the in-force text governs (DEC-b7d985 R2). The registry stays listed above the boundary, and `concept_source_reference` stays unclassified in RL-01. A change that departs from the in-force text before the landing carries a Foundation-gate override naming this ruling.

## The amended text

### The Contract Grammar

1. "Source agnosticism above the canonical boundary": the list reads "(metric contracts, the metric directory, intervention contracts)". The section ends: "The Business Concept Registry is on neither side of the boundary: it is the shared dictionary that both sides author against (Vocabulary section, FND-ERR-025)."
2. Vocabulary section, a new subsection after "The registry is a dictionary for authoring", "The registry is a shared dictionary (FND-ERR-025)":

> The Business Concept Registry is a shared dictionary for authoring. It belongs to neither the source side nor the canonical side. It is not an authoritative object, and Invariant II orders authoritative objects only. People author observation contracts on the source side, and canonical and metric contracts on the canonical side, against the same concepts.
>
> A concept and its versions never name a source-bound object. One reference-only table, `concept_registry.concept_source_reference`, may relate a concept to a source catalog field, for authoring. The source catalog (`source.source_field`) is the platform's product catalog per source system version. For example, Open Invoice may relate to a field of SAP version x, Odoo version y and Oracle version z. The link is advisory and carries no meaning.
>
> Nothing that evaluates, runs or proves reads that table, and neither does any contract (observation, canonical, metric or intervention) or the Metric Directory (RL-01). Adding a source, or a link to one of its fields, writes no new concept version.

### The decision record: DEC-ef91cc

A Foundation statement that a decided record also states changes through a decision record (`the-authority-model.md`, the ladder; DEC-b7d985 Decision 5). DEC-ef91cc (decided 2026-12-16, grant 1008) amends DEC-47c3fb:

- **Decision 5 and R5.** The list of declarations above the canonical boundary is "metric contracts, the metric directory, intervention contracts". The Business Concept Registry is a shared authoring dictionary on neither side. Its concepts and concept versions never name a source-bound object. The one reference-only table `concept_registry.concept_source_reference` may relate a concept to a `source.source_field` for authoring; no evaluation, scheduled run, proof, contract or Metric Directory object reads it.
- **What stays.** Decisions 1 to 4 and 6 to 8, the words of R5, and R1 to R4 and R6 to R8.
- **DEC-ddc13e.** Unchanged in substance: its invariant 1 ("evaluation never reads it") stands, and DEC-ef91cc R3 widens it to contracts and the Metric Directory.

### RL-01 (draft; changed only by the rulebook act under its own recorded grant, RL-130)

**Rule.** Only source contracts, admission contracts, observation contracts and the Source-Canonical Contract Map may refer to a source system. Canonical contracts, the Metric Directory, metric contracts and intervention contracts must never refer to a source system, a source field or a source code, directly or indirectly. The Business Concept Registry is a shared authoring dictionary: a concept and its versions never name a source-bound object, and only the reference-only table `concept_registry.concept_source_reference` may relate a concept to a source catalog field. No evaluation, scheduled run, proof, contract or Metric Directory object reads that table. Only evidence rows that record what an act read may name source-bound objects. When breached: change refused, at the bc-db and bc-core CI layer-reference checks, leaving the failed check.

**Technical scope (changed parts).**

- The `concept_registry` schema stays in the scanned set, with one allowlisted reference: the foreign key `concept_source_reference.source_field_id` to `source.source_field`. Every other reference from `concept_registry` to a source-bound object is a breach (live today: `concept_registry.supersession_proposal`, constraint `fk_supersession_proposal_observation_contract`).
- The sentence that leaves `concept_registry.concept_source_reference` "still to be classified" is removed; it is classified as the allowed reference-only link.
- **New checked row, the read ban.** No view, materialized view, function or trigger body in the `concept_registry`, `metric_directory`, `mcf` or `contract` schemas reads `concept_registry.concept_source_reference`, and no bc-core code under `src/registry/mcf`, `src/registry/metric-directory`, `src/registry/metric-audit`, `src/registry/contracts`, `src/registry/resolvers`, `src/boundary` or the pipeline directories names it. Allowed readers are a closed list: the authoring service under `src/registry/concept-registry/source-reference/` and the authoring generators that propose draft contracts for review (DEC-ddc13e). Database half: a catalog query added to bc-db `tools/check-layer-references.sh`. Code half: a bc-core `src/__architecture__/` gate. Neither half has a baseline or an exception list: any read outside the closed list of allowed readers is refused. No authoring generator names the table in bc-core `src` or `scripts` at origin/main `d27a443d` (E3); one joins the list by a reviewed change.
- **Live breach, fixed in the same batch.** `metric_directory.v_member_concept_coverage` reads the table for its `has_soft_ref` column; `metric_directory.v_member_realizability` reads that view (`soft_ref_concepts`, the `needs_source` verdict); bc-core `src/registry/metric-directory/metric-directory.service.ts` `listMemberRealizability` and `getMemberRealizability` (origin/main `d27a443d`, lines 1533 to 1552) serve them. A bc-db migration in the same batch removes the soft-reference leg from both views, under its own database yes, and the service stops reading it. The rule carries no exception: the new row refuses the read, and the read is removed.
- **Proof requirement (added).** A planted view in `metric_directory` that reads `concept_registry.concept_source_reference` fails the database row; a planted `.ts` file under `src/registry/metric-directory` that names it fails the code row.

## Places that change together

The search is E5. Each says the registry is above the boundary, or must never name a source, or classifies `concept_source_reference`:

1. `docs/foundation/the-contract-grammar.md`: the two places above (changed in this landing).
2. `docs/governance/adrs/ADR-47c3fb.md`: Decision 5 and R5, amended by DEC-ef91cc (`docs/governance/adrs/ADR-ef91cc.md`), not edited in place; the amendment note goes on DEC-47c3fb when DEC-ef91cc is decided.
3. `docs/implementation/business-concept-registry.md`, "A dictionary for authoring only (DEC-5b01b8)": the shared-dictionary paragraph and the reference-only link (changed in this landing).
4. `docs/implementation/metric-catalog-and-source-reference.md` §3, "The source-reference layer (D500)": invariant 1, "Evaluation never reads it", widened to contracts and the Metric Directory (changed in this landing).
5. `docs/development/platform-refactor-program/functions-authoring-lanes.md` (the `concept-registry/source-references` route row) and `definition-vocabulary.md` (row R6, "no step of the thread reads it"): both cite the read ban of DEC-ef91cc R3 and RL-01 (changed in this landing).
6. `docs/development/decision-and-change-procedure.md`, Foundation-gate steps 7 and 8: they quote DEC-47c3fb R5 generically; no change unless the amended R5 is quoted.
7. RL-01 in the rulebook (above), and its mirrors.

`the-invariants.md` (Invariant II), `the-object-model.md` (registry row: "Grammar vocabulary") and `the-evaluation-boundaries.md` (registry reads are disallowed at canonical evaluation) need no change.

## Resolution state

Closed. The owner decided DEC-ef91cc by grant 1008, the auditor accepted the wording on thread gen-cd5a3c, reply 03, and the Foundation text merged as `756b5f177795d4c8e1f5d5fce5f85bbf45392c42`. Three things remain, each outside this erratum: the amendment note on DEC-47c3fb (place 2), the RL-01 amendment (rulebook act, its own grant) and the bc-db migration that removes the coverage-view read (its own database yes).

## References

- `docs/foundation/the-contract-grammar.md` (bc-docs origin/main `2254b11`), lines 264 to 266 and 308 to 334
- `docs/foundation/the-invariants.md`, Invariant II
- `docs/foundation/the-authority-model.md` (the ladder; "An owner ruling conflicts with in-force text"); `docs/foundation/foundation-overview.md` (the three routes for a locked chapter)
- DEC-ddc13e (D500, the table), DEC-02f5a9 (the registry), DEC-5b01b8 (dictionary for authoring), DEC-47c3fb (Decision 5, R5), DEC-b7d985 (an owner ruling binds once in the rulebook), DEC-79b62f (Foundation gate)
- RL-01 (`RUL-3f9a21`, locked version 5, read from DevHub `GET /api/rules/RL-01` on 2026-12-16)
