---
uid: DEC-e48fde
title: "Records keep their own identity; admission makes every check; a final result is never recalculated"
description: "The owner's rulings of 2026-12-07 as eight Foundation principles: every source record keeps its own identity; admission settles the legal entity, the fiscal calendar and every check; a canonical evaluation run writes all or none; a total is complete or withheld; a derived canonical contract version pins exact inputs; a final result is never recalculated; every result states up to when it knows each source; a tenant declaration is never overwritten. Amends 21 earlier records. With FND-ERR-019."
status: in_progress
date: 2026-12-07T06:45:00.000Z
project: bc-docs
domain: contracts
subdomain: foundation
focus: record identity, admission checks, derived pins and final results
amends: DEC-69b802, DEC-c7762c, DEC-afedb9, DEC-b53011, DEC-49ea38, DEC-5b01b8, DEC-fea2a6, DEC-a57eb8, DEC-7a8cbc, DEC-bacbf5, DEC-c05551, DEC-ffbc24, DEC-ea4523, DEC-d7e7a0, DEC-3d5070, DEC-6e951e, DEC-47c3fb, DEC-9c0da7, DEC-5ea578, DEC-c4c742, DEC-83fda0
related_adrs: [DEC-79b62f, DEC-c48b0f, DEC-485cd0, DEC-97bb94, DEC-b30e9b]
---

# Records keep their own identity; admission makes every check; a final result is never recalculated

> **Amendment (decided 2026-12-07).** DEC-e98827 amends this record at these points. (a) Decision 4, second bullet: a usable Canonical Object stands under the pinned canonical contract version that the proof of the metric names, and its Source-Canonical Contract Map version is active and proven. (b) Decision 7, first bullet: the cut-off states one source time for each source whose source records the evaluation can include. (c) Decision 7, third bullet, and R14: "each source" becomes each source that can feed the total. (d) R11: a stopped run withholds only a total for which the run can write a Canonical Object, and an uncovered part only a total that can include its events. An added cause: the Canonical Objects that the metric reads do not account for an observation or input row on which the total can depend. (e) Decision 2, second bullet, and R3: the business date selects the three versions. The business date is the date that the admission contract declares for the record kind, and the posting date for an accounting posting. (f) R2: the earlier Canonical Object that a newer one names is the row directly before it in the order of cut-off, then of evaluation. DEC-e98827 was decided on 2026-12-07 (desk request 859) and its amendment applies. The Foundation text was updated in the same landing (FND-ERR-020, closed). The rest of this record stands.

> **Amendment (decided 2026-12-09, grant 872).** DEC-3b5831 amends this record at Decision 2, first and second bullets, R3 and item (e) of the amendment by DEC-e98827: the time zone of the legal entity is a fourth dated tenant fact, and a known instant in the declared business-date field takes its date from it, with a move or zone change starting at midnight in the earlier zone. R4: a time-zone correction admits affected records again from their saved originals. Decision 6: a recorded mistake can be in one of four tenant facts. FND-ERR-022 (closed) holds the Foundation texts.
>
> DEC-3b5831 Amendment 1 (2026-12-10, grant 901): a source company's move between legal entities is the source's fact. Admission resolves each source record's legal entity through the declared binding of the source company that the record carries. The record's instant selects that binding (DEC-3b5831, decision 4). The midnight rule applies to a legal entity's change of time zone only.

> **Amendment 1 (2026-12-23).** The section "Amendment 1" after the rules adds R18, the rule line for RL-108.

*Recorded in DevHub as D718 by the Chief (unit SES-b8164e), 2026-12-07, status decided. Draft: barecount-devhub commit `463e9fe76383a6e03fd7040fb854b93a4c32a2e9`, folder `artifacts/chief/foundation-amend-2026-12-07` (ADR-DRAFT.md, sha256 `01b8d890cffa903b3e70ceaa4cf43440e9d584443e2382c7595a11c6f4277cd7`), accepted by the auditor on thread gen-d87a8d, reply 01.*

**Decided.** The owner decided this record, as written below, in his own grant on the bc-exchange desk: desk request 858, grant id `2026-12-07T06-44-14-425Z-37d3f727`, text sha256 `37d3f72756825882e523c614a59a2e73edcd0ef2d862d8efd4f86a55cf820ded`, at bc-docs main `c67de94320a87e1a728787dd604af3bdbae553ad`. The same grant approves the new Foundation text in FOUNDATION-EDITS.md (sha256 `190a810d44dbc0e61523b189d523cbb0c108f39723bb5cae1907bb14e4d97aa7`) for the five chapters it names, approves the erratum FND-ERR-019 and its closing in the same landing, and amends the earlier decision records listed below at the points listed.

