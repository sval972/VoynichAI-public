_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1302 — The historical control did not reproduce the intermediate gain

## Plain language

In the Voynich study, predictions improved when a two-glyph
variant had a possible intermediate spelling already on the
prediction used only older lines and considered every
possible spelling at two changes from a specified donor.
We checked readings that retain or expand abbreviation marks.

Neither historical reading reproduced the Voynich gain.
Both estimates were slightly negative, with uncertainty
ranges crossing zero. This comparison uses one known text,
with different spelling units and donor opportunities from
Voynich. It leaves the specificity of the pattern open.
The next native test can ask whether the actual connection
to the donor matters after accounting for any one-glyph
neighbor of the target on earlier lines.

## Frozen results

Freeze `0c006cc566`. The E1292 cohort and opportunity counts
reproduced. Both bridge gates passed. There were 1,577 FAC
pairs from 768 targets and 1,544 DIPL pairs from 737 targets.
Each reading covered 122 pages. There were 43 and 44
observed bridges, compared with 58.06 and 61.99 expected
under BASE. These pooled counts are descriptive.

| Contrast, bits per pair | FAC, marks retained | DIPL, marks expanded |
| --- | ---: | ---: |
| BRIDGE minus BASE | −.01006 [−.02357, +.00768] | −.01202 [−.02579, +.00390] |
| BRIDGE minus UNBRIDGED | −.00210 [−.02854, +.03433] | −.00543 [−.03242, +.02800] |
| UNBRIDGED minus BASE | −.00795 [−.02688, +.00516] | −.00659 [−.02445, +.00696] |

The means weight pages equally. Pooled BRIDGE minus BASE
was −.02167 and −.02386. No law beat both rivals in both
readings. The outcome is `UNRESOLVED`. The historical
readings share one source, and the E1300 native and E1302
historical magnitudes are not standardized to shared support.
This result supplies neither a language inference nor an
intermediate breakthrough.

Six owned checks and both metadata preflights passed.
Producer 17.05 s, independent audit 19.10 s. Four historical
archive passes closed. See
[the protocol](../experiments/E1302_HISTORICAL_INTERMEDIATE_PROTOCOL.md)
and the closure.
