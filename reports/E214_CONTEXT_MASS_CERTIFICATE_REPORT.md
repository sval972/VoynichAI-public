# E214 — Exact score versus search failure certificates

2026-10-04. Complete independently checked diagnostic of fixed E212 outputs; no new decoder selected.

## Scope and mathematical meaning

For all1,504 sealed E212 outputs, compare the combined weight of the known answer T and selected stream S against total parsing-path weight Z. The graph sums every parsing path for each stream. These are conditional weights of E212's artificial score model, not probabilities of historical encryption or meaningful translation.

For wrong, disjoint streams, S>T proves the known answer cannot maximize combined stream weight. Switching from maximum-path selection to a perfect combined-stream maximizer alone cannot recover those answers under the same model. T>S proves the selected stream cannot be that maximizer, but some third stream may still win. T=S is inconclusive. T>Z/2 would guarantee the truth is the unique combined-stream maximizer; equality does not.

No encoders, language models, keys, coefficients, targets, thresholds or original source roles are changed. Prior adaptive FIT exposure remains; native/CAL/FINAL/unselected/SeedLing text stays closed.

## Registered result

Across all fixed strata: **1,128 score-defect certificates**, **16 search-defect certificates**, **360 inconclusive ties**, zero correct complete messages and zero truth-majority certificates. Every retained-positive/equal-or-disjoint mass consistency condition passes. In EACH natural .03 matching-bigram source/version, at least one score defect is present: the registered prediction **passes**.

| Natural .03 matching context | Messages | Wrong stream higher mass | Known truth higher mass | Tie |
|---|---:|---:|---:|---:|
| EN/v1 | 29 | 29 | 0 | 0 |
| EN/v2 | 29 | 29 | 0 | 0 |
| LA/v1 | 18 | 18 | 0 | 0 |
| LA/v2 | 18 | 18 | 0 | 0 |

These exact counts diagnose this model, not the prevalence of such failures in Voynich or another source. Both defects can coexist conceptually: a selected stream may be inferior to a third stream even when it exceeds the truth. The categories retain only certificates justified by the compared pair. No statistical significance, causal attribution or confidence threshold is fitted.

## Verification and next step

All13 fixtures pass, including a maximum-path/combined-stream counterexample, exact-half boundary, huge rational values, invalid disjoint/equal masses and exhaustive small partitions. A separate verifier reconstructs all1,504 certificates using cross-multiplied integers without importing the classifier, verifies strings/lengths and all64 strata. E212's original stream masses already have their own audit; that shared provenance is explicit. Storage guards complete with zero events.

Next register an explicit component/separator-loss channel graph and independently qualify it before testing the same known-answer ciphertexts. That revision is informed by these FIT outcomes; preserve old failures and do not represent it as fresh heldout evidence. No native language/key/translation established, Azure/reset/publication/contact.

## Plain-language explanation

**Question.** Does the decoder choose the wrong answer because it searches badly, or because its rules reward the wrong answer?

**Approach.** On messages whose answers are known, we compared the exact score of the real answer with the score of the guess, including every way of producing each reading.

**Findings.** In most outputs the wrong guess scores above the real answer. A better search alone cannot fix those cases under the same rules. A few cases also show a search problem.

**Limits.** This diagnoses an experimental model on artificial encrypted messages. It does not identify Voynich's language or explain the manuscript's original production.

**Next step.** Test rules that account for cipher components and missing spaces, then evaluate their recovery of known messages.

[Protocol](../experiments/E214_context_mass_certificate_protocol_v1.md), all64 strata, [audit](../results/E214/v1/validation.json).
