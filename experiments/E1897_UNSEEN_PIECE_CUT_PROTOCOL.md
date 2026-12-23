# E1897 - Recovering a known cut when a true word was unseen

## Question

The established known-space detector recovers cuts between two
familiar words. Its inventory cannot give mass to a true cut
with an unfamiliar piece. E1896 also finds that the usual
fragment orientation favors intact decoys in the known assignment
test. This study gives all models the fact that one space was
removed and asks where it was. It distinguishes useful productive
spelling from an advantage that depends on both complete words
being available. It also asks whether the proper fragment
orientation helps this inverse task at the same widths.

## Exact scope and cohort

One new producer and auditor pass for each of the E013 compressed
derived alignment and run files. Their SHA256 digests are
3d3d6105a13b3292b78e3bbbcc7cbc29cf49b2fe352dd9365ed57cad0a8f1d8d
and 654a1961b45e8bf9e6caf771cde5350b5d2da0642bb71712d09841ffa382057f.
Bounded history returns UNKNOWN, reconciled with E013 and E1602,
E1860, E1867, E1877 and E1896. No earlier pass reopened. No
manuscript, raw edition, images, outside access or protected
data. No retry.

Use E1860's exact held historical page folds and E013 accepted
runs separately in abbreviated and expanded forms. Consider
every adjacent pair within these runs as an intervention.
Concatenate the two words and hide the true cut. Keep only
joins absent from the fit inventory and representable in its
alphabet, with both true widths supported by the training
word histogram and at least two possible cut widths. Retain
each occurrence, including repeated strings or different
true cuts for a string. No target-dependent score calibration.
The primary cohort has exactly one true piece absent from the
fit stock. Both-familiar and both-unfamiliar cases are reported
with their own support, with no substitution of primary cohorts.

## Matched models and decisions

All models use the same cut prior, proportional to the product
of the two training width counts. WIDTH uses that prior alone.
SPELL multiplies it by the probabilities of the two segments
as independently spelled complete words. WHOLE blends SPELL's
segment product at half with a product of familiar word
probabilities at the same widths. The whole component contributes
zero at a true split with an unfamiliar piece. NORMAL and SWAP
instead blend the proper-prefix/proper-suffix product or its
fully swapped version, using E1874 counts at that same cut.
A fragment branch without fitted width support falls back to
SPELL. These are fixed mixtures with no tuned weights. Normalize
the weights across eligible cuts to score the actual true cut.
Report tied argmax accuracy with equal credit across tied cuts.

Demand at least 25 held page events and 200 cut events in both
editorial forms in the primary cohort. Weight page events
equally. Use 2,000 group draws with seeds 1897000 and 1897100
and fixed panel/contrast offsets. A win requires gain above
.025 bits per cut at the point and every deletion with a
positive interval in both forms. SPELL must beat WIDTH and
WHOLE to support productive spelling. NORMAL must beat SPELL
and SWAP to support an added value of orientation. Report
contrary directions and both side cohorts separately. Compare
accuracy and log probability as different outcomes. The
known-one-cut task does not decide whether a cut exists or
authenticate an original Voynich space.

Check that all models sum to one over cuts, that WHOLE has
only its spelling component at unseen true cuts, and that
the full matching, scoring and audit paths work on invented
data. Expect under 200 seconds per phase. Hard 300 seconds,
512 MiB and 16 MiB. Log each fold and keep original failures.
