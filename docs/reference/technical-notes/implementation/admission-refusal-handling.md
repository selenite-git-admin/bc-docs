---
uid: admission-refusal-handling
title: Handling refusals at the admission boundary (design proposal)
description: "Design proposal for TSK-2607e2: how operators learn of records refused at the admission boundary, where per-run counts come from, what a review surface shows, and when a pattern of refusals should lead to an admission contract revision. It records what bc-core does today and puts proposals to the owner. Nothing is built."
status: drafting
authority: reference
date: 2026-12-25
project: bc-docs
domain: operations
subdomain: admission/refusal
focus: design
---

# Handling refusals at the admission boundary

*Design proposal, 2026-12-25. It is not authoritative. Nothing in it is decided, built or written to a database.*

## Purpose and status

The Admission boundary refuses a record that does not meet the declarations, and emits Evidence of the refusal. It creates no Source Object for that record. This note asks what the Control Plane does with those refusals.

The split is fixed by the task: the Reader definition and the Runner that executes it admit or refuse, and emit the proof. Watching that proof and acting on it belongs to the Control Plane. Nothing here adds a duty to the Reader.

The note holds to these rules:

- Evidence is emitted, never inferred (Invariant VI). Alerts and counts start from records that the boundary act wrote.
- Reads never trigger evaluation. Opening a list, a count or a ticket admits nothing.
- No admission is run again to audit it (Invariant V).
- Records, Evidence and contract versions are never altered (Invariant III).
- BareCount observes the source. It reports what it refused and why. It does not police or correct source records.

## What exists today

Read on 2026-12-25 from bc-core `origin/main` at `160bed87`. No database was read, so this note does not say which tenant databases carry the tables below.

### The judgement

`src/boundary/admission-batch.service.ts` judges each record. A record is accepted only when it passes every check. The checks are admission contract validation, the Observation Contract source filter, required fields, code translation and source date and time. The demo plane also checks the source key and its stamp.

### What a refused record leaves behind on the tenant plane

- A `progression.admission` row marked as not accepted.
- One Evidence object of type `admission_rejected` for the record, written when the record has a resolved run context. Its output names one refusal code, the first that applies.
- No Lineage.
- Rows in `progression.admission_refusal`, one per record, reason and field, with their scope rows. They name the run, the source entity and key, the admission contract version, the reason code, the field and the rule. They are written in the same transaction as the admission rows by `src/boundary/reader-runtime/tenant-admission-refusal.writer.ts`, and the tables refuse update and delete (bc-db `migrations/tenant/0008_tenant_refusal_records.sql`).

A tenant database without those tables is refused by name before any admission (`tenant-refusal-substrate.ts`). The demo plane keeps its own refusal records in the `demo` schema.

A request refused before any run starts, such as a legal entity with no dated time zone, is recorded in `progression.reader_request_refusal`. It belongs to no run and is in no run count.

### Run counts

The engine counts observed, admitted and refused records while the run executes.

- The run record keeps `recordsObserved`, `recordsAdmitted` and `recordsRejected`. They are written at close (`tenant-admission-run.service.ts`). The platform run record has the same three. The close writes zero for a count it is not given.
- On the tenant path, one run Evidence object of type `admission_run` carries the three counts, and a failed write fails the run (`src/boundary/orchestrator.service.ts`).
- The `admission_run_completed` event carries the same three counts.

### Who is told

- A run that fails raises a reader failure ticket (`reader-runtime.service.ts`).
- Refused records alone raise no ticket through the event path. The ticket consumer in `runtime-event.service.ts` looks for failure, deferral and run status keys, and the admission payload has none of them.
- `BoundaryTicketService.onAdmissionFailure` exists in `boundary-ticket.service.ts`. No caller was found.

### What an operator can read

- Run lists: `GET /api/admission-runs` (platform) and `GET /api/t/admission-run-logs` (tenant). bc-admin has an Admission Runs page.
- A platform summary, `execution.rejection_summary`, read by `GET /api/execution/rejections` and the bc-admin page at `operations/rejections`. The write is best effort, adds to a running counter, and happens only when the run object carries a contract id. Whether reader runs carry one was not verified.
- No controller was found that returns the per-record refusal rows. Canonical evaluation reads them (`tenant-standing-canonical-refusal.ts`).

### A difference to settle

