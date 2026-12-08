---
uid: foundation-amendment-standard-metric-and-variant
title: "Foundation amendment proposal: standard metric, variant and view"
description: "Draft 3, after the auditor's gen-9cd935-01. Defines the standard metric (base or derived), the variant and the view in the Metric Directory Member family, with one test for each, so that a count of metrics always says what it counts. No invariant is added."
status: drafting
authority: reference
date: 2026-12-08
project: bc-docs
domain: metrics
subdomain: metric-directory/identity
focus: design
governing_adr: DEC-79b62f
---

# Proposal: standard metric, variant and view

*Draft 3, 2026-12-08, after the auditor's answer gen-9cd935-01 (CHANGES REQUIRED: the variant test, the view rule). Not an ADR and not Foundation text yet. The owner agreed the split on 2026-12-08 ("A: yes, this split"; DevHub TSK-a48151) and the rule for one part ("A: yes, if steered"). The owner has not yet approved this text.*

## 1. The problem

Foundation defines base and derived metric groups, members and breakdowns. It does not say when two calculations are one metric, two metrics, or one metric calculated in two ways. Each list therefore counted something else.

The Source Data Builder holds 1,753 entries under 925 names (read 2026-12-08):

```
sqlite3 "file:$HOME/bc-stack/state/source-data-builder/dwm-map.sqlite?mode=ro" "select count(*), count(distinct metric_name) from dwm_metric"
1753|925
```

Nothing records which entry of a name is the standard one, or whether the others are the same metric.

## 2. The proposed Foundation text

For `docs/foundation/the-contract-grammar.md`, Metric Directory Member family, after "Concept grounding of metric groups".

> #### Grammar commitment: standard metric, variant and view
>
> **Standard metric.** A standard metric is one business meaning with one definition. It is **base** when it is measured from the records of one business entity, and **derived** when it is calculated from other metrics.
>
> **Variant.** A variant has the meaning of exactly one standard metric and differs from it only in the value of one or more calculation choices. It has its own name, definition, metric contract and proof.
>
> **Calculation choices.** A calculation choice is a typed role on the definition. The list is closed. Each choice may have the stated effect and no other.
>
> | Choice | Values | The only effect it may have |
> |---|---|---|
> | Window | the length of a look-back window that ends at the evaluation point P | which records of the same population fall in the window by the same period anchor; a day-count constant declared as the length of this window moves with it |
> | Balance used | closing, or the average of closing balances at declared points | the points at which the same balance, by the same measure concept, is read |
> | Period compared with | the period offset of the earlier input of a comparison | the period for which the same input is read |
> | Annualisation | none, or the factor from the window to one year | a multiplication by that factor |
> | N | the number of a `top_n_share` | how many partitions, ranked by the same ranking concept, are added |
>
> **The test.** The platform compares a variant with the pinned version of its standard metric in this order:
>
> 1. **Set the choices equal.** Each calculation choice of the variant takes the value it has in the standard metric. An input that is a variant is replaced by its own standard metric, and this is repeated until every input is a standard metric.
> 2. **Compare everything else.** Every other grounded role, every governed parameter outside the list, every selection and every pinned semantic reference must be equal, role by role. Any difference is refused: the candidate is a different standard metric, however similar its name or its value.
> 3. **Find a difference.** At least one choice must differ, in the candidate or in one of its inputs. If none differs, the candidate is the same metric under another name.
>
> Meaning is compared only after step 1. A change of records, of reading points or of an offset that a choice brings about by its stated effect is therefore not a change of meaning. An input whose replacement leaves a difference in any other role fails step 2.
>
> **A different meaning is a different standard metric.** After step 1, the meaning differs when the business entity, the measure, the population or selection, the period anchor, the kind of calculation, the unit, the sign, or a standard metric used as input differs.
>
> **View.** A view is a value of a metric read by a period key, or by an output breakdown that the same metric contract version declares and its proof covers. It changes no part of the definition. It is not a metric and has no definition, metric contract or proof of its own. Nothing else is a view.
>
> **A selected part.** A member that selects governed values on an axis, or one age band, is a standard metric with its own metric contract and proof, and is counted as one. It is never turned into a view. A new member of this kind is authored only with a recorded reason: somebody steers by that part alone, a derived metric needs it as an input, or no declared breakdown can show it, as with an age band or a group without a total. Where a breakdown shows the part and no such reason exists, no member is authored and the part is read as a view.
>
> - **Other names.** The same calculation under another name, or in another form that always gives the same information (60 % paid on time, 40 % paid late), is one metric with another name. It is neither a metric nor a variant.
> - **The reference.** A variant names its standard metric by type, identity and version. A variant without this reference is refused. A variant is never the standard metric of another variant.
> - **The choice of the standard.** Which calculation is the standard one is a recorded decision made on business meaning, never on the data of one company or source. A change of that choice is a new recorded decision; it rewrites no definition and no value.
> - **The end of a standard metric.** A standard metric with a variant in use is not retired before the variant is retired or is given another standard metric.
> - **Counting.** A count of metrics says what it counts. Standard metrics and variants are counted apart. A view is never counted.

