---
id: product-specification
order: 27
title: "Product Specification: the product items moved out of the rulebook"
status: drafting
authority: authoritative
depends_on: [implementation-overview]
governing_sources:
  - "Owner, 2026-12-09: \"Yes, sort them\" and \"Yes, accept the sort\" (barecount-devhub DECISIONS.md S.1 and S.2)"
  - "Owner, 2026-12-23, decision 20, item 13 (barecount-devhub artifacts/chief/owner-decisions-2026-12-23.md)"
governing_adrs:
  - DEC-3b5831 (time zone of a legal entity; leaves the steps and timing for readmission and corrected results to this document)
  - DEC-47eff5 (two matching demo values before activation; leaves the reviewer's procedure and screens to this document)
errata_referenced: []
v2_sources: []
diagrams: []
---

# Product Specification

This document holds the product items moved out of the rulebook. They include settings, defaults and limits, schedules, alerts, retention and views. They also include the tenant admin's notes and workflows, and reviewer procedure. **Nothing in this document is a rule.** It changes no rule, and an item here is not a claim that the product does it today.

A part of a draft stays in the rulebook only if it passes two tests. It follows from Foundation, an invariant or an evaluation boundary. A machine can refuse its breach at a named place. Every other part comes here (owner, 2026-12-09, "Yes, sort them").

Record paths below are in the repository barecount-devhub. `DECISIONS.md` and `CHECK-CODEX-*.md` are in `artifacts/chief/rules-missing-ten-2026-12-08/` on branch `claude/rules-missing-ten` (commit `16794f25`).

## 1. Retention when a tenant is removed

From rule RL-49 (RUL-64a403). The owner, 2026-12-23, decision 20, item 13. The words left the rule with its version 3. The sentence:

> Removing a tenant follows a declared retention rule.

- **Still a rule:** RL-49 keeps that removing a tenant changes no demo world, locked reference or source.
- **To be built by:** TSK-6f858a, "RL-49 row 2: a declared retention tier for removing a tenant". The rule's database check row for "a retention tier" left with these words. It had no check.

Record: `artifacts/chief/prg10-act-words-exc-2026-12-23/BEFORE-AFTER.md`.

## 2. Settings of a Source Reading (ruled to move, still in RL-123)

The owner, 2026-12-10: "Yes, move the 5, keep RL-143, split RL-123". The split proposal sends part of RL-123 (RUL-25d33f) here. The part is: run schedule, retry policy, circuit breaker, error handling, alerts, time windows and rate limits on the Reader and the Connection. The proposal's text, written before the term "Source Reading" replaced "read run":

> The definition of a read run comes from the Reader and the Connection. The Reader declares the default: the schedule (time and frequency), the retry policy, the circuit breaker, rejection and error handling, and alerts. The Connection may change any of these values for its tenant, and declares what only a tenant has, such as allowed time windows (off-peak hours) and rate limits.

**The rulebook act for this split has not been made.** On 2026-12-23 RL-123 is in force at version 2 and still carries these words. The rule governs until it is changed.

Record: `artifacts/prg10/guidelines-proposal/RULE-CHANGES-2026-12-10.json` on branch `claude/prg10-guidelines-proposal` (commit `58b584b2`).

## 3. Items that decision records leave to this document

- **From DEC-3b5831 (answer M.1):** the steps and timing for admitting records again and issuing corrected results after a wrong time zone is corrected. They are not set out here.
- **From DEC-47eff5:** the reviewer's procedure and screens for the "not tested by the demo data" mark, with the written reason required by answer L.2. They are not set out here.

## 4. The sort of drafts A to M, and standard U

The quoted text below is the record of 2026-12-09. It is unchanged except that its headings sit one level lower. "Core" means the part that stayed in the rulebook. Its "not decided by the owner" and "NO RULE" statements are as of that day.

**Changed after the sort, for L and M:** the owner had Foundation amendments drafted for both (`DECISIONS.md` S.3). They are decided as DEC-47eff5 (L) and DEC-3b5831 (M). The rules that follow are RL-141 and RL-142, both in force. Where sections L and M below differ from those records, the decision records and the rules govern.

> The owner, 2026-12-09: "Yes, sort them" (DECISIONS.md S.1). These parts are product choices: settings, defaults and limits, schedules, alerts, what views show, the tenant admin's notes and workflows, and anything the owner never said. Each keeps the number of the owner's answer it rests on, or says "not decided by the owner". Taken unchanged from CHECK-CODEX-4-SORT.md. Nothing here is a rule.
>
> ### A. Currency of a legal entity — KEEP
>
> - Tenant declaration of functional currency and the setting’s no-default behavior. No numbered `DECISIONS.md` answer expressly sets that default policy. The admission refusal for an absent applicable assignment stays in the core.
> - Which record kinds and fields require local currency belongs in the admission contract. Earlier ruling, `SUBJECTS.md` row 12, puts the comparison at admission. The owner did not decide a record-kind inventory.
> - The August and annual reporting example, including separate INR and USD values. **1.1 A.** The substantive mixed-sum and per-currency behavior is also retained in the core.
>
> ### B. Starting fiscal year — NO RULE
>
> - Require the tenant to select a fiscal year, with scope beginning on its first day, and prevent business-record reads until selected. Apply the earlier-event exception for a confirmed opening balance where applicable, as specified in F. Earlier rulings, `SUBJECTS.md` rows 30–31. The proposed Reader and setting refusal wiring was **not decided by the owner**.
> - Count the subscription lookback in whole fiscal years preceding the current year on the choice day. Earlier choices remain possible within that limit. The plan supplies the number of years. **2.1 A, 2.2 A.**
> - Allow correction to a later starting year until a result is final or an opening balance is confirmed. Refuse a later choice once either lock applies. **2.2 A.**
> - If unread books from the old system cover part of the chosen starting year, balances begin in the next fiscal year. The rule concerns balances. Earlier ruling, `SUBJECTS.md` row 25, also distinguished in **2.3 A**.
> - The tenant admin records when the business began. Count from that day, report the short first-year total, and give earlier months no value rather than zero. **2.3 A.**
> - Require a books-complete declaration for each source company, or only where old books may affect the starting year, and use it to distinguish unread history from a new business. **Not decided by the owner.** This is a product evidence-design question.
>
> ### C. Closing day and time — KEEP
>
> - The tenant admin sets month, quarter and year closing times in the legal entity’s own zone. Default to end of day when no time is entered. **3.1 A** for the clock. End of day was stated in the question without objection. The admin workflow comes from the earlier rulings in `SUBJECTS.md` rows 14–15.
> - Defaults after period end are day 10 of month 1 for a month, end of month 1 for a quarter, and end of month 3 for a year. Latest permitted times fall at the ends of months 1, 2 and 9 respectively. Only open periods can move, and the new time must be in the future and within the limit. **3.2 A, 3.3 A.**
> - Apply the deadline at the tenant setting write. After the deadline, incomplete readings or a withheld total still leave the period open. **3.2 A** for the setting limit. The continued-open outcome follows the core.
> - Choose the first eligible cut-off with all required complete readings and a reportable total. For months ended before joining, use the first qualifying complete readings permitted by the declaration. Earlier rulings, `SUBJECTS.md` rows 14 and 20. The extension to historical quarters and years was **not decided by the owner**. Foundation sets eligibility and does not prescribe first-eligible scheduling.
> - Count late records in an open quarter or year through its own cut-off, including records that missed the final month. Compute from eligible inputs for that period. **3.1 A**, as stated in the question, and earlier ruling `SUBJECTS.md` row 17.
> - Apply the legal-entity clock specified in M to the setting. Any H exception to the source-time gate needs Foundation authorization. Adding an H UID to the technical scope was **not decided by the owner** and depends on a future rule.
>
> ### D. Daily check for deleted records — KEEP
>
> - Record the run kind. A regular run reads new and changed records. A complete run proves source state at one source time. A list check compares source record numbers against admitted **or refused** numbers, reads only numbers, admits no records and supplies no exit proof. The Reader definition declares support and timing for each kind. Leave the contracts unchanged. **4.1.**
> - Run the list check at least daily over open months and older records still contributing to an open balance. Other records are covered by complete readings before monthly closing. A deletion in a final month can be found at the next monthly closing for the still-open quarter or year. **4.1 and 4.1, scope.** Counting a month as open while any of its results is open was **not decided by the owner**.
> - Trigger a complete reading of the declared scope when a known number is missing from the source list. A complete reading may be limited to a month only if that month is the governed scope. The daily design comes from **4.1**. Limiting this follow-up to the affected month was explicitly left open. Settling all differences up to the complete reading’s source time follows the proved state and is a proposed implementation detail.
> - Running the list check after the regular run to avoid differences from new records, and allowing capture in lieu of the list check only if it captures **every** deletion at least daily. The capture-log alternative was discussed in **4.1**. The exact sequencing and exception test were **not separately decided by the owner**.
> - Alert on failed or partial runs or lost access, and report missed checks with the overdue runs. The earlier ruling in `SUBJECTS.md` row 23 supports a failed-check alert. **4.1** supplies the daily duty. The exact alert triggers, daily report and evidence shape were **not decided by the owner**.
> - Allow Connection overrides within the daily requirement. **4.1** discusses overrides within limits. Reconcile the product validation with RL-123’s current permission to change the schedule. The proposed RL-123 amendment and refusal wiring were **not decided by the owner**.
> - Targeted recovery of each number the platform lacks, and an exemption for a recorded permanent switch-off, were **not decided by the owner**. Neither is a current requirement. This follows CHECK-CODEX-3 where the FINAL technical scope still makes targeted recovery mandatory.
>
> ### E. Remarks and the register — KEEP
>
> - Show observed changes, deletions and late arrivals before and after closing, independent of whether a metric in use changes. For changes, only fields selected by the observation contract qualify. **5.1 A** for field selection. The before-and-after register is the earlier ruling in `SUBJECTS.md` row 34.
> - Show the source record, old and new values, and observation time. Keep entries factual and append-only, and give no new period value through an entry. **5.2 A** expressly preserves the entry. The exact fields, wording and write checks were **not decided by the owner**. Mark affected final results in the metric view, as described in the earlier rulings in `SUBJECTS.md` rows 13 and 34.
> - Let the tenant admin add an optional explanation and later append another. Show each beside the entry with the admin’s name and date, attributed to the admin. Allow no edit or deletion and let no act wait for an explanation. **5.2 A.**
> - Suppress register entries for readmission from preserved payloads after setup correction, and suppress late-arrival entries on the first reading of an earlier fiscal year. The exact register behavior was **not decided by the owner**.
> - Link later changes to affected confirmed opening balances and extend the Glossary term “remark” accordingly. `SUBJECTS.md` records that a later opening-balance discrepancy would be shown with a remark. The precise link and Glossary extension were **not decided by the owner**. The explicit Foundation remark requirement concerns final results.
> - Run a daily register completeness report listing missing entries and remarks. **Not decided by the owner.**
>
> ### F. Opening balance and its lock — KEEP
>
> - Use “opening balance” for the single-source-company confirmation workflow. The tenant admin confirms the complete outstanding position at the start of the start day, including unpaid items with their original dates. Record name, date and cut-off. Earlier rulings, `SUBJECTS.md` rows 24 and 32–33, support the move, lock and admin confirmation. The exact form fields and single-company restriction were **not decided by the owner**. Check completeness against an identified reading or proved cut-off as part of implementing the confirmation gate.
> - Show any difference between account balances and unpaid items before confirmation, allow confirmation with it, and record it on confirmation. **6.1 A.**
> - For the decided first-of-month move, use the held records at the old entity’s prior-month closing cut-off, identified by the source time of the closing reading for that company. The new entity’s balance waits for closing and confirmation. Preserve the unchanged old allocation and closed evidence so the old month’s sales stay whole. The new entity uses pre-move events through the starting position. **6.2 A.** The mid-month extension, including which closing cut-off controls and the treatment of events from move day, was **not decided by the owner**.
> - Readmit only affected records as required by RL-37, using preserved payloads. Apply start-day currency and fiscal-calendar selection under A and RL-42, preserving closed evidence. These are existing boundary obligations for the **6.2 A** workflow. The owner did not decide a separate readmission mechanism.
> - Route later source changes to the opening-balance remark treatment described under E. The precise confirmed-balance remark design was **not decided by the owner**. A later source change leaves the confirmation intact under the core.
> - Introduce a later-added balance kind with a new opening balance covering **all** kinds from the next fiscal year. **6.3 A.**
>
> ### G. A source company left out — NO RULE
>
> - Let the tenant admin record that a non-business source company is excluded, including one that previously counted. Identify the company, person, date and reason, and identify the decision on every affected result. Earlier ruling, `SUBJECTS.md` row 26, and **7.1 A** for previously counted companies and the decision reference.
> - A never-counted record outside the applicable scope withholds no total. After previous counting, keep final results and the confirmed opening balance unchanged. For open periods, stop counting the company’s records when a complete reading of the governed scope proves the exits and the empty rows stand. **7.1 A** for the open-versus-final outcome and decision trace. RL-63 and D govern the proof and withholding mechanics. Exact timing for ending the opening balance’s contribution was **not decided by the owner**.
> - The draft would refuse a result missing its exclusion reference or required exit evidence and would make the declaration the exclusive exclusion path, barring other filters, settings or code. **7.1 A** supports identifying the decision. The exclusive mechanism and declaration-write validation were **not decided by the owner**.
> - Restore a company through a new declaration and withhold affected open totals until a complete reading covers it. **Not decided by the owner.**
> - After permanent switch-off, an already-counted company has no next complete reading to prove exit. Its existing contributions therefore remain eligible in open periods, subject to independent withholding. Allowing a declaration to prove an exit, and fixing the records’ and balance’s contribution end date in that case, were **not decided by the owner**. The declaration-as-proof option requires a Foundation and DEC-e48fde R17 change.
>
> ### H. A source switched off for good — NO RULE
>
> - Allow the tenant admin to record permanent switch-off. Refuse it while the source still answers. Earlier ruling, `SUBJECTS.md` rows 27–28, supports recording switch-off and what follows. The exact liveness test and declaration-write refusal were **not decided by the owner**.
> - For an ended period, use the last complete reading if it passes C’s source-time gate, all other contributing sources have eligible complete readings, and the total is reportable. Identify the reading and switch-off declaration on the result. Earlier ruling, `SUBJECTS.md` row 27, supports last-reading closing with a remark. The specific reference fields and allowing a reading from before the declared closing moment were **not decided by the owner**. The latter requires a Foundation amendment.
> - Per source company, record either a business end date or a named replacement and takeover date. Until that records what happened, withhold open totals that can depend on uncovered events. Carry balances forward from a confirmed opening balance at takeover. Earlier ruling, `SUBJECTS.md` row 28. RL-63 supplies the withholding guard.
> - Permit takeover while the old source still answers. Count the old source through the day before takeover and the replacement from the takeover date. While readable, keep checking the old source for late entries dated before takeover, with C and D still applying. **8.1 A.**
>
> ### I. A record that can no longer be admitted — NO RULE
>
> - When a required record is unavailable from both the source and preserved payload, make the affected canonical run wait and identify the record. Use no guessed or manually entered replacement value. Earlier ruling, `SUBJECTS.md` row 6, plus RL-37 and RL-14.
> - The platform owner decides the case. For a never-counted non-business record, the tenant admin names it in the scope declaration and the affected result identifies the decision. Otherwise withhold every open total that can include it and preserve final results. **9.1 A.**
> - The declaration makes a never-counted record out of scope. Record no exit and release only the withholding attributable to that record. This is the technical application of **9.1 A** and RL-63’s includability test. Preserve other grounds for withholding.
> - The draft requires record, person, date and reason on the decision, refuses writes for missing authority or facts or for excluding a previously counted record, and retains boundary refusal evidence. **9.1 A** determines who decides and limits the approved exclusion. The exact fields and decision-write enforcer were **not decided by the owner**. The previously counted stopped-source extension is the unresolved G case.
>
> ### J. A definition holds for any company — KEEP
>
> - Author a company-independent definition with business meaning, a formula in business words and every input. Keep individual company, source-system, account-number and company-specific department references out of it. The exact required fields and company-specific wording check were **not decided by the owner**. RL-01 already prohibits source-system references and RL-102 keeps definitions in the reference-only Directory.
> - Do not change, narrow, rename or archive a definition simply because data is missing. The draft would require a reason and confirming reviewer for every new member version or archive, check required fields at the write, and have the reviewer assess the business rationale and record any refusal. **Not decided by the owner.**
> - Withhold only totals that depend on a missing or partly recorded input. A known zero stays a value. **J.1 A.** RL-63 already covers known incomplete totals. RL-04 governs gaps in other maps and the chosen-map field check at realization.
> - Establish coverage evidence through admitted data or a pinned coverage parameter. The proposed admin declaration would identify legal entity, record kind, missing portion and effective dates, with a possible prerequisite declaration before the first value. **J.1 A** settles the no-value result for known partial inputs. The declaration, its fields and the consequence of silence were **not decided by the owner**. They do not block the role-by-role realization rule.
>
> ### K. One calculation is one metric — NO RULE
>
> - The proposed test requires the same cases to yield values and fixed arithmetic to recover either value from the other throughout those cases. Inverse, complement, sign and unit changes are candidates only when they satisfy that test. Equal values observed in company data are insufficient. **Not decided by the owner.**
> - Keep one Directory member and make alternative names authoring or navigation references with no separate definition, contract or value. The proposed alias record stores the arithmetic, person and date. Refuse prohibited alias artifacts or machine-recognized equivalent duplicates at the Directory or contract write and leave a refusal record. **Not decided by the owner.** RL-102 already applies to evaluation and proof.
> - For every existing metric with the same inputs, require two invented cases where one value stays fixed and the other differs, and record the human definition review and any refusal. **Not decided by the owner.**
> - Preserve the approved names `human_capital_roi`, `number_of_business_entity_employees_per_hr_function_fte`, and `conversion_costs_as_a_percentage_of_cost_of_goods_sold` under RL-86. Earlier owner approvals are recorded in `METRIC-RULES.md` Q22. Exceptions or separate definitions under the proposed test were **not decided by the owner**.
>
> ### L. A value that never moves — NO RULE
>
> - A marked version stays inactive. Two distinct eligible demo values matching the expected reference can clear the mark. Any nonzero difference in the values can qualify, and a reviewer may retain the mark with a written reason. A retained mark still blocks activation. **L.1 A, L.2 A.** Implement the activation refusal only after the governing gate is amended, including for derived metrics.
> - The proposed status starts at the first proof, is derived from proof and review records with no manual edit, counts no missing value as a value, compares like-currency amounts without conversion, and cannot be cleared by tenant data. A single-value proof leaves the definition and version intact. Later demo evidence may demonstrate the second value for the same version. **L.1 A** establishes demo variation as the condition, and **L.2 A** establishes review retention. The precise lifecycle, currency test and same-version evidence model were **not decided by the owner**.
> - Do not change a formula or definition to make a value move. Reviewer inspection of small movements and the retained reason belongs to the review workflow. **L.2 A** supports the reviewer’s discretion and written reason. The separate authoring prohibition was **not decided by the owner**.
> - Define later evidence against RL-04’s single-proof requirement and `0076_demoed_gate.sql`. Amend Foundation’s Demoed and derived-metric provisions, DEC-afedb9 Decision 21 and RL-33 for the new gate. Publish the status, proof and review fields under RL-118 and RL-121 in the vocabulary and Glossary. The draft identifies `TRM-e2142f` for Demoed and `TRM-4963fb` for the withdrawn mark. **L.1 A, L.2 A** motivate this work. The exact amendments, publication and proof-record design were **not decided by the owner**.
>
> ### M. Time zone of a legal entity — NO RULE
>
> - Require one legal-entity zone, with no default and no business-record reads until set. Use that same zone across its sites. For a source moment, derive the entity-local business day. Preserve plain dates as supplied. **Time zone of a legal entity, A** in `DECISIONS.md`. Plain dates and the multi-site limit were stated in the question.
> - Distinguish source instant interpretation under the source contract from tenant-local date selection. Retain the source moment in the payload, define plain dates and moments in the admission contract, and refuse a required moment whose instant cannot be determined. Later attribution uses the recorded business date. The schedule zone remains a separate configuration, and C uses the entity’s clock for closing. **Time zone of a legal entity, A** and **3.1 A** settle the clock choices. The precise field inventory and refusal wiring were **not decided by the owner**.
> - The proposed setup versions apply from stated dates, preserve prior versions, name a corrected version and record the version used at admission. The proposed correction readmits affected records. Treating an incorrect zone as a recorded mistake would correct affected final results at their original cut-offs and preserve the originals. **Not decided by the owner.** The admission inventory, recorded-mistake list, RL-37 and ADR-e98827 Decision 6 need reconciliation before such a rule can proceed.
> - The proposed move or zone-change tie-break uses midnight in the earlier zone and floors the later business date at the start date. Preserve start-day selection for starting positions and specify which fields beyond the business-date field receive a derived local day. **Not decided by the owner.** The draft’s blanket ban on later zone use would conflict with the decided closing clock in C.
>
> No owner question blocks the six retained cores. The unresolved questions above govern product details or extensions that would need separate Foundation authority. Core lengths count the plain text inside each code block.
>
> | Rule | Verdict | Core length | Blocked by |
> |---|---|---:|---|
> | A | KEEP | 668 | — |
> | B | NO RULE | — | — |
> | C | KEEP | 417 | — |
> | D | KEEP | 503 | — |
> | E | KEEP | 332 | — |
> | F | KEEP | 560 | — |
> | G | NO RULE | — | — |
> | H | NO RULE | — | — |
> | I | NO RULE | — | — |
> | J | KEEP | 214 | — |
> | K | NO RULE | — | — |
> | L | NO RULE | — | Current Foundation activation criteria |
> | M | NO RULE | — | Current Foundation admission and recorded-mistake inventories |
>
> ### U. Moments are stored in UTC — PRODUCT STANDARD (owner "Yes, split it", DECISIONS.md U.2)
>
> - Every moment BareCount records is stored as an instant with its zone (PostgreSQL timestamp with time zone), and every database connection runs with TimeZone UTC. A business date is stored as a date, never as a moment. The preserved source payload keeps the source's own values (that part is rule RL-140). How moments are shown to people (entity zone or user zone) is a display setting. Checked 2026-12-09, platform database only: 581 timestamp with time zone columns, none without, 95 date columns, server TimeZone UTC.
> - Enforcement as an engineering standard, not a rule: a CI check over bc-db platform and tenant migrations that compares the catalog before and after applying them in scratch databases and fails a new or altered column of type timestamp without time zone or time; the same check over the tenant skeleton and the tenant fact tables that bc-core generates; connections set TimeZone UTC explicitly; zone-less source times are never handed to the database or to a JavaScript Date without a declared clock. See the fix task.
> - Open product question (M.3): how a source time without an offset is read, and whether admission refuses it when no clock is declared. Foundation gives time discipline to the Admission Contract, not the Source Contract. Not decided by the owner.
