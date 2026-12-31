---
id: FND-ERR-026
title: "Foundation requires sixteen header keys of every contract family; a canonical contract has two, and a metric contract holds no free text"
status: closed
authority: authoritative
affected: "The Contract Grammar (Envelope and common structure, the opening sentences and the header row; Common header; Active contract families, the opening sentences; Metric Contract, Declared elements; the Master Shape row of Three-level governance; Versioning and immutability on publish, the row Immutability on publish; Lifecycle and deprecation policy, the contract-family envelope subsection; Scope, Chapter boundaries and References)"
temporary_governance:
  - until this erratum closes, the in-force text of The Contract Grammar governs, and a departure carries a Foundation-gate override (DEC-79b62f item 5)
target_resolution: the chapter takes the corrected text in the same landing as this erratum, on the owner's word-by-word approval, before any code of the closed form merges
opened: 2026-12-31
---

# FND-ERR-026 — The canonical and metric contracts hold no free text

*Unit SES-43db0b, task TSK-d0861f. FND-ERR-026 was the next free number, as read under "Evidence of the reads", E1.*

## Contradiction summary

The owner decided on 2026-12-31 that a canonical or metric contract holds no free text and that its title is its short code. The source is barecount-devhub `artifacts/chief/owner-decisions-2026-12-31.md`, items 2 and 3.

| What the in-force text says | What the owner decided |
|---|---|
| The common header has sixteen keys, each required, for every contract family. Several keys hold typed text: `name`, `display_name`, `owner`, `tags`, `description`. | A canonical or metric contract holds no free text. A source name in a header can be read as if the contract served one source system only. |
| A new version records its predecessor in `lineage[]`. | A canonical contract records it in `predecessor_version`. `lineage[]` carries a free `note`, so it leaves the canonical header. |
| `name` is a stable machine name, and `display_name` a readable name. | The title of each contract is its short code, which the platform gives. The words that people read come from the dictionary and the Metric Directory on screen. |
| Each instance of an active contract family is a JSON document with four top-level keys. | A metric contract holds no free text and is kept as typed records, not as one JSON document. The envelope applies to the other families. |

No invariant changes. Invariant IV (every reference is explicit) still holds, because the predecessor stays a recorded value.

## Implementation behavior

As read on 2026-12-31:

- The canonical format in force in code, `barecount/canonical/v3`, requires all sixteen header keys (E2).
- The platform database holds no canonical contract, canonical contract version, metric contract or metric contract version (E3). No kept record changes.

## Evidence of the reads

**E1, number check.** bc-docs, after `git fetch origin`. The first command prints no line for a number above 025 on any origin branch. The second lists every open pull request, paginated. Read on 2026-12-31 at 02:58Z, 12 were open, and the only line was the file of this erratum, from its own pull request 430.

```sh
P='errata/FND-ERR-(02[6-9]|0[3-9][0-9])'
for b in $(git for-each-ref --format='%(refname)' refs/remotes/origin | grep -v '/HEAD$'); do
  git ls-tree -r --name-only $b docs/governance/errata | grep -E "$P"; done
for n in $(gh api --paginate "repos/selenite-git-admin/bc-docs/pulls?state=open&per_page=100" -q '.[].number'); do
  gh api --paginate "repos/selenite-git-admin/bc-docs/pulls/$n/files?per_page=100" -q '.[].filename' | grep -E "$P"; done
```

**E2, header keys.** bc-core `fd0d1515`. The list `$defs.header.required` has 16 entries.

```sh
git show fd0d1515:src/registry/meta-schemas/canonical-v3.schema.json \
  | python3 -c "import json,sys; print(len(json.load(sys.stdin)['\$defs']['header']['required']))"
```

**E3, live rows.** Platform database `bc_platform_dev`, read-only, 2026-12-31. Each count is 0.

```sql
select count(*) from contract.canonical_contract;
select count(*) from contract.canonical_contract_version;
select count(*) from mcf.metric_contract;
select count(*) from mcf.metric_contract_version;
```

## Temporary governance

Until this erratum closes, the in-force text governs. No code of the closed form merges before that.

## The amended text

The text is in `docs/foundation/the-contract-grammar.md`, changed in the same landing.

1. Common header: the sixteen keys apply to the source, admission, observation and intervention families and to the provisional AI Contract.
2. Common header: the Canonical Contract header has two keys, `contract_id` and `predecessor_version`.
3. Common header: a Metric Contract holds no header text and no chosen name.
4. Envelope and common structure: a Metric Contract is held as typed records, not as one JSON document, and the envelope applies to the other families. The sentences that said every active family shares it follow. In that paragraph the three retired primitive names take code marks and one long sentence is split in two, with no change of words.
5. A metric contract has no document body: the sentences in Scope, Active contract families, Metric Contract, the Immutability row, the Master Shape row, Chapter boundaries and References say so. In Scope and Chapter boundaries, long sentences are split and `Canonical Mapping` takes code marks.
6. The sentences on `governance.state`, `lineage[]`, immutability, Scope, Chapter boundaries and References follow.

The decision record is DEC-293f12 (`docs/governance/adrs/ADR-293f12.md`, decided). No rule word and no Glossary wording changes.

## Resolution state

Closed. The owner approved the Foundation wording on 2026-12-31 ("foundation wording approved", barecount-devhub `artifacts/chief/owner-decisions-2026-12-31.md`, item 11). The amended text merges in the same landing as this erratum.

## References

- `docs/foundation/the-contract-grammar.md`
- DEC-3fe389 (one short code, no descriptive name), DEC-293f12 (closed contract form, decided), DEC-41a32c (canonical contract format, implemented), DEC-79b62f (Foundation gate)
