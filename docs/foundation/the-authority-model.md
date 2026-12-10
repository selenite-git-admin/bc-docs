---
id: the-authority-model
order: 7
title: "The Authority Model"
status: locked
authority: authoritative
depends_on: [the-invariants]
governing_sources:
  - "Foundation: Overview"
  - The Invariants
governing_adrs:
  - DEC-a4e550 (D221 decision-record-first workflow)
  - DEC-623f8f (D370 decision record hygiene policy)
  - DEC-633b2a (D334 UID vs D-code identifiers)
  - DEC-ebf0b4 (D268 session discipline and change records)
  - DEC-b7d985 (an owner ruling binds once it is written into the rulebook)
errata_referenced:
  - FND-ERR-001
  - FND-ERR-002
  - FND-ERR-003
  - FND-ERR-004
  - FND-ERR-005
  - FND-ERR-006
  - FND-ERR-007
  - FND-ERR-008
v2_sources:
  - system/foundation/index.md
  - system/foundation/patent/foundation-gaps.md
  - docs/decisions/index.md
  - CLAUDE.md (session protocol and decision record hygiene policy)
---

# The Authority Model

## Scope

This chapter defines the authority model under which platform documentation and decisions are governed. It defines the five-level authority ladder, the mechanism by which contradictions are recorded and resolved, the structure and lifecycle of Architecture Decision Records, the distinction between `DEC-xxxxxx` UIDs and `Dxxx` nicknames, and the patent's status as an evidentiary track rather than an operational one. It does not redefine the execution model described in The Invariants through The Evaluation Boundaries, the contract grammar described in The Contract Grammar, or the runtime systems that store governance records and session artifacts (DevHub and Governance).

## Authority ladder

The authority model has five levels (extended from three by DEC-5a9dee, which placed the two
previously implicit claimant classes — the generated enforcement map and the live substrate —
explicitly). A lower level does not silently override a higher level. Conflicts are resolved only
through an explicit higher-level decision, a Foundation Erratum, or both.

| Level | Artifacts | Governs | Change mechanism / conflict rule |
|---|---|---|---|
| Foundation | Foundation: Overview through The Governed Selection, and locked Foundation documents | Invariants, object taxonomy, grammar taxonomy (including admitted families and their state names; transition detail is delegated), and boundary model | Changed only through a decision record, a Foundation Erratum or a Foundation amendment |
| Decision records, Foundation Errata and the platform rulebook | Decisions, Foundation Errata, locked platform rules, and their governed source records | INTENT: decisions, supersessions, reversals, locked platform rules, and temporary authority over Foundation contradictions | Changed through new decision records, supersession pairs, Foundation Erratum state transitions and the governed rulebook act (RL-130). A platform rule never overrides the Foundation. A conflict goes to the owner as a Foundation Erratum or a Foundation amendment. |
| Generated enforcement map | `docs/reference/enforcement-surface-map.md` and sibling generated renderings. *Awaiting a rule: this detail stays until PRG-10 locks a platform rule that holds it, and that rule then replaces it (owner ruling L2, 2026-12-10)*. | WHAT IS ENFORCED: SQL bodies, transition matrices, gate logic — derived from substrate | Regenerated after every substrate change; a disagreement between the map and a decision record is a FINDING (drift) resolved by a decision record or a fix — never by editing the map |
| Live substrate | The running database objects: functions, triggers, constraints | FACT: what actually enforces | A map/substrate disagreement means the map is stale — regenerate; substrate wins as fact, the decision record level wins as intent |
| Descriptive layer | Sources and the Catalog through Risk and Vendor Management, appendices other than Decisions and Foundation Errata, SOPs, runbooks, development guides, and runtime read-model consumers | Operational detail, implementation description, audit mapping, and platform use | Updated through chapter editing and session records, subject to higher-level authority; never authority itself |

The ladder is distinguished by scope and by recording discipline. Foundation defines what the
platform is — it names identities, not enforcement. Decision records, Foundation Errata and locked platform rules define how change is
governed. The generated map is the bridge between intent and fact and must be regenerated, never
hand-corrected. The substrate is the fact layer. Descriptive layers explain how the governed
system operates. Operating doctrine, one line: **map beats memory, substrate beats map** —
with Foundation above both.

## Foundation authority

Foundation is the top authority level. All other artifacts are validated against it.

| Foundation subject | Canonical v3 reading |
|---|---|
| Execution invariants | Six invariants govern execution (The Invariants) |
| Authoritative object types | Six object types are recognized: four progression objects and two proof objects (The Object Model) |
| Grammar artifacts | Fifteen governed grammar artifacts are recognized (The Contract Grammar; extended by DEC-5a9dee under the authority-creation admission test) |
| Evaluation boundaries | Four evaluation boundaries produce authoritative state (The Evaluation Boundaries) |

Foundation does not change through descriptive editing. A Foundation-level change takes one of three routes:

