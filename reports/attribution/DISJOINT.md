_Edited archive copy. Some lines were omitted. See [edition notes](../../EDITION.md)._

# Two physical supports, one direct comparison of all three sections


## A. The two samples and their price

**Two gathering-disjoint samples support the three differences simultaneously under additivity. Only one supports them all directly.** This is true on the original TRAIN part alone as well as on all development. Released VAL alone supports none, even before deletion. The second support is possible only by borrowing across strata. No independent writer or subject claim follows.

Here is one pair, verified against the original split-specific carrier counts. An entry only designates an available profile on a physical unit. Other profiles on the same unit cannot be used by the other sample.

|Sample|Gatherings|Sufficient sheets and profiles|How the three differences are obtained|
|---|---|---|---|
|First|1, 19|q1-1 supplies 1AH and 1AT, q19-1 supplies 1AP|All three directly within 1A|
|Second|4, 13, 15|q15-1 supplies 1AH, q15-2 supplies 1AP, q4-2 supplies 2BH, q13-2 supplies 2BT|H−P at 1A, H−T at 2B, P−T by subtraction|

These are disjoint even at the coarser gathering level. If each profile must instead use a different gathering *inside* each sample too, substitute q2-1 for the first H and q3-1 for the second H. This is also available in TRAIN. No split was reassigned. The machine ledger may display other equally valid witnesses. A gathering sample consumes its entire gathering. Grouping by sheet alone does not enforce that condition.

|Difference|Additive sheets / gatherings|Direct sheets / gatherings|Inclusion-minimal sets of profiles permitting additive identification|
|---|---|---|---|
|IHP|3 / 2|3 / 2|hp or ptuv|
|IHT|2 / 2|2 / 2|ht or uv|
|IPT|2 / 2|1 / 1|pt or hpuv|
|All three in each sample|2 / 2|1 / 1|hpt, hpuv or ptuv|

The symbols h,p,t,u,v denote means at 1AH, 1AP, 1AT, 2BH and 2BT respectively. Here H = herbal, P = pharmaceutical and T = text only. Direct means matching the other two fields exactly within each difference. The two IHT realizations occur at **different** strata. If one fixes the same stratum across samples, each has at most one IHT realization. Indirect minimal alternatives for IHP and IPT and both indirect joint alternatives all require v and so give at most one such sample. IHT has no other minimal path.

**Upper certificates.** Every P path needs 1AP on one of q15-2, q19-1, q19-2. Every T path needs q1-1 or q13-2. Only q1-1 offers a direct T match for P. Thus there cannot be three complete supports, even by sheet. Three direct H−P sheet pairs are realized by pairing those three P units in order with q1-1, q1-2, q1-4. For two separate gatherings per H−P pair use q15 with q2 and q19 with q3. The table counts carrier separation **between** samples. Within each sample multiple roles can share one carrier. The stricter different-endpoint direct pair counts in E2448 are compatible.

**Correction to the proposed shortcut.** Each of the other 14 contrasts has a fatal gathering in the [published loss table](../E2448_ATTRIBUTION_SUPPORT_DECISION.md). A fatal gathering must occur in every support, giving exactly one gathering-disjoint realization because the full set works. Eleven also have a fatal sheet, including all hand contrasts and Currier. IBH, IBP and IBT each fail on q13 but **no individual sheet**. Their exact additive sheet maxima are 4, 3 and 2 respectively. The corresponding direct pair counts in E2448 are 3, 0 and 1. Thus a blanket one-sheet limit would be false. TRAIN has the same maxima except contrasts involving absent hand 5 are zero. VAL supports no within-factor contrasts. Some sheets straddle the old splits, so withholding a split would not establish physical independence.

**Checks.** Verified the published completion hash and all six member digests. Subtract each saved deletion count from its own baseline to recover incidence, checking totals and the full arrangement against the saved block design. Enumerated all 1,024 full-ledger profile subsets by integer rank augmentation and checked the three minima independently via the weight family below. Enumerated covers by choosing one carrier per required profile, collapsing repeats inside a sample and removing supersets. A complete sample must hit any fatal set. Branching on one such hit per sample yields disjoint feasible allocations. Recheck rank on each actual union and failure after deleting the displayed upper cut. Every count meets its cut bound here. Each single-contrast additive cut was also checked against the original minimum-loss family. This matching of bounds is a property of these instances.

