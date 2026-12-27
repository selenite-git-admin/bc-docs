---
id: canonical-field-seeding
order: 54
title: "Canonical Field Seeding"
status: retired
authority: authoritative
depends_on: [the-object-model, the-contract-grammar, the-authority-model, business-vocabulary, metric-catalog, business-field-and-business-object-onboarding, data-model-and-schema]
governing_sources:
  - The Contract Grammar
  - Business Vocabulary
  - Metric Catalog
governing_adrs:
  - DEC-804874 (semantic_family column / D366; cited in a Governing source footer, TSK-ab351b)
  - DEC-3395bc (bc-docs SSOT cutover: the documentation layout, chapter list, voice discipline and editorial gates)
  - DEC-d72560 (D301 Canonical Field as 3rd contract primitive)
  - DEC-9d1f4b (D327 Shared dimension normalization)
  - DEC-69f09e (ISO 11179 naming discipline)
  - DEC-a17d0f (Semantic Definitions Authority — governing authority for CF/BF/BO certification)
  - DEC-b7affa (D404 G11 BF↔CF semantic-family compatibility gate)
  - DEC-a49413 (D407 SDA Phase 1 implementation profile — CF semantic_family advisory panel)
governing_sops:
  - legacy-v2/docs/sops/cf-seeding-sop.md
errata_referenced: []
v2_sources:
  - sops/cf-seeding-sop.md
diagrams: []
---

# Canonical Field Seeding

> **Retired procedure. Do not run it.** Canonical Field is retired for Business Concept under DEC-cb9d4f. The steps below are kept as history. To add a concept, use [Business Concept onboarding](business-field-and-business-object-onboarding.md).

> **Bridging note.** `Business Field` and `Canonical Field` are retired for Business Concept under DEC-cb9d4f (DEC-02f5a9, FND-ERR-013). `Business Object` is retired for entity under DEC-cb9d4f. The legacy `contract.business_field`, `contract.business_object`, and `contract.canonical_field` tables are retired and no longer in use. See The Contract Grammar and Business Concept Registry for the current model.

## Scope

This chapter records the governed sequence by which Canonical Fields (CFs) are admitted to the platform vocabulary. It names the demand signal that drives CF creation (metric formula variables), the naming rules that distinguish CFs from BFs, the role of the five shared dimensions in CF naming, the registration procedure (single and bulk), and the verification gate that confirms every metric formula variable has a corresponding registered CF. It records the boundary between Canonical Field Seeding and the contract families that consume CFs (Canonical Contract Creation, Metric Contract Creation). It records the as-built drift between the procedure and the platform's current CF state.

This chapter does not redefine the contract grammar that introduces CF as the third contract primitive (The Contract Grammar; DEC-d72560), the metric catalog that owns metric definitions and their formula variables (Metric Catalog), or the BF and BO vocabulary that CFs are explicitly distinct from (Business Vocabulary; Business Field and Business Object Onboarding).

**Governing source.** DEC-3395bc; The Contract Grammar.

## What a Canonical Field Is

A Canonical Field is a named, function-scoped field in the platform's metric vocabulary. The persistent store is `contract.canonical_field`. Each row carries an identifier (`canonical_field_id`), a globally unique `field_name` (snake_case), a `display_name`, a `function_code` (and optional `subfunction_code`), a `unit_type_code`, a `data_type`, a `role` (`input` or `output`), and a `description_text`.

CFs are the contractual binding between two vocabularies that the contract chain keeps separate. The source-side vocabulary (BF names) lives in source structure; the metric-side vocabulary (CF names) lives in metric formulas. The Canonical Contract `cc_field_mapping` translates between them. Without the CF as a third primitive, the chain has no place to record the translation; it has either source vocabulary or metric vocabulary, but not both.

A CF is not a BF. BFs are source-scoped (composed into BOs). CFs are metric-scoped (referenced by metric formula variables). They share no namespace. A CF named `accounts_receivable_balance` is metric vocabulary; a BF named `receivable_hdr_amount` is source vocabulary. The Canonical Contract translates between them via `cc_field_mapping`.

**Governing source.** The Contract Grammar.

## What the Procedure Produces

A Canonical Field seeding session produces:

| Artifact | Persistent store | Created by |
|---|---|---|
| Canonical Field rows for all formula variables | `contract.canonical_field` | Steps 4 or 5 |
| Updated coverage state | (derived from gap query) | Step 6 verification |

The procedure does not produce `cc_field_mapping` entries; those are created at Canonical Contract Creation. CF Seeding produces the CF rows that future CC creation will reference.

**Governing source.** The Contract Grammar.

## When the Procedure Runs

The procedure runs in three situations:

