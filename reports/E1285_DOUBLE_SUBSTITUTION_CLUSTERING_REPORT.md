# E1285 — The spelling model already expects most adjacent changes

## Plain language

We looked at neighboring words of equal length that differ
in exactly two glyph positions. The spelling model considered
every way to replace two glyphs in the first word. We compared
its predictions with two versions that give extra weight to
changes that sit together or to changes that are separated.

Adjacent changes were common. ZL had 88, compared with about
85 expected under the spelling model. IT had 205, compared
with about 201 expected. Neither weighting rule reliably
improved on that model. The observed counts alone give little
reason to add either fixed weighting rule.

## Frozen evidence

Freeze `a5c39c3a4d`. `UNRESOLVED`, independent `AUDIT_PASS`.
The gates passed with 115 ZL cases across 29 groups and 279
IT cases across 38 groups. There were 27 and 74 separated
cases. Observed and expected adjacent counts above are pooled
descriptive totals. The frozen score weights physical groups
equally.

| Contrast, bits per case | ZL mean [95% group range] | IT mean [95% group range] |
| --- | ---: | ---: |
| CLUSTER minus SPREAD | +.01483 [−.16795, +.19706] | +.02979 [−.12756, +.17549] |
| CLUSTER minus BASE | −.03956 [−.13241, +.05244] | −.03660 [−.11631, +.03854] |
| SPREAD minus BASE | −.05439 [−.14554, +.03671] | −.06639 [−.14064, +.01247] |

No law clears the .02-bit margin and positive lower ranges
against both rivals in both witnesses. The conditional test
supplies the donor, length and two-substitution event. It
cannot assess whether two-change words occur more often than
expected in the first place. It establishes no copying
mechanism, physical segmentation or meaning. The adaptive
TRAIN witnesses are related. No intermediate breakthrough
follows.

Four owned checks and both actual preflights passed. The
full-factor audit agreed with the local update calculation.
Four derived TRAIN frame and eight numeric passes closed.
Producer 5.31 seconds, auditor 6.13. See
[protocol](../experiments/E1285_DOUBLE_SUBSTITUTION_CLUSTERING_PROTOCOL.md)
and closure.
