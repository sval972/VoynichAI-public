# E1744 — Pooled near and far examples beat either neighborhood alone

## In plain language

We predicted each line's words from other lines on the same page.
One model used lines up to two places away and one used more distant
lines. We matched their numbers of examples on each side of the line,
in each line role and spelling category. A third model combined the
two samples. All models assigned the same chance to predicting a
word found anywhere in that combined pool.

The combined model predicted exact words better in both
transcriptions. Nearby examples alone did not reliably beat
distant ones alone. The combined model had twice as many donor
occurrences, even with the same total reuse probability. The
comparison therefore cannot tell whether collecting examples at
different distances helps beyond simply collecting more examples.
The next study will give the combined model the same total number
of examples and test that difference directly.

## Results

FLAT_ADVANTAGE. All support gates pass. Equal-group bits per
comparable target and paired fixed-fit ranges are shown.

| View | Comparable words / groups | Union hits / groups | FLAT − NEAR | FLAT − FAR | NEAR − FAR |
| --- | ---: | ---: | ---: | ---: | ---: |
| ZL | 4,448 / 34 | 775 / 26 | .048666 [.008506, .104999] | .065301 [.028416, .114746] | .016635 [−.061823, .090514] |
| IT | 12,274 / 42 | 2,405 / 38 | .029059 [.017966, .041017] | .047892 [.032720, .065042] | .018833 [−.003617, .043026] |

The unfamiliar contrasts are individually unresolved. Under
the fixed .10 mixtures the pooled forecast averages the two
single-distance probabilities, and its larger empirical sample
can reduce noise and give direct donor weight to more spellings.
The outcome favors that pooled forecast on these pages, with
no causal inference or intermediate-breakthrough classification.
Distance is defined by witness order among retained lines.

## Verification and closure

AUDIT_PASS, maximum delta 2.132e−14. The producer and auditor
took 12.66 and 13.41 seconds and each stayed under 140 MB.
Two exact E008 TRAIN passes closed. No protected access.
[Protocol](../experiments/E1744_NEAR_FAR_LINE_ALLOCATION_PROTOCOL.md)
and closure.
