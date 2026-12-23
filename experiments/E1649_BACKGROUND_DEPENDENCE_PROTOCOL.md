_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1649 — Sharp sign-rate limits with any within-piece background dependence

## Exact scope

Use only pinned E008 strict derived TRAIN once per phase.
The checksum history search is UNKNOWN. E008, E1624, E1628,
E1643 and E1648 document exact lineage and closed scopes.
Preserve the two strict views, original spans, folds and
separate identities. Omit actual manuscript word one.
images or outside access.

Use E1628's fixed width menu and off-fold frequencies.
Each complete piece law is the same weighted combination
of empirical complete piece counts and eight background
pseudo-events. Only the background's dependence among
positions can change. Keep its exact one-position letter
probabilities, and retain the empirical complete chunk
distribution and weight. Allow arbitrary dependence
between completed pieces. Query lengths and roles are
supplied. Actual query widths never choose a plan.

## Sharp limits

At each background position j, put i on a common uniform
coordinate's left interval of length p_j(i) and e on its
right interval of length p_j(e). The intervals are disjoint
at each position. On their complement use the other signs
in the original proportions. This preserves every positional
letter marginal, attains min(p_j(i),p_k(i)) for every i pair,
and simultaneously minimizes presence of i, e and both in
the piece. The respective presence probabilities are max
p_j(i), max p_j(e), and max(0,max p_j(i)+max p_j(e)-1).

Combine the sharp background values with unchanged empirical
counts and mixture weights. For ii, sum expected internal
adjacent windows and the exact between-piece maxima given
fixed endpoint marginals. These maxima can be glued along
the chain as in E1643, so the resulting upper rate is sharp.
For BOTH, compose the three minimized piece presences with
E1648's monotone sharp minimum. It is attained by the common
coordinate background and E1648's piece coupling. Average
each over the original width frequencies. The two extremes
need not come from the same between-piece coupling.

Reconstruct the original independent-background bounds
exactly. Compare each relaxed bound with the corresponding
observed rate, in both views. If the relaxed and original
extremes straddle the observed point, give the exact weight
of a mixture attaining that expectation. Do this separately
for ii and BOTH. This broad family can include zero mass
for some pieces, so the existence certificate does not
supply a positive predictive model.

## Frozen decisions and verification

Use E1643's 200/20 support with positive multi-sign plans in
each view. Give every physical group equal weight after
normalizing by its retained word count. A remaining
obstruction requires the same directional point gap >5
per 1,000 words and a paired 2,000-draw group lower endpoint
above 1e-10 in both views. Use 1649000 plus view index and
the same indices for both endpoints. Finite feasibility
requires exact bracketing in both views. Otherwise unresolved.
Report each outcome separately and retain all expected rates.
The group ranges are descriptive. Fixed single-sign letter
totals are unaffected and retain their original limitations.

Check exact extreme interval couplings, matched individual
marginals, original bounds, two observed counters, exact
mixture witnesses and independent reconstruction. Exercise
actual gzip JSON Lines, support refusal and complete audit
candidate. Expected under one minute per phase. Hard caps
180 s, 512 MiB, 16 MiB final and 4 MiB progress. Two exact
TRAIN passes, no retry or selection of alternative margins.
Preserve first failures and retire unused passes. No physical
unit, historical rule, language or meaning claim.
