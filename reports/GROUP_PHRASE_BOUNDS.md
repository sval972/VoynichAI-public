# Can one physical group account for the surviving excess? | 19 December 2026

**The proposed inequality holds. The actual group question is open.** On [published TRAIN totals](PHRASE_DELETION_BOUND.md), ZL still has at least 3.371568 excess junctions under the narrow removal rule. IT still has no positive guarantee. The improvement can matter for ruling out dependence on one group, even though it cannot certify a new individual group positive. [Proposed calculation](../experiments/GROUP_PHRASE_INSPECTION.md) prepared on inventions only.

## What would be removed?

Keep exactly the earlier strict EVA population within each reading. The junction is a y ending followed by a q opening. Keep all copies of each ordered pair of **different entire words** on any one line of its page, removing its junction observations on the other lines. The first junction is exempt because E1587 drops the first word. No word edits, role changes, new neighbors or within-line deduplication. Each removal has a distinct occurrence match to one fixed retained copy. Overlap between neighboring junctions does not invalidate this injection.

[E1109 strata](../src/statistics/q_prefix_conditioning.py) fix page, exact stripped base and role, rejecting group conflicts. [E1587](../tools/E1587.py) checks unique group per page and counts across lines within page. Under the [documented token continuity](PHRASE_DELETION_BOUND.md#which-occurrences-count) and common split, neither stratum nor match crosses a group. A constant margin stays constant. For each group, let N be slots in initially variable strata, D their summed observed minus uniform expected count, and T the smaller of N and the entire group match count. The relevant deletions number at most T even when matches are wasted outside variable strata.

## A signed refinement

For one stratum of n slots with binary indicators X,Y, write C for their unnormalized centered product, equivalently joint count minus the product of the margins divided by n. Recompute margins on the retained slots. Define C of an empty part as zero. Set L = C − C_kept and q = t/n for t deletions.

Let U = X+Y−1, V = X−Y. Write SS for the sum of squared deviations about a sample's own mean. Then 4C = SS(U) − SS(V). Put u,w equal to the absolute means of U kept and deleted, respectively. For two nonempty parts:

* Dropping the nonnegative V variance loss, using U² ≤ 1 in the deleted part and bounding the difference of means by u+w gives 4L/n ≤ q(1−w²) + q(1−q)(u+w)².
* On the kept part, V² = 1−U² and E[U²] = E[|U|] ≥ u. Thus the V variance minus the U variance is at most 1−2u+u². Hence −4C_kept/n ≤ (1−q)(1−u)².

For 0 ≤ z ≤ 1/2, add the second bound times 4z² to the first. The resulting upper bound for 4(L−4z²C_kept)/n is convex in u. Both endpoints are bounded by 4[(1−2z)q+z²].

* At u = 0 the expression is q−q²w²+4z²(1−q). The proposed ceiling exceeds this by q[4(1−z)²−1]+q²w² ≥ 0.
* At u = 1 put h = q(1+w). The expression is 2h−h². On [q,2q] this is at most 4q(1−q) up to q = 1/2 and at most 1 afterwards. The ceiling dominates by the square 4(q−z)² in the first range and by monotonicity in q in the second.

At t = 0 use C ≥ −n/4. At t = n use C ≤ n/4 and (1−z)² ≥ 1/4. Substituting C_kept = C−L gives the claimed inequality throughout:

    (1+4z²)L ≤ 4z² C + (1−2z)t + z² n.

Sum with common z in each group. Its deletion coefficient is nonnegative. With H(N,T) = T(1−T/N) for 2T ≤ N and N/4 otherwise, take H(0,0) = 0. The group loss cap and residual floor are

    A = min(H(N,T), min over z=i/200, i=0..100 of
            [4z²D+(1−2z)T+z²N] / (1+4z²))
    b = D−A.

Keep negative b. The continuous minimum of (1−2z)T+z²N alone is H(N,T). Each grid residual is therefore at most (D−H)/(1+4z²). When D ≥ H none improves on D−H. When D < H every grid residual stays negative. Hence **b > 0 exactly when D > H**. The gain is limiting how negative other groups could become.

## Three distinct guarantees

1. Sum b. Also keep the earlier [pooled floor](PHRASE_DELETION_BOUND.md#pooling-without-locations) and a pooled allocation bound. Take the maximum, never add certificates. For each variable group with s strata, touched capacity is at most U = N − 2 max(s−T,0). Use loss ≤ min(A,H(U,T)). Maximize the sum of these caps over integer 1 ≤ s ≤ floor(N/2), total S as published. The recurrence starts at zero cost for zero strata. For each group and previous reachable total j, update j+s by the maximum of previous cost plus that group's cap. The actual allocation is feasible, so subtracting the final maximum from total D is conservative. This also dominates a common pooled grid choice since common z is available everywhere and summed T cannot exceed the pooled budget.
2. For any one **originally variable** group omitted, use sum b − max b over those groups, including ties and negative maxima. No allocation of pooled credit to particular groups.
3. Count strictly positive b among originally variable groups. Compare with original positives and **more than half** of all variable groups. These are guaranteed floors. A failed guarantee does not produce an erasing deletion.

For example, take two groups each with two joint ones and two joint zeros, one group with one of each, and one with two of each discordant pattern. One stratum per group. Only the last has a deletion budget, two. Its original D = −1 is already minimal. The refinement gives loss cap zero there. The minimum omission floor rises from −1/2 to +1/2. Conversely two +1/2 groups and one −1/2 group with no deletions have a positive majority but zero omission floor. Two +1/2 and two zero variable groups give a positive omission floor without a strict majority.

## What is known without opening group results?

| TRAIN | Variable slots / strata / groups | Original positive / negative | Match ceiling | Earlier loss bound | Grid loss at low D | Combined residual floor |
|---|---:|---:|---:|---:|---:|---:|
| ZL | 420 / 94 / 16 | 14 / 0 | 46 | 39.469136 | 41.048731 | 3.371568 |
| IT | 1,598 / 273 / 26 | 22 / 4 | 220 | 187.560322 | 185.146368 | −52.367499 |

Losses shown to nearest six decimals. Residuals rounded down using displayed D minus 0.0000005. Each grid residual increases with D. The smallest deletion budgets not excluded from erasing the excess stay 51 and 150 respectively. The table cannot place the matches within the groups.

[Invented checks](../tools/group_phrases/check_math.py) passed all 125,969 binary tables and subdeletions through n=12 using the quadratic slack at both endpoints and any interior minimum. This includes 57,072 negative, 1,819 exhausted and 5,460 singleton-remainder cases. On 442 invented layouts the allocation recurrence agreed with direct enumeration. All 85,264 joint residual combinations respected the three guarantees. [Exact implementation](../tools/group_phrases/bounds.py). These checks allow arbitrary deletions, often more than real phrase removal can achieve.

Even a positive omission result would concern this one retrospective removal rule. It would not demonstrate independent replication, causation, significance, general copying, language or validation. No old endpoint is changed.
