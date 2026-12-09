---
id: the-contract-grammar
order: 5
title: "The Contract Grammar"
status: drafting
authority: authoritative
depends_on: [the-invariants, the-object-model]
governing_sources:
  - Foundation F03 Contract Schemas (locked)
  - Foundation §2.2 (contract families)
  - Patent §1.3 (contract-governed execution)
governing_adrs:
  - DEC-0e3c64 (Observation Contract introduction)
  - DEC-136a23 (Reader Observation Schema, Canonical Mapping)
  - DEC-1edaaa (Observation Contract as first-class family)
  - DEC-29c324 (N:1 Metric Contract to Canonical Contract cardinality)
  - DEC-97bb94 (N:1 Source Object to Canonical Object cardinality)
  - DEC-d72560 (Business Field and Canonical Field split)
  - DEC-02f5a9 (Business Concept Registry — supersedes the BF/BO/CF vocabulary model)
  - DEC-6187a8 (Concept grounding of metric groups — the named grammar commitment of the Metric Directory Member family; the platform-version record of that change)
  - DEC-c7762c (Concept grounding of metric groups: the grounding additions — the second amendment of that commitment; the platform-version record of that change)
  - DEC-47c3fb (One universal canonical contract per entity, meaning only; one Source-Canonical Contract Map per source type; the platform-version record of FND-ERR-012 and FND-ERR-013)
  - DEC-5b01b8 (The Business Concept Registry is a dictionary for authoring only)
  - DEC-afedb9 (Corrections, history, one active version and proof)
  - DEC-b53011 (The canonical contract is the evaluation map in concept terms; the Source-Canonical Contract Map is wiring only)
  - DEC-49ea38 (Canonical resolution binds at canonical evaluation; metric formulas aggregate across Canonical Objects)
  - DEC-69b802 (Derived canonical contracts exist by design)
  - DEC-cb9d4f (Rulebook vocabulary: Source-Canonical Contract Map, Metric Directory and Metric Catalog, six contract kinds)
  - DEC-e48fde (Records keep their own identity; admission makes every check; a final result is never recalculated)
  - DEC-e98827 (Each legal entity depends only on its own sources; a metric is proven once; every business record has a legal entity; amends DEC-e48fde; FND-ERR-020)
errata_referenced:
  - FND-ERR-001
  - FND-ERR-002
  - FND-ERR-003
  - FND-ERR-004
  - FND-ERR-010
  - FND-ERR-011
  - FND-ERR-012
  - FND-ERR-013
  - FND-ERR-014
  - FND-ERR-015
  - FND-ERR-019
v2_sources:
  - system/foundation/contract-schemas/index.md
  - system/foundation/contract-schemas/common-header.md
  - system/foundation/contract-schemas/source-v1.md
  - system/foundation/contract-schemas/admission-v1.md
  - system/foundation/contract-schemas/observation-v1.md
  - system/foundation/contract-schemas/canonical-v1.md
  - system/foundation/contract-schemas/metric-v1.md
  - system/foundation/contract-schemas/intervention-v1.md
  - system/foundation/contract-schemas/business-object-v1.md
  - system/foundation/contract-schemas/business-field-v1.md
  - system/foundation/contract-schemas/canonical-field-v1.md
diagrams:
  - DG-binding-chain
word_target: 5000
---

# The Contract Grammar

## Scope

This chapter defines the fifteen grammar artifacts in the platform's contract-grammar taxonomy (extended from twelve by DEC-5a9dee, which admitted the MCF Metric Contract, the Business Concept Registry, and the Metric Directory Member under the authority-creation test — see FND-ERR-007). Four of them — the three vocabulary primitives and the Canonical Mapping supporting schema — are superseded by the Business Concept Registry (DEC-02f5a9); the Artifact classification and Vocabulary sections state which artifacts govern and which persist only as the physical taxonomy retained until the greenfield cutover. The chapter classifies each artifact, defines the common envelope and header used by contract-family instances, describes the family-specific body shape each active family declares, and states the versioning, immutability, binding, and lifecycle rules that apply across the grammar. It does not describe contract storage in the database (Data Model and Schema), API validation and publication workflows (API Surface), or the runtime behavior of Readers and evaluators that apply these artifacts (Sources and the Catalog through Chain Completeness and Verdict).

## Artifact classification

The platform grammar taxonomy comprises fifteen artifacts. The admission test is doctrine, not enumeration: **a family enters the taxonomy iff it creates authority** (DEC-c3e57f Decision 3; adopted as the taxonomy rule by DEC-5a9dee). Six contract families are active at runtime — Source, Admission, Observation, Canonical, Intervention, and the MCF Metric Contract; the legacy Metric Contract family is superseded and frozen (authoring door DEC-7bdd03; activation retired DEC-d9fa49; corpus empty since the M17 transition). One vocabulary family (the Business Concept Registry) and one governed intent/directory family (the Metric Directory Member) create authority alongside the contract families: authority over vocabulary and directory intent at authoring, never at run time. No evaluation, scheduled run or proof reads either (DEC-5b01b8; DEC-cb9d4f, RL-102). There are therefore six contract kinds: source, admission, observation, canonical, metric and intervention (DEC-cb9d4f); the Business Concept Registry, the Metric Directory and the Source-Canonical Contract Map are not contract kinds. One family is provisional (AI Contract) and one retired (Extraction Contract). The remaining four — one supporting schema (Canonical Mapping) and three primitives (Business Object, Business Field, Canonical Field) — are superseded by the Business Concept Registry (DEC-02f5a9) and remain only as the physical taxonomy retained until the greenfield cutover. Together they define the grammar referenced by publication, binding, and boundary evaluation.

Recorded exclusions under the admission test (DEC-5a9dee §6): the seed-metric reservoir informs authoring and never creates authority, so it stays outside the taxonomy; Reader flavors carry an operational draft→active gate but are Operating-Model runtime configuration — their admission, if ever, is its own considered act.

| Artifact | Classification | Status | Primary governing record | Active at runtime |
|---|---|---|---|---|
| Source Contract | Contract family | Active | Source family schema | Yes |
| Admission Contract | Contract family | Active | DEC-0e3c64 | Yes |
| Observation Contract | Contract family | Active | DEC-0e3c64, DEC-136a23, DEC-1edaaa | Yes |
| Canonical Contract | Contract family | Active | Canonical family schema | Yes |
| Metric Contract (legacy) | Contract family | Superseded / Frozen (DEC-7bdd03, DEC-d9fa49) | DEC-29c324 | No |
| MCF Metric Contract | Contract family | Active | DEC-c3e57f, DEC-c48b0f, DEC-(platform-version record) | Yes |
| Business Concept Registry | Vocabulary family | Active | DEC-02f5a9, DEC-149ab2 | No (authoring only; no evaluation reads it, DEC-5b01b8) |
| Metric Directory Member | Intent/directory family | Active | DEC-b5c7ff, DEC-5842d4 | No (reference only: read at authoring and realization, never at run time; DEC-cb9d4f, RL-102) |
| Intervention Contract | Contract family | Active | Intervention family schema | Yes |
| Canonical Mapping | Supporting schema | Superseded (DEC-02f5a9) | DEC-136a23 | Yes |
| Business Object | Primitive | Superseded (DEC-02f5a9) | Primitive specification | No |
| Business Field | Primitive | Superseded (DEC-02f5a9) | Primitive specification | No |
| Canonical Field | Primitive | Superseded (DEC-02f5a9) | DEC-d72560 | No |
| AI Contract | Provisional family | Provisional | Provisional AI schema | Not in execution spine |
| Extraction Contract | Retired family | Retired | D069 | No |

