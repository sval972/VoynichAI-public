_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1686 — Is the unfamiliar vocabulary concentrated on particular pages?

## Bounded decision

1. Select an exact allocation of off-fold unfamiliar singleton types.
   E1674–75 distinguish vocabulary coverage across fit budgets.
   E1681 supplies membership and compares cross-page word sharing.
   E1683 finds complementary forecasting roles for exact and edited
   history without solving coverage. E1684 stopped before native data.
   E1685 could not compare recent and delayed repeats. Here the target
   is the page placement of unfamiliar distinct types after supplying
   the number in each physical group and matched shape/role stratum.
   A shared group stock alone makes the matched labels exchangeable.
   Independent page propensities favor more concentrated allocations.
   A balanced allocation favors more even placement. Both changes can
   be tested without generating spelling or fitting novelty totals.
2. Park other recency windows after the support nonpass.
3. Park new physical or source input under current scope restrictions.

## Exact input, target and matched laws

Use the pinned E008 derived TRAIN archive once per phase. Bounded
SHA history UNKNOWN, reconciled against E008, E1588, E1620,
E1670/74/75 and E1681/83/85. Preserve strict ZL and IT separately.
Take every E1620 eligible word of length 5–12 and its original
role/slot. Omit actual manuscript word one. Use no donor minimum.
An eligible singleton occurs exactly once in its physical group
across all eligible roles and pages. Its label is unfamiliar if
absent from all eligible occurrences outside the query fold.
Supply its exact role, length and outer signs, group and page,
and the total unfamiliar labels K in each group-role-shape cell.
Treat the spellings as anonymous slots for prediction. No earlier

For a cell with page sizes n, let k be a feasible page count vector
with sum K and let m(k) be the product of binomial(n_p,k_p).
The three base laws give a count vector weight m(k) to powers
0, 1 or 2, respectively CLUSTER, EXCHANGEABLE and BALANCE.
Within each vector all m(k) labelings have equal probability.
CLUSTER corresponds to independent uniform page propensities
conditioned on K. EXCHANGEABLE corresponds to a shared group
propensity conditioned on K. BALANCE favors counts with more
possible assignments. Use exact integer partition sums and
full labeled assignment likelihoods. A cell is informative
exactly if m(k) is nonconstant, checked by Cauchy–Schwarz.

CLUSTER and BALANCE each mix their base law with EXCHANGEABLE.
Fit the nonexchangeable share in {0,1/4,1/2,3/4,1} on the other
folds, maximizing equal-group bits per informative type.
Resolve ties within 1e-12 bits to the smaller share. Same fit
budget and same support. Predictive mixtures are per cell.

## Frozen decisions and qualification

Require at least 200 informative types and 16 groups in each
view, and at least 100 informative types and eight groups per
outer fit. Score complete binary assignments, normalized per
informative type within each group. Retain all inactive cells.
Compare all rivals with 2,000 paired group draws at 1686000 plus
view index. A directional winner must beat both others by more
than .02 bits with positive lower endpoints in both views.

Generate 49 assignments per law and view at seed
1686100 + 10000*view index + 100*law index + replicate.
Preserve K, exact slot sizes and singleton strata. Compare both-
unfamiliar pair rates within and across pages and the fraction
of represented pages receiving zero unfamiliar types in the
informative cells. Require 100 of each pair opportunity in 12
groups in both views. All rates must lie in the generated
envelope and within five per 1,000 of its mean in both views.

Qualify exact sums, label normalization, mixture tickets, known
clustering and balance, full-size invented parser and audit, and
the layout loader. Expect under two minutes per phase. Hard
180 s, 512 MiB, 16 MiB final and 4 MiB progress. Preserve failures
and retire unused passes. No native retry or expanded scope.
Conditional allocation cannot establish historical vocabulary,
historical writing process, language or meaning.