## Context

The owner ruled on 2026-12-07, in chat. No ruling is a desk record yet. RULINGS-PLACED.md holds the words of the owner, one row per ruling, with the task.

The owner then drew a line: "these are operation rules -- they were not supposed to be part of 'Foundation'", and "Yes, split it" (TSK-8b905e). This record therefore decides only what must always be true, for every tenant and every source. Foundation today says otherwise on these points, or is silent. FND-ERR-019 lists the statements.

**The operating rules are a separate, later decision.** Some cover closing days and times, the starting fiscal year and opening balances. Others cover moves, changes of system, source companies left out and checks for deleted records. The operating rules go through the Rules workspace in DevHub, with the owner, after Foundation.

An owner ruling binds builders once the ruling stands in Foundation, a decided ADR or an adopted erratum (The Authority Model, "Override and conflict handling"). Until then the text in force governs.

## Decision

1. **Every source record keeps its own identity.**
   - A source record is one record of one Connection and source object type, under the key by which the source tells its records apart. Where that key has a governed key domain, the key domain is part of the key. The source table or API endpoint is provenance, not identity. A new version of a contract of any kind leaves this identity unchanged.
   - Two source records with the same business number both count. Source records combine only where the pinned canonical contract version declares the combination, in concept terms.
   - Admission records the source time of each observation. The source time is the time of the source state that the observation shows. Where the reading proves no such time, the source time is the observation time.
   - Admission records the order of the observations of one source record. The order follows the source time, then the order of the admission acts. A canonical evaluation run reads only the latest eligible observation. An older observation that arrives late never counts beside a newer observation.
2. **Admission settles the legal entity, the fiscal calendar and every check on a source record.**
   - Admission uses three tenant facts: the legal-entity binding, the currency of the legal entity and the fiscal calendar assignment. Each fact has its own recorded versions, and each version applies from a stated date. A correction is a new version that names the version it corrects. No act overwrites an earlier version.
   - The posting date selects the three versions, never the observation time. The Source Object names the versions that admission used. The canonical evaluation run selects none of the three.
   - Admission refuses a source record that fails a check, and records the reason. No later boundary judges, filters or drops an admitted source record.
   - Each observation contract version and canonical contract version pins the exact value set that it uses, master values included. The activation compares the two pinned sets and judges no source record.
   - The setup of an admission act consists of the pinned contract versions of each kind, the recorded facts of the tenant that the act reads, and the admission software. After a correction of the setup, the platform admits each affected source record again from its preserved payload. The new admission is a distinct act, not a replay. The new Source Object keeps the observation time and the source time of the preserved payload.
3. **A canonical evaluation run writes all of its Canonical Objects or none.** A fault is an error in a declaration or a failure in the system that prevents a run from finishing. A run that meets a fault stops and records the fault.
4. **A total is complete, or metric evaluation withholds the total.**
   - A total covers every value of a metric for one period and one legal entity. To withhold a total is to report none of these values. A refused source record withholds the total of each period and legal entity to which the source record can belong. The total stays withheld until the source record has a usable Canonical Object. The same holds for a source record that the platform must admit again.
   - A usable Canonical Object comes from the refused or affected observation, or from a later observation of the same source record. After a correction of the setup, the Canonical Object comes from an admission under the corrected setup. The Canonical Object stands under the exact versions that the proof of the metric names.
   - A Source-Canonical Contract Map version takes over in one recorded act. At that act, each source record in scope has a usable Canonical Object under the new version, or metric evaluation withholds its totals.
5. **A derived canonical contract version pins the exact canonical contract versions and fields that it reads.** Only a new version takes a corrected input. The corrected input version, the derived versions and the proven metric contract versions become active as one set.
6. **A result is open, then final. The platform never recalculates a final result.**
   - Only a recorded mistake leads to a corrected result. A recorded mistake is a recorded error in a contract of any kind, in the software or in one of the three tenant facts of decision 2. The corrected result is a new Metric Snapshot that names the earlier Metric Snapshot. The earlier Metric Snapshot stays unchanged. The corrected result uses the cut-off of the result that it corrects, so no later source change enters the corrected result.
   - When a later source change touches a final result, the platform records a remark. The remark changes no value.
   - A quarter or a year is a period of its own, with its own result.
