---
id: source-and-admission-contract-creation
order: 55
title: "Source and Admission Contract Creation"
status: drafting
authority: authoritative
depends_on: [the-object-model, the-contract-grammar, the-evaluation-boundaries, sources-and-the-catalog, source-registration, admission-and-observation, contract-chain-assembly, quality-gates-and-chain-integrity, data-model-and-schema, api-surface]
governing_sources:
  - The Contract Grammar
  - Admission and Observation
  - Quality Gates and Chain Integrity
governing_adrs:
  - DEC-f4084d (D511 registerSourceStack; cited in a Governing source footer, TSK-ab351b)
  - DEC-3fe389 (D560 contract-identity doctrine; cited in a Governing source footer, TSK-ab351b)
  - DEC-3395bc (bc-docs SSOT cutover: the documentation layout, chapter list, voice discipline and editorial gates)
  - DEC-242d60 (D245 AC body purity; SC body declares structure only)
  - DEC-ca4c1e (D247 AC master shape locked, DQC integrated, GL/PL/TN scope prefixes)
governing_sops:
  - legacy-v2/docs/sops/contract-creation-sop.md
errata_referenced: []
v2_sources:
  - sops/contract-creation-sop.md
diagrams: []
---

# Source and Admission Contract Creation

## Scope

This chapter records the governed sequence by which a Source Contract (SC) and its paired Admission Contract (AC) are created against a registered source catalog object. It names the prerequisites the procedure assumes, the artifacts the procedure produces (one SC plus one AC, both versioned), the body keys an SC declares (per the SC body-purity discipline, DEC-242d60), the body keys an AC declares (per the AC master-shape discipline, DEC-ca4c1e), the quality gates the procedure enforces, the canonical SC and AC naming convention, and the bulk SC-plus-AC generation surface for system-scale onboarding. It records the boundary between SC-and-AC creation and the contract families that consume them (Observation Contract Creation, Reader Creation). It records the as-built drift between the procedure and the SC and AC state captured by the readiness baseline.

This chapter does not redefine the contract grammar that introduces Source Contract and Admission Contract as the entry-boundary contract families (The Contract Grammar), the admission and observation runtime acts (Admission and Observation), the source catalog the contracts reference (Sources and the Catalog), or the chain integrity rules that govern contract composition (Quality Gates and Chain Integrity).

**Governing source.** DEC-3395bc; The Contract Grammar.

## What the Procedure Produces

A complete SC-and-AC creation produces:

| Artifact | Persistent store | Created by |
|---|---|---|
| Source Contract identity | `contract.source_contract` | Step 1 |
| Source Contract version 1.0.0 (active) | `contract.contract_version` (with `category: source`) | Step 2-3 |
| Admission Contract identity | `contract.admission_contract` | Step 4 |
| Admission Contract version 1.0.0 (active) | `contract.contract_version` (with `category: admission`) | Step 5-6 |
| Activation transitions | `contract.contract_version_governance` | Step 3 and Step 6 |

The two artifacts are paired: every AC depends on an active SC. A standalone AC creation (without a paired SC creation) is admissible only when an active SC for the same source object already exists.

**Governing source.** The Contract Grammar; Admission and Observation.

## Naming Convention

> **⚠ SUPERSEDED by D560 (DEC-3fe389, 2026-08-14).** The semantic `sc__{system}__{table}` / `ac__{system}__{table}` names below are **RETIRED**. Under D560, a contract's UUID is its sole authority and it carries an **opaque per-family uid** (`sc-xxxxx` / `ac-xxxxx`) — no semantic name is minted, and dedup is on the identity tuple `(source_object_id, source_version_id)`, never the name. Meaning is resolved from structured attributes (source_version → system/flavor/version + object → table), never by parsing a name string. The table below is retained as historical context for the pre-D560 catalog; new contracts are born nameless via `registerSourceStack` (see *Authoring SC-and-AC Pairs* below).

The chapter records the historical (pre-D560) naming pattern (D289 in the v2 SOP shorthand):

