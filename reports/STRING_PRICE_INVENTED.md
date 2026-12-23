# How many units could shorter codes actually save?

16 December 2026 · Invented words only. **The proposed price bound is valid.** It can limit savings even when a compound is possible. It need not find the true optimum. It changes nothing in the pending review.

## Problem and closest comparisons

For a multiset of complete nonempty words of total size N, minimize the number U of pieces over all tilings with at most K distinct used nonempty strings. Preserve all positions, word cuts, multiplicities and internal order. The maximum saving against one piece per position is N−U when feasible. No dictionary, decoding uniqueness, language, link between words or extra bound on string lengths. This is a token count objective. Bit compression with dictionary storage costs is different.

Our [earlier proofs](FIXED_STRING_PROOFS.md) bound the number of dictionary entries or force particular literals. [One extra entry](FIXED_STRING_SAVINGS.md) assumes all literals available. E569 and E597 test decoding properties. This question permits dropping literals even at a tight budget.

[Prior art and exact versions](../literature/notes/PRICE_MATH_20261216.md). The generalized graph in [Tempus et al., §3](https://arxiv.org/pdf/2605.22821) includes this integer vocabulary-selection objective with all edges priced and no edge joining words. [Du and Chen, Theorem 1](https://arxiv.org/pdf/2609.35869) price occurrence links and use shortest paths, mandatory single bytes and a budget for extra types. Here we instead price exact position coverage and retain disjointness **within each type**. A link bounding each occurrence separately by its type mass is weaker locally. In AAA put half a path on AA|A and half on A|AA. The two AA occurrences each take half, but both cover the middle position, so together require AA type mass one. No claim of mathematical priority.

## Certificate

Let p be arbitrary signed prices on the N separate positions. For each distinct nonempty within-word substring t, including singleton signs, give a placement I weight sum(p over I)−1. Let g(t) be the maximum sum of weights on a disjoint family of placements of that type, possibly empty. Sort equal-width placements by end. The optimum through the current interval is the better of skipping it and taking it plus the optimum through the last compatible predecessor. Different word occurrences are separate, including repeats. No candidate crosses a cut.

The actual uses of each type form such a packing. Summing their weights over types gives exactly sum(p)−U. At most K types are used. Hence

**U ≥ ceil(sum(p) − sum of the K largest g values)**, padding with zeros.

A bound above N proves infeasibility. At equality **before rounding**, every used type realizes its maximum and the used gains sum to the full top-K charge. Thus no strictly higher gain is missed in favor of a lower one. A positive cutoff forces all types strictly above it, with freedom among ties. Slack budget requires every unused gain zero. These conditions do not construct a tiling. Rounding alone can conceal slack.

## Exactly which relaxation?

For each t place nonnegative mass on each nonempty disjoint packing P, with total at most one for that type. Give the residual probability to inactivity. Across all types the sum of active masses is at most K. Each position must be covered with expected multiplicity exactly one. Minimize the expected number of placements. This is a finite linear program, even though one type can have many packings. Correlating the different types to tile **in every realization** would instead impose the integer problem.

Dualize only the coverage equalities, with signed p multiplying one minus coverage. At fixed p, a unit of active mass goes to a maximizing packing with gain g(t), or stays inactive. The remaining maximization of total gain with masses in [0,1] and integral budget K fills the largest K nonnegative bids. Thus the unrounded formula maximized over prices equals the fractional optimum by finite LP duality. Equivalently assign a nonnegative budget multiplier b and pay Kb plus the sum of max(0,g(t)−b), minimized at a cutoff bid. If fractional coverage is impossible, separation from the compact convex coverage set gives an unbounded price certificate. Finite subgradient search has no such guarantee.

## Constructive and computational checks

[Integer search](../tools/string_price.py) starts with p=1, which gives the simple N minus top-K disjoint per-type savings bound. The selected maximizing packs supply a supergradient, one minus coverage. Iterate on an integer grid using the supplied feasible unit count as a target, or N+1 without a witness. Only the best exact numerator counts. The [independent verifier](../tools/string_price_audit.py) schedules backwards within each word and checks all substrings again. Separately it concatenates every proposed segmentation, checks nonemptiness and counts distinct used strings. Any verified tiling of cost V caps minimum U at V. Always combine the price lower bound with at least one unit per word. A certificate proving s compulsory singleton types at **this K** can also reserve those s slots and subtract only the largest K−s compound savings from N. A proof at smaller K is insufficient.

[Reproduce](../tools/test_string_price.py) with `python -I -B tools/test_string_price.py`. Each run capped at 45 CPU seconds, 90 elapsed and 256 MiB. Final run 1.86 CPU seconds, 20,574,208 peak bytes. All 420 unordered binary two-word inputs with repetitions, lengths 1–3 and K from 0 through 3 agreed between exhaustive cuts and enumerating possible books. The price lower bound reached the optimum on all 230 feasible cases given the oracle upper bound as a target. It refuted the other 190. During development a target of N without a tiling stopped at N and left all 190 unproved. Changed that search target to N+1. Exhaustive signed overlap checks covered all price vectors on {−2,0,3} through seven repeated positions and each width, including zero gains.

|Invented words|K|N|Minimum by word count alone|Simple raw bound|Price bound|Verified minimum|
|---|---:|---:|---:|---:|---:|---:|
|A, B, twenty AB, AC|3|44|23|23|43|43|
|A, B, AA, AAA, AAAAA, ABAB|3|16|6|4|12|12|
|AAAAA, AAAA, AAAAAA|2|15|3|−2|5|6|
|A, B, AB, BA|2|6|4|4|6|6|

In the first row, A and B must be literal, leaving at most one compound. That conditional bound alone permits saving 20 via AB. But C also needs coverage. The book A, B, AC spells every AB with two units and AC with one, proving exactly one possible saving. For a short independent price certificate give A and B alone and the final C price 21, all others one. Three maximum gains are 21, 20, 20 (AC, then ties among A, B, AB and C). The bound is 104−61=43. In the third row the search still missed by one at 800 iterations. No claim this particular miss is inherent to the relaxation.

**Length-only cross-check.** Forget spelling, enumerate all sets of up to K positive piece lengths through the longest word, and minimize the number of summands by dynamic programming separately for each word under the same set. Every real tiling survives this relaxation. In table order the minima are **23, 8, 6, 4**. The third case where the price search missed is actually settled by lengths alone. The rare-sign case improves from 23 to 43 even against the stronger length baseline. The added check repeated only the invented suite in 1.73 CPU seconds, 20,942,848 peak bytes.

## An unavoidable fractional gap

Use A, B, C, D alone once each, plus two copies each of ABC, BCA, CAB, ABD, BCD, CAD, with K=6. Give each isolated sign price five and every other position one except the middle of each cyclic word ABC, BCA, CAB, priced one half. Sum 53. The six largest gains are four each. This proves 29. A matching expected cover gives half mass each to all occurrences of AB, BC, CA and ABD. Complete the residual positions fractionally with the four singleton types. [Fixture](../tools/test_string_price.py) constructs these disjoint packings explicitly and checks all masses and expected coverage by integers. The fractional value is exactly 29. The four isolated words force their entries, and exhaustive choice of up to two others gives **30**. AB and BC suffice with the four literals. Even perfect prices plus rounding cannot close this gap.

No assignment to actual text follows. The optimum counts emitted units under exact recorded cuts, even if different parses or colliding meanings are possible. It cannot identify a key or the historical cost of writing.