7. **Every result states up to when the result knows each source.**
   - A result names its cut-off and the readings on which the result rests. The cut-off states one source time for each source. A result claims no more than those readings prove.
   - A complete reading proves the state of the source, for the declared scope, at one source time. The state consists of each source record in scope that the source holds at that source time, with its values. A snapshot proves the state at its own source time, and no earlier change. A capture of changes proves each creation, change and exit after a proved state. The proved state and the captured changes together prove a later state. The begin and the end of a reading prove no source state.
   - A closing evaluation requires a complete reading of each source. The source time of each reading is after the last day of the period that the source covers. That source time is also no earlier than the tenant declaration allows. The cut-off states exactly these source times. Without a complete reading of each source, the result stays open.
   - A source record exits when the source record leaves the declared scope or when the source no longer holds the source record. Only an observation proves an exit. A failed or partial reading never proves that the source no longer holds a source record.
8. **The platform records each tenant declaration and never overwrites one.** Each act that uses a tenant declaration names the exact version.
   - A tenant declaration selects no contract of any kind, changes no meaning and alters no final result.
   - A tenant declaration may limit which source records and which days are in the declared scope. Each result that loses source records or days by such a limit names the tenant declaration.
   - A starting position accounts for every event of the source companies that it names before a stated start day. The starting position consists of admitted source records, and the tenant confirms the starting position. A confirmed starting position stands as a final result does.

**Not in the owner's words:** FOUNDATION-EDITS.md lists the means that the drafter chose, with the reason for each.

## Rules

- **R1.** Each source record gives its own Canonical Object, unless the pinned canonical contract version declares a combination in concept terms.
- **R2.** A Canonical Object replaces only an earlier Canonical Object of the same source record, declared combination or derived canonical grain. The newer Canonical Object names the earlier Canonical Object and changes nothing in it. A canonical evaluation run reads only the latest eligible observation of each source record.
- **R3.** Where the admission contract requires a legal entity, admission records the legal entity, its currency, its fiscal calendar and the versions used. The posting date selects the versions. Admission refuses a source record for which no legal-entity binding, no currency or no fiscal calendar assignment applies.
- **R4.** A changed legal-entity binding, currency, fiscal calendar assignment or contract version of any kind never applies to a kept Source Object. The change reaches a source record only when the platform admits the source record again from its preserved payload.
- **R5.** Admission makes every check on a source record and records each refusal. Admission reads no canonical contract.
- **R6.** Canonical evaluation never judges, filters or drops an admitted source record.
- **R7.** A canonical evaluation run commits all of its Canonical Objects with their Evidence and Lineage, or none. A stopped run records its fault.
- **R8.** The platform refuses an activation that would let an observation contract version feed a value that the canonical contract version does not allow. The comparison uses two pinned sets, master values included.
- **R9.** A derived canonical contract version pins the canonical contract version and the fields of each input.
- **R10.** A corrected input version, the derived versions that adopt the corrected input and the proven metric contract versions become active as one set.
- **R11.** Metric evaluation withholds a total that is incomplete. The cause is a stopped run, a refused source record, a source record to admit again, or an uncovered part of the period.
- **R12.** A Source-Canonical Contract Map version becomes active only on one condition. Each source record in scope has a usable Canonical Object under that version, or metric evaluation withholds its totals.
- **R13.** A Metric Snapshot replaces a final result only as a corrected result that names a recorded mistake.
- **R14.** A closing evaluation completes only with a total that is not withheld and a complete reading of each source. The cut-off states the source time that each complete reading proves. No source time is earlier than the tenant declaration allows.
- **R15.** A tenant declaration is insert-only. An act that uses a tenant declaration names the exact version.
- **R16.** Where a legal entity needs a starting position, the tenant confirms the starting position first. Until then, a state on or after the start day has no value.
- **R17.** Admission records an exit only from a successful observation that proves the exit.

## Amendment 1 (2026-12-23): the rule line for RL-108

The owner approved this line on 2026-12-23 (grant `2026-12-23T04-27-16-078Z-35dd01b8`, item 13; barecount-devhub `artifacts/chief/owner-decisions-2026-12-23.md`, item 14, commit `05ed263d655fb61c024ecfd1b020f8d7a1a9609f`). It adds no decision: it applies R9 and R10 along the derived graph. The platform rulebook holds the rule's own words.