| Artifact | Name pattern (RETIRED) | Display pattern (RETIRED) |
|---|---|---|
| Source Contract | `sc__{system}__{table}` | `SC {SYSTEM} {TABLE}` |
| Admission Contract | `ac__{system}__{table}` | `AC {SYSTEM} {TABLE}` |

**Governing source.** The Contract Grammar.

## Prerequisites

| Precondition | Why it is required |
|---|---|
| Cognito authenticated session for a platform actor | Contract mutations are `@PlatformOnly()` JWT-guarded |
| Source catalog populated (at least one Source System with Source Tables and Source Fields) | The SC binds a `source_object_id`; the AC references the SC and inherits its source object |
| Meta-schemas seeded (`barecount/source/v1`, `barecount/admission/v1`) | The chapter validates the contract envelope against the registered meta-schema; absence of the meta-schema rejects the create |
| The bc-core contract surface is reachable | The procedure writes via `POST /api/contracts` and `POST /api/contracts/{id}/versions` |

A precondition that fails is not bypassed.

**Governing source.** Sources and the Catalog; The Contract Grammar.

## Step 1: Create the Source Contract Identity

The actor selects a Source Catalog object (drilling Provider to System to Version to Module to Table) and submits the SC identity:

```
POST /api/contracts
Idempotency-Key: {act-key}
{
  "name": "sc__ecc__bkpf",
  "displayName": "SC ECC BKPF",
  "category": "source",
  "sourceObjectId": "<object-uuid>",
  "description": "Source contract for BKPF",
  "tags": ["BKPF", "ecc"]
}
```

The service validates that the source object exists, is not archived, and carries `catalogStatus: approved`. A draft or archived source object is not admissible at SC creation; the chapter does not admit an SC against a source object that has not passed Source Registration.

**Governing source.** Sources and the Catalog.

## Step 2: Create the Source Contract Version

The SC version 1.0.0 carries the contract envelope (`barecount/source/v1`) with a header (16 required keys per the structural-completeness discipline; D253 in the v2 SOP shorthand) and a body. The body declares the source-side structure only:

| Body key | Form |
|---|---|
| `table_code` | The source table code (e.g., `BKPF`) |
| `label` | The display label for the contract (e.g., `SC ECC BKPF`) |
| `source_system_version_id` | The Source Version identifier from the catalog |
| `module_code` | The Source Module code (e.g., `fi`) |
| `fields[]` | Array of field declarations with `field_code`, `label`, `type`, `nullable`, `z_extension` |
| `primary_key[]` | Array of field codes that compose the source table's primary key |

The SC body is pure declaration per DEC-242d60. It declares structure only; it does not declare runtime behavior, validation rules, or drift detection logic. Those concerns belong to the Admission Contract.

```
POST /api/contracts/{contractId}/versions
Idempotency-Key: {act-key}
{
  "$contract": "barecount/source/v1",
  "version": "1.0.0",
  "header": { ... },
  "body": {
    "table_code": "BKPF",
    "label": "SC ECC BKPF",
    "source_system_version_id": "<version-uuid>",
    "module_code": "fi",
    "fields": [
      { "field_code": "BUKRS", "label": "BUKRS", "type": "string", "nullable": true, "z_extension": false }
    ],
    "primary_key": ["MANDT", "BUKRS", "BELNR", "GJAHR"]
  }
}
```

**Governing source.** The Contract Grammar.

## Step 3: Activate the Source Contract Version

```
POST /api/contracts/{contractId}/versions/1.0.0/activate
Idempotency-Key: {act-key}
```

Each of these writes needs an `Idempotency-Key` header: one value of 8 to 200 characters with no surrounding space. The caller chooses the key, one per act. A missing key is refused with `act_id_required`, and a badly formed one with `act_id_malformed` (both 400).

Activation transitions `governance_state` from `draft` to `active` and writes a row to `contract.contract_version_governance`. The SC is then admissible as a reference for an Admission Contract or for a downstream Observation Contract.

**Governing source.** Quality Gates and Chain Integrity.

