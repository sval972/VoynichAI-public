_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1449 — Does y/q coupling carry to new pairings of familiar spellings?

Cycle 75 block 5. Select a reusable junction dependence versus
independent flags given their own word remainders. E1109 tested
conditional q placement. E1378 compared matched marginals at
the two edges of one word, E1386/E1387 tested Currier transfer,
and E1448 predicted y on unfamiliar preceding remainders.
Here the target is the pair of flags at a boundary whose ordered
base pair is new despite both sides being individually familiar.
E1447 and other exact scopes remain closed.

Use separate E1165 TRAIN frames. Extract each within-line pair
and remove one optional terminal y from the left word and one
optional initial q from the right word. Preserve original
indices and exclude empty remainders. The left and right
individual familiarities are role-specific. Retain a target
only when each base has at least three fitting occurrences
on its own side in that following-word role (second, last,
interior, second priority) and the ordered pair of full
remainders has no fitting occurrence in any role. All
fitting folds exclude the target physical group fold.

For each flag separately, fit its Bernoulli probability with
half-count smoothing at role, own remainder length capped at
five and own adjacent remainder sign. Shrink the exact
remainder and role estimate to that backoff with eight
pseudo-observations. Both signs' marginal probabilities are
identical under all models. Use E1378's qualified four-cell
calculator with odds ratios 1, 2 and 1/2 for INDEPENDENT,
POSITIVE and NEGATIVE. The association strength is frozen
and receives no pair-specific estimate. Predict the joint
observed flags conditional on the supplied remainders.

Require >=200 retained recombinations in >=15 physical groups
with >=30 occurrences of each y and q flag value per witness.
Report all eligible and retained counts. Compare POSITIVE
minus INDEPENDENT, NEGATIVE minus INDEPENDENT and POSITIVE
minus NEGATIVE. Equal-group bits per target, 2,000 paired
resamples, seeds 1449000 and 1449001, E1416 near-zero rule.
POSITIVE_GAIN requires both pertinent positive contrasts
NEGATIVE_GAIN mirrors it. INDEPENDENT_GAIN requires both
coupled minus independent contrasts below −.01 with negative
upper endpoints in both. Otherwise UNRESOLVED, or
UNASSESSABLE_SUPPORT at a gate failure. A gain distinguishes
the fixed joint law on this sample, without attributing a
historical choice order, semantics or linguistic prefix.

Four exact derived TRAIN passes. Keep earlier history and
closures. Alternate stripping, fold membership/count paths
and E1378 bisection versus closed-form joint calculation,
with independent bootstrap. Owned fixtures verify pair
novelty, individual familiarity, marginals, normalization
and full-size serializer output before native access. 90
seconds per phase, 4 MiB per archive. No raw, external,
protected, annotation or image access or nested verifier.
Preserve original failures and retire unused passes.
