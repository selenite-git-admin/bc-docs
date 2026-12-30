---
id: FND-AMD-004
title: "The contract grammar names the six states of a metric contract version"
status: closed
authority: authoritative
affected: docs/foundation/the-contract-grammar.md
opened: 2026-12-30
---

# FND-AMD-004: the contract grammar names the six metric states

*Filed by the Docs controller (unit SES-43db0b, task TSK-8773de). It closes in the landing that applies it.*

## What it is

DEC-6234ca sets six states for a metric contract version: `draft`, `review`, `approved`, `active`, `superseded` and `withdrawn`. The states `audit_pending` and `audit_blocked` are removed. bc-db migration `0270` is applied to the live platform database (ledger event 250, 2026-12-30). This amendment corrects two passages of `docs/foundation/the-contract-grammar.md` that described the removed states and their gates.

The edges in edit 2 are read in one file, bc-db `migrations/0270_column_cap_certification_simplify.sql` at `4badd63f`. Line 11 of its header states them, and the function `mcf.fn_mcv_state_transition_check` holds them (lines 1075 to 1082).

## Authority

**The design:** the owner's grant `2026-12-29T11-26-51-264Z-70789f37`, text sha256 `70789f375ed7657fa6ccf9bf3ddbf163ace68ad357d4876478950fe545fbca27` (request 1287).

**This text:** the owner's grant is the desk grant that names bc-docs pull request 425 and its head.

## The edits

1. **Section "The common header", paragraph on `governance.state`.**
   - Removed: "The metric contract family adds `audit_pending` and `audit_blocked`."
   - Added: "The metric contract family adds `withdrawn`."
2. **Section "MCF Metric Contract family", first paragraph.**
   - Removed: "The matrix includes the C6 invalidation cascade, the C7 reintake gate and the C8 activation gate."
   - Added: "Every edge goes forward, and `superseded` and `withdrawn` are final. The certification gate stands on the edge from `approved` to `active`."

## Not in this amendment

- The paragraph of edit 1 also lists `canonical_mapping_version` among five tables. That sentence belongs to the open question on the four retired kinds and stays as it is.
- The chapter still uses the words "Metric Certified", "certified metric" and "governed reintake". Those passages are a separate act.