| Situation | Trigger |
|---|---|
| Before Canonical Contract Creation | CC Creation prerequisite check requires every CF the CC's `cc_field_mapping` will reference to exist |
| After Metric Registration | A newly registered metric carries formula variables whose names are the demand signal for CFs |
| After chain gap analysis | A chain status check (Chain Completeness and Verdict) reports L4 (CC mapping) gaps that trace to missing CFs |

The procedure does not run speculatively. Every CF is traceable to a metric formula variable or to a grain reference. The chapter does not admit CFs that have no demand signal.

**Governing source.** The Contract Grammar; Metric Catalog; Chain Completeness and Verdict.

## Prerequisites

| Precondition | Why it is required |
|---|---|
| Cognito authenticated session for a platform actor | CF mutations are `@PlatformOnly()` JWT-guarded |
| The bc-core canonical-field surface is reachable | The procedure writes via `POST /api/canonical-fields` and reads via `GET /api/canonical-fields` |
| Metric definitions are registered | Legacy `metric.metric_formula_variable` is retired under DEC-80eade. Metric formulas live in `mcf.*`. |

A precondition that fails is not bypassed. The procedure does not seed CFs from a speculative list; the demand signal is mandatory.

**Governing source.** The Contract Grammar; Metric Catalog.

## Step 1: Extract the Demand Signal

Legacy `metric.metric_formula` and `metric.metric_formula_variable` are retired under DEC-80eade. Metric formulas live in `mcf.*`.

**Governing source.** DEC-80eade.

## Step 2: Read Existing CFs

```
GET /api/canonical-fields?limit=<page-size>
```

The actor collects the registered set of `field_name` values.

**Governing source.** The Contract Grammar.

## Step 3: Identify Gaps

This gap query against `metric.metric_formula_variable` and `contract.canonical_field` is retired (DEC-80eade, DEC-cb9d4f).

**Governing source.** DEC-80eade, DEC-cb9d4f.

## Step 4: Register CFs Individually

For each gap, the actor calls:

```
POST /api/canonical-fields
{
  "fieldName": "accounts_receivable_balance",
  "displayName": "Accounts Receivable Balance",
  "functionCode": "finance",
  "subfunctionCode": "accounts_receivable",
  "unitTypeCode": "currency",
  "dataType": "decimal",
  "role": "input",
  "descriptionText": "Total outstanding accounts receivable at period end"
}
```

The required fields are `fieldName`, `functionCode`, `dataType`, and `role`. The optional fields populate the CF's metadata; a CF that is registered with only the required fields is still admissible, but later chapters (Metric Contract Creation, Chain Completeness and Verdict) treat the metadata gaps as drift.

**Governing source.** The Contract Grammar.

## Step 5: Bulk Register

For large gap sets, the bulk endpoint admits an array of CFs in a single call:

```
POST /api/canonical-fields/batch
{
  "fields": [
    {
      "fieldName": "accounts_receivable_balance",
      "functionCode": "finance",
      "subfunctionCode": "accounts_receivable",
      "unitTypeCode": "currency",
      "dataType": "decimal",
      "role": "input",
      "descriptionText": "Total outstanding accounts receivable at period end"
    }
  ]
}
```

The bulk endpoint enforces the same per-row validation as the single endpoint; an invalid row in the batch causes the row to be rejected with the rest of the batch admitted. The endpoint is convenience, not a discipline change.

**Governing source.** The Contract Grammar.

## Step 6: Verify Zero Gaps

This verification query against `metric.metric_formula_variable` and `contract.canonical_field` is retired (DEC-80eade, DEC-cb9d4f).

**Governing source.** DEC-80eade, DEC-cb9d4f.

## CF Certification

`Canonical Field` certification and the `/api/semantic-definitions/cf/*` workflow are retired under DEC-cb9d4f (DEC-02f5a9, FND-ERR-013). `contract.certification_record` is frozen deny-all (DEC-7f9597, recorded as frozen in DEC-fbc085). `bc-ai` is retired under DEC-ffee4e.

**Governing source.** DEC-cb9d4f, DEC-7f9597, DEC-ffee4e.

## Step 7: Submit for Review with proposed semantic_family

The `/api/semantic-definitions/cf/*` endpoints are retired under DEC-cb9d4f.

## Step 8: Preview SDA gates

The SDA gate preview endpoint is retired under DEC-cb9d4f.

## Step 9: Certify

The SDA certify endpoint is retired under DEC-cb9d4f. `contract.certification_record` is frozen deny-all (DEC-7f9597, recorded as frozen in DEC-fbc085). Legacy `l_node` tables and `LNodeSemanticService` are retired under DEC-b390ef.

## Step 10: Bulk Certification

The bulk certify endpoint is retired under DEC-cb9d4f.

## Step 11: Verify Certification Coverage

