# E1761 — Learned disjoint-copy forecasts with two link-placement rules

## Bounded decision

E1760 constructs geometry-only disjoint copy ensembles that
match pair and triple rates when chosen using the observations.
Ask whether a specific rule predicts held physical groups
with only a pair-rate estimate from other groups. Compare
DENSE, which favors long lines and leaves fewer third slots,
with BALANCED, which spreads the same number of links across
lines. Hold the pair rate and every slot marginal fixed.
The models differ in which actual pairs they favor and in
their expected three-way rate. Include independent spelling.

## Source and frozen laws

One exact E008 TRAIN pass per phase. SHA history UNKNOWN in
bounded coverage, manually reconciled with E008, E1697,
E1756–57 and E1760. Use guaranteed aligned exact spelling
and role slots, common off-fold familiar stock, same-role
same-class pairs and triples on distinct lines of one page.
Keep separate view-specific E1740 fits and E005 physical
folds. No E1760 optimized link weights or protected results.

Both policies use the exact maximum link count in each cell.
DENSE selects slots from the longest lines up to each line's
matching cap. BALANCED adds one slot per eligible line in
cyclic locus order until the count is reached. List selected
slots by locus and link the two halves. Each line uniformly
assigns its eligible slots to positions in that construction.
If two lines have ell links, an individual pair's link
probability is ell divided by the product of their counts.
Use the same copy activation probability theta for both
policies. The pair marginal mixes independent spelling
with a single common draw at probability theta times
the pair's link probability. Score every eligible pair,
including zero-link pairs. These are normalized pair
marginals, with group dependence in the uncertainty.

For each target fold, compute pair-rate calibration on every
other fold with both folds excluded from the fresh fit and
stock. Use each unordered pair exclusion in both directions.
Keep physical identities aligned across views. Fit one shared
theta by matching equal-view and equal-group pair excess to
the available pair capacity, clipped to [0,.95]. A calibration
view needs 20 groups, 10,000 pairs and 100 matches. If either
misses, set zero and flag the fold. Fit no triple or log score
parameter. Rebuild fresh probabilities excluding only the
outer target fold before scoring its pairs.

## Outcomes and limits

Require E1757's pair and triple support in each view and
four qualified outer fits. A policy wins if it improves on
independence and its rival by >.001 bits per pair with
positive lower paired 2,000-group-resample endpoints in
both views. Compute exact expected pair and triple rates
under each named policy. The pair rate is identical between
DENSE and BALANCED. Check both full and one-group-deletion
gaps within ±.002 for pairs and ±.00025 for triples. Keep
predictive superiority separate from rate adequacy. The
scope supplies roles, classes, shared familiarity and layout.

Qualify independent link calculations, score by direct
finite enumeration, the common pair rate and complete
invented nested audit. Expected under three minutes per
phase, hard 300 s/512 MiB, 16 MiB result and 4 MiB progress.
Checkpoint each fold. Preserve failures and close remaining
passes. No raw, protected, images, outside access or retry.
