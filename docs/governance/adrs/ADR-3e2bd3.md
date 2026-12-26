---
uid: DEC-3e2bd3
title: "The allowed tenant override: a closed, declared list per contract kind, kept as insert-only versions in typed columns"
description: "Defines the tenant override shape that DEC-3d5070 Decision 10 and RL-48 wait for."
status: proposed
date: 2026-12-26T03:27:16.597Z
project: bc-docs
domain: contracts
subdomain: contracts/scoping
focus: allowed tenant override shape
---

# The allowed tenant override: a closed, declared list per contract kind, kept as insert-only versions in typed columns

## Context

*Proposed 2026-12-26 (DEC-3e2bd3, D728). Not decided.* Some points wait for the owner. There the Decision holds under the recommended answer and names the question (Q1 to Q11). A reference such as [EXT:42] gives a file key and a line. The keys are under Sources.

Rules named here: RL-03 (RUL-133ad6), RL-09 (RUL-5158b7), RL-38 (RUL-baf887), RL-48 (RUL-2742d4), RL-110 (RUL-b88e53), RL-123 (RUL-25d33f).

**The pause.** This record answers DEC-3d5070 Decision 10, first bullet. The request named it "item 4". That is the owner's auditor-round item, which the bullet quotes [RUN:59].

**What was decided first.** The platform defines and the tenant tunes [D053:24-28]. Every field of a master schema is `fixed`, `overridable` or `extensible` [GOV:51-59]. The platform holds the contract of every kind, and the tenant holds only the difference [PLAT:20-24]. The operating model chapter bounds this [EXT:42-45]. The set of claims is closed, platform content is preserved and no new logic enters. Each extension is recorded against one contract version.

**What paused it.** On 2026-11-30 the owner forbade tenant overrides until a decision record defines an allowed shape [RUN:59]. RL-48 carries the pause. Migration 0105 refuses any non-empty `override_json` [M105:55-56]. On 2026-12-26 the owner confirmed that a tenant should be able to override a pre-allowed portion of any contract [OWN:13-18]. Overrides are paused, not abolished.

**What exists today** (bc-core `225a0bfd`, bc-db `1ac0df1f`).

- `tenant.contract_binding` may name a Source-Canonical Contract Map version and nothing else [M210:20-21]. It keeps `override_json`, held empty.
- No bc-core service reads `override_json`. The column is declared [CB:29], and two master schemas mention it [MS-MET:108] [MS-INT:47-49]. The loaders return an empty list of tenant fields [PROV:208, 316].
- The master schemas for admission, metric and intervention contracts mark overridable or extensible fields. The one for source contracts marks extensible fields. Those for observation and canonical contracts mark everything fixed [MS-OBS:74, 148] [MS-CAN:5].
- The `metric-v1` master schema describes the legacy metric contract, which is frozen [SWEEP:30].
- The metric contract version in use refuses a threshold value on every row that realizes a directory definition [M086:340-346].
- bc-core states that thresholds belong to the tenant and that the platform holds none [PROJ:92-93].
- So no master schema in force declares an overridable claim for the metric contract in use.

**Conflicts between the records.** Each is answered in the Decision or asked as a question.

| # | Conflict | Where |
|---|---|---|
| C1 | "Any contract" (owner) against "none" for the canonical contract | [OWN:14] / [EXT:68] [GOV:73] |
| C2 | The observation contract has a tenant mapping surface, against "fixed only" | [EXT:62] / [GOV:75] [MS-OBS:74] |
| C3 | Metric thresholds: a platform default that a tenant replaces, against bands that are the tenant's own records | [D053:26, 31] [GOV:63] / [REV:1415] [PROJ:92-93] |
| C4 | Metric direction: overridable, against declared by the definition version | [D053:33] / [REV:1415] |
| C5 | Admission rules: a tenant may relax them, against never relax and report only | [D053:37] [GOV:66, 70] / [EXT:133] [RES:31] |
| C6 | Intervention contract: the chapter and the master schema open different attributes (Q5) | [EXT:195] / [MS-INT:18-62] |
| C7 | Home of the record: tenant database, against `tenant.contract_binding` in the platform database | [EXT:46, 224] / [TDB:104] [BIND:43] |
| C8 | A tenant moves to a new contract version with no consent step, but an extension never advances silently | [GRAM:381] / [EXT:223] |
| C9 | "A tenant selects a map, and nothing more", against any override | RL-48, [RUN:58], [GRAM:407] / [OWN:17] |
| C10 | A tenant may record its own account classification, but migration 0162 refuses any value unlike the platform default | [GL:37] [SREG:115] / [M162:6, 18] |
| C11 | Header tags: the source, admission, metric and intervention master schemas let a tenant add them, against "Tenant customization does not modify header fields" | [MS-TAG] / [GRAM:111] |
| C12 | Source drift check: a tenant may move it from strict to warn, against a closed list that has only custom fields for a source contract | [GOV:57, 66] / [EXT:110-113] |

