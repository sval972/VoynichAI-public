# E2110 — Separate the gain for sign inventory from the gain for ordering

## Decision to resolve

E2108 isolates longer next-sign choice when exact
outer signs, width, line role and stock membership
are supplied. E2109 gives both choice models the exact
interior bag and independent position preferences.
Its overall longer-choice result becomes mixed, but
the unfamiliar subset still favors longer choice in
both transcriptions. The two experiments admitted
different words, so subtracting their aggregate scores
cannot identify what changed.

This study uses the same admitted E2109 words for
every score. Fit precisely the same short and long
choice layers on the same train folds, with longer
continuation and the same multiplicative position law
in both. Score the whole spelling once without giving
its inventory. Factor that probability into the chance
of the exact inventory and the chance of its observed
order given that inventory. The matched identity
distinguishes advantages from recovering sign counts
and from sequencing the same signs.

## Common law and fixed decomposition

Both laws condition on the exact prefix and suffix of
two typed signs each, word width, recorded noninitial
role and fit-stock membership. Use the E2109 width/
position/role tables and their unchanged smoothing. For
each candidate, multiply the literal transition weights
from sign three through the supplied suffix by those
independent weights in the free positions. Keep exact
positive E2108 conditional choice rows, continuation
order two and off-fold vocabulary. The leading pair
and final stop cancel within each conditional class.

For the whole spelling, sum over all possible free
sign strings at their fixed positions. Forward and
backward dynamic programs calculate this mass in the
two phases with the position factor included at each
free position. The exact fitting known stock forms a
finite partition. Use its mass for familiar words.
For unfamiliar words subtract it from the unrestricted
mass. If subtraction leaves at most 1% in either law,
sum positive disjoint paths at the first departure
from a known candidate prefix, verifying the full
partition. This prospectively handles near cancellation
without changing the scientific rule.

Use E2109's exact unique-permutation probability for
ORDER, the observed ordering given the exact bag and
all other supplied observations. ALL uses the same base
law with the bag unknown. In log space BAG is ALL minus
ORDER, the log probability of the actual sign counts.
Compute longer minus shorter for each piece. Check ALL does not exceed ORDER for each word, and
reconcile the summed terms at each group. Independent
exhaustive fixtures verify both methods and the
decomposition against separately enumerated masses.

## Support and interpretation

Use the same strict E2109 noninitial slots, with the
same short, invariant, singleton and >4096-order
censor reasons. Report equal physical-group FULL,
FAMILIAR, UNFAMILIAR and WITHOUT_FREE_I_E effects.
FULL requires 300 words and 20 physical groups in
each view. Companions keep 150 words and 15 groups.
Use the same .02-bit point and all-deletion margin,
2,000 paired group draws and numerical guard.
Seeds are 2110000 plus 1000 per view, 100 per panel in
E2109 order and 0/1/2 for ALL/BAG/ORDER.

Joint positive ALL, BAG and ORDER in both views
supports both contributions. Positive ALL and BAG
with equivalence for ORDER supports a bag advantage
alone. The symmetrical case supports an order
advantage alone. Full practical parity requires
equivalence of all three. Preserve reversals,
mixed patterns and support shortfalls. Both component
contrasts are co-primary and require the ALL gate
for a positive joint explanation. No companion
rescues a decision.

## Provenance and verification

Exact strict derived E008 plus E005 metadata, four
fitting folds and one held in five rotations per
witness. The literal SHA history lookup is unknown
in bounded coverage. Manual reconciliation with E008,
E2105, E2108 and E2109 verifies existing TRAIN use.
Prior studies remain closed. One new producer and one
auditor pass. No protected, external, image, raw or
other experiment's result body. Source-free tests
cover analytically distinct decision profiles,
narrow mass partitions and exhaustive membership,
followed by full-size owned schema verification.
Require 240 s and 768 MiB maximum per phase,
1 MiB progress and 8 MiB encoded result. If native
execution fails, preserve original partials and
retire unconsumed phases without replay.
