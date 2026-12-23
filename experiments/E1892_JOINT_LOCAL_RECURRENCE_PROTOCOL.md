# E1892 - Can separate local repeat and edit links explain both rates?

## Question and distinction

E1891's learned edit rule nearly reproduces the held familiar-only
one-edit rates but makes exact repeats rarer. E1892 tests whether a
second term for exact repeats solves both deficiencies and improves
complete forecasts. An edit-only mechanism favors one kind of neighbor.
A joint rule has independently learned contributions for both kinds.
The existing E1775–80 comparisons concern cross-line links. E1887–91
test local edits using the shared mixed spelling law but give exact
repeats no separate term.

Use an identical vocabulary and probability for each individual slot
under all four models. IID has no link. EDIT and EXACT each use one
term. JOINT uses both with the same total strength limit. A forecast
win without both rates would identify predictive information and
leave the recurrence mechanism incomplete. Both rates without the
forecast win would leave aggregate fit as the only positive result.
The primary decision requires both.

## Scope and fit

Use exactly one producer and one auditor pass of the E008 derived
TRAIN archive with SHA256
b25d5ac56490cfa4645d89bf4ed66074f52ea0c6a8ad2d49cc8ca75be4a2bbd8.
The exact bounded index gives UNKNOWN, reconciled through E008 and
E1886–91. The prior passes remain closed. No protected data, raw data,
historical inputs, images or outside access. No native retry.
Reconcile E1891 geometry, familiar group counts, and independent
one-edit and exact rates using the closed aggregates.

Keep both strict EVA readings, E1891 adjacency, true familiarity and
observed widths, and all fit and calibration folds. Use the same MIX
conditional probabilities by width and membership. At a familiar edge,
center the exact-match indicator and one-edit indicator separately
using E1862's row and column construction. Multiply independent pair
mass by one plus edit strength times the edit feature plus exact
strength times the exact feature. Use the product over eligible edges
in each line, with probability factor one on all other edges. Both
features have zero conditional mean in every row and column. They are
bounded below by minus one, so a total strength at most .95 preserves
positivity and every individual slot probability.

Calibrate strengths by complete-line likelihood on the next cyclic
fold, with a provisional spelling fit which excludes both the held
and calibration folds. Each weight is a multiple of .05 and their
sum is at most .95. The JOINT grid contains both single-link grids.
Select the highest equal-group per-slot likelihood, rounding objective
scores to 12 decimal places for deterministic ties, then choosing the
smallest total weight and the smallest edit weight. Evaluate unchanged
strengths with the full outer spelling fit. Preserve the separate
rates and the joint normalized forecast differences. A descriptive
two-equation calculation reports whether common continuous weights
could match both observed point rates. It uses the held rates as
targets and provides capacity evidence only.

## Frozen decision

Require 25 focal edges and three groups in each calibration. Require
at least 200 familiar-only edges, 20 groups and exact familiarity
agreement in each held witness. Use all noninitial slots in the
forecast denominator and all familiar adjacent edges in the rate
denominator. Use equal physical-group weights, all single-group
deletions and 2,000 draws with seeds 1892000 and 1892100 plus offsets.

A JOINT success needs both familiar one-edit and exact-repeat rate
errors within .005 at the point and every deletion, with ranges
covering zero in both witnesses. The observed minus expected rate is
the residual. It also needs JOINT to beat IID by .015 bits per
original noninitial slot and each single-link law by .005 bits at the
point and all deletions, with positive ranges in both witnesses.
Report separate passes for rates and scores. Every model receives
word widths and familiarity. Because lines remain independent,
changing these local links preserves between-line pair expectations.

Verify the small enumerated distribution, exact marginal identities,
event probabilities, grid selection and both full-size invented paths.
Expect under 140 seconds per phase, hard 300 seconds, 512 MiB working
set and 16 MiB endpoint, with a checkpoint after each fold and
original failures preserved.