> **Vocabulary model superseded — DEC-02f5a9.** The three primitives (Business Object, Business Field, Canonical Field) and the Canonical Mapping supporting schema are superseded by the Business Concept Registry: one governed registry of `entity.property` Business Concepts replaces them. They persist physically until the greenfield cutover (DEC-02f5a9 §6); the Vocabulary section below states the governing model.

The `FND-ERR-001` entry documents the historical gap between this taxonomy and Foundation's earlier enumeration of contract families. The taxonomy in this chapter is the canonical v3 reading.

## Envelope and common structure

Each instance of an active contract family is represented as a JSON document with four top-level keys. The same envelope also applies to the provisional AI Contract. Envelope validation uses `additionalProperties: false` at the envelope level and at nested objects unless a family schema explicitly defines an extension point.

| Key | Type | Required | Purpose |
|---|---|---|---|
| `$contract` | string constant | Yes | Meta-schema identifier declaring family and schema version, for example `barecount/canonical/v1`. |
| `version` | string (semver) | Yes | Version of the published contract instance. This is distinct from the meta-schema version. |
| `header` | object | Yes | Common governance and identity metadata shared across families. |
| `body` | object | Yes | Family-specific declaration governed by the family's schema. |

The envelope applies to the six active contract families and to the provisional AI Contract. The vocabulary primitives — Business Object, Business Field, Canonical Field — do not use the envelope; until the greenfield cutover they are governed through primitive specifications and relational constraints rather than through JSON contract instances. Under DEC-02f5a9 they are superseded by the Business Concept Registry (see the Vocabulary section), which is likewise not an envelope-using contract family.

## Common header

The common header is shared by the six active contract families and by the provisional AI Contract. It contains sixteen direct keys. Each key is required. Tenant customization does not modify header fields. A tenant selects contracts through a separate Contract Binding record, and that record never varies what a contract means (the Three-level governance section; FND-ERR-016).

| Key | Type | Purpose |
|---|---|---|
| `contract_id` | uuid | Matches the parent contract record primary key. Immutable. |
| `name` | slug | Stable machine name. Immutable after creation. |
| `display_name` | string | Human-readable contract name. |
| `category` | enum | One of `source`, `admission`, `observation`, `canonical`, `metric`, `intervention`, `ai`. |
| `kind` | string | Subtype within the family, for example `per_table` for a Source Contract. |
| `created_at` | ISO 8601 datetime | Publication timestamp. Immutable. |
| `owner` | object | Ownership metadata: `team`, `email`, `slack`, `oncall`. |
| `tags` | array of slug strings | Classification tags. |
| `description` | string | Contract purpose statement. |
| `domain` | string | Business domain, for example `finance` or `sales`. |
| `subdomain` | string | Business subdomain, for example `accounts_receivable`. |
| `tenant_scope` | object | Scope metadata: `scope`, `provider`, `variant`. |
| `governance` | object | Governance state and classification: `state`, `data_classification`, `pii`, `sox_critical`. |
| `compatibility_policy` | enum | Compatibility rule applied to this family instance. |
| `lineage` | array | Predecessor relationships declared by the contract. |
| `bindings` | array | Target relationships declared by the contract. |

Two header fields govern relationships between this contract and other artifacts.

| Field | Declares | Required elements |
|---|---|---|
| `lineage[]` | Predecessor dependencies | `from_contract_id`, `from_version`, `relation`, optional `note` |
| `bindings[]` | Target relationships | `target_contract_id`, `target_category`, `relation`, optional mapping reference, optional `note` |

`lineage[].relation` uses the enum `derives_from`, `extends`, `validates`, `maps_from`, `measures`, `responds_to`, or `references`.

`bindings[].relation` uses the enum `extracts_from`, `structured_by`, `validates`, `consumed_by`, `maps_from`, `measures`, `responds_to`, or `references`.

`governance.state` uses the DDL-enforced lifecycle. Five states are common to every family: `draft`, `review`, `approved`, `active`, `superseded`. The metric contract family adds `audit_pending` and `audit_blocked`. Legacy states such as `deprecated` and `retired` do not appear at the version level. Section 4.11 maps those legacy terms to the governing lifecycle.

## Active contract families

The six active contract families share the envelope and common header defined above. Each family declares a family-specific `body`. This section describes the grammar-level responsibility of each family. How each family is applied at runtime is described in the Operating Model chapters named in the relevant cross-reference.

### Source Contract

**Purpose.** A Source Contract declares the structural shape of one source table or API endpoint: field inventory, field types, primary key, and whether a field is a standard field or a tenant-scoped extension.

**Body elements.** The body declares six required keys: `table_code`, `label`, `source_system_version_id`, `module_code`, `fields[]`, and `primary_key[]`. Each `fields[]` entry declares `field_code`, `label`, `type`, `nullable`, and `z_extension`.

**Governs.** Structural declaration of admitted source state. Admission validation uses the Source Contract as the structural reference.

**Referenced by.** Admission Contracts for structural validation, Observation Contracts for field selection, and Canonical Contracts indirectly through Observation Contracts.

**Disallowed behaviors.**
- A Source Contract body includes validation rules, runtime configuration, or lifecycle state.
- A Source Contract declares fields that do not exist in the referenced source table or API endpoint.
- A Source Contract version is modified in place after publication to reflect a source-system schema change.

**Governing source.** Foundation; D245 (SC body purity); D253 (structural completeness).

### Admission Contract

**Purpose.** An Admission Contract declares the rules under which observed source state is admitted at the admission boundary: identity semantics, required fields, structural validation, temporal rules, and rejection policy.

**Body elements.** The body declares the referenced Source Contract, field-level required and nullable rules, the source record key (the key by which the source tells its records apart), observation timestamp discipline, and admissibility rules defining rejection versus warning behavior. For each record kind, the Admission Contract declares whether the record kind requires a legal entity. Where the record kind requires a legal entity, the Admission Contract declares which source field gives the business date. Admission uses a date given on its own as supplied. It derives the business date from a known instant in that field under the Admission boundary rules. The Admission Contract declares which source field, if any, identifies the source company. Where the record kind has a posted state, the Admission Contract declares which source values mean posted (DEC-e48fde).

The body may declare `semantic_preconditions[]` (DEC-8849c8): conditions on the source system under which the contract's field meanings hold at all. Each entry names `precondition_code`, `subject_kind` (`system_config` | `module_presence` | `field_semantics` | `scoping`), `subject_ref`, `expected_value`, `rationale_text`, and `on_violation` (`block` | `warn`). Preconditions are versioned with the contract and immutable per version — a precondition is part of what a field means (Invariant I). They are declarations only: verification against a connected instance is an execution-plane concern (the tenant-level Scanner), which reads declarations and never invents checks.

**Governs.** The admission evaluation boundary (The Evaluation Boundaries). Each admitted observation is validated against an Admission Contract at the boundary. Rejected observations emit Evidence but do not emit Source Objects.

**Referenced by.** Readers and admission services at runtime (Admission and Observation).

**Disallowed behaviors.**
- An Admission Contract declares canonical interpretation of admitted state.
- An Admission Contract is applied retroactively to previously admitted Source Objects.
- An Admission Contract version is modified after publication.

**Governing source.** Foundation.

### Observation Contract

**Purpose.** An Observation Contract declares field selection from a Source Contract to business-vocabulary fields and defines the resulting Source Object shape preserved at admission.

**Body elements.** The body declares the referenced Source Contract, `observation_field_map`, and the resulting `observation_schema`. Each `observation_field_map` entry binds one source field to one Business Concept together with role and nullability (DEC-02f5a9; formerly Business Field). The source-reference leg pins its governing contracts as **native version pairs** — `(sc_contract_id, sc_version_code)` and `(ac_contract_id, ac_version_code)` — the platform's version identity (composite keys); a single contract UUID is not a version pin (reader-admission source-filter design v5, TSK-a83188).

