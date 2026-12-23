# E2096 — Same adjacent repeats leave both memory laws incomplete

## In plain language

We gave two models the same base word probabilities
and the same chance of repeating the previous word
when only that word is known. One model can copy the
previous word. The other lets every earlier word
change the preferences on its page. That makes
different predictions at longer distances and for
complete spellings.

Neither memory rule reliably improves complete
word forecasts across both transcriptions. The
previous-word rule predicts too few repeats three
steps back in both. The page rule predicts too
many in ZL. Both predict too few pairs that differ
by a single sign. The page rule also scores
unfamiliar spellings worse even though its overall
unfamiliar fraction is close. Next test whether
sharing a page preference among related spellings
helps, with the full word-width probabilities
held equal.

## Frozen complete prediction

**OPEN**. Q is a complete grouped spelling law
fitted on three folds. One other physical fold
sets each shared rate, then the fifth supplies the
assessment. All ten calibration fits pass. Rates
range from .4495% to 2.7111% in ZL and .5949% to
1.3914% in IT. There is no actual target width,
membership, future text or other-line donor
information in any forecast. Both dependent laws
use the same causally available earlier words.
The first and second word have identical complete
probabilities in both dependent laws. Other
adjacent pairs also have identical joint marginal
laws.

Complete bits per word with equal physical-group
weights, 2,000 paired group resamples and all
deletions. There are 5,000/12,676 complete
predictions and 1,452/2,877 realized unfamiliar
outcomes under the smaller disjoint fitting stocks.

| All words | ZL [range] | IT [range] |
| --- | ---: | ---: |
| Page − last word | −0.00950 [−0.06010, +0.04186] OPEN | −0.03415 [−0.08413, +0.01277] OPEN |
| Page − independent | +0.01073 [−0.04245, +0.06760] OPEN | −0.02317 [−0.07358, +0.02684] OPEN |
| Last word − independent | +0.02022 [+0.00378, +0.03927] OPEN | +0.01098 [+0.00314, +0.01975] EQUIVALENT |

| Unfamiliar words | ZL [range] | IT [range] |
| --- | ---: | ---: |
| Page − last word | −0.17845 [−0.26019, −0.10402] NEGATIVE | −0.31583 [−0.42290, −0.21510] NEGATIVE |
| Page − independent | −0.17348 [−0.25981, −0.08427] NEGATIVE | −0.32493 [−0.42776, −0.22402] NEGATIVE |
| Last word − independent | +0.00497 [−0.01834, +0.03697] OPEN | −0.00910 [−0.01573, +0.00280] EQUIVALENT |

## Absolute predictions

The first two rows of each view use identical
target rosters with three earlier words. For
these two diagnostics only the designated anchor
is known. The other three assess the causal
forecasts with their complete actual histories.
All percentages use equal physical-group weights.

| View | Event | Targets | Observed % | Independent % | Last word % | Page % |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| ZL | Adjacent exact repeat | 4,310 | 1.643 | 0.368 | 2.024 | 2.024 |
| IT | Adjacent exact repeat | 11,868 | 1.400 | 0.370 | 1.515 | 1.515 |
| ZL | Lag-three exact repeat | 4,310 | 1.199 | 0.336 | 0.337 | 1.993 |
| IT | Lag-three exact repeat | 11,868 | 1.031 | 0.377 | 0.377 | 1.522 |
| ZL | Same width, different word | 4,741 | 17.343 | 13.871 | 13.645 | 14.219 |
| IT | Same width, different word | 12,388 | 16.943 | 14.294 | 14.131 | 14.864 |
| ZL | Unfamiliar | 5,000 | 33.132 | 32.346 | 32.356 | 32.151 |
| IT | Unfamiliar | 12,676 | 25.520 | 24.010 | 24.028 | 24.184 |
| ZL | Known substitution | 3,378 | 2.313 | 0.934 | 0.919 | 1.025 |
| IT | Known substitution | 9,584 | 2.503 | 0.953 | 0.942 | 1.056 |