- **R18 (RL-108, RUL-698341).** A correction of a canonical contract reaches each derived canonical contract that reads the corrected canonical contract, directly or through others. Each such derived canonical contract takes a new version that pins the corrected input (R9). The past periods are evaluated again under those versions, in the order of the derived graph, as a new recorded act. A final result keeps its cut-off. The corrected version, the new derived versions and the proven metric contract versions that pin them become active together (R10), and until then the earlier versions serve.

## Conflicts found, and the smallest amendment for each

| # | Conflict | Resolution |
|---|---|---|
| 1 | **Invariant III against "admit again".** Two Source Objects of one source record exist, and only one Source Object may count. | The older Source Object stays unchanged and addressable. Selection follows the recorded order. Edits B-8, B-12, B-17. |
| 2 | **Invariant V against "admit again".** | The new admission is a distinct act from the preserved payload, with its own proof, never used for audit. Edits I-6, B-31. |
| 3 | **An admission contract may not declare canonical interpretation.** | No conflict. The legal-entity binding is a tenant record. The admission contract declares only whether the record kind requires a legal entity, and where the source holds the source company and the posted state. Edits G-2, G-24. |
| 4 | **Invariant VI: Evidence is no operational input,** yet a metric run reads a standing refusal. | The text names one bounded use: metric evaluation withholds a total. The use never changes a value. Edits I-7, O-7. |
| 5 | **Exact pins against the cascade of DEC-69b802, "one active version" and "one answer per key".** | The cascade becomes a chain of new versions that become active as one set. A read stays within the pinned versions. Edits I-5, B-13, G-10, G-14, G-19, G-25. |
| 6 | **"Evaluated again from the kept Source Objects" against a code change.** A kept Source Object keeps its old translation. | The platform first admits the source records again. Edits G-27, G-37. |
| 7 | **A backdated legal-entity binding** (review finding C3). | The backdated binding changes no admitted source record. The binding acts only when the platform admits a source record again. Edits B-6, G-24. |
| 8 | **"A snapshot is never replaced" (Object Model) against "the one snapshot that no other snapshot replaces" (Contract Grammar).** | To replace is a reference on the newer Metric Snapshot. The reference decides only which Metric Snapshot a read returns. Edits O-9, O-10, G-38, S-2, B-26, B-27. |
| 9 | **A final result against newer rows.** | Rows that stood at the cut-off stay readable. Rows stand in order of cut-off, then of evaluation. Edits B-28, B-14, B-19, G-19. |
| 10 | **The Governed Selection has no query under an earlier knowledge time.** | One bounded case: the named cut-off. Edits S-1, S-3. |
| 11 | **`source_filter` is the only source slice.** | One general exception: a recorded tenant declaration. Edits G-24, G-40, G-41. |
| 12 | **A state is derived from every event up to P,** but the declared scope can begin after events that still affect a state. | The starting position accounts for the earlier events. Edit S-4. |
| 13 | **Invariant VI against a deletion.** A short answer of the source could be taken as proof of a deletion. | Admission records an exit only from an observation that proves the exit. Edits B-30, B-10. |
| 14 | **"Final" against what a reading proves.** A source can change while a reading runs. The begin and the end of the reading therefore prove no source state. | A complete reading proves one source state, at one source time. The cut-off of a closing evaluation is that source time. Without this proof, the result stays open. Edits B-8, B-26, B-27, B-28, B-30. |

## What changes in each ADR