The body may declare `semantic_preconditions[]` (DEC-8849c8) with the same entry shape as on the Admission Contract: the conditions under which the mapped fields carry the meaning the map asserts (e.g. an accounting mode that must be enabled for a cost field to be populated, a costing method under which a price field denotes what the binding assumes, a module whose absence removes the concept, or company-scoped fields whose value depends on the reading company). Declarations are versioned with the contract; the Scanner verifies them, never defines them.

**Joins and translation (DEC-b53011, FND-ERR-014).** An Observation Contract is the Reader's complete plan for one source: the source tables it reads, the joins between them (keyed on source fields, within that one source), and the translation of each source field and code into a Business Concept (its field map and `code_lookup`; DEC-5b01b8). Admission applies the translation, and refuses a source record whose source code has no translation (DEC-e48fde). No later artifact names a source field, a join or a code translation. Source Objects of different Observation Contracts combine only where the Canonical Contract declares the combination, over concepts.

**Row selection (`source_filter`).** The source-reference leg MAY declare a `source_filter`: an immutable, versioned **row selection at admission** — the row-axis of the same observation declaration whose column-axis is field selection. It is an AND-only conjunction of predicates (`eq`, `ne`, `in`, `not_in`, `is_set`, `is_not_set`) over the leg's own cataloged source fields; absence means whole-table observation. The filter selects *what is observed*; it is not canonical logic, not an Admission Contract rule, and never a flavor or runtime configuration. Changing a slice means a new Observation Contract version. Enforcement is dual: connector pushdown (derived optimization) plus admission-time re-evaluation of every returned record (the authority); a record outside the slice is refused with recorded evidence, never admitted. A tenant declaration may also limit the declared scope (Three-level governance). A tenant declaration is not part of a contract of any kind (DEC-e48fde).

**Governs.** Field selection, row selection, and business-vocabulary binding at admission. The Observation Contract is the governed source of this mapping. A denormalized runtime copy may appear on Reader Flavor artifacts, but the governed source remains the Observation Contract.

**Referenced by.** Readers at runtime (Admission and Observation), and Source-Canonical Contract Maps, which name the Observation Contract versions that supply a Canonical Contract's concepts.

**Disallowed behaviors.**
- An Observation Contract declares canonical evaluation logic.
- A runtime Reader Flavor diverges from the governed Observation Contract rather than being regenerated from it.
- An Observation Contract maps the same source field to multiple Business Concepts without a declared role distinction.
- Apart from a tenant declaration (DEC-e48fde), a source slice is expressed anywhere other than the Observation Contract's `source_filter` — scenario labels, flavor configuration, and connector behavior carry no row-selection authority.

**Governing source.** DEC-0e3c64, DEC-136a23, DEC-1edaaa; FND-ERR-001 and FND-ERR-002.

### Canonical Contract

**Purpose.** A Canonical Contract is the evaluation map of one Entity (DEC-02f5a9), in concept terms (DEC-b53011, FND-ERR-014). It declares how the inputs of one Canonical Object become that object: which concepts it carries, what identifies it, how several inputs reduce to one value, and the canonical fields it produces. It names no source artifact. There is one Canonical Contract per entity, the same for every source and every tenant, and one of its versions is active at a time (DEC-47c3fb, FND-ERR-013).

**Body elements.** The body declares eight required keys: `business_object_code`, `evaluation_tier`, `grain[]`, `field_selection[]`, `resolution_rules[]`, `resolved_schema`, `semantic_rules[]`, and `temporal_gate`. Under DEC-02f5a9 the `business_object_code` key names an Entity and `field_selection[]` references Business Concepts; the schema-level key naming is settled at the greenfield cutover. Every key is declared over entities, concepts and canonical fields only:
- `field_selection[]`: the concepts the Canonical Object carries, and their translation to canonical fields;
- `grain[]`: the canonical grain, which says what one Canonical Object represents, bound to the entity's identity-bearing concepts. A repeated canonical grain value never merges two source records. Source records combine only where the pinned Canonical Contract version declares the combination, in concept terms (DEC-e48fde);
- `resolution_rules[]`: the reduction when several inputs supply one concept (`sum`, `average`, `latest`, `earliest`, `assert_equal`, or preference by input role). They bind at canonical evaluation (DEC-49ea38);
- `resolved_schema` and `semantic_rules[]`: the output shape and its business rules;
- `temporal_gate`: the readiness meaning (when the inputs of a period are complete enough to evaluate). A run schedule is not part of it.

The version carries every registry fact a run uses (see the Vocabulary section, "The registry is a dictionary for authoring").

**Tiers.** A tier 1 Canonical Contract reads Source Objects, through a Source-Canonical Contract Map of each source type that feeds it. A tier 2 (derived) Canonical Contract reads the Canonical Objects of other entities. A derived Canonical Contract pins the exact Canonical Contract version and fields of each input. A derived Canonical Contract has no Source-Canonical Contract Map. The derived Canonical Contracts form an acyclic graph. A corrected input reaches a derived Canonical Contract only through a new version that pins the corrected input version (DEC-69b802, DEC-e48fde).

**Governs.** The canonical evaluation boundary (The Evaluation Boundaries). Each tier 1 Canonical Object emission applies one Canonical Contract version together with one Source-Canonical Contract Map version of the source type the Source Objects come from.

**Cardinality.** One Canonical Object evaluation may consume N Source Objects (FND-ERR-004). The Source-Canonical Contract Map names the observation contract versions that supply the Canonical Contract's concepts; the Source Objects that they admit combine into one Canonical Object only by a combination that the Canonical Contract declares, over concepts (DEC-e48fde), and never by a join on source fields; the resolution rules reduce them. The Canonical Contract itself names no source contract (DEC-47c3fb, DEC-b53011; the N:1 cardinality of DEC-97bb94 stands).

**Referenced by.** Metric Contract versions, by a pinned Canonical Contract version and its fields (DEC-485cd0). A pinned Canonical Contract version binds its fields to Business Concepts directly (DEC-02f5a9). The Canonical Mapping identity layer is superseded.

**Changes.** A new Canonical Contract version only fixes a mistake, adopts a newer concept version or pins a corrected input version. Only a derived entity has the third reason (DEC-e48fde). A source change is a new observation contract version and, where the wiring changes, a new Source-Canonical Contract Map version, never a new Canonical Contract version. A new meaning is a new entity or a new concept. All three reasons use the correction path. The platform evaluates past periods again from the kept Source Objects. For a derived Canonical Contract, the platform evaluates past periods from the Canonical Objects of the pinned input versions. Every derived Canonical Contract that reads the corrected Canonical Contract, directly or through others, gets a new version (DEC-69b802, DEC-e48fde). Every metric whose active Metric Contract version pins the predecessor version has a proven new Metric Contract version. The new version has a new identity, pins the new Canonical Contract version, and realizes the same Metric Directory definition. It is proven before it goes live (DEC-485cd0). The old version serves meanwhile (DEC-afedb9, DEC-5b01b8).

**Disallowed behaviors.**
- A Canonical Contract body includes runtime configuration, schedule-specific parameters, or tenant-specific values.
- A Canonical Contract version names an observation contract, source contract, source table, source field, join key or code translation (DEC-47c3fb, DEC-b53011).
- A Canonical Contract declares a reduction keyed on a source field (DEC-49ea38).
- A resolution rule or field translation carries a metric's meaning: a count, a filter or a ratio that defines a metric (DEC-49ea38).
- A second Canonical Contract is created for an entity that already has one.
- A Canonical Contract is applied to admit Source Objects.
- A Canonical Contract is modified to retroactively alter a previously produced Canonical Object version.

