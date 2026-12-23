# Exactly when a different retained prefix suffices for parity

17 December 2026 • **The proposed criterion is exact for binary counts with free fixed offsets.** It does not require equal retained starts. Even with unlimited prefix variation from the same book, the published packet sums still force some exceptions at K=20. They do not settle feasibility at larger K.

## Model and proof

Take a nonempty list of paired parity rows. Center by any row, letting U be the span of differences in the direct sum of the left and right binary count spaces. Write R=dim U and A,B for the dimensions of its two projections. The unknown offsets are fixed for the entire list and unrelated between sides. Use at most K joint vectors, one per unit, with no extra independent kinds in a prefix. Each pair is an arbitrary common suffix plus an extra prefix on the left. Across rows the prefix varies within d dimensions, centered on one fixed choice. The same result holds with the right side longer throughout.

Feasibility is equivalent to

**K ≥ max(A,B) and K+d ≥ R.**

Indeed the shared contributions span at most K directions. Even the longer marginal still uses only its own projection of that same book. The variation due to extending it adds at most d joint directions beyond the common span. A guarantee on latent parity dimension also suffices, since its rendered dimension cannot increase.

For sufficiency take a basis of the pure left directions L in U, dimension R−B, and one of the pure right directions P, dimension R−A. Their union is independent. Complete it by A+B−R linked vectors. Retain all linked vectors. Pair off as many pure left and pure right basis vectors as possible, retaining the sum of each pair, and keep the unpaired vectors. These independent vectors span H inside U. Both projections are unchanged because each paired sum contains the respective original marginal. The book now has max(A,B) vectors.

Each pair still needs one direction. Add as many of its pure left vectors to the book as remaining slots permit, stopping at R dimensions. The rest, at most d, are supplied by taking corresponding **paired units themselves** in a left-only prefix. Their left images are exactly the missing vectors. This proves sufficiency even when d limits variation before rendering. Reverse left and right to reverse the extension direction. Arbitrary mixtures of directions on different rows do not create another parity obstruction if the same latent prefix choices are allowed: a right-only addition equals the left-only addition plus the joint vector, and the common suffix coefficients are unrestricted.

Choose binary coefficients giving each row minus the fixed offset. Each 1 can be realized by a single occurrence. A unit emits the letters indicated on each side in any fixed order, with silence allowed. If nonempty emissions are required, a zero parity image can instead emit a doubled letter in a nonempty alphabet. To require a nonempty common suffix or prefix one can insert two copies of any available unit without changing parities. With K=0 only empty sequences are possible, so nonempty requirements additionally need K≥1. No premise that every possible unit must be used. An empty input is vacuous. The construction only promises the observed parities.

## Why the assumptions matter

A prefix menu spanning d dimensions needs ≥d+1 choices, but can require all 2^d. With two-bit marginals, use K=2. The five pairs (0,0), (1,0), (2,0), (0,1), (0,2) use bit-vector integers. Here A=B=2 and R=4. Two diagonal units plus prefixes chosen from 0,1,2 suffice. All sixteen pairs have the same dimensions but each menu entry covers at most four pairs, requiring four choices. Hence a finite menu needs further evidence.

All of a, aaa, abb have identical parity in one unchanged reading. Their integer count differences span two directions, impossible for one fixed repeated unit with a fixed offset. Even ab and ba have equal counts but cannot be different ordered concatenations of one repeated nonempty unit at the same length with fixed decoration. Restrictions on spacing, lengths, permissible words, prefixes, nonerasure or fixed position can constrain a real rendering more sharply. If the prefix can use unrelated units, the longer marginal need no longer satisfy its K limit.

[Standalone invented checks](../tools/invented_shared_prefix.py), `python -I -B tools/invented_shared_prefix.py`. All 65,535 nonempty subsets of the 16 joint vectors reduce to 67 difference spaces by translation. For each space, either direction, K=0..4, d=0..2, checked reachability by enumerating arbitrary unit sets and prefix directions from their own projections. Translation is free and the reachable sets for unrestricted coefficients are subspaces, so testing span inclusion suffices. Duplicate and zero generators cannot enlarge the space. Independently constructed and verified a witness on every predicted positive. All 2,010 decisions agreed (1,308 positives, 24,348 direct configurations, about 0.91 CPU seconds). A separate exhaustive finite-menu search checked the two examples.

## A remaining obstruction when starts may differ

The exact marginal and joint dimensions of the full historical collections are **unknown** here. A joint floor of 38 or 37 already implies K≥19 for common maps even with unlimited prefix variation since R≤A+B. There is a stronger left-marginal consequence from two published arithmetic summaries alone.

On a packet let r denote augmented joint rank and x augmented FSG rank. For any K,

    max(0,r−1−K) − (r−x) ≤ max(0,x−1−K).

The right side is a necessary error floor for the FSG marginal by itself. Sum over one disjoint partition. The [older direct bound](E2289_READING_PARITY_BOUND_REPORT.md) gives the **calculated sum** of r−x for the local packets or the maximum of local and pooled sums for the common case. It therefore *upper-bounds that particular arithmetic sum*, even though it lower-bounds errors under a different model. The [new released table](SHARED_PARITY_COROLLARY.md) confirms that the common numbers at the seven published sizes are attained by the same pooled packets. This argument would be invalid for two unspecified lower bounds on errors or an unverified mixture of partitions.

At K=20 the following are certified FSG marginal misses even if every retained span is allowed to differ, provided each still uses only the same K unit kinds and fixed rendering and offset within scope.

| Pair's row selection | Maps | ALL alone | Equal | Unequal | Strongest whole sample |
|---|---|---:|---:|---:|---:|
| FSG/IT | common |470−457 = 13|283−270 = 13|162−153 = 9|**22**|
| FSG/IT | local |0|0|48−44 = 4|**4**|
| FSG/ZL | common |175−170 = 5|105−104 = 1|64−62 = 2|**5**|
| FSG/ZL | local |0|0|0|**0**|

The maximum uses only the two disjoint strata together or ALL alone. Do not add across readings. Thus a perfect common book needs at least 21 kinds in each selection, and at least one IT-paired group individually needs that many. This deduction gives zero at the other published sizes ≥22. No marginal dimension or feasibility is estimated from zero. Reproduce the scalar calculation with `python -I -B tools/invented_shared_prefix.py totals`. No E2289 certificate, individual observation or address was used.

**Decision boundary.** For parity alone the missing quantities are the full centered dimensions in the intended population and an independent cap on prefix variation. In particular K below either marginal, or fewer than R−K independent prefix differences, refutes this explanation. For an observed physical claim one needs external evidence of the retained starts and ends or a small justified menu of possible offsets. [The recorded agreements](SPAN_LIMITS.md) do not supply it. A full parity fit would give neither the actual suffixes nor a reading. No change of access or next study follows.
