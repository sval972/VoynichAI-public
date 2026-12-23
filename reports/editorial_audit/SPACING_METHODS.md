# Exact editorial accounting and the limits of the table

23 December 2026 · [Decision](SPACING.md) · [aggregate program](../../tools/editorial_conventions.py) · [independent checks](../../tools/check_editorial_conventions.py)

## Provenance and validation

The [E2445 plan](../cut_inventory/PLAN.md), [limitations](../cut_inventory/limitations.md) and [published decision](../E2445_EXCLUSIVE_DIVISIONS_DECISION.md) cover linkability, disagreement and selection. The known strict 66 IT-only, 12 ZL-only and uncertainty margins motivate this separate net-count and omission audit. No prior joint fixed-budget derivation found there. [Recording history](../E2416/recording.md) distinguishes IT 2a EvaT and ZL 3b Eva-. A source period codes confident separation. Export processing can introduce a period from a drawing marker. U excluded interruptions and compared valid identical letters. Commas describe recorded doubt. Accepting one here is a hypothetical counting choice. ZL-only uncertainty is certified on this population, without assuming a general absence of doubt in IT.

Only summary.csv feeds the calculation. SHA-256 `163bcdd89330fca1fc5d544984bf19c3c963d3b5888206e4dbb643771bef2b36` verified before parsing. The completion metadata matches the binding file hash `cd5b210f4c5b3f943b54534686ba1ca442c19c1e2aabdd8a7d60b180e1bcf84b` and declares receipt digest `d1308c53307a8bb04183569cda872451846bacfbfd04c560f2f135782a1ad62a`. The original receipt was not needed or revalidated. Static producer lines 37–110 checks both representations and fixes IT, varies ZL only on spacing rows, sums row extrema and deletes whole units. See role flags, [exclusive fields](../../tools/cut_ranges.py#L6), [metadata verification](../../tools/cut_receipt.py#L81), [table export](../../tools/cut_tables.py#L12). Prior software was neither imported nor executed.

All 372 distinct rows reconcile for the relevant integer columns. Strict/spacing/combined have 41/42/43 represented sheets, 13 gatherings each, two original splits, seven joint IT/ZL start/end/middle roles, four letter bands (<20, 20–39, 40–59, ≥60), one total and all sheet and gathering complements. The band formula uses offsets+1. Only nonempty groups are exported. Missing groups contribute no counts to addition and have undefined rates. Two sheets occur only in spacing, one only in strict. Zeros with a positive denominator remain. Every sheet subtotal sums to its gathering. Retained counts plus omitted counts equal the panel. Adding strict and doubt counts within a unit is valid. Averaging their rates as though they had equal denominators is not.

## Identities and attainable signs

For each cell take B,C as IT-only and ZL-only counts, H common, A neither, N total offsets. The subscript − denotes the low marginal value, + the high. All doubts absent gives (B+,C−,H−,A+). All present gives (B−,C+,H+,A−). Both tuples sum to N. Each counted doubtful ZL mark moves either one B to H or one A to C. Therefore

* Total doubt M = (B+ − B−) + (C+ − C−) = (H+ − H−) + (A+ − A−).
* Here 502 + 281 = 783. Independently the discordance width is 783 because IT is fixed and every ZL choice is free. Choosing ZL to disagree at every doubt attains the upper discordance value, a different convention from counting them all.
* Net total (B+H)−(C+H) = D−k where D = B+ − C−, k any integer from 0 to M. Every k is realizable under the plan's separate choices. No re-admission. The pooled rate in percentage points is 100(D−k)/N. Strict gives a single point.

TRAIN strict +34, doubtful +331 to −148, combined +365 to −114. VAL +20, +224 to −80, +244 to −60. Combined TRAIN and VAL have 479 and 304 doubtful divisions respectively, with fixed offset counts 32,175 and 21,374. These are previously exposed labels.

|Panel and grouping|Positive only|Negative only|Tie only|Positive or tie|Negative or tie|Both signs and tie|
|---|---:|---:|---:|---:|---:|---:|
|Strict sheets|22|2|17|0|0|0|
|Doubt sheets|1|0|0|6|3|32|
|Combined sheets|5|0|1|3|1|33|
|Strict gatherings|10|1|2|0|0|0|
|Doubt or combined gatherings, each|0|0|0|1|0|12|
|Strict roles|3|0|4|0|0|0|
|Doubt or combined roles, each|0|0|0|2|1|4|
|Strict splits / bands|2 / 4|0|0|0|0|0|
|Doubt or combined splits / bands, each|0|0|0|0|0|2 / 4|

Within a unit zero is attainable iff 0 ≤ D ≤ M. Direction table includes all local budgets and denominators with rates as fractions. A group can support several signs across resolutions. No zero offset denominator occurs in those rows. Original selection still omits unequal letters and quality failures.

## Equal-unit allocations

For u represented units, the mean is Σ(Dᵢ−kᵢ)/Nᵢ divided by u. With Σkᵢ=k and integer limits ℓᵢ≤kᵢ≤hᵢ, fill minima first. Allocate the remaining marks first to largest N for the maximum, smallest for the minimum. Exchanging one mark from a higher cost 1/N to a lower one increases the mean. This proves both endpoints. Certificates give order, exact rates and attaining vectors. For every k one may call `envelope(U,k)` with (N,D,M) triples in that order. Positive, zero and negative endpoint run lengths cover k=0…M in order. Both signs are possible inside opposing strict endpoints. The endpoint interval is not a continuous set.

|Equal weighting|All choices positive through k|All choices negative from k|Exact zero k|
|---|---:|---:|---|
|Doubt sheets|97|742|558 verified, others unresolved inside 98–741|
|Doubt gatherings|122|718|555|
|Combined sheets|181|756|Impossible|
|Combined gatherings|152|725|609|

The strict means are +0.1609 and +0.1571 points by sheet and gathering. For split and band means zero occurs only at 555 (doubt) or 609 (combined). Joint role means also permit 530 or 568 respectively. For the combined sheets, multiply through by the least common multiple of denominators. Only q19-1 has the prime 449 in its denominator and its numerator stays 1 or 2. Thus exact zero fails modulo 449. In general the solver tests each residual sum for divisibility by the gcd of remaining weights and capacity, pruning only impossible branches. The 3,000-node limit stopped the complete doubt-sheet tie list. A small constructive certificate at 558 is checked instead, with no other interior tie inferred. This limit does not affect either sign test.

For approximately uniform treatment use ℓᵢ=floor(pMᵢ), hᵢ=ceil(pMᵢ). Exactly the integer budgets between their sums are feasible. The certificates include both neighboring global totals at p=0,¼,½,¾,1 for every grouping. For example, with combined k=588, free sheet weights give −0.381 to +0.695 points. The three-quarter rule gives −0.166 to +0.086 by sheet, −0.138 to −0.117 by gathering. These are separate allocations. For two capacities 2,2 at half the only budget is 2. Independent Bernoulli inclusion has expectation k=pM, with a random total. Deterministic rounding has fixed local limits. Accepting or rejecting whole sheets restricts k to subset sums and links choices within sheets. No probability law or consistently rounded allocation across unrelated partitions is assumed.

## Omissions at fixed global k

The omitted marks are still part of the global budget. If unit i disappears, retained accepted marks range from max(0,k−Mᵢ) to min(k,M−Mᵢ). The table gives **last positive / first negative** budget for which the full sign and every specified omitted sign are possible. A joint answer requires one allocation throughout. Adaptive answers allow a different allocation for each question. Positive feasibility is a prefix of budgets and negative a suffix by monotonicity. Strict stays positive only.

|Panel, unit deleted|Pooled joint|Pooled adaptive|Equal-unit joint|Equal-unit adaptive|
|---|---|---|---|---|
|Doubt sheet|553 / 557|553 / 556|734 / 133|736 / 132|
|Doubt gathering|553 / 557|554 / 556|705 / 139|716 / 124|
|Combined sheet|603 / 611|603 / 610|740 / 204|741 / 202|
|Combined gathering|607 / 611|608 / 610|709 / 167|723 / 153|

* Pooled positive requires D−k>0 and kᵢ≥max(0,k−D+Dᵢ+1) for every i. Check each capacity and sum of minima against k. For both sheet and gathering deletions simultaneously, each gathering must meet its own lower bound and the sum of its sheet minima. Fill to the greater, then spend the balance freely. The joint and adaptive pooled limits for both levels equal the sheet entries.
* For equal units let sᵢ=wᵢ(Dᵢ−kᵢ), wᵢ=LCM(N)/Nᵢ. Need Σsᵢ>max(0,max sᵢ). Enumerate t=0 and every possible positive single contribution. Enforce sᵢ≤t through integer lower bounds and maximize the sum by the exchange argument. A sum above t certifies success. Any successful assignment would have been found at its own threshold. Negative uses reversed signs and complement dispositions (Dᵢ becomes Mᵢ−Dᵢ, k becomes M−k). For adaptive checks set omitted costs and contributions to zero and maximize each retained sum separately.
* Extra nested check keeping **sheet** weights even on gathering deletion. Enforcing both levels gives doubt last positive 734, first negative between 133 and 134. Combined last positive 738–740, first negative 204–227. Attaining conservative allocations add cheap marks only while all deletions retain sign. Sheet-only joint necessity and the adaptive bound restrict the other end. Exact nested adaptive limits are 736 / 132 and 741 / 202. The slack is unresolved. Gathering-weighted means with a constituent sheet removed are a different target. No nesting of two separately optimized allocations is implied.
* Two invented units each have one offset and one doubtful mark opposite an IT division. At k=1 total sign is positive. For any specified removal one can put the accepted mark there. No single allocation avoids a zero when the other unit disappears.

## Verification and restart

From the project root run the following in order. No old reader or producer is needed.

```
python -I -B -S tools/editorial_selection_audit.py
python -I -B -S tools/editorial_conventions.py
python -I -B -S tools/check_editorial_conventions.py
```

The second command checks saved artifacts byte-for-text after line ending normalization. Add `--save` only for deliberate regeneration of these derivative tables. The third checks actual certificates by direct fractions, enumerates all binary choices on tiny tables and uses independent attainable-sum dynamic programming. It covers missing support, invalid ranges, flipped editions and doubt owner, scaling, labels, uniform rounding, simultaneous and adaptive feasibility. Splitting (10 offsets,+2) into two identical-rate halves beside (2,−1) preserves pooled +1/12 but moves the mean from −3/20 to −1/30. The first proposed artificial impossible tie actually had a tie at k=2 and remains a regression check. The corrected witness uses (N,D,M)=(2,1,2),(5,0,2). The three attainable sums are −1/2, −1/5 and +1/10. No endpoint or admission was tuned.