## Decision

### D1. What a tenant override is

A tenant override is a tenant's value for a claim that the platform has declared open. It is also a tenant's addition to a list that the platform has declared open. Anything not declared open is closed. The master schema of the contract kind declares which claims may be open. The exact contract version declares the bounds of each open claim. Bounds are the type, unit, range or allowed codes, and order. No service reads an extensions record today, and the master schema notes that name one describe nothing built.

### D2. The closed list for each surface

| Surface | Open to the tenant | Bounds | Question |
|---|---|---|---|
| Source Catalog extension (a catalog record, not a contract) | Custom tables and custom fields seen in the tenant's own source | Names an existing source system version. Never repeats or changes a platform entry [EXT:86-92] | |
| Source contract | Declaration of a custom field, marked `z_extension`. The drift check is not open | The field is in the tenant's Source Catalog extension. Never replaces or renames a platform field [EXT:110-113] | Q10 |
| Admission contract | Additional field rules | Only rule types that the admission contract version declares. Report only. Never relaxes or removes a platform rule | Q4 |
| Observation contract | Nothing: the list is empty | | Q2 |
| Canonical contract | Nothing: the list is empty | | Q1 |
| Metric contract | The boundary values of the declared threshold bands | Bands, order, type and allowed range are the platform's. All bands are set together and do not overlap | Q3 |
| Intervention contract | The people assigned under each declared role | Only roles that the intervention contract version declares [TEN:138, 144] | Q5 |

An empty list is a declared list. It answers "any contract": every kind has a list, and only a new decision record adds a claim. The AI contract is provisional and its list is empty.

### D3. What is never open, for any kind

- The formula, inputs, filters, grain, unit, temporal gate and numeric profile of a metric contract.
- The direction of a metric. The definition version declares it [REV:1415]. This closes C4 and amends [D053:33].
- Every part of a canonical contract: its shape, business keys, resolution rules, semantic rules and signs.
- The Source-Canonical Contract Map and the source to concept wiring [D053:44-45]. A tenant still selects a map version through its registered source (RL-09).
- The trigger conditions, evaluation model and terminal states of an intervention contract [EXT:203-204].
- The header of a contract of any kind, tags included [GRAM:111]. The four master schemas stop marking header tags `extensible` (Q11).
- The classification of accounts. It decides which class a canonical value carries, so it is meaning. The refusal in migration 0162 stands.

### D4. An override is a version, and it is insert-only

Each override version names its tenant, its author, its time and its reason. It names one exact version of a source, admission, metric or intervention contract. A Source Catalog extension names one source system version instead. A change is a new override version that names the one it replaces. An end is also a new version. No row is updated or deleted (Invariant III).

A new override version acts forward only. It changes no Source Object, Metric Snapshot, Action Object or final result already recorded.

**A version is sealed.** An evaluation names a version, so the content of that version can never grow or change. The database enforces each of these:

- The version row and all its value rows are written in one database transaction.
- A value row is refused unless its version row is written in that same transaction.
- A value row carries the same tenant as its version row, held by a foreign key.
- At commit the version is checked as a whole. No row is missing, and every value is within the bounds of the exact contract version.
- After the commit no value row can be added, changed or removed.

**One head for each chain.** A chain holds the versions of one tenant for one contract version, or for one source system version. Each version has the next `version_seq` and names the current head, unless it is the first. The database refuses a repeated number and a second successor of the same version. Concurrent writes on one chain are serialized. The version in force is the highest `version_seq` when the act starts. A date does not decide it.

The later database design shows each of these refusals before any implementation is accepted.

### D5. An override never follows a new contract version by itself

The platform may move a tenant to a new version of a metric, admission, source or intervention contract. The move then uses the carry act of D8 (Q7). The carry act writes only when the new version declares the same claims and every value is in bounds.

Otherwise it writes nothing, and no override applies under the new version. The tenant is told which claim needs a new value. For a metric the value still shows, with no band. No action that depends on a band is raised until the tenant sets the bands again.

### D6. Every evaluation records the exact override version

The act takes the override version when it starts, as a declared run parameter. It reads no other override version after that [RUN:41-46]. Its Evidence names the contract version and the override version. If no override applied, the Evidence records an explicit "no override" marker, which differs from a missing value. An act is refused only when it can record neither the override version nor that marker. This is Invariant VI, and it carries out the "evidence impact" of [D053:49].

