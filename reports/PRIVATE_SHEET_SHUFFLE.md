_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# Private spellings on five sheets | 18 December 2026

**Token shuffling can badly understate variation if lines travel together.** In an exploratory check, q20-3 has about 15–16 more private spellings per 100 tokens than q20-5 and q20-6. Both contrasts have small conservative probability bounds under a common bag of uniformly shuffled word occurrences. A four-line invention produces an even smaller bound a quarter of the time under exchangeable whole lines. Do not use token shuffling alone to attribute this contrast to a sheet effect.

## Which counts can be recovered?

[The full table](E2393_PRIVATE_HAND_STOCK_DECISION.md) gives Hand 3 as 226 lines, 2,024 tokens and 883 types. [E2393 r02](../experiments/E2393_HAND_STOCK_R02.md) preserved the partition. [E2394, Inputs and sample and the full-block omissions](../experiments/E2394_MATCHED_HAND_STOCKS.md) uses those same agreed cuts and multiplicities, with a bijection of types across conventions. Its [five omission rows](E2394_MATCHED_HAND_STOCK_DECISION.md) remove entire sheets, separately from the twenty matched draws. Subtracting each remaining total gives the omitted line and token counts. A type disappears precisely when all its occurrences in this inventory were on that sheet. A spelling repeated there still counts once. There is no claim of privacy elsewhere in the book.

| q20 sheet | Remaining lines / tokens / types | Removed lines | Removed tokens | Private types | Private per 100 tokens |
|---|---|---:|---:|---:|---:|
| 1 | 195 / 1744 / 809 | 31 | 280 | 74 | 26.43 |
| 3 | 182 / 1636 / 713 | 44 | 388 | 170 | 43.81 |
| 4 | 187 / 1709 / 757 | 39 | 315 | 126 | 40.00 |
| 5 | 172 / 1557 / 752 | 54 | 467 | 131 | 28.05 |
| 6 | 168 / 1450 / 719 | 58 | 574 | 164 | 28.57 |

Checksums are 226 lines and 2,024 tokens, with 665 private types and 218 occurring on multiple sheets. Private types per token is a density, not the fraction of tokens belonging to private types.

## Conditional proof

Fix the external allocation and pooled bag for sheets A and B, capacities m ≤ n, both positive. Under the token null the m occurrences for A form a uniform subset of labelled copies. In an auxiliary experiment assign each independently to A with fixed p = m/(m+n). Ignore any type present outside, but **keep its tokens** in the capacity calculation. For the other types condition on the exact set confined to a single sheet, without conditioning on which sheet. These events, or their complements, factor by type on disjoint copies. Thus the confined types independently choose A with probabilities p^f/(p^f+(1−p)^f) ≤ p for multiplicity f ≥ 1. This independence generally fails at fixed capacity.

Let a,b be the resulting private counts and U = Pr[Bin(a+b,p) ≥ a], including U=1 if a+b=0. Coupling to independent Bernoulli(p) variables gives stochastic domination at each confined set. The inclusive discrete tail therefore satisfies Pr(U ≤ u) ≤ u, also after averaging over those sets.

Move one occurrence B → A, keeping p fixed. An ignored type changes nothing. Losing one B-private type reduces the binomial trial count at the same cutoff. Gaining one A-private type adds a trial and raises the cutoff by one. Both operations weakly decrease U by coupling the old and new binomials. A singleton makes both changes. Other moves leave U unchanged. So the event U ≤ u is increasing along prefixes of a random permutation of the labelled copies. Given k assigned to A, this prefix is uniform. For k ≥ m the conditional probability is at least the one at m. With D = Pr[Bin(m+n,p) ≥ m], we get

    D × Pr(U ≤ u | exactly m assigned to A) ≤ Pr(U ≤ u) ≤ u.

Hence min(1,U/D) is conservative at the required capacity, conditional on the outside and pooled bag, and therefore unconditionally. No assumption of independence among the ten pairs is needed.

## All ten directions

Smaller to larger by token capacity. Difference Δ is A minus B private types per 100 tokens. Bounds are rounded for display. The last column multiplies the capacity bound by ten and caps at one.

| A,B | a,b | Δ | U | D | Capacity bound | ×10 |
|---|---|---:|---:|---:|---:|---:|
| 1,4 | 74,126 | −13.57 | .998364 | .516056 | 1 | 1 |
| 1,3 | 74,170 | −17.39 | .999927 | .514794 | 1 | 1 |
| 1,5 | 74,131 | −1.62 | .683390 | .513815 | 1 | 1 |
| 1,6 | 74,164 | −2.14 | .732674 | .512869 | 1 | 1 |
| 4,3 | 126,170 | −3.81 | .797534 | .514600 | 1 | 1 |
| 4,5 | 126,131 | +11.95 | .00277151 | .513598 | .00539627 | .0539627 |
| 4,6 | 126,164 | +11.43 | .00290370 | .512626 | .00566436 | .0566436 |
| 3,5 | 170,131 | +15.76 | .0000723960 | .513277 | .000141047 | .00141047 |
| 3,6 | 170,164 | +15.24 | .0000604573 | .512262 | .000118020 | .00118020 |
| 5,6 | 131,164 | −0.52 | .584461 | .512002 | 1 | 1 |


## Whole-line check and decision

Four labelled lines of 16 tokens each. A gets one uniformly, B the other three. One line contains 16 different singletons. The other three are identical repetitions of two alternating types. With probability 1/4 A gets the singleton line, giving (16,2) and a token bound of 3.80 × 10⁻⁸. If both fillers also occur outside, (16,0) gives 4.25 × 10⁻¹⁰. Spreading four singletons onto each line in the same pooled bag gives bound 1 every time. Bundling couples the types, and the fixed-size subsets no longer range uniformly over tokens.

Even the **same observed sheet bags** can support different line tails. Keep both fillers outside as well, put eight singletons on the observed A line and distribute the other eight as (8,0,0) or (4,2,2), completing each line with alternating fillers. The probability of at least eight A-private types is 1/2 or 1/4 respectively.

For any later exchangeable-line control one sufficient anonymous input per comparison is the multiset of line lengths and the number of pooled-only types for each identical set of incident labelled lines. A type is private exactly when its entire support goes to one side. No spelling or within-line multiplicity is needed beyond lengths. Preserve capacities, line counts if conditioned, and any blocking restrictions. Uniformly weight feasible labelled allocations, including repeated lines. Marginal totals alone do not identify this law. Require actual variation and a defensible exchangeability unit before interpreting residual evidence. No line test on manuscript material was authorized.

[Reproduce](../tools/private_sheet_arithmetic.py) with `python -I -B -S tools/private_sheet_arithmetic.py` followed separately by `tiny`, `tables`, `lines`. Before application, 1,784 exhaustive multiplicity, external-presence and capacity combinations of 2–7 tokens passed joint factorization, every single move and every attainable threshold under both allocations. The two table tails were independently computed by direct upper sums and complementary lower-mass recurrences with exact integers. Only published scalar inputs and inventions. No new study or change to the earlier decisions.