**Open (not decided by this chapter).** The owner still decides on two source types for one entity (DEC-b53011, point 6). The question is whether both source types may feed the entity for one legal entity at the same time. Until that decision, one business record read through two Connections is two source records, and both count (DEC-e48fde).

**Governing source.** Foundation; DEC-47c3fb, DEC-b53011, DEC-49ea38 and DEC-69b802; FND-ERR-013 and FND-ERR-014; FND-ERR-004; D244 and D245.

### The Source-Canonical Contract Map

**Purpose.** A Source-Canonical Contract Map is the wiring between one source type and one Canonical Contract, always named with both ends (for example "Odoo 19 EE → Customer Invoice"). It is the Canonical Mapping's wiring role restored: one per Canonical Contract and source type (canonical contract SOP, CM-INV-001), platform-scoped. It is versioned and immutable on publish, like a contract version (DEC-47c3fb, DEC-b53011, DEC-cb9d4f).

**Contents.** Which observation contract versions supply which of the Canonical Contract's concepts, in which input role (for example primary), and any source preference among the named versions inside a declared combination. Nothing else: the source tables, the joins between them and the translation of each source field and code into a concept are the observation contract's; every reduction is a Canonical Contract resolution rule.

**Scope.** One declared source type, never a tenant. A tenant selects a Source-Canonical Contract Map through its registered source; while there is no tenant, the demo world plane pins the Source-Canonical Contract Map version it read (DEC-afedb9). At most one version per Canonical Contract and source type is active. A new version takes over in one recorded act, and the earlier version serves until that act. At that act, each source record in scope has a usable Canonical Object under the new version (The Evaluation Boundaries). Where a source record has none, metric evaluation withholds each total that can include the source record (DEC-e48fde).

**Disallowed behaviors.**
- A Source-Canonical Contract Map declares meaning: a concept, an allowed value, a sign, a grain, a resolution rule or a semantic rule.
- A Source-Canonical Contract Map names a source field, a join or a code translation.
- A Source-Canonical Contract Map names a tenant.
- A derived (tier 2) Canonical Contract has a Source-Canonical Contract Map.

**Not to be confused with.** The field map inside an observation contract (a source field or code to a Business Concept), and realization (a Metric Directory definition to a metric contract version).

**Classification.** The Source-Canonical Contract Map is not a contract kind and not an identity mapping. Its place in the taxonomy table and its storage are settled by the split's own design unit; this chapter's artifact count is unchanged until then.

**Governing source.** DEC-47c3fb; DEC-b53011; DEC-cb9d4f; FND-ERR-013; FND-ERR-014; FND-ERR-015.

### Source agnosticism above the canonical boundary

Above the canonical boundary (metric contracts, the metric directory, the Business Concept Registry, intervention contracts), no declaration references a source-bound object: a source system, source contract, admission contract, observation contract, Source-Canonical Contract Map, Reader, Flavor, connection, source table or field name, or source code literal. Only evidence rows that record what an act read may name them. Metric Directory groups and members and the other declarations above the boundary pin entity versions and concept versions, and never a Canonical Contract version. A Metric Contract version pins Canonical Contract versions and their fields. After the split, the pinned Canonical Contract versions and their fields carry no source-bound object (DEC-485cd0). Adding a source type, a Source-Canonical Contract Map or an observation contract version writes no new version of a metric contract, directory group, directory member, concept or Canonical Contract (DEC-47c3fb, FND-ERR-012). This is Invariants I and IV applied at the canonical boundary, not a further invariant.

### Metric Contract

**Purpose.** A Metric Contract version pins Canonical Contract versions and declares a numeric assertion over one or more Canonical Object versions. It declares the Canonical Contract fields it pins, formula, grain, temporal gate, thresholds, and unit semantics.

**Body elements.** The body declares the formula expression and its inputs, filters and dimensions by pinned Canonical Contract version and field. It declares its grain by pinned Canonical Contract version (DEC-485cd0, FND-ERR-017). It also declares grain alignment, required parameters, evaluation timing, result shape and units, and admissible comparison operations. A Metric Contract version pins its inputs and names no Business Concept and no Registry entity. The meaning of each input is the concept that its pinned Canonical Contract version records for the field. The grain entity is the one that version records.

**Governs.** The metric evaluation boundary (The Evaluation Boundaries). Each Metric Snapshot emission applies one Metric Contract at the boundary.

**Cardinality.** One Metric Contract may reference N Canonical Contracts. One Metric Snapshot evaluation may read N Canonical Object versions across those referenced contracts. FND-ERR-003 and DEC-29c324 supersede the earlier linear framing.

**Referenced by.** Intervention Contracts and secondary Metric Contracts.

**Disallowed behaviors.**
- A Metric Contract references raw Source Objects.
- A Metric Contract is used to produce metric values by read-time query rather than boundary evaluation.
- A Metric Contract is modified to change a historical Metric Snapshot value.

**Governing source.** Foundation; DEC-29c324 and FND-ERR-003.

### Intervention Contract

**Purpose.** An Intervention Contract declares the conditions under which an Action Object is created, the eligible Metric Snapshot references, the required threshold or comparison conditions, declared intent semantics, outcome resolution rules, and closure conditions.

**Body elements.** The body declares activation mode, trigger conditions, assignee pool, closure window, and evaluation model for outcome resolution against preserved snapshots.

**Governs.** The action evaluation boundary (The Evaluation Boundaries). Each Action Object emission applies one Intervention Contract at the boundary.

**Referenced by.** Operational surfaces that display and track actions (Action Evaluation and Frontend Experience). Operational execution of an action is external to the platform and does not modify the Action Object.

**Disallowed behaviors.**
- An Intervention Contract is modified to rebind an existing Action Object to newer Metric Snapshots.
- An Intervention Contract defines metric logic.
- An Intervention Contract permits open-ended actions with no closure condition.

**Governing source.** Foundation.

## Supporting schema: Canonical Mapping

> **Superseded — DEC-02f5a9.** Canonical Mapping as a Business-Field-to-Canonical-Field *identity* mapping is eliminated by the Business Concept Registry: with one Business Concept there is no source-side / canonical-side identity to bind. Field-resolution content survives where it is real: per-source resolution (source fields, joins within one source, code translations, per-source cases) in the Observation Contracts; the wiring (which Observation Contract versions supply which concepts) in the Source-Canonical Contract Map, which restores the Canonical Mapping's wiring role; reduction over grain, translation to canonical fields and semantic rules in the Canonical Contract (DEC-02f5a9 §2 as amended by DEC-47c3fb and DEC-b53011; FND-ERR-013, FND-ERR-014). The description below applies until the greenfield cutover (DEC-02f5a9 §6); new authoring does not create Canonical Mappings.

Canonical Mapping is a governed and versioned supporting schema. It is not a contract family, but it is part of the grammar because it binds field vocabularies across contract families.

**Purpose.** Canonical Mapping binds Source-side Business Fields to Canonical-side Canonical Fields. Observation Contracts declare the input Business Fields. Canonical Contracts declare the output Canonical Fields. Canonical Mapping records the field-level correspondence used by a specific Canonical Contract version.

**Body elements.** The body is a collection of `cc_field_mapping` entries. Each entry records the target Canonical Field, the source Business Field or reduction across multiple Business Fields, and the Canonical Contract version for which the mapping applies.

**Governs.** Field-level binding during canonical evaluation. Each Canonical Object version records the Canonical Mapping version applied. Mapping changes produce new Canonical Object versions going forward. They do not alter prior versions.

**Referenced by.** Canonical Contract versions. Metric Contracts reference Canonical Fields only and are not directly coupled to the mapping layer.

**Disallowed behaviors.**
- A Canonical Mapping is modified to retroactively change a prior Canonical Object's field values.
- A Canonical Mapping binds a Business Field to a Canonical Field outside the scope of the declared Canonical Contract version.

