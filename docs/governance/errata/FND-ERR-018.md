---
id: FND-ERR-018
title: "Foundation does not say where correctness comes from: at runtime no rule inspects a result, and results are compared only at proof"
status: open
authority: authoritative
affected: The Invariants (Invariant I, "Disallowed behaviors" and "Consequence"; Invariant VI, "Consequence")
temporary_governance:
  - DEC-b30e9b (decided 2026-12-02 under the owner's grant 2026-12-02T05-07-30-921Z-21e6c17c; the owner's ruling of 2026-12-02 about 03:27Z, and his ruling of 03:32Z on the contract grammar thresholds)
target_resolution: applied; the-invariants.md takes the sharpening texts below in its own later Foundation landing, under the owner's own grant, and this erratum closes then
opened: 2026-12-02
---

# FND-ERR-018 — At runtime no rule inspects a result; results are compared only at proof

*Filed open by the Chief (unit SES-b8164e), 2026-12-02, under the owner's grant on the bc-exchange desk: request 770, grant id `2026-12-02T05-07-30-921Z-21e6c17c`, text sha256 `21e6c17c7de17f6aa1947b683f35e1e3d14cc83d661e5389ba0354bcb7f807ce`. The grant approves filing this erratum as proposed in barecount-devhub `artifacts/chief/rule-amend-2026-12-02/FND-ERR-018-PROPOSAL.md` (commit `29d4027fdcc80d0f6676788bd916c5d01c3ff0e7`, file sha256 `374b558d8aa5c35abb5082baca5c62ceeaea93ed6f62e3707e7c231203f5bacd`), and states that the change of the Foundation text is its own later landing. FND-ERR-018 is the next free number after FND-ERR-017, checked against the files on bc-docs main `205f972a` and every open pull request branch on 2026-12-02. The Foundation chapter is not edited in this landing.*

## Contradiction summary

This is a sharpening, not a contradiction. Foundation does not contradict the owner's principle (DEC-b30e9b): "At runtime, no rule inspects a result to accept, refuse or alter it. Correctness comes only from the inputs (declared, pinned, admitted) and a deterministic evaluator. Results are compared only at proof, once per metric version, as a test of the mechanism, never as a gate on a live run." It also does not say it. Line numbers are at bc-docs main `205f972a`.

- Invariant I (`the-invariants.md`, "Behavior", line 60): "No other operation produces, modifies, or reinterprets meaning." This covers a gate that alters a produced result, but it does not name a gate that refuses one.
- Invariant V ("Consequence", line 140): "Historical outcomes cannot be reconstructed by rerunning the platform." This already forbids a run-time determinism check that reruns an evaluation. It does not say where correctness comes from instead.
- Invariant VI (line 163): "Evidence does not influence meaning. ... not operational inputs to what the platform is doing." This covers evidence, not a computed value.

So nothing says that correctness comes from declared inputs and a deterministic evaluator, and that results are compared only at proof.

| # | Where | The sharpening (text to add) |
|---|---|---|
| 1 | Invariant I, "Disallowed behaviors", one added line | A rule at runtime inspects a produced result to accept, refuse or alter it. |
| 2 | Invariant I, "Consequence", added sentences | Correctness comes from the declared, pinned and admitted inputs and a deterministic evaluator. A result is compared with an expected value only at proof, once per metric contract version, as a test of the mechanism. |
| 3 | Invariant I, "Consequence", added sentence (the owner's ruling of 2026-12-02 03:32Z on thresholds) | A threshold never accepts, refuses or alters the metric's value; it is how the next object (the Action Object) is evaluated, with the Metric Snapshot as its pinned input. |
| 4 | Invariant VI, "Consequence", added sentence | A comparison of a result with an expected value is an act of proof and is recorded as evidence of that proof. It is never a gate on a live run. |

No invariant is added or changed in meaning. This applies Invariants I, V and VI to the owner's ruling. The contract grammar keeps the Metric Contract "thresholds" (`the-contract-grammar.md` line 266) and the Intervention Contract "required threshold or comparison conditions" (line 285) unchanged: the owner ruled to keep both (2026-12-02 03:32Z), and row 3 says what a threshold is.

## Implementation behavior

The sweep behind DEC-b30e9b (barecount-devhub `artifacts/chief/p1-tracker/OWNER-POINT-INPUT-NOT-OUTPUT-SWEEP-2026-12-02.md`) found three rulebook rows with result-side wording, none enforced, and two mechanisms outside the rulebook that inspect results. DEC-b30e9b lists the five moves. The rule texts of RL-110, RL-125 and RL-33 that carry the principle were approved by the same grant; each rulebook version act is its own later request.

## Temporary governance

DEC-b30e9b governs until the Foundation text changes. A change that adds a result gate on a live run departs from DEC-b30e9b and from this erratum.

## Resolution state

Open. A later Foundation landing, under the owner's own grant (a design act under DEC-79b62f), adds the four texts above to `the-invariants.md`, and this erratum closes then.

## References

- DEC-b30e9b; DEC-79b62f; DEC-c48b0f
- The Invariants (Invariants I, V and VI); The Contract Grammar (Metric Contract "Purpose"; Intervention Contract "Purpose")
- barecount-devhub `artifacts/chief/rule-amend-2026-12-02/FND-ERR-018-PROPOSAL.md` and `RULES.md` (RL-110, RL-125, RL-33), commit `29d4027f`
