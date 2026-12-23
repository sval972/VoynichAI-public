# E2160. Exact copying plus shape redraw still forgets too quickly

## In plain language

We gave four models the same list of possible spellings
and the same overall word probabilities. The models
either draw a new word, copy an earlier spelling,
redraw a word of the same shape, or combine the two
forms of reuse. Here shape means length and two
markers at the beginning and end. The rules learned
on one set of pages and predicted a different set.

The combination predicted spellings better than
copying alone in both transcriptions. Its advantage
over drawing a new spelling was uncertain. At a
distance of three words of the same original role,
the test found more recurring shapes whether or
not their spelling was identical. The combination
also left too few nearby one-sign relatives in IT.

A word model can reuse shape without remembering
which spelling appeared under that shape. The next
test asks whether an earlier spelling remains useful
after the sequence passes through a different shape.
The observations concern manuscript structure.
They give no reading or language evidence.

## Complete spelling predictions

**OPEN_OR_MIXED**. The dependent laws share adjacent
and longer conditional shape rates. The fit uses
three original strict folds and the next separate
fold for two calibration rates before scoring the
held fold. No target length or familiarity is supplied
for prediction. All ten calibration geometries pass.
Across folds, total shape weights range from
1.803–12.681% in ZL and 1.739–7.018% in IT and copy weights
from 0.362–1.934% and 0.515–1.128% respectively.

Effects are joint-minus-reference bits per complete word,
with equal physical-group weighting and 2,000 paired
group resamples. The margin is .02 bit and must survive
all single-group deletions.

| View and panel | Words / groups | Exact | Shape | Fresh |
| --- | ---: | ---: | ---: | ---: |
| ZL FULL | 5,000 / 43 | 0.03748 [0.02585, 0.04988] POSITIVE | 0.01481 [0.00282, 0.02827] OPEN | 0.02212 [-0.00107, 0.04755] OPEN |
| ZL UNFAMILIAR | 1,452 / 43 | 0.05336 [0.03636, 0.07042] POSITIVE | 0.00683 [-0.01218, 0.03314] OPEN | 0.00973 [-0.02082, 0.04677] OPEN |
| IT FULL | 12,676 / 45 | 0.02636 [0.02097, 0.03203] POSITIVE | 0.00745 [0.00162, 0.01440] EQUIVALENT | 0.01373 [0.00389, 0.02503] OPEN |
| IT UNFAMILIAR | 2,877 / 45 | 0.04799 [0.03668, 0.05997] POSITIVE | -0.00473 [-0.01168, 0.00707] EQUIVALENT | -0.00064 [-0.01331, 0.01552] EQUIVALENT |

## Absolute recurrence diagnostics

These counts use the same eligible held targets for
lags one and three, with the actual anchor supplied
at its designated distance. The substitution panel
uses the separately fixed, finite fitting-known set.
Observed and predicted are percentages, residuals
are percentage points. All support gates pass.

| View and event | Targets / groups | Actual % | Joint % | Actual minus joint |
| --- | ---: | ---: | ---: | --- |
| ZL Exact at one | 4,310 / 41 | 1.643 | 2.029 | -0.387 [-1.061, 0.421] OPEN |
| ZL Exact at three | 4,310 / 41 | 1.199 | 0.340 | 0.859 [0.377, 1.403] POSITIVE |
| ZL Shape at one | 4,310 / 41 | 10.603 | 11.303 | -0.700 [-3.259, 2.065] OPEN |
| ZL Shape at three | 4,310 / 41 | 9.071 | 5.431 | 3.640 [1.565, 5.939] POSITIVE |
| ZL Distinct shape at one | 4,310 / 41 | 8.961 | 9.274 | -0.313 [-2.568, 2.083] OPEN |
| ZL Distinct shape at three | 4,310 / 41 | 7.872 | 5.091 | 2.781 [0.695, 5.159] POSITIVE |
| ZL Known substitution | 3,307 / 43 | 2.358 | 1.761 | 0.596 [-0.738, 2.277] OPEN |
| IT Exact at one | 11,868 / 43 | 1.400 | 1.514 | -0.114 [-0.508, 0.304] OPEN |
| IT Exact at three | 11,868 / 43 | 1.031 | 0.378 | 0.653 [0.386, 0.919] POSITIVE |
| IT Shape at one | 11,868 / 43 | 9.342 | 9.873 | -0.531 [-1.653, 0.602] EQUIVALENT |
| IT Shape at three | 11,868 / 43 | 8.308 | 5.949 | 2.360 [1.276, 3.420] POSITIVE |
| IT Distinct shape at one | 11,868 / 43 | 7.941 | 8.359 | -0.417 [-1.402, 0.586] OPEN |
| IT Distinct shape at three | 11,868 / 43 | 7.277 | 5.571 | 1.707 [0.706, 2.694] POSITIVE |
| IT Known substitution | 9,454 / 45 | 2.532 | 1.481 | 1.051 [0.046, 2.381] POSITIVE |

The exact-repeat, total shape and distinct same-shape
shortfalls at lag three pass the frozen positive
decision in both witnesses. This is a held failure of
the specified transition and power law after fitting
both adjacent events. It leaves slower persistence
and content-dependent anchors open. The local rule
does not establish an adequate predictive mechanism.
Word roles, pages and segmentation are supplied. The
fixed-fit group ranges omit fitting and selection
uncertainty. The two witnesses correlate and the
TRAIN archive has been reused adaptively. No certified
intermediate breakthrough.

## Verification and closure

Freeze `63b7ae3a0348ca00ea72c71210e84de9314ec9ea`.
Producer SHA256 `24c44d473cb5586d42b48483d419334faf95ec157d30ad67d92558e6a909d3e0`.
Maximum audit discrepancy 1.8190e-12.
The audit checks the exact input, distinct calibration
and held identities, positive normalized shape marginals,
lag-event decomposition, and every result and group
deletion. Producer and auditor took 22.433
and 23.243 seconds, each below 154 MiB.
Decoded producer payload 392,658
bytes. Exactly one strict pass per phase is consumed
and closed. Protected, raw and outside reads are zero.

[Protocol](../experiments/E2160_JOINT_EXACT_SHAPE_REUSE_PROTOCOL.md) |
Closure
