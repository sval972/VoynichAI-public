_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# What is left to learn after the signs are known?


## Fixed decision, extra information


Use the common product given K alone to calculate the marginal mean and variance in each group, by multiplying w[i] by the coefficient at residual total in the product excluding that group. Each feasible contribution is the smaller of 16 and the floor of squared deviation divided by variance, or zero if variance vanishes. Even then an originally variable group counts toward the signs. Sum to J. Recompute both original inclusive rejection regions **without** sign selection. Reject common for the upper tail ≤1/20, wide for the lower tail ≤1/20. Keep these regions for all three laws. This answers a prior-information question, without recalibrating the test.

Multiply positive factors keeping total, J and the three sign counts. Each step assigns one group, multiplies its mass, and adds its exponents. Summing like terms counts every labeled allocation exactly once. Exact integer scaling cancels. Prune only if the remaining signs cannot be reached, or the remaining total lies outside the extrema for the remaining signs. Holes between extrema still get checked. At fixed K divide the sign-restricted mass by the unrestricted mass for the sign probability, then normalize the selected histogram for the four outcomes. Empty selection means inconsistent assumptions, never zero rejection probability. Signs can make a formerly valid .05 rejection certain. For four identical rows (1,4,1) at K=4, the 2 positive, 2 negative, 0 tie condition leaves just the six allocations scoring 16 of total weight 454 before selection.

## Exact invented examples

Z and I denote the two **synthetic scales** in the [earlier support check](SIGN_DISCLOSURE_SUPPORT.md). No real group factors, counts by identity, or linkage. All four cutoffs and score sets match independently, including holes. Balanced Z has K=148, cutoffs 21/37 and scores 8–66 plus 68. Uneven Z uses 21/38 and 6–64 plus 66. Balanced I has K=532, cutoffs 31/162 and scores 28–316. Uneven I uses 30/152 and 24–378 plus 380. Signs are respectively (14,0,2) and (22,4,0). All four allow only common rejected, only wide rejected, and both rejected. Neither has probability **zero** in each row. The last three columns below are conditional on own signs and K. Exact fractions were used before display rounding.

| Layout | Law | Signs given K | Common only | Wide only | Both |
|---|---|---:|---:|---:|---:|
| Z balanced | common | .0130801 | .00000706226 | .884823 | .115170 |
| | wide | .00171718 | .272546 | .0109993 | .716455 |
| | moderate | .0322730 | .00275302 | .424521 | .572726 |
| Z uneven | common | .0778261 | .00000302753 | .976183 | .0238136 |
| | wide | .00428835 | .471951 | .00989094 | .518158 |
| | moderate | .0714691 | .00553953 | .603978 | .390482 |
| I balanced | common | 5.11083e−7 | 5.16149e−22 | 8.44524e−7 | .9999991555 |
| | wide | .00338461 | .553345 | 5.58460e−37 | .446655 |
| | moderate | .00574193 | 3.04156e−7 | 4.91731e−15 | .999999696 |
| I uneven | common | 5.05042e−6 | 5.26767e−20 | .000472435 | .999527565 |
| | wide | .0152596 | .815362 | 4.85483e−31 | .184638 |
| | moderate | .00908552 | 7.17306e−6 | 8.37423e−11 | .999992827 |

In particular a sign event of probability about one in two million under common in balanced I leaves the common rejection almost inevitable. This is a constructed selection effect. It does not make double rejection logically compulsory, nor estimate a historical error rate.

## What two readings can say

Encode each outcome by a two-bit mask. Logical possibilities for the shared decisions are bitwise intersections of masks from the two attainable sets. A bit constant across the Cartesian product adds no new information, even if some pairs cannot co-occur. A variable bit need not be variable after additional restrictions. Stop scoring if both fixed and refer if one fixed. No dependence assumption is needed for this screen.

**Given two own-conditioned margins.** Couple the four categories with any joint distribution preserving both. For a shared rejection with marginal probabilities p and q the sharp range is [max(0,p+q−1), min(p,q)]. For a general event on category pairs, such as neither shared rejection, draw a bipartite network with left and right capacities a and b, edges of unlimited capacity just for pairs giving that event. Maximum mass H equals the minimum over left subsets S of a(outside S)+b(neighbors of S), by the flow cut theorem. The minimum is one minus the maximum for the complement. A maximum can be completed with remaining rows and columns, since no unused endpoints still admit a favorable edge. Hence the two endpoints are attainable, separately for each question. This treats the union jointly. For the historical shapes only, ZL cannot reject both, so the shared rejections are disjoint. In these inventions both shapes overlap.

