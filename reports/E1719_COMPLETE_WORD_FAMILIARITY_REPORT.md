# E1719 — Complete-word familiarity calibrates novelty and preserves the clock gain

## In plain language

We kept the spelling rules within each category and changed only
the chance of choosing a word already seen in fitting or a word
that was unfamiliar. The calibrated clock generates unfamiliar
words at rates consistent with both transcriptions. It still
predicts better than the calibrated baseline on the full samples
and on words containing an internal i run.

The change helps prediction on unfamiliar words overall, while
the full score gain misses the preset margin and unfamiliar
i-run scores decline relative to the uncalibrated clock.
The calibrated clock still generates longer words than observed
in one transcription. Next check a separate established ordering
constraint, the relationship between a preceding y ending and
a following q start.

## Frozen evidence

CLOCK_GAIN_AFTER_CALIBRATION, no joint generator. AUDIT_PASS
2.842e−14. All supports pass. Equal-group bits per word and
paired ranges follow.

| Witness | Panel | CAL_CLOCK − CLOCK | CAL_CLOCK − CAL_BASE |
| --- | --- | ---: | ---: |
| ZL | CLASS | -0.05466 [-0.09740,-0.01659] | +0.53247 [0.23723,0.93239] |
| ZL | FULL | +0.02021 [0.00342,0.03742] | +0.06433 [0.04040,0.08961] |
| ZL | NOVEL | +0.30446 [0.26971,0.33624] | +0.05514 [-0.00538,0.12413] |
| ZL | NOVEL_CLASS | -0.19911 [-0.30222,-0.09417] | +0.58222 [0.06309,1.20358] |
| IT | CLASS | +0.00983 [-0.03216,0.04772] | +0.27763 [0.15898,0.40259] |
| IT | FULL | +0.02451 [0.01360,0.03707] | +0.04967 [0.02509,0.08402] |
| IT | NOVEL | +0.21022 [0.16949,0.24670] | +0.02368 [-0.00385,0.05462] |
| IT | NOVEL_CLASS | -0.74261 [-0.78615,-0.70068] | +0.31866 [0.06061,0.59011] |

The .03 full calibration margin misses in both views.
Duration at matched familiarity passes on FULL and CLASS.
All laws use identical generated class and memory paths.
Both calibrated laws produce the same unfamiliarity rates,
as required by their common membership draws.

| Witness | Measure | Observed | CLOCK median | CAL_CLOCK median | CAL_CLOCK check |
| --- | --- | ---: | ---: | ---: | --- |
| ZL | novel | 0.29525 | 0.24093 | 0.29660 | pass |
| ZL | width | 4.94102 | 5.06441 | 5.22598 | miss |
| IT | novel | 0.22955 | 0.19477 | 0.21496 | pass |
| IT | width | 4.88369 | 4.97136 | 5.03364 | pass |

CAL_CLOCK passes six of seven absolute checks in ZL and all
seven in IT. The ZL width point lies within the .5 margin
but outside the finite generated range. The scope supplies
positions and roles, with class, width and membership withheld.
The first invented audit amplified a tiny class-probability
difference in an unclipped report field. The original is
preserved. The corrected independent audit checks the raw
ratio and the applied probability separately. The preselected
design uses no E1718 output.

Two exact derived TRAIN passes closed, under 32 seconds and
116 MB per phase. No raw, images, protected material, outside
data or retry. No certified intermediate breakthrough, physical
unit, language or meaning.
[Protocol](../experiments/E1719_COMPLETE_WORD_FAMILIARITY_PROTOCOL.md)
and closure.
