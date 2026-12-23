# E1266 — The fitted near-edge interaction worsens line-order scores

4 November 2026. Cycle 39 block 2. Freeze `fdc56628ff`.
Outcome `UNRESOLVED`, independent `AUDIT_PASS`.

## Plain-language account

We asked whether a glyph just inside one word's edge helps predict
the glyph just inside the neighboring word. Each alternative line
kept the actual words, the lengths at each position, and the glyphs
at the junction itself. One rule learned preferences for combinations
of the two inner glyphs. Another used the same individual glyph
probabilities independently. A third gave each order equal weight.

The fitted combination rule scored worse than equal weighting in
both transcriptions, with both ranges below zero. It also scored
worse than the independent rule on average. The independent rule
and equal weighting did not separate reliably, so there was no
overall winner. The test gives a negative result for the fitted
combination rule without deciding whether simpler, specific
boundary interactions exist.

Next check a bounded copy-echo prediction, where neighboring inner
glyphs preferentially match. Review the earlier whole-word
similarity and repetition comparisons before selecting it. This
would test a fixed relationship without fitting a large table of
glyph combinations.

## Frozen evidence

| Contrast | ZL EVA, bits per line | IT EVA, bits per line |
| --- | ---: | ---: |
| Joint minus independent | −.6890 [−1.3476, −.1708] | −.2458 [−.5502, .0447] |
| Joint minus uniform | −.6015 [−1.2186, −.1265] | −.3426 [−.6074, −.0795] |
| Independent minus uniform | .0875 [−.0481, .2138] | −.0968 [−.2892, .0587] |
| Mutable lines / groups | 145 / 25 | 324 / 35 |
| Lines with varying interaction weights / groups | 111 / 23 | 244 / 34 |

Both gates passed and no line exceeded the cap. The joint
probabilities have exactly the same single-side marginals as the
independent probabilities. The comparison normalizes both rules
over the same complete orders. Sparsity, the fixed smoothing
and the supplied inventories limit how broadly the loss applies.

The audit reconstructed fold counts by subtraction, enumerated the
alternative orders independently, and reproduced the exact factors
and resampling summaries within rounding. Both receipts and output
hashes were verified. Four exact derived TRAIN frame passes are
closed. The views are related and TRAIN has been used adaptively.
No syntax, reading or intermediate breakthrough is established.