| Paired inventions | Law | Both reject common | Both reject wide | No shared rejection |
|---|---|---:|---:|---:|
| Balanced | common | .11517665–.11517750 | ≈.99999294 | 0–8.44524e−7 |
| | wide | ≈.98900066 | .17410945–.44665538 | 0–.01099934 |
| | moderate | ≈.57547879 | .99724667–.99724698 | 0–3.04156e−7 |
| Uneven | common | .02334417–.02381661 | ≈.99999697 | 0–3.02753e−6 |
| | wide | ≈.99010906 | 0–.18463823 | 0–.00989094 |
| | moderate | ≈.39602175 | .99445330–.99446047 | 0–7.17314e−6 |

≈ means endpoints round together, without claiming equality. The two own-conditioned margins need not survive selection on both events.

**Condition on both sign events in an arbitrary coupling given the two totals.** Take the two K-conditioned distributions as margins. Let s,t be own sign probabilities and u,v be the masses satisfying own signs and the respective rejection. Let d be the mass where both signs hold, between max(0,s+t−1) and min(s,t). Zero is undefined for conditioning. Inside a positive overlap the two favorable masses can independently range from max(0,d−s+u) to min(d,u), and analogously on the other side. Intersect minimally or maximally, then fill the own-only and neither-sign blocks (sizes s−d, t−d and 1−s−t+d). This proves the proposed sharp conditional bounds

    max(0, d−(s−u)−(t−v))/d  through  min(d,u,v)/d.

For any category event replace the unit capacities by sign-qualified subprobabilities. Use min(d,H)/d and max(0,d−H_complement)/d. If H≥d, truncate a maximizing flow to d. Otherwise fill to d from residual capacities and then complete the outside blocks. Category couplings lift to allocation couplings by splitting each cell according to its conditional allocation margins. The lower endpoint increases weakly with d and the upper decreases. For unknown d use the smallest possible positive d or the right limit at zero. For that limit the lower endpoint is 1 only if the complement capacity is zero, otherwise 0. The upper endpoint is 0 only if the event capacity is zero, otherwise 1. If either sign mass is zero, no joint conditional law exists.

Here s+t<1 for all six paired examples. All three requested events and their complements have positive capacity in every example. Hence each individually spans **0 to 1** under unknown joint selection. For instance take s=t=1/2, u=v=1/4 and d=1/4. Choose only favorable portions on both sides or only unfavorable ones. Even with d fixed the intersection can be certain or impossible. With s=t=1/2, split the left sign mass equally between single rejections and put all right sign mass in double rejection. At d=1/4 either shared bit can be avoided separately, but their union is certain. No assumption of independent witnesses is justified here.

## Disclosure before any registration

The six proposed booleans contain exactly the two category masks, since shared flags are redundant. For each attainable J the script collects a bit for every feasible group/value at that score by union along DP transitions, then unions across each identical flag pair. The prefix union is valid because all paths reaching the same state have the same possible continuations. Compare each category's coordinate supports to the full sign-constrained supports **before** seeing any outcome. In the balanced Z example all single-coordinate supports persist. In the other three examples at least one category removes possibilities. No coordinate details needed. Equal coordinate supports would not exclude leaks of joint facts, probabilistic inference, or inference with other side information.

A sharp warning comes from two variable rows (1,19) and (1,1), offsets 0 and 3, total 4. Exactly one increments. Both allocations have one positive and one negative, but probabilities 19/20 and 1/20 under common. J is zero for the frequent allocation or 32 in the rare one (two capped contributions). The common rejection bit alone tells which increment occurred. For a separate hazard, take (1,c) and (c,1), same total and shifts, c≥5. The total uniform mean stays four. The common rejection frequency given signs is 1/(1+c²), disclosing c at sufficient precision if that is the only unknown. A possible-score set can disclose the only realized score whenever it is a singleton. Even a diagnostic refusal or a published implied flag can convey information. Signs can themselves fix values before any diagnostic. These concerns cannot be resolved by removing group names.


[In-memory recurrence and Cartesian check](../tools/invented_prior_signs.py) and [coupling verifier](../tools/invented_decision_couplings.py). See the plan for reproduction and measured resources.
