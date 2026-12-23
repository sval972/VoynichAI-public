# E1834 — Do opening and closing mark preferences alternate across lines?

## Decision and source

1. Select a necessary sign test for a shared page law.
   E1754 gives excess exact recurrence across roles
   relative to fitted word probabilities. E1764–65 leave
   general static inventories open on pair/triple and
   four-line projections. E1806 tests same-role alternation
   for nearby spellings. E1110 tests within-line q counts.
   Here compare the relative opening and closing mark
   preferences of different lines. The new sign bound
   allows arbitrary word laws at both roles and arbitrary
   dependence within either line. It fits no word law.
2. Park initial-q donor variants after E1833. The
   forecast gives no calibrated advantage over the
   role/shape baseline and matched donor.
3. Park further oriented uniform edit-copy laws after
   E1832. These forecasts lose in key held comparisons.

Use one exact E008 derived TRAIN pass per phase.
Known SHA history UNKNOWN within coverage, manually
reconciled with E008, E1110, E1697, E1754–65, E1806
and E1821–33. Preserve prior closed passes. Both strict
readings, independent original word boundaries, no stock
filter, raw, image, protected, outside access or retry.

## Benchmark and held probe

For each strict line keep its second and last words,
requiring distinct slots and at least two noninitial
words. Give each word one of four mark states defined
by a leading q and trailing y. Keep the actual number
of noninitial words K and all editorial page identities.
Compare pairs of different lines on the same page with
the same K. For a fixed probe f on the four mark states,
let X be f(second word) minus f(last word). The endpoint
is the mean product of two lines' X values.

Under a shared page state with the same line law at
fixed K, separate lines are independent conditional on
the state. Thus the product expectation is the square
of the conditional mean of X and cannot be negative.
The two roles may have different word laws. Their marks
may interact freely inside either line. A finite role
allocation that switches or depletes preferences across
lines can give a negative product. Unmodeled line types
can also break the common-line-law premise.

Use every nonconstant four-state probe taking values
0, .5 or 1, with minimum 0, maximum 1 and one of each
sign-reversed equivalent pair. Keep the lexically smaller
integer encoding. For each held fold and reading, choose
the probe with the lowest equal-group product on the
other folds. Require eight training groups and 40
products with both factors nonzero. Break ties by the
integer probe order. Keep each fold's exact choice and
support. An unavailable training probe leaves its fold
unassessed. Score all comparable held pairs, including
zero products, with the other-fold probe. Give groups
equal weight. Reuse the same probes in a sensitivity that
also matches both exact widths at both role slots. The
sensitivity cannot replace the primary decision.

## Decision and verification

Require all folds, 15 held informative physical groups
and 100 held products with both factors nonzero in each
reading. A negative result needs a mean below −.005 in
full and every one-group deletion and a 2,000-group upper
endpoint below zero in both readings. Seeds 1834000–03.
Otherwise the stationary page-role benchmark remains
open or unassessed. The comparison gives no chronology,
physical sign, historical language or meaning.

Qualify exact signed products, training-only probe
choice, constant and opposed controls, width sensitivity,
and both full invented phases. Local CPU, under one
minute expected per phase, hard 180 seconds and 512 MiB,
fold checkpoints and under 16 MiB output.
