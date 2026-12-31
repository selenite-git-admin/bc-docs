---
id: errata
title: "Errata"
status: drafting
authority: authoritative
---

# Errata

## Purpose

The Errata Ledger is the single place where governed contradictions and version-gap exceptions live. An erratum records a case in which the platform's implementation diverges from a source of authority (typically Foundation) and names the ADR or chapter that temporarily governs the divergence until a target resolution is reached.

No chapter and no ADR may introduce a silent override of Foundation. Where an override is warranted, it is recorded as an erratum here. The Errata Ledger is the only admissible form of "X takes precedence over Y until Z" within v3.

## Entry schema

Each erratum is a separate file named `<FAMILY>-ERR-xxx.md`, where the family says what kind of source is contradicted:

| Family | Contradicted source | Resolution fields |
|---|---|---|
| `FND-ERR` | A Foundation statement | `temporary_governance` (the ADR or artifact that governs during the gap) and `target_resolution` |
| `ADR-ERR` | A stated fact or clause inside a decided ADR, without rewriting the ADR | `resolution` (what is corrected and where) |
| `GOV-ERR` | An applied-instance clause of a governance ADR that the substrate proves invalid | `temporary_governance` and `target_resolution` |
| `MCF-ERR` | A metric-context-framework implementation document | `temporary_governance` and `target_resolution` |

Common frontmatter:

```yaml
---
id: <FAMILY>-ERR-xxx
title: <one-line title>
status: open | adopted | rejected | deferred | closed
authority: authoritative
affected: <the statement, chapter, clause or ADR that is contradicted>
opened: <YYYY-MM-DD>
---
```

plus the family's resolution fields above. Body sections:

1. **Contradiction summary** — what the source says vs what the platform does or what is true
2. **Implementation behavior** — how the platform actually behaves
3. **Temporary governance** or **Resolution** — which artifact governs until resolved, or what is corrected
4. **Resolution state** — current status and expected path to closure
5. **References** — ADRs, chapters, Foundation sections, other errata

## Status lifecycle

- `open` — contradiction identified, temporary governance named, resolution not yet applied
- `adopted` — the platform's behavior is the correct behavior; Foundation will be updated to match in a future version
- `rejected` — the platform's behavior is incorrect; implementation is changing to match Foundation
- `deferred` — contradiction acknowledged, resolution postponed to a named future milestone
- `closed` — resolution applied, source of authority updated, erratum retained as historical record

## Current entries

One row per file in this directory; the frontmatter of each file is the authority for its row.