[Admission and Observation](../../../operating-model/admission-and-observation.md) describes the outcomes `admitted`, `quarantine`, `warn`, `log` and `block`, and a batch threshold taken before Source Object emission. The batch path read for this note records accepted or refused, and no batch threshold was found in it. This note does not say which side should move.

## The questions

1. Who is told that records were refused, and when?
2. Where does the per-run count of admitted and refused records come from?
3. Where does an operator review refusals, and what do they see?
4. When should a pattern of refusals lead to an admission contract revision?
5. What thresholds apply, and how does a matter escalate?

## Proposed answers

Every item below is a proposal for the owner.

### 1. Alerting on refusal Evidence

**Proposal for the owner.** A Control Plane consumer of `admission_run_completed` opens or updates a ticket. It does so when a run refused records for a reason other than `source_filter_mismatch`. A record outside the declared slice is refused by design and should not call anyone. The run counts do not separate that reason, so the consumer reads the emitted refusal rows of the run.

The ticket names the tenant, Reader, source entity and admission contract version. It gives the reason codes, fields and counts, and says where to look. One open ticket per Reader, source entity and contract version, updated by later runs, keeps a repeated cause from filling the queue.

If the refusal rows cannot be read, the consumer records that it failed. It does not treat the run as clean.

### 2. Per-run counts

**Proposal for the owner.** The totals come from the run record, confirmed by the `admission_run` Evidence. No surface counts the source again or derives a total from logs or from missing Source Objects.

A breakdown by reason or field is a read of the emitted refusal rows. It counts distinct records, by source entity and record ordinal, because one record can have several rows. The sum across reasons can therefore exceed the refused total, and the surface says so.

A surface always shows the run status beside the counts. Zero refused on a failed run is not a clean result. Keeping the breakdown on the run record would be a database change. It needs its own design and the owner's yes.

### 3. The operator's review surface

**Proposal for the owner.** A read-only view reached from the run list:

- The run, its status and its three counts.
- Refused records grouped by source entity, reason and field.
- For each group, the admission contract version, any cited rule and sample source keys.
- In plain words, what was refused, where the declaration is, and what can be done.

The tenant view shows that tenant's refusals only. The surface offers no edit, no admit-anyway and no delete. A record is admitted only by a later admission act, which has its own Evidence and leaves the earlier refusal as it was.

### 4. When a pattern points at a contract revision

**Proposal for the owner.** Flag a pattern for review in two cases. First, the same reason and field recur under one admission contract version across three consecutive runs of the source entity. Second, a reason appears that the version had not produced before.

A flag is a question, not a finding. The cause may be the source data or a change in the source structure. It may be a missing tenant fact, such as a time zone, or a wrong declaration. The reason code narrows the choice. A person decides it.

Nothing changes the contract automatically, and no code relaxes a check to make refusals stop. A wrong declaration is corrected by authoring a new contract version through the governed contract route. Earlier versions and earlier refusals stay.

### 5. Thresholds and escalation

**Proposal for the owner.** Keep two things apart. A batch threshold in an Admission Contract is a declaration that decides what is admitted. An alert threshold only decides who is told. It changes no disposition.

| Condition in one run | Ticket severity |
|---|---|
| Refusals only for `source_filter_mismatch` | no ticket |
| Any other refusal | medium |
| More than half of observed records refused for other reasons | high |
| Same open ticket updated by three consecutive runs | high, and flagged for contract review |

The half-of-records line follows the severity rule already written in `onAdmissionFailure`. The numbers are starting values for the owner to change. Where they are declared is an open question.

## What this note does not decide

- Any change to the Reader, the Runner, an admission check or a refusal reason code.
- Any database change, route or screen design.
- Whether the `quarantine`, `warn` and `log` outcomes are built.
- Who may author a contract revision, or how it is approved.
- Handling of refusals at the canonical, metric or action boundaries.

## Open questions

1. Should the alert threshold be one platform value, or declared per tenant or per Reader?
2. Who receives an admission ticket: the tenant's operator, the platform operator, or both?
3. The write of `execution.rejection_summary` is best effort. Should it stay as a surface, or should review read only the emitted records?
4. Should a run keep an emitted per-reason count at close?
5. How should the demo plane appear on the same surface, since its refusal records are separate?
6. Which way should the outcome list in Admission and Observation and the batch path be brought together?