Even with distinct parchment units, classification sources and inclusion rules are common. Comparing the same quantity across the two samples requires transportability across their physical groups and, for the indirect path, a common H−T contrast across hand and variety. Direct contrasts can describe different strata without asserting such equality. Unrestricted offsets for every sheet eliminate IHP and IPT in the original design. That stress test in [E2448](LIMITS.md) still applies. Nothing here makes the collections independent realizations of an outcome process.

## B. What is borrowed?

There are ten means and rank nine. The only observable additive restriction up to scale is

**r = h − t − u + v = 0.**

The four terms have coefficients +1, −1, −1, +1. The direct H−P difference h−p can be replaced by t−p+u−v, H−T by u−v instead of h−t, and P−T by p−h+u−v instead of p−t. In each case the replacement subtracts r. Every linear witness adds some multiple of this same relation. Minimal support occurs when a nonzero coordinate cancels. Taking inclusion-minimal unions of the resulting supports yields exactly the joint list. Only two differences are linearly independent since H−T equals H−P plus P−T. Neither disjoint sample by itself can check r, because it needs **both** unique T carriers.

**Invented bounded means.** Give 1A the values (H,P,T) = (.75,.50,.25), and 2B the same observed H and T. Keep all other occupied cells fixed at .50. The observable check always holds. At 2B, P=.50 transports both differences. P=1 reverses H−P, while P=0 reverses P−T. The two reversals cannot occur together. In a third stratum 3A with all three cells unobserved, (.25,.50,.75) reverses every difference, whereas the 1A values transport all three. No occupied number differs between these worlds.

For rates in [0,1], the sharp no-assumption intervals in 2B are [−.25,.75] for H−P, [.5,.5] for H−T and [−.25,.75] for P−T. If all three differences can change by at most δ each between any two of these strata, the first and last become .25 ± min(δ,.5), coupled through their sum .50. Take P=.5±min(δ,.5). At 3A every difference has range [−1,1] without transport and, for a reference difference d, **[max(−1,d−δ), min(1,d+δ)]** with transport. To attain either endpoint e, leave 2B identical to 1A. Change the first and second members of the target pair monotonically in opposite directions by a total of |e−d| using their available headroom. Hold the third member fixed. Its two contrasts each change by at most that amount. This proves sharp marginal bounds for continuous means, without claiming simultaneous attainment of every endpoint. Complete enumeration on the quarter grid checked nine caps from 0 to 2 and 625 possible completions per cap. At δ large enough to be vacuous the full widths return. No outcome was used to choose δ.

## C. Single-loss resistance does not imply two disjoint samples

For a fixed stratum and three required profiles, give the three invented sheets the sets HP, HT and PT. Any two sheets suffice. Losing any one leaves all comparisons. HP alone is obtainable on the first sheet or jointly from the other two, likewise HT and PT. Yet each complete three-profile sample requires two sheets, so two such samples require at least four. Even requesting HP and HT alone jointly produces this obstruction. No one- or two-unit example can do this for any monotone nonempty requirement, since after either deletion among two units each singleton would have to suffice.

Enumerating all 585 labelled 0–3 carrier incidence tables over the eight possible subsets including the empty set, only the six permutations of that triangle gave the joint separation. This minimality claim concerns direct three-profile coverage. We tested every carrier and profile permutation, including controls HP,HP,T (last sheet essential) and HPT,HPT (two complete samples). An independent exhaustive assignment of every unit to labelled samples checked the packing routine.

For a single direct pair on disjoint carrier classes the maximum equals the smaller class size by pairing by index. Single-loss survival is equivalent to both counts being at least two. Even if one unit may carry both profiles, use every dual unit alone then pair the remaining two exclusive classes. Again the maximum is the smaller total carrier count. With any number of nonoverlapping classes, indexed pairing proves the analogous minimum for simultaneous coverage. The triangle shows why that argument stops working for three overlapping classes. In all monotone cases two disjoint supports imply single-loss resistance because at most one support can be hit.
