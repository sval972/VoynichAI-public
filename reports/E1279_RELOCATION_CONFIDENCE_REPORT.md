# E1279 — The relocation score lead is unresolved after calibration

## Plain language

The whole-word and short-gap models chose the agreed cut about
equally often, but the whole-word model gave it a slightly better
probability score. We tested whether that lead would survive after
giving each model a chance to calibrate its confidence. Each
confidence scale was learned from predictions on other folios.
Neither the predictions used to learn that scale nor the scale
itself had access to the folios it would score.

Calibration narrowed the average lead from 0.032 to 0.018 bits.
The remaining difference was below the preset practical margin
and its uncertainty range includes zero. The comparison also
did not establish equivalence. Calibration preserved every
preferred cut because it changed the size of each model's
preference while preserving its direction.

## Frozen evidence

Freeze `845ac82c8f`. `UNRESOLVED`, independent `AUDIT_PASS`.
All 1,646 E1278 pairs in 383 lines and 41 physical groups
matched. The ten double-exclusion fits used 207–288 agreed
training lines. Calibration used 1,532 inner line predictions
across the five outer folds. Each inner prediction excludes
its own and the outer scoring fold. The original outer margins
and raw mean were verified before scaling.

| Comparison | Equal-group mean [95% group range], bits |
| --- | ---: |
| Calibrated WORD minus calibrated LOCAL | +.01769 [−.00929, +.04728] |
| Raw WORD minus raw LOCAL | +.03151 [+.01194, +.05289] |
| WORD calibration gain | −.00076 [−.00681, +.00418] |
| LOCAL calibration gain | +.01306 [−.00248, +.02706] |
| Change in WORD minus LOCAL | −.01382 [−.02955, +.00227] |

All scales are interior to the allowed interval. WORD ranges
from .806 to 1.645. LOCAL ranges from 1.566 to 2.100, indicating
sharper LOCAL probabilities on every fold. The change in the
gap is uncertain, so the experiment leaves confidence scaling
as a plausible contributor without establishing that it explains
the original lead. The raw E1278 result remains valid for the
fixed models and constructed alternatives.

Five owned checks passed after correcting an inherited receipt
field before freeze. The original failed owned tests are retained.
Both real preflights passed. Four derived TRAIN frame and two
archived numeric passes closed. Producer 6.13 seconds, auditor
7.31 seconds. No physical space, language or intermediate
breakthrough follows. See [protocol](../experiments/E1279_RELOCATION_CONFIDENCE_PROTOCOL.md)
and closure.

Close the native calibration scope. Next check whether the same
constructed one-cut alternative is similarly easy in the aligned
historical edition, where known writing provides a control for
the benchmark. Keep the edition's conservative run boundaries
and separate marked and expanded readings. This tests how much
evidential weight to give high agreement recovery in Voynich.