### D7. Meaning does not change

An override fills a declared parameter. It never adds a formula, rule type, band, role or trigger. The table checks each surface against Invariant I and states the risk.

| Surface | Could it change meaning? | What prevents it |
|---|---|---|
| Source Catalog extension, source contract field | Not by itself, as the field has no concept. It can change which records are admitted [RES:31] | The field reaches a concept only through platform wiring. Evidence names the override version |
| Admission rules | **Yes, if a rule could refuse.** Two tenants would then count different records under one metric | Report only. A tenant rule never refuses, holds or changes a record |
| Observation mapping | **Yes.** It chooses which source field becomes a concept's value | The list is empty |
| Metric thresholds | Not the value [RES:38]. But "good" differs between tenants | Bands and direction are the platform's. Evidence names the override version. Bands are never compared between tenants |
| Assigned people | No. They decide who acts, not what the metric says | Roles are the platform's |

### D8. Who may write, and what is refused

There are three write paths, and the database accepts no other.

- **The tenant write.** The tenant's administrator writes a new version or an end [D053:47].
- **The carry act.** Only the recorded act that moves a tenant to a new contract version may call it. It accepts no value. It copies the values of the previous head unchanged into the new contract version. It records the platform actor, the move and the version it copied. It writes nothing when that head is an end.
- **The platform end.** A named platform authority may end an override as its own recorded act (Q6). It accepts a reason and no value. It writes only an end version on the current head, with no value rows. It records the platform actor, the reason and the time. The database refuses any value row under it.

The platform never writes a value of its own in the tenant's name.

The write is refused, and nothing is stored, in each of these cases:

- The claim is not on the closed list, or the value is out of its declared bounds.
- The contract version does not exist or is superseded.
- The override would relax, remove or replace platform content.
- The writer is none of the three write paths, or a path does more than it is allowed above.

The refusal names the claim, the value, the bound and what to do. The database refuses as well as the service, so no writer can go around it.

### D9. Where it lives: typed columns, not `override_json`

DEC-1918d0 bars JSONB for queryable data and requires foreign keys [DB:59-61]. One shared table could not carry a foreign key to each kind of contract version. So each surface has its own pair of tables, a version table and a value table. They sit in schema `tenant` of the platform database (Q8).

| Table (design level) | Its own columns |
|---|---|
| Common to every version table | `<table>_id`, `tenant_id`, `version_seq`, `replaces_<table>_id`, `carried_from_<table>_id`, `ended_flag`, `reason_text`, `recorded_by_issuer_text`, `recorded_by_subject_text`, `recorded_at` |
| `source_catalog_extension_version` and `_field` | `source_version_id`, `table_code`, `field_code`, `data_type_code`, `nullable_flag` |
| `source_field_override_version` and `_field` | the source contract version key, `source_catalog_extension_version_field_id` |
| `admission_rule_override_version` and `_rule` | the admission contract version key, `field_code`, `rule_type_code`, one typed column per declared parameter |
| `metric_threshold_override_version` and `_band` | `metric_contract_version_uid`, `band_code`, `lower_bound_value`, `upper_bound_value` |
| `intervention_assignee_override_version` and `_assignee` | the intervention contract version key, `role_code`, `assignee_issuer_text`, `assignee_subject_text` |

The version in force follows D4, not a date. No end date is stored on an earlier row, because writing it later would be an update. Map selections order by date [M224:14-15], and these chains order by number instead. A person is named by issuer and subject, never by name or address [M224:26-27]. `tenant.contract_binding` keeps one meaning, the selection of a map version. This amends point 3 of DEC-f7d4fc [BIND:43]. Bounds and full band sets are checked in the database against the exact contract version. Static column checks are not enough, so the database design says how those bounds are held. Exact names follow DEC-69f09e and are settled there.

### D10. How this replaces the refusal of migration 0105

One later bc-db change does it, under the owner's own database yes. It adds the tables, their bounds checks and their insert-only guards. It also removes `override_json` with its constraint, so no untyped place is left. Until that change is live, 0105 stays and every override is refused. This record alone opens nothing.

## Consequences

