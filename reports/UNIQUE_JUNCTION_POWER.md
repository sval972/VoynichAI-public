# How much room must remain after deleting repeated pairs?

20 December 2026 · **The primary comparison remains unresolved. The stronger sharing sensitivity cannot reach 80% in ZL.** Even before removing repeats, ZL has at most 171 units of movement. The primary needs at least 84, the sensitivity at least 174. These are necessary limits for a particular prospective comparison, with no power claim about a smaller effect or a different design. Only published totals and synthetic examples entered the calculation. [Question, source and selection limits](UNIQUE_JUNCTIONS.md).

## Fixed opportunity

In each retained page × exact right base × original role cell, let n be the count, y the number following the cue, and m the number marked. Conditional on these margins the reference probability for j matches is proportional to

    C(y,j) C(n−y,m−j) r^j.

The primary null permits independent cell overlaps each stochastically no greater than this law at r=2. Independence and domination are required **on the retained frame after conditioning**. Independent quantile coupling bounds the sum's upper tail by the convolution at two. Equal marginals at two attain that envelope. The benchmark is the independent convolution at r=4. These choices were supplied, not estimated. A candidate explanation can treat repeated positions arbitrarily provided the retained law satisfies these assumptions.

Subtract the forced minimum max(0,m+y−n) in each cell from both distributions and the cutoff. The remaining width is w=min(y,n−y,m,n−m). Constant cells contribute no width and cannot become variable by deletion. Summed width W counts possible increments, not independent observations. Keeping the same cells and reducing all four counts y,n−y,m,n−m can only reduce this minimum. Equivalently, if d positions including a marks and b cues disappear, subtract b,d−b,a,d−a respectively. The exact condition for no width loss is that all four residual counts remain at least the old minimum. Reassigning roles, joining over gaps, merging pages or moving marks before selecting changes the argument.

Given **only** the unlabeled triples (n,y,m), multiply the shifted count polynomials. If coefficients are gᵢ, assign weights gᵢ2ⁱ and gᵢ4ⁱ. Take the largest upper suffix whose doubled sum is at most 1/100 of the doubled total. Its quadrupled fraction is power. With no qualifying score the suffix is empty. Inclusive ties, no randomization. Power ≥4/5 is required separately per reading. Do not multiply across readings. No realized overlap enters. The actual upper-tail comparison, if ever separately authorized, would require both readings at ≤1% and could only challenge this limited explanation on exposed TRAIN.

## Why a width can rule out power

Adapt the [binomial upper envelope](EDGE_WIDTH_POWER_BOUND.md). Each uniform polynomial has only nonpositive real roots by the [derivative argument](JUNCTION_TAIL_TRANSFER.md). Replacing z by 2z leaves that property unchanged. Hence the shifted doubled count has the mass A of a sum of W independent Bernoulli variables in distribution. The change from two to four then multiplies odds by **two** again.

For any nonempty rejection suffix j≥k, match its actual size with B=Bin(W,p) at that k. Newton's inequalities make Aⱼ/Bⱼ log concave. The nonnegative differences A−B occupy one interval and the sum on each side of k is zero. Thus below k any excess lies to the right of the deficit, and above or at k any excess lies to its left. Identical sides include their endpoints in the interval and cause no exception. Weighting by 2ʲ increases the lower sum relative to B and decreases the upper sum. Normalizing cannot give more power than B tilted to 2p/(1+p). Increase p to saturate the allowed size and maximize over k. A smaller W cannot do better since appending a Bernoulli with success chance tending to zero and adjusting the original p down continuously preserves size in the limit. This envelope need not be attained by a retained layout.

For the separate [sharing sensitivity](JUNCTION_TAIL_TRANSFER.md), the read-two exponential certificate requires inf over s≥1 of E₂[s^(T−t)] ≤ .0001 at threshold t. Every such t has independent doubled inclusive tail ≤ .0001 by Markov. Thus power cannot exceed that of the independent .0001 test under the same fourfold benchmark. This is only necessary. In 18 independent cells (3,1,1), doubled overlap is binomial with p=1/2. At 17 hits its tail is 19/2¹⁸ but its best moment is 9¹⁸/17¹⁷ at s=17, above .0001. Adding the earlier width penalty cannot improve the ceiling.

| Necessary independent size | W | Best threshold k | Lower p numerator over 2⁴⁰ | Enclosing power |
|---|---:|---:|---:|---:|
| .01 | 83 | 44 | 437461991962 | .797328727–.797328728 |
| .01 | 84 | 45 | 444292941501 | .802615473–.802615474 |
| .0001 | 173 | 93 | 434022450688 | .797626079–.797626080 |
| .0001 | 174 | 94 | 437293122159 | .801309842–.801309843 |