1. A decision record.
2. A Foundation Erratum that names each affected Foundation statement.
3. A Foundation amendment on the owner's grant, recorded as FND-AMD-nnn in `docs/governance/amendments/`.

A change on any route also updates every affected Foundation chapter and every later chapter that depends on the changed rule.

The adopted errata register includes:

- `FND-ERR-001` Observation Contract outside the earlier six-family Foundation list
- `FND-ERR-002` Reader Observation Schema dual-layer arrangement
- `FND-ERR-003` Metric cardinality N:1
- `FND-ERR-004` Source-to-Canonical cardinality N:1
- `FND-ERR-005` Object count clarification
- `FND-ERR-006` Evaluation boundary count clarification
- `FND-ERR-007` Live authority-creating families (MCF, Business Concept Registry, Metric Directory) outside the grammar taxonomy until DEC-5a9dee
- `FND-ERR-008` Legacy five-state lifecycle stated linear/no-rollback; implementing machine allowed `review→draft` and `draft→active`

These errata do not lower Foundation authority. They record where the current canonical reading is governed while Foundation text is aligned.

## Decision records, Foundation Errata and the platform rulebook

The second authority level records decisions, locked platform rules and controlled divergence. Decision records state what was decided. The platform rulebook holds the locked platform rules, each locked by the governed rulebook act (RL-130). Foundation Errata record where a higher-level source and the current canonical reading differ during an alignment period.

### Decision record

An Architecture Decision Record documents one decision. The canonical identifier is a `DEC-xxxxxx` UID.

| Frontmatter field | Required | Purpose |
|---|---|---|
| `uid` | Yes | Canonical `DEC-xxxxxx` identifier |
| `title` | Yes | One-line decision statement |
| `description` | Yes | One-line summary used in scanning and registries |
| `status` | Yes | One of `proposed`, `decided`, `implemented`, `superseded`, `reversed` |
| `date` | Yes | Decision date |
| `domain` | Yes | Top-level domain classification |
| `subdomain` | Recommended | Finer domain classification |
| `focus` | Recommended | Aspect within the domain |
| `supersedes` | When applicable | Prior decision record UID superseded by this record |
| `superseded_by` | When applicable | Later decision record UID that superseded this record |

The decision record body uses these sections: Context, Decision, Rationale, and, where applicable, Consequences, Non-goals, and Sequencing. *Awaiting a rule: this detail stays until PRG-10 locks a platform rule that holds it, and that rule then replaces it (owner ruling L2, 2026-12-10)*. The full template is defined in Decisions.

### The Decision Identifier and the Decision Number

Each decision record may carry two identifiers. Only one is canonical.

| Identifier | Form | Canonicality | Use |
|---|---|---|---|
| Decision Identifier | `DEC-` plus six hexadecimal characters | Canonical | Primary key in registries, filenames, chapter references, code references, and frontmatter |
| Decision Number | `D` plus monotonic integer | Nickname | Human shorthand in conversation, commits, and session notes |

DEC-633b2a (D334) governs the dual-identifier model. Cross-references in chapters, decision record bodies, and code use the Decision Identifier (`DEC-xxxxxx`). The Decision Number (such as D268) remains a convenience label and is not the canonical key.

The allocator assigns both identifiers atomically. Sessions do not hand-author the Decision Number. *Awaiting a rule: this detail stays until PRG-10 locks a platform rule that holds it, and that rule then replaces it (owner ruling L2, 2026-12-10)*.

### Decision record hygiene

DEC-623f8f (D370) governs decision record hygiene. Four rules are especially important to authority handling.

| Rule | Enforcement | Effect |
|---|---|---|
| Supersession pair rule | Audit tooling and review discipline | A new decision record that supersedes an existing one updates the prior record to `superseded` in the same change |
| `closes:` commit token | Commit convention and optional automation | A commit implementing a decision record references its Decision Identifier so status transitions can be tracked. *Awaiting a rule: this detail stays until PRG-10 locks a platform rule that holds it, and that rule then replaces it (owner ruling L2, 2026-12-10)*. |
| Canonical reference rule | Authoring convention | Chapters, code, and registries use the Decision Identifier rather than the Decision Number |
| Proposed-age limit | Audit tooling | Decision records do not remain indefinitely in `proposed` state without resolution, reversal, or split |

Additional classification and naming rules are applied during authoring and registry review.

### Ledger of Foundation Errata

Foundation Errata holds the ledger of Foundation Errata. An erratum records a contradiction between a source of authority and the current governed reading, usually between Foundation text and the platform's current canonical interpretation.

| Erratum state | Meaning | Transition rule |
|---|---|---|
| `open` | Contradiction identified; temporary governing artifact named | Initial state |
| `adopted` | Current governed reading is accepted while the higher-level source is updated | Promoted from `open` when the reading is confirmed |
| `rejected` | Current implementation is incorrect and will be changed to match the higher-level source | Promoted from `open` when corrective direction is chosen |
| `deferred` | Contradiction acknowledged but resolution postponed to a named milestone | Promoted from `open` with explicit deferral reason |
| `closed` | Resolution applied and higher-level source aligned | Terminal state retained as history |