**Governing source.** DEC-136a23.

## Vocabulary: the Business Concept Registry

DEC-02f5a9 (Business Concept Registry) supersedes the earlier three-primitive vocabulary model. The platform's business vocabulary is one governed registry of Business Concepts — not three separate primitives (Business Object, Business Field, Canonical Field) joined by a Canonical Mapping.

| Construct | Role | Replaces |
|---|---|---|
| Entity | A globally governed, role-bearing business concept; simple, or composite / dependent | Business Object |
| Property | Belongs to exactly one entity; kind `value` or `reference`; `identity_role` `identity_bearing` or `descriptive` | (new) |
| Business Concept | The addressable, observable unit of vocabulary, identified as `entity.property` | Business Field and Canonical Field, collapsed into one concept |

Concept identity is exactly `entity.property` — two levels, unique by construction (`UNIQUE(entity_id, property_id)`); family is classification, not identity. Standards are evidence and candidate source, never identity authority. Contracts reference Business Concepts by identity. The Registry is versioned and governed; it is not a contract-family instance and does not use the contract envelope.

The earlier primitives and the Canonical Mapping identity layer are superseded. They persist physically until the greenfield cutover (DEC-02f5a9 §6); new authoring is against the Registry. The full model is `business-concept-registry.md`; DEC-02f5a9 is the governing decision.

### The registry is a dictionary for authoring (DEC-5b01b8)

> **The Business Concept Registry is a dictionary for authoring only; no evaluation reads it; every fact a run uses is carried by the pinned contract (observation, canonical, metric).**

People and the AI panel read the registry to author and review contracts. At authoring, each observation, canonical and metric contract version copies the registry facts it uses and is versioned with them:

| Contract kind | What its version carries |
|---|---|
| Observation Contract | the translation of each source code it maps into a code concept (its `code_lookup` value map onto governed values) |
| Canonical Contract | its entity and entity version; its identifying key (the identity-bearing concepts with their kind, reference role and target entity); the concept versions it selects and their fields; the allowed values of its code concepts and their signs |
| Metric Contract | its inputs, filters, dimensions and grain, by pinned Canonical Contract version and field; the typing (representation term, data type, unit) copied from each pinned field. The registry facts it relies on reach it through the Canonical Contract version it pins |

No evaluation, scheduled run or proof reads the registry. A registry change reaches a run only through a new, reviewed and proven observation, canonical or metric contract version. This is a named grammar rule, not a seventh invariant: it applies Invariant IV (a reference names its version; no head-version semantics) to concept versions, and the boundary rule that a boundary act reads only the declared state of the earlier layer and the governed artifacts permitted for that boundary (The Evaluation Boundaries).

## Provisional family: AI Contract

The AI Contract is a provisional family. A provisional meta-schema exists in the grammar inventory. The readiness baseline does not include an AI Contract in the execution spine.

**Scope of provisional status.** The family is declared so governance exists before first runtime use. It is not counted among the six active families for execution-spine purposes. The runtime chapters do not reference it.

**Promotion rule.** Promotion from provisional to active requires an ADR that declares the evaluation boundary the family governs, how it composes with Canonical or Metric Contracts already governing that boundary, and what Evidence and Lineage it emits.

**Current effect.** AI-assisted behavior may occur at advisory or surface layers. It does not produce authoritative objects under the execution model until the family is activated by governance.

**Governing source.** Provisional AI meta-schema in the v2 grammar inventory.

## Retired family: Extraction Contract

The Extraction Contract is a retired family. It governed an earlier extraction-oriented ingress model. That model has been superseded by the combined use of Source Contract, Admission Contract, and Observation Contract.

| Historical concern | Replacement artifact |
|---|---|
| Declaring expected source-table structure | Source Contract |
| Declaring admission-time validation rules | Admission Contract |
| Declaring field selection and business-vocabulary binding | Observation Contract |

New Extraction Contracts are not authored. Existing Extraction Contracts remain preserved as historical artifacts. They do not participate in the active execution spine.

**Governing source.** D069.

## Versioning and immutability on publish

Every contract family instance is identified by `contract_id` plus `version`. The following rules apply across the six active families and Canonical Mapping.

| Rule | Effect |
|---|---|
| Immutability on publish | A contract version in `governance.state == "active"` is immutable. Neither header nor body may be modified in place. |
| New versions for changes | Any change is expressed as a new version. The prior version remains preserved. |
| Version coexistence | Multiple versions may coexist. Authoritative objects remain bound to the version under which they were produced. |
| Semantic versioning | `MAJOR` indicates incompatible change, `MINOR` backward-compatible addition, `PATCH` backward-compatible correction. |
| Tenants move by a recorded act | When a new version enters `active` (for a metric, the version of the metric contract that supersedes the old one), the platform moves each tenant using the contract to it by a recorded act at the moment of the notice, with no consent step. Each evaluation names the version it applies. |
| Notice of a value change (DEC-56d140, FND-ERR-016) | Any change that alters a metric value sends each allowed recipient of each tenant using the metric a critical notice, and the changed metric is marked until each recipient acknowledges it. A change that alters no value, such as a wording-only change with a proof of equal values, sends no notice and appears only in the release notes. |

Contract version changes do not alter previously produced Canonical Objects, Metric Snapshots, or Action Objects. This is Invariant III applied to contract-governed evaluation.

### Corrections and history (DEC-afedb9, FND-ERR-013)

| Rule | Effect |
|---|---|
| One table per kind | Canonical Objects are kept in one table per entity, Metric Snapshots in one table per metric. No table is made per contract version. |
| Each row names its producer | Every row records the Canonical Contract or metric contract version that produced it; a tier 1 Canonical Object also records the Source-Canonical Contract Map version, and a tier 2 (derived) Canonical Object the input Canonical Object versions it read (DEC-69b802). |
| A correction adds rows | A correcting row names the row it replaces and the reason. No row is updated or deleted. Replaced rows stay queryable as history. |
| One answer per key | A canonical read names the Canonical Contract version and the Source-Canonical Contract Map versions that apply. The read returns one row per source record, per declared combination or, for a derived entity, per canonical grain value. The returned row is the last row of its subject under the named versions, in the order of cut-off, then of evaluation (The Evaluation Boundaries). A canonical read at a cut-off ignores each row whose cut-off is later for a source of its subject (DEC-e48fde). A metric read returns, per complete declared snapshot key (the period, the legal entity and every further dimension the metric contract declares), the one snapshot that no other snapshot replaces (DEC-fea2a6, FND-ERR-016). The Evaluation Boundaries says what may replace a Metric Snapshot (DEC-e48fde). |
| A new Canonical Contract version only fixes a mistake, adopts a newer concept version or, for a derived entity, pins a corrected input version | A source change is a new observation contract version and, where the wiring changes, a new Source-Canonical Contract Map version; a new meaning is a new entity or concept. Every case is a correction: past periods are evaluated again (next row), every metric whose active Metric Contract version pins the predecessor version has a proven new Metric Contract version, with a new identity, that pins the new version and realizes the same Metric Directory definition before it goes live (DEC-485cd0), and the old version serves meanwhile. |
| Past periods are evaluated again after a correction | After a Canonical Contract correction, every past period is evaluated from the kept Source Objects under the corrected version, as a new recorded act with its own Evidence and Lineage. Its rows replace the earlier rows; the earlier rows and their Evidence are unchanged. This is not the replay Invariant V forbids: it reads Source Objects, not prior Canonical Objects, and it is a new act, never presented as the original one. A final result gets a corrected result only where a recorded mistake made the final result wrong (DEC-e48fde). A tier 2 (derived) Canonical Contract takes a correction only through a new version that pins its exact inputs. The new version fixes a mistake in the Canonical Contract or pins a corrected input. The platform then evaluates the past periods of the derived entity again, in the order of the derived graph. This evaluation reads the Canonical Objects of the pinned versions. This evaluation never reads a prior version of its own Canonical Objects, so it is not a replay (DEC-69b802, DEC-e48fde). |