[Exact arithmetic](../tools/unique_junction_width.py) brackets p between the displayed numerator and its successor for each winner and checks every threshold. An independent inverse check solves for power .80 first via the integrated binomial derivative on a decimal grid. It divides odds back and tests size by exact integers. Only k=42–48 at W=84 and 90–97 at W=174 can meet the respective goals in the envelope. None can one unit lower.

At least **168 or 348 slots in variable cells** respectively are necessary, with that many distinct page-specific ordered pairs after selection. Each cell of width w requires ≥w of each cue class and mark status, and at least 2w distinct left bases there. These must come from one page and one original role. SECOND or LAST needs ≥2w separate lines in that cell. INTERIOR can repeat within a line. No universal requirement of w distinct pages, physical groups or separate inputs follows. Even 84 cells of (2,1,1) give only about 58.6% primary power.

## A tighter ceiling from the published ZL likelihood

[Full TRAIN totals](E1109_Q_PREFIX_REPORT.md) give 420 variable slots in 94 variable cells. Half the slots gives only W≤210. A stronger bound uses H=log E₁[2^(T−E₁T)] = (d−b) log 2, where d is uniform excess and b log₂ likelihood ratio. Using d=42.840705 and b=33.943611 with ±.000002 each yields **H<6.168**. H adds over cells and is zero for forced overlaps.

For one uniform Bernoulli factor of probability p the contribution is

    log(1+p)−p log 2 = p(1−p) ∫₁² (r−1)/[r(1+(r−1)p)] dr.

Expand 1/[1+(r−1)p] at p=1 in powers of (1−p)(r−1)/r. The first two terms alone give ≥p(1−p)[(log 2−1/2)+(1−p)(log 2−5/8)]. For a cell with variance V and third central moment C, the sums of p(1−p) and p(1−p)(1−2p) are V and C. So the cell contributes at least (.193 V + .034(V+C)) in natural units.

For the uniform overlap, the expected falling factorial of order j is (m)ⱼ(y)ⱼ/(n)ⱼ by sampling distinct positions. Expanding the first three moments gives

    V = m(n−m)y(n−y) / [n²(n−1)]
    C/V = (n−2m)(n−2y) / [n(n−2)]   for n>2, and C=0 at n=2.

Set s=(n−2w)²/[n(n−2)] or zero at n=2. Then C≥−sV and V≥[w(n−w)]²/[n²(n−1)]. At most 234 slots can belong to any variable cell because the other 93 require at least two each. For **all 13,689** integer pairs 2≤n≤234, 1≤w≤floor(n/2), exact rational comparison verifies

    [193+34(1−s)] [w(n−w)]²/[n²(n−1)] ≥ 26w+23−6(n−2w).

Thus 1000H ≥ 38W+23·94−6·420, already 6,178 at W=172. Hence W≤171. A preliminary shortcut V≥(w+1)/8−(n−2w)/32 failed for balanced n=4,w=2 (1/3<3/8). It is unused. Direct moment and integer power checks on every variable table through n=12 validate the corrected argument. The independent .0001 envelope at 171 is below .790112. **Park the two-reading power target for this sensitivity only.**

## Which opportunities remain open?

* Full E1109, before thinning, has 5,000 ZL and 12,676 IT junctions. With the [published support identity and factor bounds](JUNCTION_TAIL_TRANSFER.md), full W sums to 564 across readings. Thus ZL 104–171 and IT 393–460, given the identical variable tables across symbol conventions. IT alone has 1,598 variable slots in 273 cells. After deletion the separate upper bounds still apply. Losing ≥88 ZL width units would rule out the primary even at the upper bound. No such loss is established.
* [E1110](E1110_LOCAL_Q_JOINT_REPORT.md) reported 343 and 1,357 movable positions when also fixing the cue-specific mark totals. Those positions may all be in single-cue cells. Conversely a two-slot cell with opposite cues and one mark contributes width one here and zero movable slots there. Under E1110's actual constraints this score is fixed. Even a hypothetical restriction to its movable slots with the cue constraint removed has crude width ceilings 171 and 678. These are not the unique-only denominators.
* [The narrower protected-layout calculation](LOCAL_PAIR_COUNT.md) counted 45 ZL and 101 IT strict TRAIN interior opportunities, 156 and 101 with local eligibility. Width ceilings from these counts alone are 22/50 and 78/50. Even 78 permits <.769140 primary power. Requiring word-disjoint opportunities gives ceilings 12/27 and 42/27. **Park both interior frames.** Neither count limits a full E1109 page including first junctions. Do not substitute the interior selection for a complete page.
* [The literal repetition counts](PHRASE_DELETION_BOUND.md) imply losses of some slots, without telling us their width cost. [The constructed contrast](UNIQUE_JUNCTIONS.md) illustrates the missing information.

Reproduce with `python -I -B -S tools/unique_junction_width.py` and `python -I -B -S tools/invented_unique_junctions.py`. All calculations use published scalars and inventions only. No historical power or score computed.