## Step 4: Create the Admission Contract Identity

The actor selects the active SC the AC will govern and submits the AC identity:

```
POST /api/contracts
Idempotency-Key: {act-key}
{
  "name": "ac__ecc__bkpf",
  "displayName": "AC ECC BKPF",
  "category": "admission",
  "sourceObjectId": "<same-object-uuid-as-SC>",
  "description": "Admission contract for BKPF",
  "tags": ["BKPF", "ecc"]
}
```

The service validates that an active SC exists for the same `sourceObjectId`. An AC identity created against a draft SC, an archived SC, or a source object with no SC is rejected.

**Governing source.** The Contract Grammar.

## Step 5: Create the Admission Contract Version

The AC version 1.0.0 carries the `barecount/admission/v1` envelope with a body that declares admission rules:

| Body key | Form |
|---|---|
| `source_contract_version_id` | The active SC version this AC governs |
| `rulebook_version` | The DQC rulebook version this AC honors (baseline `v1`) |
| `structural_validation` | Object with `expected_field_count`, `unknown_field_policy` (`warn` or `quarantine`), `missing_field_policy` (`warn` or `quarantine`) |
| `field_rules[]` | Array of field-level DQC rules, each with `rule_id`, `category`, `type`, `severity`, `action`, `description` |
| `record_rules[]` | Array of record-level DQC rules with the same structure |
| `outcome_thresholds` | Object with `warn_pct_limit`, `quarantine_pct_limit`, `action_on_exceed` (e.g., `hold_batch`); reports only |
| `validation_policy` | One of `warn`, `quarantine`, `block`; reports only |
| `max_observation_age` | ISO 8601 duration (e.g., `P30D`) |

A rule that checks the declared shape of a record may still quarantine: the declared type of a field (GL-003) and the uniqueness of a primary key (GL-007). The type is part of the declared shape, and a record's key is its identity. Every other field rule and record rule, `outcome_thresholds` and `validation_policy` report only. Each flags a record or a batch in the admission report. None refuses, quarantines, holds or alters a record or a batch, because no rule inspects a result at runtime (DEC-b30e9b, proposed). `structural_validation` stays: it checks a record against the declared shape, which is the input mechanism. The meta-schema `admission-v1` still lists `quarantine` as an `action` value for every rule, `block` and `quarantine` as `validation_policy` values, and `hold_batch` and `reject_batch` as `action_on_exceed` values. The change that limits `quarantine` to shape rules is pending.

The AC body is the bronze-layer DQC declaration; the master shape is locked at DEC-ca4c1e. Rules are scoped with three prefixes (D247 in the v2 SOP shorthand for the scope-prefix rule):

| Prefix | Scope | Authored by |
|---|---|---|
| `GL-*` | Global; applies to all entities | Platform actor |
| `PL-{table}-*` | Platform; applies per entity | Platform actor |
| `TN-{table}-*` | Tenant; applies per entity per tenant | Tenant via `contract_binding` |

```
POST /api/contracts/{contractId}/versions
Idempotency-Key: {act-key}
{
  "$contract": "barecount/admission/v1",
  "version": "1.0.0",
  "header": { ... },
  "body": {
    "source_contract_version_id": "<sc-uuid>",
    "rulebook_version": "v1",
    "structural_validation": {
      "expected_field_count": 166,
      "unknown_field_policy": "warn",
      "missing_field_policy": "quarantine"
    },
    "field_rules": [
      { "rule_id": "GL-001", "category": "completeness", "type": "not_null", "severity": "warning", "action": "warn", "description": "All fields not null" }
    ],
    "record_rules": [],
    "outcome_thresholds": { "warn_pct_limit": 10, "quarantine_pct_limit": 5, "action_on_exceed": "hold_batch" },
    "validation_policy": "warn",
    "max_observation_age": "P30D"
  }
}
```

**Governing source.** The Contract Grammar; Admission and Observation.

## Step 6: Activate the Admission Contract Version

```
POST /api/contracts/{contractId}/versions/1.0.0/activate
Idempotency-Key: {act-key}
```

