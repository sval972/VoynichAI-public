_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# Does one association strength suit every group? | 19 December 2026


The question is whether the tendency for a q opening to follow a y ending differs across groups. Holding the **total** number of such junctions fixed allows any one common strength, even a very strong one. What remains is whether the groups divide that total unusually unevenly given their opportunities.

## Exact benchmark

| Invented layout | Sites / strata / groups | Fixed total K | Reject at statistic ≥ | Null size | Power, 1 or 16 | Power, 2 or 8 |
|---|---:|---:|---:|---:|---:|---:|
| ZL size | 420 / 94 / 16 | 148 | 21 | 3.939800% | 99.958126% | 57.991218% |
| IT size | 1,598 / 273 / 26 | 532 | 31 | 4.784371% | 1 − 1.11955 × 10⁻¹⁹ in probability units | 99.476567% |

The null has all 173 integer statistics from 0 through 172 in the first layout, all 417 from 0 through 416 in the second. The smallest attainable upper tails are about 6.265 × 10⁻⁵⁴ and 1.707 × 10⁻¹¹⁴. Including the next lower score would give 5.183666% and 5.965328%, above 5%. Tiny possible tails do not imply high power. IT's wide-alternative power is strictly below one. The miss probability was converted separately to avoid rounding it away.

Each artificial stratum has half its slots after y and half marked q. Deal all size-six strata first, then all size-four strata, cyclically without restarting. ZL has 22 sixes and 72 fours. Group shapes (sixes, fours) are six (2,4), eight (1,5) and two (1,4). IT has 253 sixes and 20 fours, giving thirteen (10,1), six (10,0) and seven (9,1). Uniform means are 105 and 399.5. Add [E1109's published TRAIN excesses](E1109_Q_PREFIX_REPORT.md) of 42.840705 and 132.778870, then round once to get the invented K. No actual group allocations, overlaps, distributions or outcomes entered.

## Which previous comparisons does this differ from?

* [E1109](E1109_Q_PREFIX_REPORT.md) compared a common doubling with uniform placement. The [later odds argument](JUNCTION_ODDS_ADEQUACY.md) constrained the adequacy of that doubling and a conditional swap class using the observed total. Conditioning away the total loses that evidence entirely. A common multiplier of 100 has exactly the same conditional law as one of 1.
* [E1110](E1110_LOCAL_Q_JOINT_REPORT.md) fixed previous-ending status within the conditioning strata and looked for additional within-line concentration. [E1248](E1248_Q_LINE_MARGIN_REPORT.md) fixed line totals as well as spelling margins and found preceding-context evidence. [E1249](E1249_Q_FLANK_DIRECTION_REPORT.md) left flank asymmetry unresolved. [E1250](E1250_Q_RETENTION_REPORT.md) examined cross-line retention at fixed flanks. These do not test the allocation of the combined overlap across groups with the present margins.
* [E1386](E1386_CURRIER_BOUNDARY_TRANSFER_REPORT.md) asked about transfer of association strength between Currier cohorts and lacked support. [E1418](E1418_FIXED_Q_COUNT_PLACEMENT_REPORT.md) already showed cancellation of a common multiplier at a fixed count in its line-placement calculation. The cancellation principle is not new. No matching group dispersion comparison was located in the inspected work.
* [E1112](E1112_PRODUCTIVE_Q_WORD_REPORT.md) evaluated full spellings. [ProductiveQ](../src/statistics/productive_q_words.py) counts q openings by role h and previous-y flag b. Its adjusted probability is p(h,b) = (marked + 20 m_h)/(total + 20), with m_h the raw model's role-specific q mass. It multiplies raw probabilities by p/m_h or (1−p)/(1−m_h). [The runner](../tools/run_E1112.py) refits outside each evaluated fold. For fixed fits and exchangeable alternative slots within an exact remainder and role with unchanged later cues, a swap has odds odds(p(h,1))/odds(p(h,0)), potentially different by role and fitted fold. This is not a single shared multiplier. Out-of-fold training sets also overlap. Testing a fixed homogeneous allocation cannot adjudicate that whole-word procedure. Conditioning instead on overlap totals for every role-by-fit cell would remove corresponding fixed nuisance factors under a suitable product law, at a cost in support. No such alternative was run.

## Conditional law and computation

Fix every stratum's page, spelling remainder, role and margins. For n slots with y eligible predecessors and q marked targets, write

    W_s(x) = sum_k choose(y,k) choose(n−y,q−k) x^k
    W_g = product over s in g of W_s,  w_g(k) = [x^k] W_g(x).

These count labeled assignments. Forced overlaps shift powers, including any deterministic stratum. For a common r > 0 the vector probability is the product of w_g(k_g) r^k_g / W_g(r). At fixed feasible sum K both r^K and the normalizing denominators are constant, leaving probability proportional to the product of counts. The same holds for any mixture over a **single shared** r, or a selection weight constant at fixed margins and total.

With Z = [x^K] product W_g, the conditional marginal numerator at k is

    c_g(k) = w_g(k) [x^(K−k)] product over h≠g of W_h(x).

Compute other-group polynomials by exact high-degree division. With A = sum k c_g(k), B = sum k² c_g(k), mean A/Z and variance (BZ−A²)/Z², assign zero for zero variance. Otherwise use exactly

    s_g(k) = min(16, floor((kZ−A)² / (BZ−A²))).

Convolve sum w_g(k) x^k u^s_g(k) across groups. Extract x^K and use the inclusive upper tail of the u exponent. Reject only at or below 1/20. No random tie splitting. The groups are dependent after conditioning. The joint coefficient calculation accounts for that dependence. If only one vector is possible the statistic is zero and its tail is one.

For each alternative each group independently draws r = a or b with probability 1/2 **before** conditioning. Its unconditioned polynomial has weights proportional to

    w_g(k) [a^k W_g(b) + b^k W_g(a)].

The removed group constant is 2 W_g(a) W_g(b). Keep the null scores and cutoff. Compute the exact total coefficient and subtract the exact coefficient for scores below cutoff. Nonnegative points permit dropping terms once they reach cutoff in this latter convolution. Both runs use deficits from maximum overlap, discard unreachable totals, and cancel common integer factors. All comparisons precede rounding.

## Attempts to break the interpretation

Use a switch of two slots with one cue and one mark. Its overlap is 0 or 1 with odds r.

* **Mixing order.** Give one group two switches and the other one. For 1 or 16 and K=1, the probability of (0,1) is 14357/27771 when drawn as specified. Averaging the four conditionals equally gives 157/396. Rate assignments must be reweighted by their probabilities of reaching K.
* **Role confounding.** Give each group one switch. If the first contains only role A with odds 16 and the second only role B with odds 1, the conditional allocation at K=1 is 16:1. A group-only rule with those odds gives identical observations. Replicating the switches preserves this equivalence.
* **Invisible differences.** Give both groups two switches in different roles. Use role odds (1,16) and (16,1) respectively. Both group polynomials are (1+x)(1+16x) despite opposite role schedules. Swapping either schedule cannot be detected from group totals. At K=1 the entire allocation law even agrees with the common null. At K=2 it need not. With one switch per group and K=1 even two different attainable vectors always tie on this statistic.
* **Dependence or selective retention.** For two groups of two fair switches each at K=2 the null masses on (0,2), (1,1), (2,0) are 1/6, 2/3, 1/6. Copy the same fair bit within a group, independently between groups, and conditioning leaves only the two extremes equally. Every switch is still marginally fair. Selecting extremes from the null also gives that law. A group state, duplicated phrases, or retention depending on cue and mark can thus change the conditional tail without any group difference in marginal odds. Sharing only one global random r does not do so.

## Checks and next decision

[Reproducible script](../tools/conditional_group_dispersion.py), from project root with `python -I -B -S tools/conditional_group_dispersion.py` followed separately by `check`, `ZL`, or `IT`. Direct slot enumeration agreed on 56 conditional cases across eight layouts including deterministic margins and offsets, with 21 nonempty rejection regions. It checked common multipliers 1/3, 1, 2 and 7, marginal probabilities, scores, every inclusive null tail and both alternative rejection probabilities. A separate exact tie check covers equality at .05. Full calculations checked coefficient mass and first moments. Job limits were 55 CPU seconds, 90 seconds elapsed, 256 MiB per layout. The final runs took about 0.31 and 5.73 CPU seconds, below 31 MiB peak each. A second formatting pass displayed the tiny IT miss probability without changing the test.

