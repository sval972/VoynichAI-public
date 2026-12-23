# E171: Source-free 32-class CTC probability and gradient audit

## Question and frozen design

Can the distinct literal export32 reader and decoder wrappers compute probabilities and training gradients correctly before manuscript fitting? The [protocol](../experiments/E171_export32_math_protocol_v1.md) and [registration](../data/metadata/E171_preregistration.json) precede the actual grid. The 32 classes preserve the original 30-class order and append apostrophe and colon, without reinterpreting any old model. This audit uses no manuscript inputs or fitted manuscript reader.

Nine fixed random score matrices cross one, two and three time steps with ordinary, punctuation-favored and punctuation-suppressed scores. Every one of the 32^T paths is enumerated independently, with adjacent repeats collapsed and blank removed. This gives exact complete-sequence probabilities and conditional frame occupancies. Seven targets per matrix include empty, both new signs, a repeated sign, an old class and a three-sign sequence. Every infeasible target is retained as an expected rejection.

## Exact probability result

| Matrix | Time steps | Paths | Collapsed sequences | Beam equals exact MAP |
|---|---|---|---|---|
| T1_ordinary | 1 | 32 | 32 | yes |
| T1_punctuation_favored | 1 | 32 | 32 | yes |
| T1_punctuation_suppressed | 1 | 32 | 32 | yes |
| T2_ordinary | 2 | 1024 | 962 | yes |
| T2_punctuation_favored | 2 | 1024 | 962 | yes |
| T2_punctuation_suppressed | 2 | 1024 | 962 | yes |
| T3_ordinary | 3 | 32768 | 28893 | yes |
| T3_punctuation_favored | 3 | 32768 | 28893 | yes |
| T3_punctuation_suppressed | 3 | 32768 | 28893 | yes |

Across all matrices, 101472 paths produce 48 feasible target cases and 15 expected infeasible cases. The numerical prediction is **PASS**: maximum loss difference 3.55e-15, maximum gradient-entry difference 2.44e-15, each against a fixed absolute tolerance of 1e-10. All infeasible cases reject rather than changing target or time length.

All 288 stored beam hypotheses are lower bounds on their exact collapsed-sequence masses. The selected beam transcript differs from the exact global maximum in 0 of these nine tiny examples. Agreement here cannot prove exact selection on long lines; pruning can remove paths. Sequence probability is not a probability that a visible physical glyph was correctly identified.

## Independent verification and preserved failure

Sixteen source-free fixtures verify added-class derivatives, exhaustive short paths, repeated-label blank requirements, common 30-class numeric embedding, lower bounds, literal mappings, bounded inputs, objective coefficients, clipped-Adam updates and native checkpoint roundtrips. The first fixture attempt before storage replacement had 15 passes and one Windows483 file-open error. Its source/output remain preserved; it was not a numerical failure and was not treated as a full readiness pass. The new attempt002 passes all 16 fixtures after the replaced-storage integrity audit.

Independent verification rebuilds all nine matrices and checks 89661 exact sequence masses with a separately implemented CTC graph recursion. It checks 3360 score derivatives using that independent graph, with maximum derivative error 2.09e-10, and all 288 beam bounds. All 11340 prior sealed paths pass. [Validation](../results/E171/v1/validation.json), target audits, decoder audits and [summary](../results/E171/v1/summary.json) preserve the data.

CTC and prefix decoding are established methods; this project makes no new-algorithm or broad novelty claim. Tiny exact cases and finite derivatives support numerical implementation correctness, not trained reading accuracy, physical glyph fidelity, historical allograph policy or source-rights clearance. No CAL, FINAL, unselected, author-test or native content is exposed. No GPU, Azure or publication is used.

## Next step

[E172](../experiments/E172_design_brief.md) proposes a separately registered reader fit using the literal punctuation-preserving FIT view. It must freeze membership, features, wrong-target donors, optimization budget, empty controls and predictions before updates. Previous failures remain unchanged; a later new-source evaluation needs a distinct frozen contract.

## Plain-language explanation

We are adding colon and apostrophe to a known-script reader's alphabet. Before training it, we checked whether the mathematics still works. We made tiny examples small enough to count every possible path through the reader and compared those exact answers with the software's calculations.

The maximum discrepancies were 3.55e-15 for loss and 2.44e-15 for training gradients. The registered check passed. Impossible repeated-character targets were rejected correctly. An earlier file-saving failure was kept in the record; the same fixture now passes after the storage replacement.

This shows that the software can handle the larger alphabet in these controls. It does not show that a trained reader will read a new manuscript, and it provides no Voynich translation. Next we can test the larger practice corpus with a separately registered model and still require a new-source test afterward.