| ADR | Exact point | Change |
|---|---|---|
| DEC-69b802 | Decision 2; Decision 5; R1, R4, R7, R8; the relation row on DEC-5f11f8 | A derived version pins its inputs by canonical contract version and field, no longer by entity and concept version only. Past periods use the pinned versions. R6 (acyclic graph) stays. |
| DEC-c7762c | Addition 2 | Admission applies the code map. The canonical boundary no longer does. After a code change, the platform admits the source records in scope again. |
| DEC-c7762c | Addition 3 and the owner's ruling Q1 it carries | Admission refuses the source record with an untranslated code. The whole canonical evaluation run is no longer refused. "Whole or absent" is kept by R7 and, for refused source records, by R11. |
| DEC-c7762c | Addition 3, values from a master | "The active rows of its master" becomes the exact master value set that each contract version pins. |
| DEC-c7762c | Addition 7 | The source record's identity is the counting key. A canonical grain value may repeat. |
| DEC-afedb9 | Q3 points 3, 4 and 5 (R4, R5, R6) | One answer per source record or declared combination, within the pinned canonical contract version and map version. A third reason for a new version. Past periods of a derived entity come from the pinned inputs. |
| DEC-afedb9 | Q4 point 9 (R9); read with points 11 to 13 (R11, R12) | A corrected version becomes active with its derived successors as one set. The limit of one active version and one version that hands over stays. |
| DEC-b53011 | Point 1; R5 | The canonical grain alone no longer composes N Source Objects. Only a declared combination composes several Source Objects. |
| DEC-b53011 | Point 4 | "Who stamps the legal entity" has an answer: admission. The derivation leaves the canonical contract. |
| DEC-b53011 | Point 6 | Identity within one Connection is settled. Two source types for one legal entity at one time stays open. |
| DEC-49ea38 | Decision 3, item 5; R1 | `assert_equal` still stops the evaluation. The disagreement is now a fault in the declaration and stops the whole run. |
| DEC-5b01b8 | Decision 2; R2 | The legal-entity key form leaves the canonical contract version. |
| DEC-5b01b8 | Decision 5; R5 | The allowed-value check moves from canonical evaluation to the activation. The check still reads pinned versions, never the registry. Each observation contract version also pins the exact master value set that it may produce. |
| DEC-fea2a6 | Decision 7; R5 | "Per business identity and period" becomes per source record, declared combination or derived canonical grain, within the pinned canonical contract version and map version. |
| DEC-a57eb8 | Decision 1 | The identity is the source's own record key. The Odoo example `company_id + name` is withdrawn: two invoices can share it. |
| DEC-a57eb8 | Decision 2 | The canonical evaluation run uses the fiscal calendar that admission recorded. |
| DEC-a57eb8 | Decision 3 | Identity no longer serves to deduplicate. Repeated observations are told apart by the recorded replacement. The deferral of the same record in two sources stands. |
| DEC-7a8cbc | Decision 2 | The Connection and the raw source key stay in the identity. The id and version of the source contract leave the identity. The source object type and the governed key domain enter the identity. The source table or API endpoint stays provenance. A successor version of a contract of any kind therefore keeps the identity. Two Connections stay two groups. |
| DEC-7a8cbc | Decision 4; realization (c) | Admission resolves the legal-entity binding, by posting date. Canonical resolution no longer resolves the legal-entity binding by `observed_at`. |
| DEC-bacbf5, DEC-c05551 | The place and the as-of date | Realization moves to admission, and the as-of date is the posting date. The governed key domain, insert-only revisions, exactly one applicable version and connection locks stay. The rule that versions reading one key space declare the same domain is now also used for the identity of a source record. |
| DEC-bacbf5 | "No back-dating" past any evaluated observation | A legal-entity binding version may start in the past. The platform then admits the affected source records again. Metric evaluation withholds their totals until each source record has a usable Canonical Object. A correcting version names the version that it replaces. |
| DEC-ffbc24 | Section 2 | Admission sets the legal entity ID, and the Canonical Object carries the legal entity ID. The canonical engine no longer sets the legal entity ID. |
| DEC-ea4523, DEC-d7e7a0 | The choice of fiscal calendar | The choice moves from the canonical resolver to admission. Refusal without a fiscal calendar, and no `'*'` default, stay. |
| DEC-3d5070 | Decision 9, third bullet; Decision 11; R2 (R1 is unchanged: the recorded fiscal calendar is admitted data that names a frozen master) | Admission selects the fiscal calendar. A remaining tie is a fault in the declaration. A derived canonical contract version pins its inputs. |
| DEC-6e951e | D2 | The functional-currency check moves to admission. The version in force on the posting date still applies, as D2 says. A wrong currency is a recorded mistake. |
| DEC-afedb9 | Q3 points 3 and 5 (R4, R6), for Metric Snapshots | Past Canonical Objects are still evaluated again. A final result gets a corrected result only where a recorded mistake made the final result wrong. A newer concept version alone corrects no final result. |
| DEC-fea2a6 | Decision 7, metric read; R5 | The read stays. The text now states what may replace a Metric Snapshot. While the result is open, a later Metric Snapshot may replace it. Once the result is final, only a corrected result may replace it. Decision 6 stays: a derived metric keeps its pinned input version. |
| DEC-9c0da7 | Point 4 (as amended by DEC-01bd6b) | A later evaluation replaces the earlier evaluation on read only while the result is open, or as a corrected result. |
| DEC-9c0da7 | Point 7 | Unchanged in substance. Point 7 says when a period is ready to read, per tenant. A final result is a separate, later fact. |
| DEC-5ea578 | Decisions 3 and 7 | "Reads resolve the latest run", and late arrivals that give a new version, hold only for open results. |
| DEC-c4c742 | Lock 2 (knowledge time) | A closing evaluation takes its cut-off as its knowledge time. A later evaluation at the same cut-off does the same. |
| DEC-83fda0 | Mechanism: balance as of P is the sum of postings less clearings up to P | Where a starting position stands, the sum starts from the starting position. Earlier postings count only through the starting position. |
| DEC-47c3fb | Decision 2; R3 | "Legal-entity derivation inputs" leave the source mapping. |