Each erratum identifies the affected authority source, the temporary governing artifact, and the target resolution version or milestone. *Awaiting a rule: this detail stays until PRG-10 locks a platform rule that holds it, and that rule then replaces it (owner ruling L2, 2026-12-10)*. Errata are not deleted. Closed errata remain part of the authority history.

## Descriptive layer

The descriptive layer carries operational and implementation detail. It includes later chapters in this documentation, reference materials other than Decisions and Foundation Errata, SOPs, runbooks, and repository-local guidance.

| Descriptive layer may | Descriptive layer may not |
|---|---|
| Describe runtime component behavior | Introduce a new invariant |
| Describe deployment topology, operational procedures, and audit mappings | Redefine an existing invariant |
| Render schemas, APIs, and data dictionaries from governed sources | Override a decision record without a new decision record |
| Explain how governed artifacts are used in practice | Contradict Foundation without a Foundation Erratum |

An apparent descriptive-layer override has only two valid explanations:

1. the chapter is describing a higher-level change already governed elsewhere, or
2. the descriptive text is incorrect and must be corrected.

## Patent as evidentiary track

Patent material is not part of the operational authority ladder. It is an evidentiary and historical track.

| Concern | Patent role | Operational authority |
|---|---|---|
| Platform concept and protected claim surface | Evidentiary and historical | Foundation plus governed decision records |
| Runtime component behavior | Informative only | Operating Model chapters and governing decision records |
| Contract shape and grammar | Informative only | The Contract Grammar and the Contract Schemas reference |
| Audit behavior | Informative only | Evidence and Lineage and preserved Evidence and Lineage |

Where patent language differs from current operational behavior, operational authority governs the platform. The difference is recorded in Foundation Errata or decision records when it affects the authority model.

Patent filings are not updated as part of routine operational evolution. Operational change is recorded through the authority ladder.

## Override and conflict handling

No lower-level artifact silently overrides a higher-level artifact.

| Conflict case | Required handling |
|---|---|
| Descriptive chapter appears to change an invariant | Not permitted. The chapter is corrected unless a higher-level governed change already exists |
| A decision record conflicts with Foundation | Requires a Foundation Erratum naming the affected Foundation statement and the governing decision record |
| A decision record supersedes a prior one | Requires supersession-pair update in the same change |
| Later chapter contradicts earlier chapter | Not permitted without an intervening higher-level governing record |
| Platform code or behavior conflicts with a decision record | Requires either a new decision record that reverses or supersedes the earlier one, or a code correction in line with the decision record |
| An owner ruling conflicts with in-force text | The ruling binds builders once a governing record at bc-docs main holds it. The governing records are the Foundation, a decided decision record, a locked platform rule, or an adopted or closed Foundation Erratum. Until then the in-force text governs, and a change that departs from it carries a Foundation-gate override (DEC-79b62f item 5) naming the ruling and the text. *Awaiting a rule: this detail stays until PRG-10 locks a platform rule that holds it, and that rule then replaces it (owner ruling L2, 2026-12-10)*. A recorded grant authorizes only the act it names (DEC-b7d985) |

Silent override is itself a governance defect. Intent does not change that classification.

## Recording a new decision

A governed change records every decision. The working rules hold the steps of that change (DEC-a4e550, DEC-ebf0b4).

## Chapter boundaries

This chapter has defined the authority ladder, the role of Foundation authority, the level of decision records, Foundation Errata and the platform rulebook, the Decision Identifier and Decision Number distinction, decision record hygiene rules, the patent's evidentiary status, override handling, and the rule for recording a new decision. It has deferred:

- DevHub runtime components that implement session discipline and decision recording (DevHub and Governance)
- Publication and browse surfaces for decision records and Foundation Errata (Frontend Experience)
- Compliance use of decision records and Foundation Errata (ISO 27001 Conformance and SOC 2 Conformance)
- Full decision record template and registry details (Decisions)

Subsequent chapters describe the runtime, platform, and control surfaces that operate under this model.

## References

- Foundation: Overview
- The Invariants
- DEC-a4e550: Decision-record-first workflow (Decisions)
- DEC-623f8f: Decision record hygiene policy (Decisions)
- DEC-633b2a: UID versus D-code identifiers (Decisions)
- DEC-ebf0b4: Session discipline and change records (Decisions)
- The ledger of Foundation Errata (Foundation Errata)
- The Invariants: The Invariants
- The Object Model: The Object Model
- The Contract Grammar: The Contract Grammar
- The Evaluation Boundaries: The Evaluation Boundaries
- Frontend Experience
- DevHub and Governance
- ISO 27001 Conformance
- SOC 2 Conformance
- Contract Schemas reference
- Decisions: the decision record registry
- Foundation Errata: the ledger of Foundation Errata
- CLAUDE.md: Session protocol and decision record hygiene policy
