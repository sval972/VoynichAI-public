# E1640 — Literal run duration under every recorded uncertain-gap choice

## Scope and observable

Read the pinned E008 derived TRAIN conversion once per phase.
The checksum history search is UNKNOWN. E008, E030, E1152
and E1558 document lineage and previous exposure. Only the two
ZL split/join policy token fields enter the analysis. Keep
the other views as role and count records. No raw, protected,
image, outside access or prior result payload.

Pair the exact recorded locus with matching source identity,
physical group, fold and source offsets, identical concatenated
lowercase spelling, and every JOIN cut also a SPLIT cut.
Preserve missing or discordant records without pairing them.
Use the first JOIN boundary as a common excluded prefix
endpoint. This drops at least the first word under both
policies. Prefix spelling enters only alignment and its digest.
A first JOIN word occupying the whole line yields empty tail.
On the identical remaining spelling, fixed JOIN cuts cannot
move. Each SPLIT-only cut may independently be present or
absent. All other cuts stay absent. Include ALL_PAIRED and
VARIABLE_TAIL (at least one optional tail cut). Keep both
named policies separately. No newly invented boundary.

## Finite bound

For each maximal i/e run respecting the fixed cuts, its
optional cuts give a finite set of segmentations. Record
the run position, length and allowed cuts. If a candidate
completion has n runs, s2 of length at least two and s3
of length at least three, its linear statistic is
(2*r*s2-s3)/n. Use r=7/10 for i and r=1/4 for e, fixed
from the earlier strict survival rates. For each possible n
use dynamic programming to minimize the numerator over
every permitted partition. For fixed n ties use smallest
s2 then s3. Combine independent components by convolution,
and choose the smallest ratio for the whole physical group,
breaking ties with smallest n, s2, s3. Fixed runs add
their unchanged counts. Save finite count frontiers.

For any choices let S2 and S3 denote the mean per-group
fractions. Then S2^2-S3 >= 2*r*S2-S3-r^2. The mean of
the group-minimum ratios minus r^2 gives a rigorous lower
bound across all choices. The corresponding group-minimizer
count witness gives a feasible upper bound to the minimum
quadratic discrepancy. Its gap from the lower bound is
(S2_witness-r)^2. Save both exact bounds. The quadratic
minimum is bracketed, and no exact minimizer is claimed.
A positive lower bound excludes fixed continuation for
all documented cut choices at this finite scope.

## Frozen decision and resources

For each sign and cohort require at least 200 JOIN runs
in 20 physical groups. JOIN minimizes run count and all
choices preserve the groups containing the sign. Require
the exact lower bound >.03 and the lower descriptive
group-resample endpoint >1e-10 in both cohorts for a joint
flag. Use 2,000 draws with seed 1640000+10*cohort index+sign
index. Preserve named policy and per-group results even if
the global flag fails. No differing-cut or one-policy rescue.

Check both archive framing and role guards, independent
reverse-order segmentation, exhaustive invented mixed-cut
choices and deterministic tie behavior. Verify the exact
lower/feasible-upper relation, prefix exclusion, support
refusal and full audit retention. Under 30 s each expected.
Hard caps 180 s, 512 MiB, 16 MiB final and 4 MiB progress.
Preserve failed phases and retire unused passes. No retry.
No historical segmentation, physical glyph or meaning claim.