Foundation holds no counts and no list of metrics.

## 3. Examples

Mira Foods is an invented company.

| Calculation | Kind | The test |
|---|---|---|
| Revenue of the period | standard, base | measured from records |
| Revenue by region | view | the metric contract declares the region breakdown |
| Revenue by quarter | view | read by another period key |
| Taxes filed on time, by kind of tax | view | the metric contract declares the breakdown |
| Payroll taxes filed on time | standard, a selected part | recorded reason: the payroll manager steers by it alone |
| Receivables 31 to 60 days overdue | standard, a selected part | an age band is a gate of the metric contract, not a breakdown |
| Days Sales Outstanding (DSO) over 90 days, closing balance | standard, derived | receivables / sales of the window x days of the window |
| DSO over 365 days | variant | window 365 for 90, and the day count moves with it; set equal, nothing else differs |
| DSO on the average balance | variant | same receivables, read at more points; set equal, nothing else differs |
| DSO on the month's sales, annualised | variant | window and annualisation differ; set equal, nothing else differs |
| DSO on sales without tax | standard | set equal, the sales input measures another amount |
| DSO over 365 days on sales without tax | standard | the window is set equal, the amount still differs |
| Share of the ten largest customers; of the five largest | standard; variant | only N differs |
| Share of the ten largest products | standard | another ranking concept |
| Sales growth against the same month of last year; against the month before | standard; variant | only the period compared with differs |
| Late payments by due date; by invoice date | two standards | another date concept |

## 4. How it fits Foundation

- **Concept grounding (DEC-6187a8).** A group version has semantic references and typed governed parameters. A different semantic reference gives a different meaning. The closed list holds only choices that are parameters. Period offsets, constants and N are parameters in the grammar today; the look-back window, the balance used and annualisation need typed parameters of their own (section 6). A parameter outside the list, such as the sign, the unit or the kind of calculation, still changes the meaning.
- **One active metric contract version per member (DEC-afedb9).** This stays true because a variant is a directory member of its own, with a reference to its standard member.
- **Base and derived** keep the meaning they have for groups.
- **Breakdowns** are how a view by part is made. They change no member. **Selections** on axes and age bands stay members, realized role by role, as DEC-6187a8 and DEC-c7762c require.
- **Invariant I** (one meaning, evaluated once) is the reason for the rule. **Invariant IV** is the reason for the pinned reference. No invariant is added.

It also replaces one earlier working decision of the owner (DevHub TSK-dc3032, 2026-12-07, kind (c)): another look-back window was to be kept under its own clear name; it is now a variant. Kind (d), another amount or date, stays a metric of its own.

## 5. Evidence

Foundation at bc-docs `42c7e69cb4559c78a8eb94cef2aa5e3bbd669921` has no definition of either term. The full output is one line about another subject:

```
git grep -n -i -w -E 'variants?|standard metrics?' 42c7e69cb4559c78a8eb94cef2aa5e3bbd669921 -- docs/foundation
42c7e69cb4559c78a8eb94cef2aa5e3bbd669921:docs/foundation/the-contract-grammar.md:124:| `tenant_scope` | object | Scope metadata: `scope`, `provider`, `variant`. |
```

The platform database has a variant field that no row uses. Read on `bc_platform_dev`, 2026-12-08 08:53Z:

```
select (select count(*) from metric_directory.realization_event) as events,
       (select count(variant_discriminator_json) from metric_directory.realization_event) as events_with_variant,
       (select count(*) from metric_directory.realization_operative) as operative,
       (select count(variant_discriminator_json) from metric_directory.realization_operative) as operative_with_variant;
 6 | 0 | 1 | 0
```

## 6. What follows after approval

Each is its own act, with its own approval where one is needed.

1. The decision record, the next free `FND-ERR` number, and the text edits in `the-contract-grammar.md` and `docs/operating-model/metric-directory.md`, in one landing.
2. The Metric Directory: the kind, the reference, the calculation choices and the reason for a selected part in typed columns, and the refusals of section 2. This is a database change and needs the owner's separate yes. The field `variant_discriminator_json` (section 5) on the realization tables is not used for this: it is untyped, and it sits on the link to the metric contract, not on the definition.
3. The metric list and the Source Data Builder: every entry gets its kind.
4. The glossary: standard metric, variant and view.

## 7. Foundation gate (DEC-79b62f)

1. **Why this location?** B, contract semantics: the meaning of "one metric" is missing from the grammar.
2. **Why not an upper layer?** A, the source, says nothing about the identity of metrics.
3. **Why not a lower layer?** A label in the Builder or in a report would leave the platform counting in its own way.
4. **Design act or execution act?** A design act: a missing declaration.
