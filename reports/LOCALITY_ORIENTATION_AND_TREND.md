_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# How much can the local comparison detect after ties and drift?


Only inventions and the [previously published counts](GC_COMPULSORY_CUTS_AND_PARAGRAPH_SCALE.md) were used. The comparison and its [mask and swap assumptions](PARAGRAPH_LOCALITY_SWAP.md) remain separate from the earlier [copy control](PARAGRAPH_COLLISION_LIMIT.md). No positions, transcripts, keyed offers or hidden choices entered these calculations.

## Independent-triple benchmark

T is the target, A the same-paragraph predictor from another line and family, B the other-paragraph predictor of the same template and line role as A. Each triple starts anew. Give T and A one rate, .16 or .68 with equal probability, and B a separately drawn rate with that law. Draw bits independently given the rates. This removes the old simulator's sharing of preferences across triples. It is a deliberately specified alternative, not an empirical reconstruction.

The one-rate mean is .42 and second moment .244. Hence (T,A) has masses .404, .176, .176, .244 in binary order. B independently has probability .42 of one. Here are the joint masses multiplied by 12,500. A win means A alone predicts T correctly.

| T | A=B=0 | A=B=1 | Win | Loss | Discordance given T | Win given T and discordance |
|---|---:|---:|---:|---:|---:|---:|
|0|2929|924|2121|1276|3397/7250|2121/3397 ≈ .62437|
|1|1276|1281|1769|924|2693/5250|1769/2693 ≈ .65689|

Thus ties, wins and losses have probabilities .5128, .3112 and .1760. Mean advantage is .1352 per triple. Discordances average 62.3616 of 128 or 229.9584 of 472. The win rate among them is 3890/6090. The calculation integrates over the actual distribution of counts under the model, without substituting those averages as sample sizes.

**Conditional optimum.** Fix the entire target vector and each unordered predictor pair. Ties take no orientation. Under joint swap symmetry the remaining bits are uniform. Let m and n count discordant triples at T=0 and T=1 respectively. For i and j wins in the two strata, the likelihood ratio is proportional to

`(2121/1276)^i (1769/924)^j`.

At most .05 of the fair mass may be taken **at each conditioning value**. Sort descending, include full bins up to the limit, then randomize in the next bin to spend the remainder. Moving rejection mass from a lower to a higher ratio increases power, proving optimality. This allows random calls even on all ties. A conservative deterministic test omits the entire boundary bin. The deterministic optimum can instead take a fixed lexicographic subset of the boundary orientations up to floor(2^(m+n)/20) total atoms. It needs arbitrary fixed occurrence order to break ties and is not permutation-invariant in that bin. Their weights are identical under both laws.

The simple sign test discards the two target classes. For d discordances its cutoff is the first w whose inclusive upper Binomial(d,½) tail is ≤.05, with no rejection possible below five discordances. Average its alternative tail at 3890/6090 over Binomial(N,.4872). Randomizing in its boundary bin separates unused test size from information in T.

| Power, one-sided conditional .05 | ZL N=128 | IT N=472 |
|---|---:|---:|
| Simple inclusive sign | .672392600 | .994674358 |
| Randomized sign | .713254882 | .995555450 |
| Likelihood order, whole bins only | .714371190 | .995935306 |
| Best deterministic, fixed atom order | .720853711 | .995995142 |
| Best randomized | .720853711 | .995995142 |

Each displayed number is a lower bound with an upper bound one unit higher in the ninth decimal place. The last two figures agree to this resolution. In ZL using T beyond a randomized sign count adds only about 0.76 percentage point. In neither reading is this a calculated power for the **equal-sheet** statistic. For any fixed grouping with the same independent alternative, a test respecting that conditional level cannot exceed the optimum. The conclusion need not carry to shared paragraph states, other rate contrasts, outcome-dependent selection, different conditioning or a new design. Witnesses are dependent views. No joint success probability by multiplication.

**Numerical certificate.** [Script](../tools/locality_orientation_power.py) orders likelihood ratios by integer products and checks strict across-bin ordering. Within a stratum, bin sizes are C(m,i)C(n,j). If H fair atoms lie above the boundary, multiply the alternative mass of **one** boundary orientation by (2^d−20H)/20 to add the randomized contribution. Each atom uses the four integer win/loss weights above. Multiply by C(N,m)C(N−m,n)6410^(N−d) and divide by 12500^N. This sums over all tied outcomes and stratum placements. Omit a count only if one marginal binomial point probability is below 10^−11. Charge the exact omitted joint mass at power zero and one. The 4,011 ZL and 15,104 IT count cells evaluated leave respectively 1.52×10^−11 and 4.76×10^−11 mass or less. Independent enumeration of all eight raw triples and their products through N=5 reproduces the untruncated optima and inclusive sign law. CPU about 0.9 and 18.8 seconds for the two larger calculations. Reproduce from project root with `python -I -B -S tools/locality_orientation_power.py` followed by one of `tiny`, `128`, `472`, `sign`.