- **Records amended when this is decided:** DEC-0b3c08 (direction, relaxed rules, schedule) and DEC-ec9e89 (storage, the lists per kind). Also DEC-176a8e and DEC-771baf (`override_json`), DEC-f7d4fc (point 3) and DEC-3d5070 (Decision 10, first bullet).
- DEC-f02230 places a tenant's goal in an intervention override [SCH:56]. A numeric target now belongs with the metric thresholds, because the trigger is fixed.
- **RL-48 needs a new version.** Its words "and nothing more" and "every write" would contradict this record. Its first sentence, that no tenant record changes meaning, stays.
- **The Foundation needs a Foundation Erratum.** The grammar says that a contract binding is a tenant's only choice [GRAM:405-407]. The owner approves that text on its own.
- **The chapter needs edits** to the observation surface, the admission batch wording, the intervention list and the home of the record.
- **The master schemas need the declarations.** The metric contract in use declares no bands today. That design comes before any metric threshold override.
- **Foundation gate (DEC-79b62f).** Location B: each contract kind declares what is open. Not upper: a source cannot declare it. Not lower: a merge in code would hide the declaration. This is a design act.
- **Proof is not repeated for each tenant.** No open claim changes a metric value, so a metric is still proven once.

## Not in this decision

- The bc-db change, any bc-core or bc-portal change, and any rule or Foundation text.
- Schedules, retries, time windows and rate limits. They come only from the Reader and the Connection (RL-123), not from any contract. This replaces [D053:34-35].
- Tenant declarations, such as the legal entity of a source company. They are facts, not overrides [GRAM:409].
- Alerts, service levels and data classification (Q9).

## Owner questions

**Q1. The owner said "a certain portion of any contract". Does that include the canonical contract?**

- A. It has a list like every kind, and the list is empty.
- B. Some part of it opens.
- **Recommendation: A.** A canonical contract is where meaning is fixed, once, for everyone (Invariant I). B would give two tenants two meanings under one metric name.

**Q2. May a tenant map its own custom field to a business concept?**

- A. No. The tenant declares the field, and the platform authors the observation contract version that maps it.
- B. Yes, for concepts that the observation contract marks as open, as the chapter says.
- **Recommendation: A.** The mapping decides what a concept's value is. The cost is that the tenant waits for the platform. A Source-Canonical Contract Map never names a tenant (RL-09). So the scope of a mapping for one tenant's field needs its own design.

**Q3. Does the platform supply default threshold numbers?**

- A. No. The platform declares the bands and their allowed range, and the tenant sets all the numbers. With none set, the value shows without a band.
- B. Yes. The platform supplies numbers, and the tenant may replace them, perhaps all but "critical" [MS-MET:108].
- **Recommendation: A.** It matches the owner's ruling of 2026-11-25 that tenants set targets and bands as their own records [REV:1415].

**Q4. What may a tenant's own admission rule do?**

- A. Report only.
- B. Also quarantine a record.
- C. Also relax a platform rule or the age limit.
- **Recommendation: A.** The owner's ruling of 2026-12-02 already makes other field rules report only [RES:31]. B and C change which records a total contains. The age limit, open in the master schema [MS-ADM:154-158], would close for the same reason.

**Q5. What may a tenant set on an intervention contract?**

- A. Only the people assigned under each role.
- B. Also manual or automatic activation, closure policy, severity and due date.
- **Recommendation: A.** The chapter names severity and due date, and the master schema has neither. The schema opens activation mode and closure policy, and the chapter does not. No intervention contract version exists yet. Claims can be added when the action side is designed.

**Q6. Does an override need platform approval?**

- A. No. The tenant's administrator writes within bounds. The platform may only end it, through the platform end act of D8.
- B. The platform approves each one.
- C. The platform may also write values for a tenant.
- **Recommendation: A.** The bounds do the approving. C would blur who decided. [D053:47] lets the platform "override tenant overrides" and does not say how.

**Q7. A tenant moves to a new metric contract version. What happens to its override?**

- A. The recorded move carries it over if it still fits. If not, it lapses and the tenant is told.
- B. It always lapses.
- C. The move waits for the tenant.
- **Recommendation: A.** The carry act of D8 can only copy what the tenant wrote. B loses the tenant's settings at each correction. C breaks the rule that a move has no consent step [GRAM:381].
- Under A, a lapsed metric override leaves no band. Actions that depend on a band are held until the tenant sets bands again.

**Q8. Which database holds the overrides?**

- A. The platform database, schema `tenant`.
- B. The tenant's own database, as the chapter says.
- **Recommendation: A.** Only there can a foreign key tie the override to the exact contract version. The records hold settings and user identifiers, no business data.

**Q9. Older records also let a tenant change alerts, service levels and quality promises [D053:32, 36]. A tenant could also raise the data classification of a field [PII:72-74]. Do these open now?**

- A. No. Each needs its own later decision.
- B. Yes, include them.
- **Recommendation: A.** No master schema opens them to a tenant today, and the chapter does not list them. Raising a classification is the safest to add next, because it only makes protection stricter.