## Three-level governance

Contract grammar is governed at three operationally distinct levels. A lower level cannot modify artifacts of a higher level.

| Level | Artifact | Governs | Scope |
|---|---|---|---|
| Master Shape | Meta-schema per family | Shape of the family: keys, types, governance tags, and validation rules | Platform-locked. Changes require an ADR. |
| Platform Instance | Contract version | A specific governed contract in the family | Platform-locked once `active`. Changes produce new versions. |
| Tenant selection | Contract Binding | Which contracts a tenant uses, through its registered source | Tenant-scoped. Selects only; holds no override and never varies meaning. No tenant override exists until an ADR defines an allowed override shape (DEC-3d5070, FND-ERR-016). |

This three-level model is recorded in D233. A tenant's only choice is its selection at the Contract Binding layer; no tenant record changes what a contract means (DEC-3d5070 R5).

**Tenant declarations (DEC-e48fde).** A tenant may declare facts about the tenant that no source holds. One example is the legal entity to which a source company belongs. A **tenant declaration** is a governed, insert-only record that names its author and its date. A newer tenant declaration never overwrites an earlier tenant declaration. An act that uses a tenant declaration names the exact version. A tenant declaration selects no contract of any kind and changes no meaning. A tenant declaration alters no kept record and no final result. A tenant declaration may limit which source records and which days are in the declared scope. Each result that loses source records or days by such a limit names the tenant declaration. Without that reference, no limit removes a source record or a day from a result. Contracts themselves are platform-governed artifacts (D164).

![Binding Chain · field resolution path from a Source Table through the active contract families to a Metric Snapshot. The Observation Contract acts as a double bridge: it directs the Reader against the Source Contract and maps to Business Fields consumed by the Canonical Contract.](/docs/assets/diagrams/DG-binding-chain.svg)

*The diagram shows the pre-cutover binding chain. Under DEC-02f5a9 the binding target is the Business Concept, not the Business Field; the diagram is regenerated at the greenfield cutover.*

## Lifecycle and deprecation policy

Lifecycle is FAMILY-SCOPED (DEC-5a9dee). Foundation names each admitted family's states and the
authority that holds its transition detail; it does not embed transition matrices — those are
enforced in substrate and canonically rendered by the generated enforcement-surface map
(`docs/reference/enforcement-surface-map.md`), regenerated after every substrate change.

### Legacy contract-family envelope (frozen)

The `governance.state` field in the legacy common header uses a five-state linear lifecycle.
Rollback does not occur within a version. (Historical looseness recorded in FND-ERR-008: the
implementing state machine additionally allowed `review → draft` and `draft → active`; the family
is frozen and the text is errata-noted rather than rewritten.)

| State | Meaning | Entry rule |
|---|---|---|
| `draft` | Authoring in progress | Initial state on creation |
| `review` | Authoring complete and under review | Promoted from `draft` |
| `approved` | Review complete but not yet active | Promoted from `review` |
| `active` | In production use at the governed boundary | Promoted from `approved` when put in force |
| `superseded` | Replaced by a later version of the same contract | Promoted from `active` when a newer version enters `active` |

Legacy terms such as `deprecated` and `retired` do not apply at the version level. Version-level replacement is represented by `superseded`. Family-level status is represented in the taxonomy in the Artifact classification section.

When a new version enters `active`, the prior version moves to `superseded`, and the new version records its predecessor in `lineage[]` through an appropriate relation such as `derives_from` or `extends`. Prior authoritative objects produced under the superseded version remain valid and readable as preserved state.

**One active version, and handing over (DEC-afedb9).** Exactly one version of a Canonical Contract is `active` at a time. Between the successor's activation and the end of its hand-over window, the prior version is in a distinct state, handing over, which is not active: it only finishes runs already started, and no new run selects it. At most one version of a Canonical Contract is handing over at a time; a further correction waits until the hand-over ends. Three groups of versions become active as one set. The first group is the new version of the corrected Canonical Contract. The second group is each derived Canonical Contract version that pins a new version of the set. The third group is each Metric Contract version, with its proof, that pins a Canonical Contract version of the set. The earlier set serves until the new set becomes active (DEC-e48fde). At the end of the window the version is retired automatically, by a recorded act. The database enforces one active and at most one handing over. The state's name in the substrate is set by its migration. The platform holds these few structural rules (one active, at most one handing over, append-only with replacement, serve only what is proven) rather than a rule per scenario; scenarios are tests of them.

Family-level retirement occurs only through a governance act recorded as an ADR. D069 retired the Extraction Contract family. Family-level provisional status indicates a declared but not yet operational family, as with the AI Contract.

### MCF Metric Contract family

Seven states: `draft`, `review`, `approved`, `audit_pending`, `active`, `audit_blocked`,
`superseded`. The ten-transition matrix — including the C6 invalidation cascade, the C7
reintake gate, and the C8 activation gate — is enforced by substrate triggers and canonically
rendered by the generated enforcement-surface map.

**What `active` asserts.** A version reaches `active` only with a certification record, and
`active` is the certified state. It asserts three parts. *Meaning:* the metric's meaning is the
definition written in its own contract; it is asserted, not cited. *Formula:* the
formula expresses that definition. *Calculation:* the mechanical checks pass; this is the part
that is proven. The certification panel runs at every certification. It flags and never blocks.

