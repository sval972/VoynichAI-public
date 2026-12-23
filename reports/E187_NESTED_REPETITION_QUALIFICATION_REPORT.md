# E187 — Nested literal repetition controls pass known-answer checks

2026-10-03. Invented texts only. Mathematical qualification, not a manuscript finding or decipherment.

## Question, method and results

Page vocabulary, line vocabulary and immediate word order are distinct. This study qualifies fixed controls that redistribute labeled word occurrences within page×length×boundaryrole or line×length×boundaryrole. Roles single/first/interior/last keep boundary geometry fixed. We count identical complete-token pairs at all within-line positions and at immediate same-line neighbors. There is no edit-distance rule, selected word, sound mapping or cross-line pair.

For a pair drawn without replacement from one stratum, equality probability uses the number of ordered equal-word donor pairs divided by the number of all ordered donor pairs. Separate strata are independently permuted, giving a corresponding cross-stratum probability. Summing rational expectations supplies a mean without assuming pair independence. Exhaustive occurrence permutations independently qualify the formula. Duplicate resulting texts remain in their correct occurrence weights.

| Invented case | Scope | Allocations | Observed all-pairs | Expected all-pairs | Observed adjacency | Expected adjacency | Word-movable slots |
|---|---|---:|---:|---:|---:|---:|---:|
| between_lines | page | 96 | 12 | 5.666666667 | 6 | 2.666666667 | 8 |
| between_lines | line | 4 | 12 | 12.000000000 | 6 | 6.000000000 | 0 |
| mixed_lines | page | 96 | 4 | 5.666666667 | 0 | 2.666666667 | 8 |
| mixed_lines | line | 4 | 4 | 4.000000000 | 0 | 2.000000000 | 4 |
| ordered_line | page | 24 | 6 | 6.000000000 | 2 | 2.000000000 | 4 |
| ordered_line | line | 24 | 6 | 6.000000000 | 2 | 2.000000000 | 4 |
| singleton_immobile | page | 2 | 1 | 1.000000000 | 1 | 1.000000000 | 2 |
| singleton_immobile | line | 1 | 1 | 1.000000000 | 1 | 1.000000000 | 0 |
| unequal_lines | page | 96 | 5 | 6.000000000 | 0 | 2.666666667 | 8 |
| unequal_lines | line | 6 | 5 | 5.000000000 | 0 | 1.333333333 | 3 |
| two_pages | page | 192 | 14 | 7.666666667 | 7 | 3.666666667 | 8 |
| two_pages | line | 8 | 14 | 14.000000000 | 7 | 7.000000000 | 0 |

All24rational mean comparisons over553occurrence allocations are exactly equal, and all47line-control allocations preserve the all-pair count. All four registered control predicates pass. The between-lines case demonstrates clustering relative to a page control; the mixed-lines case demonstrates suppressed adjacency relative to a line control. Neither effect uniquely identifies meaning or a production mechanism. Mobility can be zero even when labeled duplicate occurrences can permute.

12scientific fixtures pass. The independent verifier reconstructs literal cases/roles/strata and every donor ledger, counts equality directly over pairs, and derives equality probabilities from explicit allowable donor-position pairs. It does not import production pair code or case helpers. Original draft arithmetic total653was corrected to553before registration/outcomes; draft versions remain preserved. No new storage events, native/global corpus reads, source acquisition or held-out exposure.

## Interpretation and limits

The all-pair statistic measures within-line repeated-token concentration; it ignores order. The adjacency statistic measures literal neighbor repetition, rather than near-copying or character-edge coupling. Length/role conditioning deliberately narrows what can vary; immobile support remains in reports. These source-free examples qualify arithmetic and named controls, not the assumption that real manuscript words are exchangeable or that transcribed words are historically correct. No covariance, variance, exact manuscript tail or semantics follow from an expected count.

## Plain-language explanation

**Question.** Can we tell the difference between words sharing a line and words being placed immediately next to copies of themselves?

**Approach.** We made short invented texts and tried every permitted rearrangement. One control keeps a page's words fixed; another keeps each line's words fixed. Both preserve word lengths and line-end roles. We checked a formula for the average against those complete rearrangements.

**Findings.** The formula matches exactly in all24comparisons. The examples show that line clustering and immediate repetition can differ, including cases with less neighboring repetition than the control expects.

**Limits.** These are invented texts, so no result yet describes Voynich. Even a later manuscript difference could arise from writing habits, grammar, layout or transcription rather than revealing a translation.

**Next step.** Separately register a TRAIN-only use of the existing sealed manuscript archives, with two-sided comparisons, fixed permutations, explicit mobility and correction for multiple comparisons. Keep reserved text closed and report all outcomes.

[Protocol](../experiments/E187_source_free_pairs_protocol_v1.md), [validation](../results/E187/v1/validation.json), [complete case results](../results/E187/v1/summary.json), [future design](../experiments/E187_design_brief.md).
