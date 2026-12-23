# E1182 Word age did not improve the registered stopping forecast

3 November 2026. Cycle 23 block 1 complete. Independent arithmetic audit passed.
Both registered positive criteria were missed. Native freeze `f99e9c1d37`.

## Plain-language account

Izumo's shelf uses a number on each tablet to decide whether a word ends. For
the same compartment and emitted glyph, longer words can meet more of those
thresholds. I tested whether that increasing chance of ending improved forecasts
of the remaining words on a line. Each model used the same glyph predictor.
One kept the chance of ending constant, one allowed it to rise with length, and
one allowed it to rise or fall. Each forecast used fits from other TRAIN leaves.

The increasing rule slightly trailed the constant rule in both witnesses when
each leaf counted equally. Allowing decreases brought no consistent improvement.
The pooled and equal-leaf summaries have different signs for the first contrast.
The equal-leaf measure and two-witness criterion were fixed before reading data.

The test concerns one fitted version of the threshold rule and a shared glyph
law. The first word and number of remaining words are supplied. Both witnesses
are related and the TRAIN leaves have been used before. The result leaves open
other fits and physical production rules. The next distinct test will assess
the shelf's glyph choice, which must also be independent of current word length
within a fixed compartment.

## Results

| Witness | Comparison | Equal-leaf bits/unit | Fixed resampling range | Pooled | Negative leaves |
|---|---|---:|---:|---:|---:|
| ZL | MONOTONE minus CONSTANT | −.001457284 | [−.005713467, .002351410] | .003138072 | 14/42 |
| IT | MONOTONE minus CONSTANT | −.001170886 | [−.005275190, .002018935] | .001738355 | 18/44 |
| ZL | FREE minus MONOTONE | .000083974 | [−.002686605, .003114194] | −.001526858 | 24/42 |
| IT | FREE minus MONOTONE | −.003173946 | [−.004747358, −.001654736] | −.002749373 | 33/44 |

The pre-effect gate passed. ZL had 8,983 supported events in 41 leaves with at
least ten such events, and IT had 22,972 in 43. All admitted events were scored,
including those outside the support gate. ZL included 670 lines, 42 leaves,
4,917 tail words and 22,792 units. IT included 1,467 lines, 44 leaves, 11,766
tail words and 53,168 units. Exclusions were three f2 lines per witness and 9 ZL
and 105 IT lines containing unsupported units. f7 was absent from the TRAIN
frames. Every excluded line identity and reason is recorded.

The three fitted laws use identical glyph probabilities, making the reported gains
differences in the stop factors of full tail forecasts. The independent exact
min-max calculation agrees with adjacent pooling on 11,673 fold/cell fits.
Both implementations agree on all eligibility identities, event trace hashes,
fit counts, line scores, support counts, group contrasts and 8,000 saved draws.
The five scientific checks passed. Producer 3.351 s and auditor 20.901 s.
424,519 decoded input bytes per phase. All four new derived TRAIN passes closed.
The study yields a scoped negative comparison. It supplies no language
identification, translation, or certified intermediate breakthrough.

Frozen protocol `experiments/E1182_SHELF_STOPPING_PROTOCOL.md` and raw receipts,
fit tables, outcomes and hashes in `results/E1182/`.