| View | Event | Independent error [range] | Last-word error [range] | Page error [range] |
| --- | --- | ---: | ---: | ---: |
| ZL | Adjacent exact repeat | +1.274 [+0.632, +2.004] POSITIVE | −0.381 [−1.063, +0.383] OPEN | −0.381 [−1.041, +0.390] OPEN |
| IT | Adjacent exact repeat | +1.030 [+0.665, +1.405] POSITIVE | −0.114 [−0.499, +0.279] EQUIVALENT | −0.114 [−0.510, +0.290] OPEN |
| ZL | Lag-three exact repeat | +0.863 [+0.390, +1.423] POSITIVE | +0.862 [+0.395, +1.428] POSITIVE | −0.794 [−1.289, −0.239] NEGATIVE |
| IT | Lag-three exact repeat | +0.654 [+0.388, +0.929] POSITIVE | +0.654 [+0.396, +0.926] POSITIVE | −0.491 [−0.772, −0.209] OPEN |
| ZL | Same width, different word | +3.472 [+1.250, +5.714] POSITIVE | +3.698 [+1.513, +5.755] POSITIVE | +3.124 [+0.967, +5.221] POSITIVE |
| IT | Same width, different word | +2.649 [+1.048, +4.282] POSITIVE | +2.812 [+1.093, +4.455] POSITIVE | +2.079 [+0.473, +3.666] OPEN |
| ZL | Unfamiliar | +0.786 [−2.699, +4.426] EQUIVALENT | +0.776 [−2.747, +4.452] EQUIVALENT | +0.981 [−2.081, +4.082] EQUIVALENT |
| IT | Unfamiliar | +1.510 [−0.911, +3.928] EQUIVALENT | +1.492 [−0.873, +3.776] EQUIVALENT | +1.336 [−0.563, +3.294] EQUIVALENT |
| ZL | Known substitution | +1.378 [+0.152, +2.955] POSITIVE | +1.394 [+0.157, +3.078] POSITIVE | +1.287 [+0.049, +2.902] POSITIVE |
| IT | Known substitution | +1.551 [+0.580, +2.849] POSITIVE | +1.561 [+0.599, +2.922] POSITIVE | +1.447 [+0.480, +2.758] POSITIVE |

Errors are observed minus expected in percentage
points. The adjacent LAST and PAGE errors are
identical on every group. In IT the two frozen
resampling seeds put their nearly equal estimated
lower endpoints on opposite sides of the
equivalence boundary. This is one common estimate,
with no evidence of different adjacent model
adequacy. Lag-three LAST is below observed in
both views. PAGE is above observed in ZL with
IT open at the .5-point margin.

Every model predicts too few known single-sign
substitutions, on 52/150 events in 23/34 groups.
This event restricts both words to the fitted
stock, same typed width and q/y flags. It is
one explicit spell-variant diagnostic, without a
claim about all morphological relations. Novel
mass equivalence does not rescue PAGE's poor
spelling forecasts on unfamiliar outcomes.
No joint sequence mechanism succeeds and the
tests do not identify any historical production
rule, reading or certified breakthrough.

## Verification and closure

Freeze `b43b6a8cee9c3046749d0bcae0a7946a3570370f`. Producer SHA256
`637ba15427bd930510fba1c8c21e9c6a1263a419edf51335a372326c729b9d7e`. Exact finite joint
enumeration shows equal adjacent probabilities,
PAGE exchangeability and different lag-three
kernels. Independent calibration counts, causal
stream counts and output-only estimates agree.
Maximum audit delta 1.819e−12 in a group bit sum.
Producer 17.359 s and auditor 19.727 s, peaks
under 144 MiB, 217,823 decoded result bytes.
Two strict E008 phases close. No older result
payload, raw, protected, image, or outside access.

[Protocol](../experiments/E2096_ADJACENT_MATCHED_MEMORY_PROTOCOL.md) |
Closure
