# E1211 — Sharing one word recovers most of the pooled repeat shortfall

## Plain language

The previous model let one unknown word recur anywhere within a line. It
slightly improved full-line prediction, but fell short of the joint success
threshold. Here the test asks a narrower question. After reading each
prefix, can that same model forecast whether the next word matches either
of the two preceding words? We kept the models and their settings fixed.

The shared-word model put much more probability on repeats than the two
comparisons. It accounted for about 81–97% of the pooled shortfall across
the two distances and transcriptions. The remaining errors were too
uncertain to establish that the forecasts were close enough in every case.
This shows how a persistent spelling preference can explain much of the
measured gap on known prefixes. Whether the manuscript's dependence extends
across line breaks is a separate question.

## Matched forecasts

Freeze `5022924444`, `UNRESOLVED`, independent `AUDIT_PASS`. All 2,137
lines and 86 witness-specific groups, 3,577 ZL and 8,832 IT opportunities
per lag. Each probability was computed before reading its actual target.

| Witness and lag | Observed | BASE | REDRAW | SHARED | Pooled BASE gap recovered |
| --- | ---: | ---: | ---: | ---: | ---: |
| ZL one-back | 42 | 13.621 | 13.666 | 37.068 | 82.6% |
| ZL two-back | 44 | 14.553 | 14.580 | 38.297 | 80.6% |
| IT one-back | 93 | 33.311 | 33.507 | 90.915 | 96.5% |
| IT two-back | 108 | 35.940 | 36.080 | 94.375 | 81.1% |

Both controls underpredicted in all four cells. Equal-group SHARED
observed-minus-expected repeats per line were .002899 [−.020726, .028504]
and .015222 [−.018181, .066579] for ZL one-back and two-back, and
−.002246 [−.018783, .014378] and −.005266 [−.019110, .009610] for IT.
All ranges include zero and none fits within ±.01. Neither the repair nor
persistent-deficit criterion passed. Pooled recovery is descriptive.
It is computed from the BASE and SHARED forecasts on these same
histories, rather than from E1208's unconditional means.

Five source-free checks passed. Producer 9.964 s and auditor 15.383 s.
The audit used marginal probability ratios instead of the direct posterior
and matched every target-level forecast and group draw. Four exact derived
TRAIN frame and twelve numeric passes closed. Adaptive TRAIN, fixed mixing
weight, known boundaries and related transcriptions limit interpretation.
The result does not establish free-generation adequacy, historical copying,
language, meaning or an intermediate breakthrough. The exact comparison
is closed without a rate search. See the
[protocol](../experiments/E1211_PREFIX_REPEAT_CALIBRATION_PROTOCOL.md),
results and
closure.