**Place only, no amendment:** DEC-b30e9b lists the input-side refusals RL-12 (RUL-a89634), RL-13 (RUL-40d601) and RL-14 (RUL-7f4741). The three refusals stay input-side refusals, at a new place.

**Read, no change:** DEC-4aa1ff (D10 plans insert-only revisions that hold the functional currency), DEC-36913d (a yearly opening balance that SAP reports itself fits a starting position), DEC-20eefe, DEC-48d222, DEC-97bb94 (superseded), DEC-6fd09d, DEC-3fe389, DEC-485cd0.

**Missing record:** bc-core cites DEC-ba46be for the local currency check. No ADR file of that id exists in bc-docs at `c67de943`. That gap must be settled before the check moves.

## Foundation gate (DEC-79b62f)

1. **Why this location.** Location A holds the checks, the legal entity, the fiscal calendar and what a reading proves. These are facts about an observation, and the admission boundary accepts or refuses an observation. Location B holds identity, combination and derived pins. A canonical contract declares all three. The rules on open, final and corrected results stand at the metric evaluation boundary. Only that boundary makes a result.
2. **Why not an upper layer.** Nothing is above A. The source cannot supply the tenant's own legal entity ID. For B, an observation contract cannot declare a combination. An observation contract sees one source only, and a combination is over concepts.
3. **Why not a lower layer.** A fix in the resolver or the read model (D to F) would compensate for a missing declaration. Today the resolver groups by number, selects the legal-entity binding and refuses source records. Each act is meaning or admission work done too late. The working code for the legal-entity binding, the fiscal calendar and the translation moves to admission. The change bypasses no working code.
4. **Design act or execution act (DEC-c48b0f).** Design act. The declarations are missing or wrong: the record key, the combination, the required legal entity, the derived pins. The bc-core and bc-db changes are execution acts and come later, each under its own approval.

**Invariants.** This record adds no invariant and changes the meaning of none. I, V and VI gain explanatory sentences. II stays: admission never reads a canonical contract. Exact pins and recorded replacement make IV stricter.

## Boundary of this record

This record approves no schema, no code, no act on a contract of any kind and no live run. The operating rules are a separate, later decision (RULINGS-PLACED.md).

**Three cases stay open.** Neither Foundation nor a ruling answers these cases:
- a tenant total evaluated directly across legal entities with different closing days;
- a balance for a date inside a period;
- duplicate Connections to one installation: the records of that installation count twice.

This record also does not decide:
- whether two source types may feed one entity for one legal entity at the same time;
- a change of accounting system while the old source still answers;
- the schema key that holds a declared combination;
- the scope and size of one canonical evaluation run.

*Status reconciled 2026-12-24 (DEC-623f8f Amendment 1): in_progress. RL-10 (RUL-f79cea), RL-27 (RUL-99bb59), RL-51 (RUL-1eb779), RL-107 (RUL-0d1d04), RL-134 (RUL-3ba872) and RL-140 (RUL-104ee3) read enforced. RL-12, RL-108, RL-133 (RUL-f0334c) and RL-138 (RUL-630e49) read partly enforced. TSK-289246 carries the admission currency requirement. Read at bc-core f754bf41 and bc-db 337f5de8, with the migration ledger and the rulebook read on 2026-12-24.*
