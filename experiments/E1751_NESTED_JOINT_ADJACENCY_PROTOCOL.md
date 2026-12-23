# E1751 — Test a learned joint neighbor preference on held physical groups

## Bounded decision

E1750 establishes that a mixture can match both familiar adjacency
rates at fixed spelling marginals. No pure law can do so on that
cohort. Those weights were selected using observed targets and
cannot support a forecast. Ask whether a combined law learned on
separate physical groups predicts an actual next word better than
either pure law and independence. Keep E1749's original
unassessable decision. This is a new mixed-law test with a
different scientific target, using no old fitted weight.

## Exact scope and estimation

Exact E008 derived TRAIN only, one pass per phase. The SHA history
is unknown within the bounded index and was manually reconciled
with E008, E1719 and E1747–50. Keep E1749's familiar-adjacent
projection, both views and E005 physical-group folds. Both
target and preceding slot roles, classes and off-fit familiarity
are supplied, along with the actual preceding word for prediction.
The next word and length are hidden. No earlier-page memory.

Each model uses the E1749 centered probability factor. The joint
factor is 1 plus the dot product of the two features and the
two nonnegative weights with sum at most .95. Each pure law
has the corresponding other weight fixed to zero. Independence
has both zero. These four laws preserve each slot's marginal
distribution exactly. The expected rates of each relation use
the audited affine coefficients from the newly fitted laws.

For an outer scored fold f, calibrate on all other folds. At
pseudo-target fold j, rebuild the E1740 fresh fit excluding
both f and j, then compute the conditional known-pair features
only in j. Use each of ten unordered exclusions in both
directions. Check physical groups across both editorial views
so the scored group enters neither view's inner features.
Within each outer fold, learn one common set of weights per law
across the two views. Weight the views equally, physical groups
equally within view and pairs equally within group. Maximize
mean log gain with a squared penalty .5 divided by the mean
number of fitting groups, then divided by two. Require each
inner view to have 250 pairs, 20 groups and 20 events of each
type. Otherwise all models fall back to zero and the fold is
marked unqualified. Refit the full fresh law excluding just
the outer fold. Do not use E1750's feasible coordinate ranges,
prior target pairs, archived numeric slopes or weights.

## Prospective decisions and resource limits

Require 500 scored pairs, 20 physical groups and 20 events of
each type in each view, and four qualified outer weight fits.
A MIX forecast win requires >.015 bits per pair and positive
paired lower endpoints over each pure law and independence
in both views, using 2,000 physical-group resamples. Record
separate exact expected rates. Joint finite-rate adequacy
requires both gaps within ±.005 edits and ±.002 repeats in
each full view and each single-group-deletion panel. Retain
fixed-fit resampling ranges separately. These are conditional
word predictions and expected moments, with no general language
or full manuscript generation claim.

Qualify finite positivity and marginal preservation, a known
joint optimum and boundary null, independently checked
simplex stationarity, exact fold routing and full invented
pipeline. Expected under three minutes per phase, hard
300 s/512 MiB, 16 MiB result and 4 MiB progress. Checkpoint
every nested and outer fold. Close remaining passes on failure.
No raw, image, protected, external access or native retry.
