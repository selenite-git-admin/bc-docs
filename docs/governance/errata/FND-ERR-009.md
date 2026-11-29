---
id: FND-ERR-009
title: "The engine falls short of the amended metric life cycle: it moves no tenant to a successor and sends no notice"
status: rejected
authority: authoritative
affected: The Contract Grammar §Lifecycle and deprecation policy, MCF Metric Contract family, and §Versioning and immutability on publish (as amended)
temporary_governance:
  - The Contract Grammar, MCF Metric Contract family and Versioning and immutability on publish (as amended); DEC-(platform-version record)
target_resolution: the engine is changed to match the amended Foundation (TSK-663b6b, TSK-d382f3, TSK-e2cf8b)
opened: 2026-11-22
---

# FND-ERR-009 — The engine falls short of the amended metric life cycle

## Contradiction summary

The Contract Grammar, as amended, says: a version of an MCF Metric Contract reaches `active` only
when it is Demoed, and each version is Demoed on its own; a metric is its Metric Directory
Member; a change within the member's grounded parts is a new metric contract joined to the one it
replaces by a supersession edge, and the prior version moves to `superseded`; a change of the
grain or a grounded part needs a new member version (DEC-6187a8); when the successor's version
enters `active`, the platform moves each tenant using the contract to it by a
recorded act at the moment of the notice, and each evaluation names the version it applies; a
change of meaning sends a critical notice, any other change that alters values sends a plain
notice, and a wording-only change sends none.

The engine does not yet do all of these things: since 2026-11-23 it requires Demoed, it already
makes a change a new contract joined by supersession, and the other respects stand as below. The engine is wrong and is being changed to match. The
Foundation text stays as amended.

## Implementation behavior

- **Demoed is now required for `active`; this respect is met.** When this entry was opened
  (2026-11-22), a version reached `active` when its chain check passed, and no check that the
  version was Demoed stood between `audit_pending` and `active`. Since bc-db
  `migrations/0076_demoed_gate.sql` (applied to the live database on 2026-11-23: ledger
  `infrastructure.schema_migration_event` event 81, id `c08da3ef-a554-4d16-b20b-f43b95ca3647`,
  `migration_sha256` `8c059ef8…ce127`, `git_ref` `e87e4aa2`, read 2026-11-29), the flip from
  `audit_pending` to `active` is refused unless the live admit names a Demoed record of that exact
  version (`c16_not_demoed_or_unbound`, now in `mcf.fn_customer_current_gate_refusal`, which
  `mcf.fn_mcv_state_transition_check` and `metric_audit.fn_intrinsic_decision_refusal` call). The
  record is historical; a check that its proof is still current applies to a new activation only
  and never undoes Demoed.
- **A change is a new contract joined by supersession; this respect is met.** Every metric
  contract has exactly one version, and a change is made as a different contract that supersedes
  it, which is what the amended text says (DEC-6187a8): the supersession edge
  `mcf.metric_supersession` names the predecessor and successor contracts and versions, its check
  `mcs_different_mc_chk` requires the two contracts to differ, and a contract can be superseded
  once. Since bc-db 0096 (ledger event 98, 2026-11-28) the successor may carry the metric's name
  and declares the version it replaces. bc-db
  `migrations/0099_mcf_version_correction_and_place_refusal.sql` adds a governed correction of a
  version before admission (ledger event 101, id `229f8a42-227d-4c12-8189-21124af3a38e`,
  `migration_sha256` `48c28933…c9775`, `git_ref` `7efb2ee8`, applied 2026-11-29T01:15Z, read
  2026-11-29; the file's header still reads DRAFT because the header records authoring, not the
  apply).
- **No tenant is moved.** A tenant asks for a metric by its metric contract. After a
  replacement, the old contract answers `unsupported`, and nothing moves the tenant to the
  successor. Each value carries its contract and version, but the version is the contract's
  current active version at the moment of evaluation, not one named by a recorded move.
- **No notice is sent.** The engine records two classes of change, `editorial` and
  `meaning_bearing`, not the three kinds the Foundation names. No service sends a notice to a
  tenant.
- **Contextual scores still gate a decision fed by the signed exchange.** The activation
  predicate `metric_audit.fn_intrinsic_decision_refusal` refuses a version whose decision arrived
  on the signed exchange feed (`feed_event_uid` present) when any contextual score is below 4 or
  the contextual decision is not `HIGH_CONFIDENCE` or `VERIFIED` (bc-db
  `migrations/0063_c8_rebase_intrinsic_decision_refusal.sql`, lines 127-136; applied to the live
  database on 2026-11-09, ledger event 69; still present in the live function body, read
  2026-11-29). A decision of the certification panel running inside the platform gates nothing there
  (the same file, lines 123-126). No task carries this respect yet.

## Temporary governance

The amended Foundation text governs. Nothing in this entry permits the behaviour described
above: an act that relies on it does not meet the Foundation, and the engine's present behaviour
is not accepted in the meantime.

## Resolution state

Rejected: the engine is changed to match the Foundation. Each task comes back to the owner as a
design first, and no engine change is made without his go:

- TSK-663b6b — becoming `active` requires the version to be Demoed, each version on its own.
  Met by bc-db 0076 (above).
- TSK-d382f3 — each tenant moved to the successor by a recorded act, each evaluation naming its
  version. Its "new versions in place" part is overtaken: a change is a new contract joined by
  supersession (DEC-6187a8; the owner, 2026-11-29).
- TSK-e2cf8b — the notice to each tenant by the kind of change, for contracts and metrics alike.

The entry is closed when the other two are built, the respect that no task carries yet is resolved, and the engine's behaviour matches the text.

## References

- DEC-(platform-version record) — the platform-version record of this amendment (The Authority
  Model, "A new platform version declared through ADR"); its uid is inserted when it is created
- The Contract Grammar — MCF Metric Contract family; Metric Directory Member family; Versioning
  and immutability on publish
- The Invariants — Invariant III (versions coexist; supersession changes future use) and
  Invariant IV (explicit references)
- DEC-c48b0f, DEC-025bfc, DEC-d5fb43 (as amended 2026-11-22)
