# E1239 — Agreement does not clear the spacing-selection benchmark

## Plain language

We asked whether accepting a line only when the two scan
directions predict exactly the same spacing gives more reliable
answers than accepting the most confident predictions from
one direction. All three policies selected the same number
of lines on each physical group.

The directions agreed on about 38% of lines in each
transcription. Agreement improved on forward confidence but
did not show a reliable improvement over reverse confidence.
The selected lines also missed the prespecified precision
benchmark in both transcriptions. This comparison leaves the
agreement policy unqualified for identifying reliable spaces.
It does not decide where the ink should be read as separated.

The next test changes the question. It will ask whether whole
spellings recur across leaves more often than alternatives
that preserve the fitted model's local spelling transitions.

## Frozen comparison

Freeze `dba61555d9`, `UNRESOLVED`, independent `AUDIT_PASS`.
Rates are equal-group exact recovery among accepted lines.
Differences are paired at the same group coverage.

| Contrast | ZL EVA | IT EVA |
| --- | ---: | ---: |
| Accepted lines, pooled | 256/670 | 565/1,467 |
| Agreement precision | .608 [.527, .689] | .493 [.422, .563] |
| Agreement minus forward confidence | .156 [.097, .221] | .076 [.039, .120] |
| Agreement minus reverse confidence | −.004 [−.092, .091] | −.040 [−.081, .002] |

Support passed in both views. Four ZL and three IT groups had
no selected lines. They contribute to coverage. This is a
selection comparison on the related TRAIN transcriptions.
It establishes no historical reading or certified breakthrough.

Five checks passed. Producer 4.37 s, auditor 4.59 s. Four sealed
numeric passes closed. See the
[protocol](../experiments/E1239_SELECTIVE_SPACING_PROTOCOL.md)
and closure.