| ID | Title | Status | Affected | Governance / resolution |
|---|---|---|---|---|
| ADR-ERR-001 | D559 reference coherence over-constrained: polymorphic references have no fixed target | adopted | DEC-3d4304 (D559) — reference-kind coherence rule (typing CHECK + source-v1 grammar mir... | bc-core PR #672 (merge 3bb21a41, 2026-08-10) — three-surface amendment |
| ADR-ERR-002 | D569 overstated the authorship evidence: one SAP source contract IS authored | adopted | DEC-ea9bdc (D569) — SAP catalog contamination declaration, Rationale §2 | correction recorded here; D569's decision stands, its evidence sentence is amended |
| ADR-ERR-003 | D569 names the wrong mechanism: the SAP tables cannot be retired under the D564 expunge path | adopted | DEC-ea9bdc (D569) — title, description, and every body sentence citing the D564 carve-out | correction recorded here; D569's declaration stands, its named mechanism is superseded by DEC-e1312a (D570) |
| ADR-ERR-004 | DEC-41e4bc roster: twelve controllers amended to thirteen (UI split into Customer Portal and Admin Portal; Metrics & Onboarding renamed Metric) | adopted | DEC-41e4bc (D637) — decision point 1, the roster | operator direction 2026-09-30, recorded in the design document (barecount-devhub PR 148, artifacts/controll... |
| ADR-ERR-005 | DEC-623f8f names an enforcer that does not exist and two automations that were never built | adopted | DEC-623f8f (D370) — rule 1 (the CI enforcer's name), rule 2 (stuck-proposed task spawne... | correction recorded here; the policy's eight rules stand; the live enforcer is scripts/docs-control/audit_a... |
| ADR-ERR-006 | DEC-a4e550 names a decision-file path that no longer exists | adopted | DEC-a4e550 (D221) — Decision, the sentence "All decisions are stored as markdown files... | correction recorded here; the decision stands; ADR files live at docs/governance/adrs/ADR-{uid}.md under th... |
| ADR-ERR-007 | DEC-38b354 housekeeping roster: three of the eight agents are retired (qa-patrol, mkdocs-maintainer, registry-refresh); task-triage folded, doc-staleness kept | adopted | DEC-38b354 — the "Agents migrated" list of eight | correction recorded here; the migration decision stands; roster of record is barecount-devhub src/lib/jobs.js (Chief ruling 2026-10-01, rationale TSK-52eec7) |
| ADR-ERR-008 | DEC-4c8bee states that no date basis other than the posting date exists; DEC-26f75a's optional period_aggregate anchor_field is one | open | DEC-4c8bee (D649) — Decision point 3, the date-basis meaning-label row | correction recorded here; the hybrid-corpus decision stands; date basis = declared anchor_field, else the posting date |
| ADR-ERR-009 | DEC-ca8943 states G2's date rule and G4's grain-contract rule as universal; both vary by gate shape, and pure compositions bind through their operands | open | DEC-ca8943 (D650) — Decision D2, the G2 and G4 rows of the entry-gate table | correction recorded here; the entry-gate decision stands; G2/G4 read per member class and gate shape; compositions bind by operands |
| ADR-ERR-010 | DEC-b5978c D5 keeps "filter semantics" in the panel; the filter class splits, and its structural (unsupported) sub-mode is a deterministic leaver | open | DEC-b5978c (D648) — Decision D5, the deterministic-leaver set and the "keeps filter semantics" clause | correction recorded here; the D5 decision stands; "filter semantics" = the semantic sub-mode only; the structural (not-in-CC) sub-mode leaves to the entry gate (G4 / TSK-93f0d0) |
| ADR-ERR-012 | DEC-ffbc24 §4 Layer-A premise wrong: company_id is already observed on the SO; no re-observe needed | adopted | DEC-ffbc24 (D673) §4 + §5/M-4 — the "company_id not observed / re-observe cost" claim | correction recorded here; the design stands; company_id is already declared+observed, the re-observe cost is zero, the G3 halt was currency_id (fixed by #959); guard in bc-core PR #963 |
| ADR-ERR-013 | DEC-eb612b §6.1/§7.1 cannot execute under D575: the proof-currency leg must be EMITTED at the act, read mcf-only on the served process | adopted | DEC-eb612b (D688) §6.1 (arm-S currency) + §7.1 (VALIDATED projection) — the read-time demo-plane re-derive of "the proof still projects current" | correction recorded here; the decision (BR1–BR6) stands; currency is emitted as mcf.demoed_bridge_proof_attestation (bc-db 0066) at the governed act and read mcf-only (bc-core credit-read path); R-4 bounds CO-store drift; checker v2 fail-closes non-period gates |
| ADR-ERR-014 | DEC-45200d: §6 fingerprint element is additive (not a basis version bump); §1 grammar omits the root-only admission the engine enforces | adopted | DEC-45200d (D690; bc-docs main `1290104`) — §6 "under a basis version bump" clause; §1 (Grammar) absent root-only rule | correction recorded here; the decision stands; event-CC element is additive (aggregate_as_of MCVs only, no stored verdict stales on serve); aggregate_as_of is root-only; realized by bc-core #1047 (`f7026d8f`) + bc-db #158 |
| ADR-ERR-015 | DEC-ffee4e point 3 names the wrong verdict word: the registry panel's rejection value is REJECT; REJECT_DEFECT is the metric panel's word | adopted | DEC-ffee4e — Locked point 3, the clause "verdict enum APPROVE_FOR_DRAFT \| OPERATOR_REVIEW \| REJECT_DEFECT" | correction recorded here; the decision (ported byte-compatible) stands; the registry panel's values are APPROVE_FOR_DRAFT, OPERATOR_REVIEW, REJECT; REJECT_DEFECT is the metric panel's word (DEC-09f86b) |
| FND-ERR-001 | Observation Contract outside six-family Foundation list | adopted | Foundation §2.2 (contract families) | DEC-0e3c64, DEC-136a23, DEC-1edaaa |
| FND-ERR-002 | Reader Observation Schema dual-layer | adopted | Foundation §3.3 (admission contracts) | DEC-136a23 |
| FND-ERR-003 | Metric cardinality is N:1 (Metric Contract to Canonical Contracts) | adopted | Foundation §6 (metric evaluation) | DEC-29c324 |
| FND-ERR-004 | Source-to-Canonical cardinality is N:1 | adopted | Foundation §4.3 (canonical evaluation inputs) | DEC-97bb94 |
| FND-ERR-005 | Object count: 4 progression plus 2 proof, not 7 or 8 | adopted | Foundation §2.2 (object taxonomy) | Chapter 2 (The Invariants), Chapter 3 (The Object Model) |
| FND-ERR-006 | Evaluation boundary count: four, not five | adopted | Foundation §2.3 and Foundation evaluation-boundaries.md | Chapter 2 (The Invariants), Chapter 3 (The Object Model), Chapter 5 (The Evaluation Boundaries) |
| FND-ERR-007 | Live authority-creating families outside the grammar taxonomy | adopted | The Contract Grammar §Artifact classification; The Authority Model §Foundation authorit... | DEC-c3e57f, DEC-c48b0f, DEC-02f5a9, DEC-149ab2, DEC-b5c7ff |
| FND-ERR-008 | Legacy five-state lifecycle stated linear/no-rollback; the implementing machine was looser | adopted | The Contract Grammar §Lifecycle and deprecation policy (legacy contract-family envelope) | DEC-5a9dee; scope corrected 2026-12-15 by FND-ERR-024 |
| FND-ERR-009 | The engine falls short of the amended metric life cycle: it moves no tenant to a successor and sends no notice | rejected | The Contract Grammar §Lifecycle and deprecation policy, MCF Metric Contract family, and §Versioning and immutability on publish (as amended) | the amended Foundation text; DEC-(platform-version record); TSK-663b6b, TSK-d382f3, TSK-e2cf8b |
| FND-ERR-010 | Metric groups are not grounded in governed concepts: the directory holds free JSON, unversioned concept references and aging buckets as canonical values | closed | The Contract Grammar, Metric Directory Member family; The Invariants I and IV; Metric Directory §6 items 2 and 4 | DEC-6187a8 (decided with DEC-45200d); Foundation and the directory chapter updated in the same landing |
| FND-ERR-011 | Metric groups lack the grounding additions: the measure's context, canonical values, one population, signed totals, the value basis, the counting key and carried parts are unstated, and an unmapped code is stored as empty | closed | The Contract Grammar, Metric Directory Member family; The Evaluation Boundaries, canonical and metric boundaries; Business Concept Registry §5 and §8; Metric Directory §6 item 3 | DEC-c7762c (amends DEC-6187a8 and DEC-61850f); Foundation and the chapters updated in the same landing |
| FND-ERR-012 | The grounding additions pin canonical contract versions on metric groups, and check values against the registry | closed | The Contract Grammar, Metric Directory Member family (one step and the event input; grounding additions 1, 3 and 8); The Evaluation Boundaries, canonical boundary refusal | DEC-47c3fb, DEC-5b01b8; Foundation updated in the same landing |
| FND-ERR-013 | Foundation places per-source content in the canonical contract, names a "Canonical Mapping" and a "Business Object" at the canonical boundary, and does not say what a correction does to history, what a proof binds, or what one active version means | closed | The Contract Grammar (Canonical Contract; Metric Contract; Versioning; Lifecycle; MCF Demoed; grounding addition 2); The Evaluation Boundaries (canonical and metric boundaries); The Invariants (V) | DEC-47c3fb, DEC-afedb9; Foundation updated in the same landing |
| FND-ERR-014 | Foundation calls the canonical contract "meaning only", gives its source joins and fields to the per-source map, leaves its resolution rules unbound, and excludes derived canonical contracts | closed | The Contract Grammar (Observation Contract; Canonical Contract; the Source-Canonical Contract Map; Corrections and history; what a proof binds); The Evaluation Boundaries (named rule; canonical boundary); The Invariants (I; a correction is not a replay); Canonical Evaluation; Contract Chain Assembly | DEC-b53011, DEC-49ea38, DEC-69b802; Foundation updated in the same landing |
| FND-ERR-015 | Foundation's vocabulary: "source mapping" stands alone, the Metric Directory and the concept registry read as run-time authority, and the contract kinds are not counted | closed | The Contract Grammar (Artifact classification; Metric Directory Member family; "source mapping"); The Evaluation Boundaries ("source mapping"); business-concept-registry.md | DEC-cb9d4f; Foundation updated in the same landing; no `metric_directory` read in served bc-core `99fd52cf` (src/boundary, src/evaluation, src/metrics, src/canonical) |
| FND-ERR-016 | Foundation sends a plain notice for a change that alters values without a change of meaning, lets a tenant record vary a contract, and returns one row per period | closed | The Contract Grammar (Common header; Versioning and immutability on publish, rows "Notice by kind of change" and "One answer per period"; Three-level governance) | DEC-56d140, DEC-3d5070, DEC-fea2a6 (decided); Foundation updated in the same landing |
| FND-ERR-017 | Foundation has a metric contract version bind concepts and never pin a canonical contract version: a metric contract version pins canonical contract versions and fields, and names no business concept | closed | The Evaluation Boundaries (Metric evaluation boundary); The Contract Grammar (Canonical Contract; Source agnosticism above the canonical boundary; Metric Contract; registry table; what a proof binds) | DEC-485cd0 (decided 2026-12-02, grant 772); Foundation updated in the same landing |
| FND-ERR-018 | Foundation does not say where correctness comes from: at runtime no rule inspects a result, and results are compared only at proof | open | The Invariants (Invariant I, "Disallowed behaviors" and "Consequence"; Invariant VI, "Consequence") | DEC-b30e9b (decided); Foundation updated in its own later landing |
| FND-ERR-019 | Foundation lets the canonical grain merge source records, checks values at canonical evaluation, pins derived inputs by entity only, and does not say when a result is final | closed | The Invariants (I, V, VI); The Object Model; The Evaluation Boundaries; The Contract Grammar; The Governed Selection | DEC-e48fde (decided 2026-12-07, grant 858); Foundation updated in the same landing |
| FND-ERR-020 | Foundation makes each total wait for every source, ties a usable Canonical Object to the one map version of the metric's proof, assumes that every source identifies a company, orders cut-offs over all sources, and dates every source record by a posting date | closed | The Evaluation Boundaries (Admission boundary, Inputs; Canonical evaluation boundary, Cut-off and Outputs; Metric evaluation boundary, Complete or withheld, and Open, final and corrected results); The Contract Grammar (Admission Contract, Body elements; Corrections and history, One answer per key) | DEC-e98827 (decided 2026-12-07, grant 859); Foundation updated in the same landing |
| FND-ERR-021 | Foundation lets a metric contract version become active on one matching demo value | closed | The Contract Grammar (MCF Metric Contract family, Demoed and Derived metrics); the Vocabulary (S7.5) | DEC-47eff5 (decided 2026-12-09, grant 872) |
| FND-ERR-022 | Foundation has no time zone for a legal entity, so a date with a time takes its day from how the source stores it | closed | The Evaluation Boundaries; The Contract Grammar (Admission Contract); The Object Model (Source Object); The Invariants (Invariant I) | DEC-3b5831 (decided 2026-12-09, grant 872) |
| FND-ERR-023 | Foundation lets a time-zone change give a business date before its start date, and dates a company's move between legal entities itself | closed | The Evaluation Boundaries (Admission boundary) | DEC-3b5831 Amendment 1 (decided 2026-12-10, grant 901) |
| FND-ERR-024 | Foundation omits the pending_provisioning state and records live lifecycle edges as legacy only | closed | The Contract Grammar (Common header, the governance.state paragraph; Lifecycle and deprecation policy, the contract-family envelope subsection); FND-ERR-008 | owner decisions 2026-12-15 Q1, Q2, Q3; DEC-3f6b1b; DEC-5a9dee; Foundation updated in the same landing |
| FND-ERR-025 | Foundation places the Business Concept Registry above the canonical boundary; it is a shared authoring dictionary that may hold a reference-only link to the source catalog | closed | The Contract Grammar (Source agnosticism above the canonical boundary; Vocabulary section); DEC-47c3fb Decision 5 and R5; RL-01 | DEC-ef91cc (decided 2026-12-16, grant 1008) |
| FND-ERR-026 | Foundation requires sixteen header keys of every contract family; a canonical contract has two, and a metric contract holds no free text | open | The Contract Grammar (Common header; Versioning and immutability on publish; Lifecycle and deprecation policy) | waits for the owner's approval; Foundation to be updated in the same landing |
| GOV-ERR-001 | DEC-97445d applied-instance clause (b): cross-feed registration supersession is structurally invalid | adopted | docs/governance/adrs/ADR-97445d.md (bc-docs main `4c63d79`) — Decision, applied-instanc... | bc-core metric_audit.fn_feed_registration_guard (DB guard — code is SoT for chain semantics), artifacts/met... |
| GOV-ERR-002 | DEC-97445d applied-instance clause (c): re-signing canary B is structurally impossible; the EXACT_REPROOF canary moves to a fresh subject | adopted | docs/governance/adrs/ADR-97445d.md (bc-docs main `4c63d79`) — Decision, applied-instanc... | AuditHub schema (bc_audit_dev audit_execution) — code/DDL is SoT for run/packet identity, docs/MEMO-Claude-... |
| GOV-ERR-003 | DEC-b7d74b retirement scope is broader than the evidence supports: the request lane stays | adopted | docs/governance/adrs/ADR-b7d74b.md (bc-docs main `31907fc`) — Decision, "WHAT IS RETIRE... | bc-core metric_audit.request_publication / metric-audit-request feed (code + substrate are SoT for the requ... |
| MCF-ERR-001 | First-real-M12 authorization DBCP: verdict-to-intake-status mapping is incorrect | adopted | docs/implementation/metric-context-framework-m12-first-real-run-authorization-dbcp.md (... | docs/implementation/metric-context-framework-m12-authoring-panel-dbcp.md (M12 design-blueprint; Step 8 + ou... |

## Governance of the ledger itself

Entries may be added only via a session that opens a DevHub change record. Entries may not be deleted; a closed erratum is retained as a historical record. Status changes are recorded in the erratum's frontmatter and noted in the session that applied the change.

## References

- Chapter 6 — The Authority Model (defines how the Errata Ledger fits into the authority ladder)
- Appendix F — ADR Registry (every erratum names a governing ADR)
- Foundation `system/foundation/patent/foundation-gaps.md` (v2 source for initial entries)