This SQL check against `metric.metric_formula_variable` and `contract.canonical_field` is retired (DEC-80eade, DEC-cb9d4f).

**Governing source.** DEC-80eade, DEC-cb9d4f.

## Naming Rules

The chapter codifies four CF naming rules. They are stated as the platform's discipline, not as recommendations.

| Rule | Form | Reason |
|---|---|---|
| CF names equal metric formula variable names | The demand signal is the source of truth for CF names | Top-down from demand, not bottom-up from source structure |
| Snake_case, globally unique | ISO 11179 naming per DEC-69f09e | The CF is a registry primary key and a JSON property name |
| Function-scoped | A CF lives in a business function (finance, supply chain, etc.); it does not live in a BO | CFs are metric vocabulary, not source vocabulary |
| Output CFs follow `{metric_short_name}_{property}` | The output CF for the DSO metric is `dso_days` | Establishes the link from the output to the metric that produced it |

A CF that is named with a BO prefix (e.g., `receivable_hdr_amount`) is a BF name, not a CF name. The chapter does not admit BO-prefixed names into the CF registry; the registration endpoint rejects them at the validation layer.

**Governing source.** The Contract Grammar; Business Vocabulary.

## Shared Dimension CFs

The five shared dimensions (`company_code`, `currency_code`, `language_code`, `country_code`, `unit_of_measure`; D294 in the v2 SOP shorthand) may be registered as CFs when metric formulas reference them in formulas or grain definitions. The CF name is the shared name verbatim, not a BO-scoped variant:

| Field | Value |
|---|---|
| `fieldName` | `company_code` (not `ar_company_code`) |
| `role` | `input` |
| `unitTypeCode` | `text` |
| `dataType` | `text` |
| `functionCode` | The function where the shared dimension is first needed, or a shared / common function code |

The shared dimension CFs unify multi-CC metrics. A metric that binds both `cc__receivable_hdr` and `cc__invoice_hdr` needs one grain key (`company_code`) that matches across both. The CC onboarding service normalizes shared dimensions in its `field_selection` per DEC-9d1f4b; this chapter governs the CF naming that the normalization expects.

**Governing source.** The Contract Grammar; Business Vocabulary.

## Quality Checks

The procedure enforces four checks the actor runs after every seeding session:

| Check | SQL form | Pass condition |
|---|---|---|
| No duplicate `field_name` | `SELECT field_name, COUNT(*) FROM contract.canonical_field GROUP BY field_name HAVING COUNT(*) > 1` | Zero rows |
| Every CF carries `function_code` | `SELECT * FROM contract.canonical_field WHERE function_code IS NULL` | Zero rows |
| Every `cc_field_mapping.cf_name` resolves to a CF row | `SELECT ccfm.cf_name FROM contract.cc_field_mapping ccfm LEFT JOIN contract.canonical_field cf ON cf.field_name = ccfm.cf_name WHERE cf.canonical_field_id IS NULL` | Zero rows |
| Every metric formula variable has a CF | The Step 6 verification query | Zero rows |

A check that returns rows identifies a violation; the violation is fixed before the chapter declares the session complete.

**Governing source.** The Contract Grammar.

## Boundary with Other Onboarding Chapters

| Chapter | Relationship |
|---|---|
| Business Field and Business Object Onboarding | BFs are source vocabulary; CFs are metric vocabulary. The two registries do not share names. The Canonical Contract translates between them via `cc_field_mapping`. |
| Source and Admission Contract Creation | No direct relationship; SC and AC operate on the source catalog, not on the CF registry |
| Observation Contract Creation | No direct relationship; OC operates on BF names (source vocabulary), not on CF names |
| Canonical Contract Creation | CC creation references CF names in `cc_field_mapping`; every referenced CF must exist before CC creation runs. CF Seeding is the prerequisite for CC creation |
| Metric Contract Creation | MC variables bind to CF names via `field_code`. Every input variable's `field_code` must be a registered CF |
| Metric Registration | The metric registration sequence registers `metric_definition` and `metric_formula` rows; the formula variable names are the demand signal CF Seeding extracts at Step 1 |

**Governing source.** Canonical Contract Creation; Metric Contract Creation; Metric Registration.

## Forbidden Patterns

The chapter records four forbidden patterns. They are forbidden because each one breaks the contract chain at a specific layer.

