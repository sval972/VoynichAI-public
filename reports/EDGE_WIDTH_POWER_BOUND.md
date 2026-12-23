# How much room for the overlap count to move?

**At 5% size, 80% power needs width at least 52 for doubled odds or 13 for quadrupled odds.** Width means largest possible overlap minus smallest, not the number of supported values. A uniformly smaller ceiling in **either** direction rules out the joint power goal under the [specified benchmark](INVENTED_EDGE_POWER.md). Larger widths give no guarantee. These are mathematical limits on the existing test. No historical input, inference about actual support, new reader or revision of a closed decision. 19 December 2026.

## Fixed opposite flags

Use the [two one-sided rules](TWO_SIDED_EDGE_FEASIBILITY.md). In one bank hold each vertex's m marks fixed on n labeled edges and fix all opposite flags, h of them present at this vertex. Uniform overlap t has multiplicity C(h,t) C(n−h,m−t). Its support runs from max(0,h+m−n) to min(h,m), width min(h,m,n−h,n−m). Add the widths over vertices. The conditional r-alternative multiplies masses by r^t before normalization. Under the joint benchmark this holds in each direction given the opposite vector. The two p-values still use the separate uniform laws.

[Factorization check](JUNCTION_ODDS_ADEQUACY.md). The generating polynomial is the coefficient of u^(n−m) in (u+z)^h (u+1)^(n−h). For Im(z)>0 the segment joining −1 and −z misses zero. The u-roots lie there, as do all derivative roots. A new derivative root off the roots makes the sum of reciprocal differences zero, hence is a convex combination with inverse-squared-distance weights. Repeated roots remain on the segment. The derivative of order n−m at zero is therefore nonzero, also for a nonzero constant derivative. Conjugation and nonnegative coefficients force all roots in z to be real nonpositive. Strip out zero roots (the forced minimum), multiply across independent vertices and normalize at one. Each remaining factor (a+z)/(a+1), a>0, has Bernoulli probability 1/(a+1). There are exactly w such factors. This represents the count distribution only. A tilt replaces z by rz and renormalizes, multiplying every odds by r. Deterministic overlaps shift the score and cancel from both tails. With width zero the inclusive p-value is one.

## Why matching a binomial bounds the power

Let A be the shifted null mass on 0 through w. Its entries are positive. A nonempty rejection region is an upper threshold k in 1 through w since the inclusive tail is strictly decreasing and the tail at zero is one. If even the top count has tail above .05, power is zero. Otherwise write a for actual size, 0<a≤.05. Choose B=Bin(w,p) with upper tail a at k. The tail is continuous and strictly increasing from zero to one as p goes from zero to one, by coupling uniforms or differentiation.

The sequence A_j/C(w,j) is log concave by Newton's inequalities. Directly, apply the (j−1)st derivative to the generating polynomial and call it G, degree D=w−j+1. At zero G″/G equals the square of the sum of inverse root distances minus the sum of their squares. Thus G″G≤(D−1)(G′)²/D by Cauchy–Schwarz. Substituting the factorials gives exactly the normalized inequality. Dividing further by the geometric factor p^j(1−p)^(w−j) keeps A_j/B_j log concave.

The differences A−B sum to zero on **each** side of k. Their nonnegative indices form an interval. If both sides differ, each has both signs and the positive part is in the middle. Thus below k, discrepancies go from negative to positive, and at or above k, from positive to negative. If either side agrees throughout, its equal entries belong to the nonnegative interval too, giving the same weak crossing direction on the other side. This covers singleton sides. If both agree, equality holds.

For r>1, multiply by r^j. On the lower side the weighted A mass is at least the weighted B mass, since moving mass to larger counts increases weight. On the upper side it is at most B's. Equivalently the conditional tilt expectations are ordered this way because the matching side masses agree. The tilted upper fraction for A therefore cannot exceed B's. The tilted binomial parameter rp/(1−p+rp) increases with p. Raise the matching size to .05, then maximize over k. This proves the proposed bound for every r>1. It covers discreteness without assuming that .05 is attainable on a given graph. It does not cover a randomized boundary, a different statistic or a different alternative.

The envelope is nondecreasing in w. Append a Bernoulli of arbitrarily small positive parameter to a maximizing binomial. Decrease the original p slightly to keep the same threshold probability .05. Such p exists for sufficiently small added parameter by continuity and monotonicity, and converges to the old one. The inclusive test then rejects at that threshold. Take the limit under the tilt. The width w+1 envelope dominates each member of that sequence. At fixed opposite flags the bound can be approached with w identical vertices, each with m=1 and rational h/n approaching p from below. This is not simultaneous attainability on both sides, nor an assertion about plausible vertex degrees.

## Integer certificates

For each threshold use dyadic bisection at denominator Q=2^48. With x as below, the null tail at x/Q is ≤.05 and at (x+1)/Q is >.05. Compare integer sums of binomial terms to Q^w/20. For tilted tails substitute integer weights rx and Q−x, then normalize. Every winning lower bound exceeds all other upper bounds at that width. Printed intervals are outward.

| Odds | Width | Winning k | x | Best possible upper envelope |
|---|---:|---:|---:|---|
| 2 | 51 | 27 | 114217636477954 | .7984127196–.7984127197 |
| 2 | 52 | 27 | 111800635637477 | .8049941694–.8049941695 |
| 4 | 12 | 7 | 88731549802483 | .7829973089–.7829973090 |
| 4 | 13 | 7 | 80797111376367 | .8083231447–.8083231448 |

[Code](../tools/invented_edge_width.py), `python -I -B -S tools/invented_edge_width.py`. Scanned every smaller positive width. A reverse check solved for .80 under tilt using repeated convolution on a decimal grid, then divided the odds back and bracketed the null size. At the first qualifying widths only k=25–30 for r=2 and 7–8 for r=4 met the target. None did one width lower. Direct enumeration covered 462 probability multisets with forced endpoints and 2,310 splits, 90 single-vertex margins through degree five, and 903 different two-vertex histograms. Tests include matching actual size, conditional tilt expectations and shifts. During development an equality check incorrectly required an integer scaling between proportional laws of different total multiplicities. Cross-products correct this check. The bound itself survived.

## Joint and practical limits

A fixed opposite vector can give a misleadingly small width. With four-cycle left vertices 0011 and right vertices 0110 and one mark at each, repeat four disjoint times. Left 1001 in each block forces right overlap, while 1010 makes eight right vertices variable. Both vectors have identical left margins. In the latter case perfect overlap has right p=1/256. One observed zero width cannot exclude unconditional power across those assignments.

Uniformly, width is at most Σ min(m,n−m) over own vertices, hence at most floor(N/2) on N edges. A bound for every possible opposite vector bounds marginal power by averaging the conditional probabilities. Requiring both rejections can only reduce that probability. Do not multiply directional bounds. A uniform 51 or 12 ceiling respectively in either bank suffices to exclude .80. This requires at least 104 or 26 edges even without topology information. The [published right-side ceilings](TWO_SIDED_EDGE_FEASIBILITY.md) of 210 and 470 under the earlier assumptions are too high to settle either case. No measured left support is available here.

At N=12,48,96 the width-only ceilings at doubled odds are approximately .2184, .5259 and .7770, and at quadrupled odds .5408, .9601 and .9991. This explains why none of the [invented 96-edge layouts](INVENTED_EDGE_POWER.md) can reach .80 at doubled odds even if rearranged. At quadrupled odds 96 edges permit both high-power and powerless examples. An upper bound alone is a way to stop an inadequate design. It cannot justify a new measurement, establish the alternative, or recover E1447.