**Demoed.** The demo plane is the area inside the platform database, apart from every tenant,
where the platform evaluates a metric on the data of a demo world. Expected values come only
from a locked reference stored in the platform; the demo world supplies none (DEC-e99811). Demoed records that the value evaluated on the demo plane agrees with the expected value of its locked reference. A version reaches `active` only when it is Demoed and no “not tested by the demo data” mark remains. Eligible demo evidence must also show at least two different values that agree with its locked reference. A later change of the demo world does not undo Demoed. A proof that is no longer current blocks a new activation. A proof that is no longer current blocks a new activation but never undoes Demoed
(the owner's ruling of 2026-11-23, DECISIONS on barecount-devhub branch claude/operator-review-content). Each version is Demoed on its own; being Demoed at one
version says nothing of another. Being Demoed concerns the metric, not a tenant and not a
tenant's source: no tenant's values are read for it, and a change of a tenant's source asks for
no new evaluation on the demo plane. The record of the agreement is preserved and names the
match, the metric version, the demo world's version, a fingerprint of the inputs, a fingerprint
of the expected values, and the engine build.

**What a proof binds (DEC-afedb9).** A proof names exactly what it proved: the metric contract
version, the Canonical Contract version it read and the Source-Canonical Contract Map version. A run evaluates a metric only on the Canonical Contract version its Metric Contract version pins and its proof names, and refuses otherwise. What serves is what was proven. A corrected Canonical Contract version goes live only after every affected metric has a proven new Metric Contract version pinning it. A metric depends on the predecessor version when its active Metric Contract version pins it. The same holds for a metric that pins a derived entity's Canonical Contract version when that entity reads the corrected one, directly or through others. The new Metric Contract version has a new identity, pins the new version and realizes the same Metric Directory definition. The old versions serve until then. A proof of a metric that reads a
derived entity names the derived Canonical Contract version and, for every input entity in its
graph, the Canonical Contract version read and, for each tier 1 input, the Source-Canonical
Contract Map version (DEC-69b802). A new source needs only its own Source-Canonical Contract Map proof; its metrics are not proven again,
because a metric is proven once per meaning.

**Derived metrics (DEC-afedb9).** A derived metric references its input metrics and never
re-computes them (Invariant I). It becomes `active` only when every input it pins is proven and `active` on those exact versions. Its own value must also match its locked reference from the same source, and it must meet the same demo-evidence and mark conditions. A correction of an input cascades: every derived metric that pins it is checked again
before the correction goes live.

**The planes (DEC-afedb9).** With no tenants, the demo world plane is the only plane, and a
platform with no tenants is a valid served state. Removing a tenant removes only its tenant
databases and tenant rows, never a demo world, its locked reference or the source it reads.
Every plane on which canonical evaluation runs has a durable home for refusal Evidence.

**The end of the platform side.** `active` is the end of the platform side: no state stands between `active` and a tenant's use. A metric's life on the
platform side ends at `active`; each tenant's own life with the metric begins there and is held
on the tenant side. A certified metric is taken out of use by retiring it, which archives the
whole metric; its versions and their values are preserved.

**Change.** The rules of Versioning and immutability on publish apply to this family. A change
to a metric within its member's grounded parts is a new metric contract, joined to the one it
replaces by a supersession edge (DEC-6187a8); a change of the grain or a grounded part needs a
new member version; a different measure is a new metric. When the successor's version enters
`active`, the prior version moves to `superseded`, where it is preserved and readable and out
of use. At most one metric contract version is `active` per directory member, across all the
metric contracts that realize it (DEC-afedb9).

### Business Concept Registry family

Registry concepts follow a six-state lifecycle (`draft`, `review`, `approved`, `active`,
`superseded`, `archived`) — the five DEC-02f5a9 states plus the `archived` terminal introduced by
admission-error withdrawal (DEC-1fbaf1); state vocabulary derived from the substrate CHECKs and
rendered in the generated lifecycle map. Change doctrine is decided and governs: supersession cascades
fail closed on live consumers (DEC-9d27a9); admission-error withdrawal is distinct from
supersession (DEC-1fbaf1); active definitions are immutable atoms — editorial amendment is the
narrow path and meaning-bearing change requires supersession (DEC-26b6e2, DEC-fb0b12).

### Metric Directory Member family

**Metric Directory and Metric Catalog (DEC-cb9d4f, FND-ERR-015).** The two are different and are never used for each other:

| Term | What it holds | Read at run time |
|---|---|---|
| Metric Directory | The governed definitions of metrics: groups, members, their intent and grounded parts (this family) | Never: it is reference only (RL-102) |
| Metric Catalog | The metric contract versions that realize directory members (the MCF Metric Contract family) | Yes: a metric evaluation applies one metric contract version |

A governed intent/directory family — not a contract family, and never realized metric
authority. A Member owns its intent state (`planned` | `blocked` + reason) and its versioned
spec; realized state is DERIVED from the MCF substrate through the realization relation, never
cached (DEC-b5c7ff). A metric is its Member: its name and intent. The entry remains when its metric is retired. Its formula and
bindings belong to the MCF Metric Contract that realizes it. A change within the member's
grounded parts is a new metric contract superseding the old; changing the grain or a grounded
part needs a new member version (DEC-6187a8). Directory identity is load-bearing for lifecycle acts: governed
reintake requires the member identity tuple (DEC-21ca17 records the operative proof).

#### Grammar commitment: concept grounding of metric groups

Adopted by DEC-6187a8 (with FND-ERR-010), decided together with DEC-45200d. It is a named
grammar commitment, not a seventh invariant. The full part tables are in the proposal
DEC-6187a8 adopts (`docs/governance/proposals/foundation-amendment-concept-grounded-metrics.md`,
sections 3.2 to 3.9).

> **Concept grounding.** A metric group version is made of semantic references and typed governed parameters.
>
> Its **semantic references** are pinned versions of entities or business concepts: the grain, the measure concept, the anchors, the axes, the breakdowns (held in a separate versioned set), the event input's entity, reference, key, date and amounts, and any one-step target. Each is reached on the grain entity, or by one declared step along one of the grain's reference concepts.
>
> Its **typed governed parameters** are not business concepts: the measure kind, the time class, age bounds, signs, period offsets and constants. Each is a typed column or row with a governed value.
>
> Members select governed values on axes and never classify records. Selection relative to the evaluation point P is declared in the metric contract and never computed by a member. A group states the directory's intent. A metric contract realizes a member only when its bindings equal the member's grounded parts, role by role.

- **Standing.** Invariant IV governs references to authoritative objects; this commitment
  imposes the stronger version pin on governed directory intent. Invariant I gives the
  boundary rule; this commitment enforces it for members.
- **Base and derived groups.** A base group declares its grain, measure kind (`entity_count`,
  `count_distinct`, `sum`), measure concept, time class (the four DEC-952faa values), unit,
  and, as its time class requires, its period anchor, open model (`gross_binary` or
  `residual`), closing concept, age bands, axes and event input. A derived group declares its
  output grain, derivation (`ratio`, `percentage_of_total`, `delta`, `linear_combination`,
  `top_n_share`), pinned input member versions with roles, period offsets and signs,
  constants and reporting anchor. A derived definition's inputs and offsets live only on the
  group version; a new input version moves no derived group until it is moved on purpose.
- **Temporal selection and age bands.** Classification is done once, by a canonical
  contract. Selection relative to P (`as_of`, `open_at`, `age_band`) is declared in the
  metric contract's temporal gate. An age band is a typed temporal choice, not an axis: the
  group declares its bands and age anchor, a member selects one band, and nothing stamps a
  record's age.
- **Realization equality.** A metric contract realizes a member version only when, for every
  role the grammar models, its binding equals the member's grounded part by semantic role and
  pinned version. The check covers this member only and sets no global limit on metric
  contract grammar.
- **Breakdowns.** A breakdown set is a separately versioned, immutable record keyed to a group
  version. Members do not pin it; the metric contract's output context pins one set version.
  Currency and unit partitions belong to the measure, not to breakdowns.
- **One step and the event input.** A step pins the grain's reference concept version, its
  target entity version and its target concept version, never a Canonical Contract version or
  a Canonical Object version set (FND-ERR-012); it never adds rows, refuses several targets, and
  puts a record with no target in a declared `unmatched` partition. A residual group's event
  input is a separately pinned event-grain input, pinned by its entity and concept versions; its
  starting amount and its result are two different concepts, and a swap is refused. Each
  evaluation records in Lineage the Canonical Contract versions and Canonical Object versions it
  resolved.
- **Currency and unit.** A monetary `sum` is partitioned by its currency context or pinned to
  one currency; a sum across currencies, or a record with no valid currency, is refused.
- **Role checks.** Every semantic reference is a foreign key with its role-specific check.

##### Grounding additions (DEC-c7762c, FND-ERR-011)

Adopted by DEC-c7762c, the second amendment of this commitment. No invariant is added. The
enforcement detail of the measure's context, governed values, one population and the counting
key is in the Business Concept Registry chapter (`docs/implementation/business-concept-registry.md`,
sections 5 and 8).

- **The measure's context is a pinned part.** The context of a `sum` measure, its currency or unit concept, is a semantic reference of the group version, pinned by concept version like every other part. It is on the measure's own entity, or on the entity that entity depends on, reached by one declared step along the measure entity's identity-bearing reference to it. The step pins the parent's entity and concept versions, never a canonical contract version (FND-ERR-012), and each evaluation records in Lineage the parent Canonical Object versions it resolved. A missing parent, or a parent with no valid currency or unit, refuses the sum; it is never an `unmatched` partition. No other step reaches a context.
- **Governed values are canonical, and a produced code is never silently renamed.** A governed value of a code concept names a business meaning in the registry's own words; it is never a source system's literal. The Observation Contract translates a source literal into a governed value, and admission applies the translation (DEC-e48fde). The registry holds no literal. Every value a concept version introduces has a code matching `^[a-z][a-z0-9]*(_[a-z0-9]+)*$` and a label. The pattern checks spelling only: the panel or the operator reviews each value's meaning, and each binding's code lookup is checked against the values. A code an earlier version of the same concept holds is carried forward by the successor unchanged, as an immutable reference to the earlier value. A produced code changes only by one coordinated, reviewed change: a new concept version, a successor observation contract version and a Source-Canonical Contract Map version that produce the new code, and, for each canonical contract that carries the concept, a successor canonical contract version that adopts the new concept version (DEC-afedb9 rule 4, FND-ERR-013). A kept Source Object keeps its translation. The platform therefore first admits the source records in scope again under the new version of the Observation Contract (DEC-e48fde). Past periods then follow the correction rule (Versioning, "Corrections and history"). The platform renames no code in a kept row.
- **A value outside its governed set never becomes a Source Object.** A business concept with canonical values takes only its governed values. The governed values are the value rows of the concept or the rows of its master. Each Observation Contract version and Canonical Contract version pins the exact set that it uses, master rows included. Admission refuses a source record whose source code the pinned set does not translate. The platform refuses an activation that would let an Observation Contract version feed a value that the Canonical Contract version does not allow. Both checks read pinned versions, never the registry or the current rows of a master (DEC-5b01b8, FND-ERR-012, DEC-e48fde). A member selection of an inactive or absent value is refused. A master gains a row only by its own governed act; a deactivated row never breaks a pinned selection.
- **The grain is one population.** A group's grain is the population of its entity as the registry defines it. The empty selection (the total member) means every record of that population and nothing else. Each version of an Observation Contract that feeds an entity admits only source records of that entity's population (DEC-e48fde). The entity's governed values name only kinds within that population. A value that names the records of another entity is a registry defect, fixed by a concept act; it is never compensated by a selection on every member.
- **A total adds like with like.** A group that exposes a total takes a measure concept that carries the sign. A group whose measure is an unsigned amount, over a population whose document types carry opposite business signs, has no total member and admits no unpartitioned realization: every member selects exactly one document type, and the sign of each type's amount is declared, not assumed. A metric contract that realizes a member of such a group without that type selection is refused at realization. A signed concept and an unsigned amount with a type selection are different meanings; an active concept is never re-signed in place.
- **Observed, holding at P, and result concepts are different.** An observed amount is fixed when its record is made, and may be summed by period. A concept whose value depends on the evaluation point P is a result concept; it may be the measure of a group only as the declared result of a residual group (DEC-3926bf: gross and binary versus residual kept apart). A stock read at P takes only an amount whose declared basis says it holds at P, shown by stamped effective facts the canonical contract carries and selected by a governed `as_of` rule (DEC-c4c742). An observation-time snapshot of a P-dependent value answers no P other than its observation, and is refused as a measure.
- **A count needs a key that tells records apart.** The registry's identity-bearing set and the canonical contract's grain key are checked together. A count uses the identity of the source record as its key, never a business number. A business number may repeat (DEC-e48fde). Each canonical grain key binds stably to an identity-bearing concept of the entity. Otherwise the entity and its contract are corrected together. An identity set made only of a reference to an owning or reporting entity does not tell records apart and is refused for an entity a group counts. A change to a live contract's grain key is proved first on a restore: object identity, replacement, Lineage and successor handling.
- **A part is carried before it is grounded.** Every part a group version names (on the grain, by a step, as a context, or in an event input) must be carried by a canonical contract version and its Source-Canonical Contract Map before a member is realized. The fit is checked at realization against the Source-Canonical Contract Map the member is realized and proven against, and the result is recorded as evidence of that act. A gap in another Source-Canonical Contract Map is reported as a diagnostic for that mapping and refuses nothing (FND-ERR-012).

## Chapter boundaries

This chapter has defined the fifteen grammar artifacts, the common envelope and header used by contract-family instances, the family-specific bodies of the six active families, the Business Concept Registry that supersedes the three vocabulary primitives and the Canonical Mapping supporting schema (DEC-02f5a9), and the versioning, governance, and lifecycle rules that apply across the grammar. It has deferred:

- Evaluation boundary semantics and once-only application rules (The Evaluation Boundaries).
- The authority model and ADR mechanism governing grammar change (The Authority Model).
- Per-family runtime behavior (Sources and the Catalog through Action Evaluation).
- Contract storage and the meta-schema table (Data Model and Schema).
- Contract publication and validation at the API boundary (API Surface).

## References

- Foundation: Contract families (earlier taxonomy; superseded by §4.1)
- Foundation F03 Contract Schemas: authoritative source for per-family body shapes
- Foundation Common Header: sixteen-key header shared across families
- Patent §1.3: Contract-governed execution
- FND-ERR-001: Observation Contract outside six-family Foundation list (Errata)
- FND-ERR-002: Observation Contract governed source versus Reader Flavor runtime copy (Errata)
- FND-ERR-003: N:1 Metric Contract to Canonical Contract cardinality (Errata)
- FND-ERR-004: N:1 Source Object to Canonical Object cardinality (Errata)
- FND-ERR-011: Metric groups lack the grounding additions; an unmapped code is stored as empty (Errata)
- FND-ERR-012: Groups pin canonical contract versions; values are checked against the registry (Errata)
- FND-ERR-013: The canonical contract, its Source-Canonical Contract Map, corrections and proof (Errata)
- FND-ERR-014: The canonical contract is called "meaning only", its resolution rules are not said to bind, and derived canonical contracts are not placed (Errata)
- FND-ERR-015: Foundation's vocabulary: "source mapping", the Metric Directory read as run-time authority, and the registry marked active at run time (Errata)
- DEC-0e3c64: Observation Contract introduction (Decisions)
- DEC-136a23: Reader Observation Schema and Canonical Mapping (Decisions)
- DEC-1edaaa: Observation Contract as first-class family (Decisions)
- DEC-29c324: N:1 Metric Contract to Canonical Contract (Decisions)
- DEC-97bb94: N:1 Source Object to Canonical Object (Decisions)
- DEC-d72560: Business Field and Canonical Field split (Decisions)
- DEC-02f5a9: Business Concept Registry — vocabulary identity model, supersedes the BF/BO/CF primitives (Decisions)
- DEC-c7762c: Concept grounding of metric groups: the grounding additions (Decisions)
- DEC-47c3fb: One universal canonical contract per entity, meaning only; one Source-Canonical Contract Map per source type (Decisions)
- DEC-5b01b8: The Business Concept Registry is a dictionary for authoring only (Decisions)
- DEC-afedb9: Corrections, history, one active version and proof (Decisions)
- DEC-b53011: The canonical contract is the evaluation map in concept terms; the Source-Canonical Contract Map is wiring only (Decisions)
- DEC-49ea38: Canonical resolution binds at canonical evaluation; metric formulas aggregate across Canonical Objects (Decisions)
- DEC-69b802: Derived canonical contracts exist by design (Decisions)
- DEC-cb9d4f: Rulebook vocabulary (Decisions)
- DEC-e48fde: Record identity, admission checks, derived pins and final results (Decisions)
- FND-ERR-019: Foundation on record identity, admission checks, derived pins and final results (Errata)
- Business Concept Registry: the adopted vocabulary identity model (docs/implementation/business-concept-registry.md)
- The Invariants: The Invariants
- The Object Model: The Object Model
- The Evaluation Boundaries: The Evaluation Boundaries
- The Authority Model: The Authority Model
- Admission and Observation: Admission and Observation
- Canonical Evaluation: Canonical Evaluation
- Metric Evaluation: Metric Runtime
- Action Evaluation: Intervention and Action
- Data Model and Schema
- API Surface
- Contract Schemas reference
- Decisions: ADR Registry
- Errata: Errata Ledger
