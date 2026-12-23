# E1407 — Supplying c count reduces the Currier shortening advantage

4 November 2026. Cycle 67 block 2. Freeze `41786ef064`.
UNRESOLVED conditional outcome. Joint drop criterion passed.
Independent AUDIT_PASS.

## Plain-language account

Knowing Currier A/B previously helped predict how much a word would
shorten when glyph combinations were counted as single units. Here
we gave every forecast one extra fact, the number of `c` characters.
We kept the same 18,095 words and the same folio folds. Under the
chosen grouping rule, each `c` guarantees at least one unit of
shortening.

The matching cohort's advantage over pooling fell in both
transcriptions. Once the `c) count was supplied, one estimate was
slightly positive and the other negative. Both uncertainty ranges
included zero and allowed effects larger than the registered small
gap. This shows a drop under the tested forecasts. It leaves open
whether any practical advantage remains. Adding a count also splits
fitting cells into smaller samples. A next comparison can give the
pooled and separate forecasts the same fixed backoff for sparse
cells to see whether the drop is robust to that choice.

## Evidence

Equal-physical-group means in bits per word, with paired resampling
ranges. A positive drop means matching minus pooled was larger in
the original E1403 forecast than after supplying `c`.

| Witness | Words | Conditional matching minus pooled | Conditional matching minus opposite | Drop from E1403 |
|---|---:|---:|---:|---:|
| ZL | 5,206 | −.023306 [−.057935, .007438] | +.103790 [.040711, .165025] | +.087843 [.055947, .120560] |
| IT | 12,889 | +.012497 [−.008503, .034323] | +.120140 [.078442, .165296] | +.066974 [.041517, .094386] |

The original matching-minus-pooled gains were +.064537 ZL and
+.079471 IT. The paired drops met the positive lower-bound and
.01-bit point thresholds in both witnesses. Neither the residual
gain nor the small-gap rule passed. Four words had only one
permitted reduction under the supplied bound, one ZL and three IT.
These were included and contributed zero conditional differences.
The forecast also changes the lower edge of the permitted outcome
range. The result does not isolate the causes of the drop or
establish historical writing units. It falls short of an
intermediate breakthrough.

## Verification

Both paths checked all 2,257 line identities and their word
indices, exact reductions, the frozen E1403 group totals, and the
additivity of the paired contrasts. Direct off-fold fitting and
subtractive audit fitting with exact ratios agreed. Four sealed
derived TRAIN archive passes are closed.