The AC version transitions to `active`. The SC-and-AC pair becomes operative.

**Governing source.** Quality Gates and Chain Integrity.

## Authoring SC-and-AC Pairs over Admitted Source Objects (registerSourceStack, D560)

> **⚠ RETIRED (2026-08-14): `POST /api/contracts/generate-source-chain` (D289) is removed.** It minted **semantic** `sc__{system}__{table}` / `ac__{...}` names, which **D560 (DEC-3fe389) retired** — a contract's UUID is its sole authority; it carries an opaque per-family uid (`sc-xxxxx` / `ac-xxxxx`), and dedup is on the **identity tuple** `(source_object_id, source_version_id)`, never the name. Use `registerSourceStack` instead.

For system-scale onboarding (authoring SC-and-AC over already-admitted source objects), the platform exposes `registerSourceStack` at `POST /api/source-catalog/stacks`. It authors **one** object's SC/AC per call (born nameless → opaque uid), fail-closed if the object is absent or not an admissible `table`:

```
POST /api/source-catalog/stacks
{
  "dryRun": true,
  "spec": { "objectId": "<admitted source_object_id>", "activate": true }
}
```

A dry run returns the derived plan (field plan + envelope preview; the `names` field shows a semantic *placeholder* only — the real write mints the opaque uid) with no rows written. A live run creates the SC (born nameless — the repo mints an opaque `sc-` uid), authors the coupled AC (`ac-` uid), and activates both. Dedup is on the identity tuple, so a re-registration of the same object is a no-op (never a duplicate). Envelopes come from the shared `buildSourceEnvelope`/`buildAdmissionEnvelope` builders — D253-compliant `barecount/source/v1` / `barecount/admission/v1` — and honor the same gates as the single-pair procedure. For a batch, iterate objectIds (each object's admission owns catalog creation via the extract-admission flow; `registerSourceStack` never mints catalog rows).

**Governing source.** The Contract Grammar; D560 (DEC-3fe389) contract-identity doctrine; D511 (DEC-f4084d) registerSourceStack.

## Quality Gates

The procedure enforces six gates at the API surface.

| Gate | Where enforced | What it checks |
|---|---|---|
| Source binding | `POST /api/contracts` (SC and AC) | `source_object_id` references an approved, non-archived catalog object |
| Meta-schema validation | `POST /api/contracts/{id}/versions` | The `contract_json` envelope conforms to the registered `barecount/{family}/v1` meta-schema |
| Structural completeness | `POST /api/contracts/{id}/versions` | All required header keys (16) and body keys (7 for SC, 8 for AC) are present with valid values; partial envelopes are rejected (D253 in the v2 SOP shorthand) |
| SC dependency | `POST /api/contracts` (AC only) | The AC's identity creation requires an active SC for the same source object (D288 in the v2 SOP shorthand for the contract-creation framework) |
| DQC rule validity | `POST /api/contracts/{id}/versions` (AC only) | `field_rules[]` and `record_rules[]` conform to the eight DQC categories; rule identifiers honor the `GL-*`, `PL-*`, `TN-*` scope prefixes (DEC-ca4c1e for AC master shape; D247 for the scope-prefix rule). A shape rule (GL-003, GL-007) may quarantine; every other field rule and record rule, `outcome_thresholds` and `validation_policy` report only; the gate that limits the refusing values is pending |
| Governance state machine | `POST /api/contracts/{id}/versions/{version}/activate` | Transitions are `draft` to `review` to `approved` to `active`; `active` to `superseded` on a new active version; backwards transitions are rejected |

A row that lands in any of the contract tables without passing the corresponding gates is in the table but is not the platform's authoritative content. The audit substrate flags it for review.

**Governing source.** The Contract Grammar; Quality Gates and Chain Integrity.

## Review: A Source Contract Declares the Full Schema

A source contract declares the full available schema of its source entity. An observation contract selects, from that schema, the fields that one Reader flavor observes.

1. Read the source entity that the source contract version describes.
2. Confirm that the version declares the full available schema of that entity.
3. Refuse a version that declares a projected field set.
4. Leave the field selection to the observation contract of the Reader flavor.
5. Record the refusal in the review record.

**Governing source.** RUL-585be6 (full source schema in the source contract).

## Boundary with Other Onboarding Chapters

| Chapter | Consumes from this chapter | Does not consume |
|---|---|---|
| Observation Contract Creation | Active SC and AC pairs (for `source_references[]`); SC field declarations (for `field_mappings[].source_field` validation) | The AC's DQC rules; OC defers DQC reporting to AC at runtime |
| Canonical Contract Creation | Nothing directly; CC operates on BO composition, not on SC or AC | |
| Metric Contract Creation | Nothing directly; MC operates on CC bindings | |
| Reader Creation | Active SC (for `runtime.reader_binding.source_contract_id`) | The AC; the Reader binds the OC at the Flavor level, not the AC directly |
| Multi-Standard Onboarding | Nothing directly; multi-standard concerns vocabulary, not source contracts | |
| Tenant Onboarding | Nothing directly; tenant onboarding consumes contract bindings (`contract.contract_binding`) which reference active contracts |

**Governing source.** Observation Contract Creation; Reader Creation; Tenancy and Binding.

## Drift Inventory

| Drift item | Form |
|---|---|
| Drift detection lives in SC `header`, not body | DEC-242d60 moved drift detection out of the SC body to keep the body pure. The drift configuration carries on the SC header; older SCs created before the move may carry drift fields in the body and are flagged for migration |
| Tenant DQC rules under `TN-*` prefix not yet routed via `contract_binding` | The DTO admits `TN-*` rule identifiers in the AC body, but the runtime path that lifts tenant rules out of `contract_binding.extensions_json` and merges them into AC enforcement is partial; tenant DQC enrichment is a queued surface in Tenancy and Binding |
| Bulk surface skips silently on conflict | The bulk generation surface catches `ConflictException` (existing SC with the same name) and continues. The skipped SC does not appear in the live-run summary; it is logged at the service layer. An actor reviewing a bulk run reads the log to recover the skipped list |
| AC errors do not roll back the paired SC | A bulk pair where the SC creates but the AC fails leaves an orphan SC in the catalog. The orphan SC is admissible to a downstream OC reference, but the missing AC means admission rules are not enforced. The orphan is flagged for repair |
| Activate-immediately is the default | The wizard and the bulk surface activate the new version immediately by default. The chapter records this as a default; the actor may opt to leave the version in `draft` and run a separate activation step for manual review |

**Governing source.** The Contract Grammar; Tenancy and Binding; Audit and Activity Logging.

## Governing Decisions

| Decision | Scope in this chapter |
|---|---|
| DEC-242d60 | Establishes SC body purity; the SC declares structure only and drift detection moves to the SC header |
| DEC-ca4c1e | Establishes the AC master shape with DQC integrated, structural validation, and the GL/PL/TN scope-prefix rule |

Several adjacent governance points (D018 contract families, D246 AC body as DQC bronze layer, D252 AC structural validation, D253 structural completeness, D288 contract creation framework, D289 SC and AC naming convention) are referenced in the v2 SOP shorthand but do not have standalone ADR files in the reviewed source set; their record lives in `legacy-v2/docs/sops/contract-creation-sop.md` and in this chapter. New ADR files may be filed if the policies are restated outside the v2 SOP.

**Governing source.** Decisions: ADR Registry.

## References

- The Contract Grammar
- Admission and Observation
- Quality Gates and Chain Integrity
- Sources and the Catalog
- Source Registration
- Observation Contract Creation
- Reader Creation
- Tenancy and Binding
- Data Model and Schema
- API Surface
- DEC-242d60: AC body purity (drift moved to header)
- DEC-ca4c1e: AC master shape locked (DQC integrated, scope-prefix rule)
- legacy-v2/docs/sops/contract-creation-sop.md (predecessor SOP)
- DEC-3395bc: Onboarding