| Forbidden | Why |
|---|---|
| Auto-create CFs during CC creation | CFs are a contract primitive (DEC-d72560); they are explicitly registered through this chapter, not synthesized as a side effect of CC creation |
| Use BO-scoped names for CFs | CFs use metric vocabulary; the CC `cc_field_mapping` translates BF (BO-scoped) to CF (metric-scoped). A BO-prefixed CF collapses the distinction |
| Skip the verification step (Step 6) | Unverified CF seeding propagates gaps into CC creation (missing `cc_field_mapping` targets) and MC creation (unbound variables); the verification is the chapter's confirmation that the demand signal is satisfied |
| Seed CFs without a demand signal | Every CF is traceable to a metric formula variable or to a grain reference; speculative CFs accumulate as registry noise that later chapters cannot clean up |
| Backfill `semantic_family` directly via SQL | `contract.certification_record` is frozen deny-all (DEC-7f9597, recorded as frozen in DEC-fbc085), and SDA endpoints are retired under DEC-cb9d4f. |
| Treat a non-overridable SDA gate (G2a, G5, G6, G7-BF, G8-CF, G10 Class-A) as overridable | The SDA's non-overridable gates have no override path. Operator remediation is to fix the inputs and re-submit (DEC-a17d0f §4) |
| Use AI panel output as an autonomous certifier | `bc-ai` is retired under DEC-ffee4e. Human approval remains required, and AI verdicts never certify autonomously. |

**Governing source.** The Contract Grammar; Chain Completeness and Verdict; DEC-a17d0f; DEC-a49413.

## Drift Inventory

| Drift item | Form |
|---|---|
| Pre-D301 CFs | The platform contains CFs registered before DEC-d72560 formalized CF as the third primitive. Some pre-D301 entries carry incomplete metadata (`unit_type_code` missing, `subfunction_code` missing); they are valid for chain integrity but flagged for backfill |
| Output CFs lag behind output BFs | Output CFs (`{metric_short_name}_{property}`) are registered alongside output BF registration in Metric Contract Creation. Some early MCs registered output BFs without registering output CFs; the catch-up registration is queued |
| Constants are CF-shaped but not registered as CFs | A formula constant (e.g., `constant_percentage_multiplier`) is referenced in `metric_formula_variable` with `role: constant`. Constants are metric-local and do not require CF registration; the verification query at Step 6 excludes them by filtering `role IN ('input', 'output')` |
| Coverage drift between metric_formula_variable and canonical_field | The chapter's verification query is the authoritative coverage check. A coverage report that disagrees with the query result is using stale data |
| Existing pre-SDA CFs are uncertified | The pre-SDA CF corpus carries `status_code='draft'` and `semantic_family IS NULL`. Until SDA Phase 1 lands (DBCPs 1a–1f + bulk `draft → proposed` migration per DBCP-1d) and the bulk backfill (Step 10) is run, every new MC activation is refused by the Step 0 gate. The catalog cleanup is the unblocking item for resuming metric promotion (DEC-a17d0f §9) |
| D366 trace rows are all `not_applicable` | Cause is the same as above (no classified CFs → `CompatibilityFilterService` cannot fire any rule). Will self-clear as SDA certification fills `semantic_family` |

**Governing source.** The Contract Grammar; Audit and Activity Logging; DEC-a17d0f; DEC-a49413.

## Governing Decisions

| Decision | Scope in this chapter |
|---|---|
| DEC-a17d0f | **Governing authority** — Semantic Definitions Authority for BF / BO / CF / semantic_family identity, certification, provenance, supersession, aliases, Meaning-once. Defines the six-state lifecycle, gates G1–G10, override matrix, AI-as-advisory posture, and evidence schema |
| DEC-b7affa | Sibling amendment to SDA — adds gate G11 (BF↔CF semantic-family compatibility) at `cc_field_mapping` authoring time |
| DEC-d72560 | Establishes Canonical Field as the third contract primitive. **Superseded by DEC-a17d0f** on lifecycle / certification topics; kept here as historical context for the two-vocabulary model |
| DEC-9d1f4b | Establishes the shared dimension normalization rule that the CC onboarding service consumes; this chapter governs the CF naming the normalization expects |
| DEC-69f09e | Establishes the naming discipline this chapter applies to CF registration |
| DEC-a49413 | SDA Phase 1 implementation profile — specifies the multi-vendor advisory panel (Gemini Maker / OpenAI Checker / Claude Moderator) for CF `semantic_family` classification and the `cf_dedup` advisory for G2b. Sources advisory evidence under SDA §5; does not introduce new gates or alter the SDA lifecycle |

**Governing source.** Decisions: ADR Registry.

## References

- The Contract Grammar
- Business Vocabulary
- Metric Catalog
- Business Field and Business Object Onboarding
- Canonical Contract Creation
- Metric Contract Creation
- Metric Registration
- Chain Completeness and Verdict
- Data Model and Schema
- DEC-d72560: Canonical Field as 3rd contract primitive
- DEC-9d1f4b: Shared dimension normalization
- legacy-v2/docs/sops/cf-seeding-sop.md (predecessor SOP)
- DEC-3395bc: Onboarding


