---
uid: foundation-amendment-standard-metric-and-variant
title: "Foundation amendment proposal: standard metric, variant and view"
description: "Draft 1. Defines the standard metric (base or derived), the variant and the view in the Metric Directory Member family, with one test for each, so that a count of metrics always says what it counts. No invariant is added."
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

*Draft 1, 2026-12-08. Not an ADR and not Foundation text yet. The owner agreed the split on 2026-12-08 ("A: yes, this split"; DevHub TSK-a48151) and has not yet approved this text. One point is open (section 5).*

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
> **Variant.** A variant has the meaning of exactly one standard metric and differs from it only in one or more declared calculation choices. The calculation choices are a closed list: the length of the look-back window; the balance used, closing or average; the period compared with; annualisation; and the number N of a "top N" share. A variant has its own name, definition, metric contract and proof.
>
> **View.** A view shows a metric for a part, such as a region or a product, or for another reporting period. It changes no word of the definition. It is not a metric and has no definition, metric contract or proof of its own.
>
> **A different meaning is a different standard metric.** The meaning differs when any of these differs: the business entity, the amount or quantity measured, the records included, the date that places a record in a period, the kind of calculation, the unit, or the standard metrics used as inputs. Such a metric is never a variant, however similar its name or its value.
>
> - **Other names.** The same calculation under another name, or in another form that always gives the same information (a share of 60 % or 40 % of the rest), is one metric with another name. It is neither a metric nor a variant.
> - **The reference.** A variant names its standard metric by an explicit, pinned reference. A variant without one is refused. A variant is never the standard metric of another variant.
> - **The test.** The platform compares the variant with its standard metric part by part. A difference outside the closed list is refused.
> - **The choice of the standard.** Which calculation is the standard one is a recorded decision made on business meaning, never on the data of one company or source. A change of that choice is a new recorded decision; it rewrites no definition and no value.
> - **The end of a standard metric.** A standard metric with a variant in use is not retired before the variant is retired or is given another standard metric.
> - **Counting.** A count of metrics says what it counts. Standard metrics and variants are counted apart. A view is never counted.

Foundation holds no counts and no list of metrics.

## 3. Examples

Mira Foods is an invented company.

| Calculation | Kind | Why |
|---|---|---|
| Revenue of the period | standard, base | measured from records |
| Revenue by region; revenue by quarter | view | no word of the definition changes |
| Days Sales Outstanding (DSO) over 90 days | standard, derived | calculated from receivables and sales |
| DSO over 365 days | variant of DSO | only the look-back window differs |
| DSO on the average balance | variant of DSO | only the balance used differs |
| Share of the ten largest customers; of the five largest | standard; variant | only N differs |
| Share of the ten largest products | standard | another thing is ranked |
| DSO on sales without tax | standard | another amount is measured |
| Late payments by due date; by invoice date | two standards | another date places the record |

## 4. How it fits Foundation

- **Concept grounding (DEC-6187a8).** A group version has semantic references and typed governed parameters. A different semantic reference gives a different meaning. The closed list holds only choices that are parameters; a parameter outside the list, such as the sign, the unit or the kind of calculation, still changes the meaning.
- **One active metric contract version per member (DEC-afedb9).** This stays true because a variant is a directory member of its own, with a reference to its standard member.
- **Base and derived** keep the meaning they have for groups.
- **Breakdowns** are how a view by part is made. They already change no member.
- **Invariant I** (one meaning, evaluated once) is the reason for the rule. **Invariant IV** is the reason for the pinned reference. No invariant is added.

It also replaces one earlier working decision of the owner (DevHub TSK-dc3032, 2026-12-07, kind (c)): another look-back window was to be kept under its own clear name; it is now a variant. Kind (d), another amount or date, stays a metric of its own.

## 5. Open point

A metric that looks at **one part only**, for example on-time filing of payroll taxes beside on-time filing of all taxes. Section 2 makes it a standard metric, because the records included differ. Shown for every kind of tax, the same figures are a view. The owner has not decided this yet (metric question Q02, 36 names). Age bands follow the same answer.

## 6. What follows after approval

Each is its own act, with its own approval where one is needed.

1. The decision record, the next free `FND-ERR` number, and the text edits in `the-contract-grammar.md` and `docs/operating-model/metric-directory.md`, in one landing.
2. The Metric Directory: the kind and the reference in typed columns, and the refusals of section 2. This is a database change and needs the owner's separate yes. The unused `variant_discriminator_json` on the realization tables is not used for this: it is untyped, and it sits on the link to the metric contract, not on the definition.
3. The metric list and the Source Data Builder: every entry gets its kind.
4. The glossary: standard metric, variant and view.

## 7. Foundation gate (DEC-79b62f)

1. **Why this location?** B, contract semantics: the meaning of "one metric" is missing from the grammar.
2. **Why not an upper layer?** A, the source, says nothing about the identity of metrics.
3. **Why not a lower layer?** A label in the Builder or in a report would leave the platform counting in its own way.
4. **Design act or execution act?** A design act: a missing declaration.
