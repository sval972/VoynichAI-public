# E1935 - Supplied word halves also preserve cross-line near recurrence

## In plain language

We asked whether nearby spellings repeat across lines
in ways that require keeping the actual words intact.
Near repeats here mean equal-length words that differ
at exactly one sign. We used the same shuffles that
preserved exact repetition in E1932. On each page,
we kept both half inventories, word lengths, line
positions and midpoint signs. We held one set of
pieces in place and shuffled the other among compatible
slots. The observed cross-line near-repeat rates were
close to both expected rates in both transcriptions.
This leaves the separate question of within-line clustering
and how the page's stocks of pieces were produced.

## Evidence

Rate per thousand equal-width pairs, equal physical-group
weights. Each reported range for a difference is a fixed
paired 95% group resampling interval.

| Cross-line, same-page panel | Observed | Heads fixed expected | Tails fixed expected |
|---|---:|---:|---:|
| ZL EVA | 71.938 | 72.902 | 72.913 |
| IT EVA | 77.828 | 78.598 | 77.770 |

Observed minus expected for heads fixed is −.964
[−3.648,1.426] in ZL and −.770 [−2.115,.384] in IT.
For tails fixed it is −.975 [−3.550,1.032] and
+.058 [−.672,.896]. The full points, deletions and
intervals are within the ±5 predeclared margin.
Frozen outcome PAGE_HALF_NEAR_RECURRENCE_EQUIVALENT.

The raw tallies are 4,292/68,350 and 26,011/417,559
cross-line equal-width pairs. All pages reproduce the
E1932 exact-match count, all-width opportunity count
and half-stock identity. Both support gates pass, with
1,151/4,471 mobile word slots and 30/42 multi-line
mobile groups. Same-page all-pair differences are small.
Within-line differences are more uncertain. Three of
the four descriptive intervals extend beyond ±5, with
no established positive or negative departure.

## Reproduction, limits and next step

Freeze c1fa637b50c0055c87409564111ad14b5f428fa2.
Exact finite permutation, planted deficit and fixed-cell
fixtures passed. Producer and auditor outputs were
byte-identical. The native phases took 4.24 and 6.23
seconds, each below 98 MiB. The two exact E008 TRAIN
passes are closed. No protected, raw, outside, image
or alternative witness access and no retry.

Actual half inventories and each slot's midpoint signs
were supplied. The two transcriptions are related and
adaptively reused. The aggregate result places a bound
on a specific residual at this resolution. It does not
determine whether individual words are produced by
recombination or copying. No language, meaning or
certified intermediate breakthrough follows. Next test
whether the joint exact and near recurrence results can
be reproduced when only the aggregate midpoint counts
are retained, allowing their slot assignments to change.
[Protocol](../experiments/E1935_PAGE_HALF_NEAR_RECURRENCE_PROTOCOL.md) |
Closure.
