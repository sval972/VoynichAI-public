# E2139 — Learning from training spaces recovers much of the boundary constraint

## In plain language

A frequency dictionary scored complete words well but could
not retain 49 recorded word divisions when it split unspaced
lines into as few fragments as possible. We made a new version
that prioritized fragments which occur inside training words
and rarely cross a training space. All dictionaries had the
same number of fragments of each length.

The new dictionary reduced the number of rejected recorded
divisions from 49 lines to seven and still ruled out many
possible positions. The improvement passed the registered
rule in both transcriptions. A narrower comparison at equal
numbers of ruled-out positions remained open. The new
dictionary beat the reference on spelling, including unfamiliar
words, but the documented fragments scored better overall.
The learned version did not meet both requirements together.

Next test whether the full-word probabilities can help choose
ambiguous spaces where the two transcriptions have the same sign
sequence. The present findings concern the fitted dictionaries
and transcribed word divisions. They establish no historical
sign units, language, reading or certified breakthrough.

## Boundary evidence

**PARTIAL_BOUNDARY_IMPROVEMENT**. Frequency minus AWARE
full-mask rejection is +1.443 percentage points [0.258, 2.964]
in ZL and +2.799 [1.431, 4.269] in IT. All-group deletion
ranges are [1.002, 1.478] and [2.408, 2.894] percentage points.
The frequency and documented E2138 counts replay exactly.
AWARE prunes 28.10% and 29.42% of possible gaps at equal-group
means, comfortably above the ten-percent requirement.

| Exact count | ZL | IT |
| --- | ---: | ---: |
| Offered complete noninitial tails | 682 | 1,575 |
| Documented incompatible masks | 0 | 0 |
| Frequency incompatible masks | 6 | 43 |
| AWARE incompatible masks | 1 | 6 |
| AWARE individually rejected recorded gaps | 1 | 6 |
| AWARE rejected possible positions | 7,491 | 19,486 |
| AWARE minimum extra groups to force the recorded cuts | 1 | 8 |

AWARE replaces 1–2 FREQ fragment types per ZL fit and 8–10
per IT fit. Equal-pruning support reaches 231/292 lines
in 37/41 groups. Its improvements, +.338 and +1.757 points,
are both open under the original rule. The exact zero-loss
requirement is violated in both views. Each residual violation
includes at least one individually rejected true cut.

## Spelling evidence

Full 5,000/12,676 and unfamiliar 1,300/2,557 words in
43/45 physical groups. Equal-group bits per word with paired
fixed-fit group resampling.

| Comparison | ZL strict | IT strict |
| --- | --- | --- |
| Full AWARE over CAL_CLOCK | +0.483 [0.365, 0.594], positive | +0.389 [0.300, 0.474], positive |
| Unfamiliar AWARE over CAL_CLOCK | +0.700 [0.443, 0.947], positive | +0.967 [0.720, 1.196], positive |
| Full AWARE over documented | -0.122 [-0.195, -0.046], negative | -0.044 [-0.082, -0.006], negative |
| Unfamiliar AWARE over documented | -0.328 [-0.485, -0.174], negative | -0.077 [-0.229, 0.084], open |
| Full AWARE over frequency | -0.027 [-0.057, -0.001], open | -0.027 [-0.085, 0.018], open |
| Unfamiliar AWARE over frequency | -0.048 [-0.125, 0.024], open | -0.092 [-0.202, 0.010], open |

All same-role repeat checks fall outside the .5-point tolerance
through underprediction. Common novelty calibration passes.
The E2136 document and frequency effects replay with the same
width and familiarity rules. The learned ranking uses training
spaces, with no held labels or documented training parse for
the learned dictionary. Both related witnesses use adaptive
TRAIN and the ranges omit fitting and selection uncertainty.

## Verification

Independent training window count partitions, exact ratio ranking,
shortest covers, probability budgets, both full owned phases
and all 84 regressions pass. One initial invented input yielded
identical dictionaries. The first planted repair removed the
clock examples. Both source-free failures are preserved. The
final fixture exercise leaves the real comparison unchanged.
Native producer 34.814 s, auditor 36.785 s, 7,478,502 decoded
bytes, maximum delta 3.375e-14. Both exact strict phases are
closed. No native repair or protected, image, raw, outside or
older result source intake.

[Protocol](../experiments/E2139_BOUNDARY_AWARE_DICTIONARY_PROTOCOL.md) |
Closure
