# E1222 — Fitted position weights leave the two-sided comparison unresolved

## Plain language

The earlier two-sided predictor scored worse when we simply replaced
its usual glyph frequencies with frequencies for each position. Here
we fitted the position weights after accounting for the four neighboring
glyphs. The start and end models still saw the same targets and word
lengths as the common reference.

The fitted end weights gave small positive gains in both
transcriptions, but both uncertainty ranges included zero. The
start-weight estimates had different signs. The test establishes
neither a gain nor equivalence. This closes the fitted-weight comparison
and leaves a different manuscript question open. Can a word's first
glyph help predict its final glyph even when the nearby spelling and
length are already known?

## Frozen outcome

Freeze `1b484c706c`, `UNRESOLVED`, independent `AUDIT_PASS`.
All 2,137 lines, 86 witness-specific groups, and 3,108/6,808 differing
targets remained. Equal-group bits per differing glyph and paired ranges.

| Witness | START over calibrated reference | END over calibrated reference | Calibrated over original pooled |
| --- | ---: | ---: | ---: |
| ZL | −.005537 [−.017200, .004857] | .009475 [−.006874, .027059] | −.005069 [−.011505, .001103] |
| IT | .005458 [−.002581, .013023] | .010006 [−.005445, .024144] | −.008884 [−.014529, −.003653] |

The shared calibration itself did not improve the equal-group
score in either view. It had small positive pooled estimates.
The calibrated reference is the frozen comparison for the two clocks.
Its performance limits what can be concluded about all possible
four-neighbor predictors. END over START was .015013 ZL and .004548
IT, with both ranges including zero. No further parameter choice
or selection is made from these outcomes. This comparison tests
conditional spelling, with no reading, meaning, or historical
mechanism established.

Four invented-data checks passed. The audit independently aggregated
contexts, verified the count arrays and fitted weights, and reproduced
every score and draw. Producer 8.47 s, auditor 10.07 s. Four exact
TRAIN frame and eight numeric archive passes closed. See the
[protocol](../experiments/E1222_CONDITIONAL_EDGE_WEIGHTS_PROTOCOL.md),
results and closure.
