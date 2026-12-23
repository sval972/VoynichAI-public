# E1348 — Same pair rates, different predictions for three repeats

4 November 2026. Cycle 55 block 3. Freeze before new TRAIN passes.

E1347 found deficits in both group and line inventories. Test two
conditional whole-word models that assign the same single-word and
pair probabilities at both scales. E1133 used a prequential cache.
E1210/E1211 compared one recurring line word with redraw and examined
two distances. E1174 was a character-row study parked at a cost gate.
This test distinguishes concentration in one line-specific spelling
from concentration spread over four equally weighted candidates by
forecasting all-three identity. It uses no original generation grid.

Use both sealed E1165 TRAIN frames. Omit the first word. Keep exact
EVA codepoint length as a supplied condition. For each held-out fold,
estimate a base from the other groups for each length. Mix 99 percent
empirical word distribution with one percent uniform distribution
over that many codepoints in the qualified 25-symbol alphabet. A
length absent in fitting uses the uniform component alone. Record the
second and third power sums P2 and P3. No actual target vocabulary,
word identity or count enters parameter fitting. The evaluation uses
actual line opportunities and lengths, so it is a conditional
production constraint.

At each length, a physical group draws one anchor word from the base.
A line independently draws one anchor for ONE or four anchors for
FOUR. Each token chooses the group anchor with probability g. ONE
assigns probability l to its line anchor. FOUR assigns l/2 to each
of its four line anchors. Remaining mass draws independently from
the base. Anchor values are independent and can coincidentally agree.
Both rivals have one-word marginal equal to the base, pair coalescence
g² between lines and g²+l² within a line. Their all-three coalescence
is g³+l³ or g³+l³/2 within a line.

Fit common g² and l² by pooled method of moments over all same-length
pairs in other folds. First fit between-line pairs within each physical
group, using the corresponding length-specific P2 and coefficient
1−P2. Clip g to [0,.25]. Then fit the additional within-line pair
mass, subtracting g², and clip l to [0,(1−g)/2]. Preserve raw moments,
all clipping and support. No triple data enter fitting.

For each held-out group score every unordered same-length triple
on one line, with all-three exact identity as the binary outcome.
If S2 and S3 denote pair and triple coalescence, its probability is
S3 + 3(S2−S3)P2 + (1−3S2+2S3)P3. Use the same held-out pair forecasts
to assess calibration in and between lines. Retain all opportunities.
Readiness requires at least 200 triples in 15 physical groups per
reading, plus nonzero fitting denominators in all folds.

Use equal physical-group means and 2,000 paired draws, seeds
1348000/1348001, for observed minus predicted pair and triple rates
and ONE minus FOUR binary log score. Intervals are central 95%.
The mechanism decision requires both pair residual intervals within
±.005 in both readings. Then ONE or FOUR wins only if the winning
triple residual is within ±.005 and its score gain exceeds .001
bits per triple with positive lower bound in both readings. A
shared triple shortfall requires both rivals' mean residuals
above .005 with lower bounds above zero in both readings. Otherwise
unresolved. These thresholds apply to related adaptive readings.

Two literal SHA histories returned unknown within coverage and were
reconciled with E1165 and E1347. One pass per derived TRAIN frame per
phase. No raw, protected, generated checkpoint, historical, image or
external input. Check exact pair/triple counting, the full label law,
fold exclusion and scoring. Local CPU, expected under 30 seconds per
phase, 300 seconds and 16 MiB caps. Preserve original failures and
retire unused passes. No rate or model rescue.
