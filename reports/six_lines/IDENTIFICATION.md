# What the six-line calculation can identify

[Decision](../E2422_SIX_LINES_DECISION.md) · [Exact checks](../../tools/six_proofs.py) · [Fixed method](../../experiments/E2422_SIX_LINES.md) · [Length-only code](../../tools/six_centers.py)

## Trend cancellation

Each entry of H is a bilinear form B on the two lines represented by vectors of indicator variables for each sign at each position. The form averages dot products at the same indices, then subtracts the four displaced means. The same L is essential. Swapping line order leaves B unchanged because both orders enter. For independent lines conditional on admission, take B of the marginal probabilities. No within-line independence is necessary here.

Write odd-row probabilities as a + r b and even-row probabilities as c + s d with r,s in {−1,0,1}. These are vectors, so slopes can differ by position, sign and parity. The four coefficients of expected H are B(a,c), B(b,c), B(a,d), B(b,d), multiplying 1, r, s, rs respectively. Every row and column sum of the prescribed W is zero and rᵀWs = 0. All terms cancel. Equal expected H from an exchangeable six-line source cancels even for dependent lines. Random selection that violates these conditional assumptions can leave a residual.

For the minimum norm, use the nine-dimensional entrywise dot product. Project the lag-one indicator off the span of the six row/column indicators and the rs matrix. Their rank is six. The residual u is orthogonal to that span. A feasible matrix has dot product 1 with u, hence squared norm at least 1/‖u‖² by Cauchy–Schwarz, with equality uniquely at u/‖u‖². Rational orthogonalization yields ‖u‖²=7/9 and exactly the prescribed integer matrix divided by 14. Squared norm 9/7 says nothing about minimizing sampling variance under reused lines.

The absolute weight totals before division are 14, 21 and 7 for distances 1, 3 and 5. Only distance 3 is negative. This proves D = h1 − 1.5 h3 + .5 h5. Reversing the six *rows* preserves each pair's coefficient and exchanges its order. No characters are reversed. The two anchor orders can differ at the edges of the interior and are counted separately. Tests cover 6⁶ single-ordinal binary configurations (two center values times three neighbor sums per line, equivalent under exchanging the two neighbors after averaging both shifts), unequal lengths, duplicated overlapping windows, unequal sheet sizes and all 8,192 availability patterns on 13 rows.

## Why a local association need not identify a production mechanism

Under the eight-symbol law the preferred probability is 19/40 and each other probability 3/40. Independent same-index match probability is .265 and adjacent-index match probability .105. A run-wide template contributes the same expected excess at every distance. Persistence with rate r=.10 adds .735 r^d at distance d since the predecessor survives d transitions with that probability. The common minimum ensures every intervening row has the position. Displaced signs evolve independently. Expected D is .735(.10 − 1.5 × .10³ + .5 × .10⁵) = .072401175.

**Exact alternative.** At each ordinal separately, partition each continuous stretch of existing positions in advance. Independently start a new block at each join with probability 1−r, always starting anew after a gap. Draw one fresh sign from the position law per block. Every finite string has the persistence probability p(x₁) ∏ᵢ [(1−r)p(xᵢ) + r 1{xᵢ=xᵢ₋₁}]. Summing over block boundaries gives the product directly, including fresh draws that happen to match. The check summed all 32 partitions and all block labels for six binary rows with marginal 1/3, 2/3. Every one of 64 sequence probabilities agreed exactly. Independent ordinals give identical full observable laws. Distinguishing these accounts requires evidence about production that the resulting lines alone cannot supply.

**Nonlinear changes.** When the preferred symbol jumps four places, cross-source H has expectation zero and within-source H has expectation .16. For k rows before the change inside a window, the expected D in units of .16/14 is 0, 2, 10, 2, 0 at k=1,…,5 and zero outside. [Independent window tally](../../tools/six_tables.py) reproduces +.0600464 IT and +.0733790 ZL. A different example uses disjoint binary alphabets at alternating indices, probability .5+(i−3.5)²/25 on line i=1,…,6 for the first symbol. Only same-index comparisons can match. The exact expected D is .0585143, with h5=.625 exceeding h1=.5075143. The ordering criterion addresses this example but can still pass the jump case. A positive D alone does not ensure monotone decay.

**Forecast on inventions only.** If the previous sign x is observed, let q(y|x)=.9p(y)+.1 1{x=y}. Gain over the position law is log₂(q(y|x)/p(y)). Given x, all changes score log₂(.9) and repeats score log₂(.9+.1/p(x)). Weight the latter by .1+.9p(x) under persistence or p(x) under independence, then average over x. Direct joint-table summation agrees at **+.039283 bits** per observed-predecessor sign under persistence and **−.031954 bits** under independence with unchanged marginals. Preassigned blocks give the former predictive gain too. There is no fitted forecast here.

## How far apart can corresponding centers be?

Use only masked length geometry. Number the sign j from zero, with k=n−1−j advances after it. If prefix, sign and suffix widths are A,x,B, the normalized center is (A+x/2)/(A+x+B). It increases with A and decreases with B. With advances individually in [1,2], the minimum is the smaller value at (j,x,2k) for x=1 or 2, and the maximum the larger value at (2j,x,k) for x=1 or 2. The derivative in x has the sign of B−A throughout. The extrema are attained and the entire interval is attainable by continuity. Endpoint enumeration agrees at every position through length ten.

Equal advances give (j+.5)/n, placing the longer line's corresponding center earlier. The order can reverse strictly if the longer line's maximum exceeds the shorter line's minimum. For intervals [a,b] and [c,d] the largest absolute difference is max(b−c,d−a). Here are the nine odd-even comparisons per window, counted once per admitted ordinal without coefficient weighting. Offsets are fractions of independently normalized lines.

|Layout|Comparisons|Unequal lengths|Can reverse|Can only touch|Remain separate|Mean / max equal-advance offset|Mean / max pointwise bound|
|---|---:|---:|---:|---:|---:|---:|---:|
|IT|132,057|116,192|115,753|14|425|.03048 / .49283|.29375 / .70417|
|ZL|28,773|26,315|26,220|2|93|.03326 / .42969|.29783 / .65426|

Exact counts also cover all 15 unordered pairs and the five adjacent pairs. The adjacent reversal counts are 63,810/63,937 and 14,439/14,466. Overlaps repeat signs. Pointwise extrema need not be jointly attainable for one fixed set of advances. These invented advances give a sensitivity bound only. No study of ink, actual horizontal coordinates, drawing labels or physical alignment was made.
