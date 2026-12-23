# E1411 — No clear advantage for either local substitution direction

4 November 2026. Cycle 68 block 1. Freeze `4f5e68c1b5`.
UNRESOLVED. Independent AUDIT_PASS.

## Plain-language account

We asked whether a preceding word predicts a nearby spelling better
than an equally distant following word. The target and the two
possible donors had the same length and were in the line interior.
The forecasts gave extra probability to spellings reachable by
changing exactly one character in the preceding word, the following
word, or either word with equal weight.

The preceding-only forecast scored higher than the following-only
forecast on average in both transcriptions, but both uncertainty
ranges included zero. Neither direction beat the symmetric forecast
on average. Single-substitution matches were also almost evenly split
between the two directions. The evidence leaves the direction
unresolved. It cannot determine whether a scribe copied a neighbor.

A distinct next test can ask whether either neighbor matches more
often than expected from the spellings already present on that line,
after preserving exact lengths. This separates close placement from
a shared line vocabulary.

## Evidence

Gains are equal-physical-group means in bits per target with paired
resampling ranges.

| Witness | Targets | Preceding minus following | Preceding minus symmetric | Following minus symmetric |
|---|---:|---:|---:|---:|
| ZL | 182 | +.117081 [−.311907, .700539] | −.087584 [−.259203, .040482] | −.204666 [−.678637, .076792] |
| IT | 488 | +.149362 [−.049034, .483227] | −.022182 [−.076200, .032294] | −.171544 [−.453960, −.017679] |

Both support gates passed. ZL had 9 preceding-only, 10 following-only
and 3 both-side hits. IT had 28, 29 and 7. The pooled preceding-minus-
following points were −.003544 ZL and +.013116 IT. Their difference
from the equal-group points shows the sensitivity to weighting.
Symmetric minus baseline was +.231115 ZL [−.071369, .706209] and
+.083661 IT [−.087051, .382338]. These were descriptive comparisons.

The test supplies both nearby spellings and the target length.
Following donors are retrospective controls. The baseline omits
dependencies among positions, and the substitution channel has a fixed
rate and uniform edit law. The result leaves broader copying models,
other edit operations and shared spelling patterns open. It falls short
of an intermediate breakthrough.

## Verification and access

Direct off-fold fitting and subtractive counts with rational scoring
agreed. Owned fixtures verified exact-length matching, fold isolation
and normalization. All 2,257 line identities and numeric opportunities
remain in the archive. Four exact derived TRAIN frame passes are closed.