## What row conditioning removes

Suppose that, conditional on the fixed layout, choices are independent with log odds α(side, exact template, role) + β(side) × numbered row. More generally the same result holds if the conditional orientation probabilities have exactly the product odds below. The matched intercepts cancel. Fix all T, unordered A/B pairs and unpaired choices. On a discordance let H=1 if the **later** predictor carries one, and let Δ>0 be the predictor row gap. Both predictors cannot occupy the same row under the original paragraph rule. Later versus earlier odds are exp(βΔ). On each side the conditional orientation vector has probability proportional to

`exp(β × sum(Δ H))`.

Conditioning on the sum of rows of all positive predictors is equivalent to fixing this weighted sum. The earlier rows and all tie contributions are constant. Each feasible assignment on that side is now equally likely. Condition **separately per side**, since pooling does not cancel different slopes. This removes a linear trend on log odds in the specified row coordinate only. Equal predictor-to-target distances are not required for this algebra.

For exact enumeration start a side with one assignment at (total,score)=(0,0). For each discordance branch to (total+rowA, score+2T−1) or (total+rowB, score−2T+1). Retain counts at the conditioned total. Normalize within side, weight scores by 1/(S nₛ) using all triples on the sheet including ties, and convolve across sides under the joint law. Include equality in the directional tail. The distribution need not center on zero. A single assignment or constant score gives tail one.

* Equal gaps give the simplest residual comparison. Two discordances can exchange which one has the later positive **only** when one is later and one earlier. Their score changes only if the coefficients (2T−1) times +1 for A later or −1 for A earlier differ. With matched gaps, merely having opposite A directions does not suffice.
* An invented boundary after row 8 with (A,B,T bit) = (3,11,0) and (14,6,1) illustrates failure. One later positive lets either orientation occur but fixes the score at zero. Two later positives force the unique perfect-win assignment. A common odds jump at that break multiplies likelihood by a factor depending only on the same later-positive count. Conditioning removes this jump too.
* At gaps 2,4,8 every subset sum is unique. At 4,6,10 there is a trade 4+6=10 despite no equal pair. In the checked example the two possible scores are −3 and +3. Pairwise matching alone is sufficient for some residual comparisons, never necessary in general.
* For (3,9,0) and (15,21,1), with target rows 6 and 18, condition on positive-row sum 24. Score +2 has null probability ½. A fourfold odds jump after row 7 with no jump across the second pair raises it to 4/5. Nonlinear smooth odds proportional to row squared give 225/274. Thus residual power is possible, and smooth curvature can mimic it.
* Six equal gaps and three later positives allow 20 assignments. With three coefficients of each sign, only one gives all wins. A common fair scheduling bit choosing all wins or all losses makes each orientation marginally fair and preserves the total, yet gives all wins half the time. Independence or an equivalent joint conditional law matters.

The [selection proof](PARAGRAPH_LOCALITY_SWAP.md) continues to hold under these flips with fixed parsing, certainty, eligibility and line roles. A new offset match must depend only on masked fields. Differences in word position, hand, template-specific slope, row length, correlated error, shared schedules or subject can violate the orientation law. An abrupt local shift can survive or disappear depending on which pairs cross it. Neither result would isolate a paragraph mechanism.

## How much could remain?

[Count check](../tools/locality_row_condition.py) uses only the values of per_page through the previously [pinned reader](../tools/paragraph_page_ceilings.py) for Git blob ed747a1fd9afd5274ed3ee867167603e6ad8f4fb. These are bounds on the **old** triples only. No location is reconstructed.

| Quantity | ZL | IT |
|---|---:|---:|
| Matched sides / singleton sides |40 / 11|64 / 10|
| Triples on sides with at least two |117|462|
| All unordered same-side pairs of triples before restrictions |246|2,773|
| Maximum disjoint such pairs before checking equal offsets |52|219|
| Maximum linear degrees after conditioning |88|408|
| Upper bound on log₂ number of assignments, rounded up |75.758|366.072|

A side with t triples has C(t,2) pairs and at most floor(t/2) disjoint pairs. Sum first within sides. There are 24 and 34 odd counts respectively. All singleton sides lose every orientation. With d>0 discordances the row constraint leaves affine dimension at most d−1, hence at most N minus matched sides overall. These are not independently flippable bits. Equal-total subsets of positive gaps form an antichain. A random ordering's nested initial segments contain at most one, and each k-subset occurs with probability 1/C(d,k), so there are at most C(d,floor(d/2)) such subsets. Multiply the corresponding bounds at d=t across sides. The minimum is one assignment and **zero** score variation. No counts establish actual discordance, row sums, equal gaps, within-pair direction balance or post-conditioning power. The conditioned totals themselves use hidden answers.

