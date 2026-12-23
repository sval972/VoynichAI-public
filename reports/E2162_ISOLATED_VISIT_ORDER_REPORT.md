# E2162. Order of isolated shape visits matters for exact repeats in IT

## In plain language

A page can reuse certain spellings more often simply
because those spellings are favored on that page.
We kept all the spellings and their counts fixed for
isolated visits to each shape, on each page and in
each original role. Shape means length, opening q and
ending y. Each comparison looked at three visits of
the same shape, with other shapes in between.

In IT the closer pairs had about 2.9 percentage
points more exact repeats than the outside pair,
after keeping the inventory fixed. ZL had a small
positive estimate with a wide range. The threshold
for one-sign relatives was unresolved in both full
sets. In IT on three distinct lines, the closer
pairs had fewer one-sign relatives. These comparisons
leave the two-transcription mechanism decision open.

The result gives a reason to compare two complete
forecasts that share the same shape and adjacent
probabilities. One lets all previous spellings of a
shape inform a stable page preference. The other
gives the most recent one a privileged role. Long
sequences and unfamiliar words can separate them.

## Registered result

**OPEN_OR_MIXED**. The full sample has 1,553 ZL and
6,182 IT overlapping triples in 29 and 41 physical
groups. Single-word shape runs account for 4,182 and
10,687 original positions across 1,944 and 2,992
page/role/shape cells. All gates pass. Each inventory
comparison keeps the complete exact singleton
multiset in its cell and fixes all nonsingleton
spelling. The exchangeable expected value of the
contrast is exactly zero, even with arbitrary
stable differences among page, role and shape cells.

Effects are percentage points, equal-weighted over
physical groups, with 2,000 paired group resamples.
The pair counts are first-near, second-near and far.
Inventory percent is the same exact permutation
reference on every edge, averaged over groups.

| View, roster and event | Triples / groups | Observed edge counts | Inventory % | Near minus far |
| --- | ---: | ---: | ---: | --- |
| ZL ALL EXACT | 1,553 / 29 | 263 / 252 / 239 | 11.789 | 0.688 [-8.580, 8.038] OPEN |
| ZL ALL VARIANT | 1,553 / 29 | 272 / 318 / 285 | 19.241 | 3.337 [-7.420, 14.138] OPEN |
| ZL DISTINCT_LINES EXACT | 1,027 / 23 | 181 / 178 / 166 | 11.214 | 1.790 [-2.299, 6.346] OPEN |
| ZL DISTINCT_LINES VARIANT | 1,027 / 23 | 170 / 207 / 193 | 19.304 | -3.364 [-14.382, 4.893] OPEN |
| IT ALL EXACT | 6,182 / 41 | 842 / 866 / 799 | 11.766 | 2.913 [0.277, 6.053] POSITIVE |
| IT ALL VARIANT | 6,182 / 41 | 1,092 / 1,072 / 1,063 | 16.485 | -2.037 [-5.700, 1.307] OPEN |
| IT DISTINCT_LINES EXACT | 4,297 / 41 | 607 / 633 / 589 | 12.841 | 1.990 [-0.808, 5.609] OPEN |
| IT DISTINCT_LINES VARIANT | 4,297 / 41 | 767 / 747 / 757 | 17.290 | -5.767 [-12.512, -0.358] NEGATIVE |

IT's exact primary deletion range is +1.735 to
+3.402 points. Its distinct-line one-sign deletion
range is −6.327 to −3.411 points. These results
come from different registered subsets. They cannot
replace the joint primary decision. The exact full
IT effect conflicts with exchangeability in its
singleton inventory. No result establishes serial
copying, intended word identity or language. Rates
and intervals use related adaptive TRAIN readings
and omit new-sample and selection uncertainty.

## Verification and closure

Freeze `1a311e09c76dd5c1da63b824da4a7cfda114437b`. The two result archives are
byte-identical. SHA256
`b47c2abd6b658932a310f51c0657b19e5340e58cd527f64590a9b92868f7a2a1`.
Independent enumeration of maximal singleton runs
and inventory pair probabilities agrees, and group
counts, ranges and deletions rebuild from all stored
cells. Producer 1.727 s and auditor 2.594 s, below 103 MiB,
1,828,056 decoded bytes. The initial source-free
control used a word ending with y in the wrong shape.
That failure and the original code are preserved.
The corrected finite and full invented paths show
the intended opposite signs. Both precise strict
TRAIN passes are consumed and closed.

[Protocol](../experiments/E2162_ISOLATED_VISIT_ORDER_PROTOCOL.md) |
Closure