**Q10. May a tenant move a source contract drift check from strict to warn, as DEC-ec9e89 says [GOV:66]?**

- A. No. The drift check is closed.
- B. Yes, a tenant may set it to warn.
- **Recommendation: A.** Warn lets records with an undeclared shape be admitted, so two tenants could count different records. The source master schema marks no drift setting as open today.

**Q11. May a tenant add tags to a contract header?**

- A. No. Header tags are closed, and the four master schemas drop the mark.
- B. Yes, as added labels that no act reads.
- **Recommendation: A.** The Foundation grammar already says that the header is not changed by a tenant [GRAM:111]. Tags can steer classification, and no reader of a tenant tag exists.

## Sources

The files were read at bc-docs `6d7eb7ae`, bc-core `225a0bfd` and bc-db `1ac0df1f`. The rule texts were read from DevHub `/api/rules` on 2026-12-26. On the same day the live database showed active rows in `contract.contract_meta_schema` and no row in `contract.intervention_contract_version`.

| Key | File:line |
|---|---|
| D053 | docs/governance/adrs/ADR-0b3c08.md:24-49 |
| GOV | docs/governance/adrs/ADR-ec9e89.md:51-77 |
| MS-TAG | bc-core src/registry/meta-schemas/: `source-v2.schema.json`:144, `admission-v2.schema.json`:491, `intervention-v1.schema.json`:113, `metric-v1.schema.json`:163 |
| PLAT | docs/governance/adrs/ADR-176a8e.md:20-24 |
| RUN | docs/governance/adrs/ADR-3d5070.md:41-49, 58-60 |
| BIND | docs/governance/adrs/ADR-f7d4fc.md:37-48 |
| TDB | docs/governance/adrs/ADR-771baf.md:104 |
| SCH | docs/governance/adrs/ADR-f02230.md:56 |
| RES | docs/governance/adrs/ADR-b30e9b.md:31, 38 |
| SWEEP | docs/governance/adrs/ADR-e14211.md:29-30 |
| PII | docs/governance/adrs/ADR-490520.md:72-74 |
| GL | docs/governance/adrs/ADR-c46354.md:33-37 |
| DB | docs/governance/adrs/ADR-1918d0.md:59-68 |
| Naming | docs/governance/adrs/ADR-69f09e.md:48-68 |
| EXT | docs/operating-model/tenant-extensions-and-overrides.md:42-47, 57-68, 86-92, 110-113, 133, 195, 203-204, 223-224 |
| TEN | docs/operating-model/tenancy-and-binding.md:138, 144 |
| SREG | docs/onboarding/source-registration.md:115 |
| GRAM | docs/foundation/the-contract-grammar.md:111, 381, 405-409 |
| Invariants | docs/foundation/the-invariants.md:60 (I), 96 (III), 114 (IV), 161 (VI) |
| Foundation Erratum | `docs/governance/errata/FND-ERR-016.md`:26, 28-29 |
| MS-MET | bc-core src/registry/meta-schemas/metric-v1.schema.json:91-108 |
| MS-INT | bc-core src/registry/meta-schemas/intervention-v1.schema.json:18-62 |
| MS-OBS | bc-core src/registry/meta-schemas/observation-v1.schema.json:74, 148 |
| MS-CAN | bc-core src/registry/meta-schemas/canonical-v1.schema.json:5 |
| MS-ADM | bc-core src/registry/meta-schemas/admission-v2.schema.json:93-158 |
| CB | bc-core src/database/schema/tenant/contract-binding.ts:29 |
| PROV | bc-core src/schema-provisioner/schema-provisioner.repository.ts:208, 316 |
| PROJ | bc-core src/registry/mcf/mcf-realization-projection.service.ts:92-93 |
| M086 | bc-db migrations/0086_metric_contract_definition_reference.sql:340-346 |
| M105 | bc-db migrations/0105_tenant_contract_binding_override_refused.sql:55-56 |
| M162 | bc-db migrations/0162_tenant_account_classification_equals_default.sql:6, 18 |
| M210 | bc-db migrations/0210_tenant_binding_names_map_version_through_registered_source.sql:20-21, 33 |
| M224 | bc-db migrations/0224_map_version_held_and_value_change_notice.sql:14-15, 26-27 |
| OWN | barecount-devhub artifacts/chief/owner-decisions-2026-12-26.md:13-18, at commit `e35edce4115676525b8688092eff04ca47f9b928` |
| REV | barecount-devhub artifacts/operator-review/DECISIONS-workflow-review.md:1415 |
