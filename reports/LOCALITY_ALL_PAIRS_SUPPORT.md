_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# When can the all-pairs comparison change?

18 December 2026 • **Many comparisons are guaranteed. No movable comparison is guaranteed once position is matched.** The key question is whether the same masked template in the same line role and position class occurs in more than one paragraph on a side. If it does, the earlier fresh-paragraph model predicts a strictly positive average advantage over permutation. If it does not, the predicted advantage is exactly zero, even though some swaps can still change the score.

These statements concern the original masked universe. They do not authorize reconstructing it. Only published counts, source definitions and invented layouts were used. No manuscript projection, outcome, outcome-dependent count, simulation of the actual layout or target score.

## Score and allowable swaps

Use one reading at a time. Keep the earlier final eligibility, before greedy selection. The page family graph includes all qualifying masked forms **before** discarding paragraphs with fewer than two families. A side needs two such retained paragraphs. Count every unordered pair of sites on different lines in different families once. Let W count within-paragraph pairs and B count across-paragraph pairs. Only sides with both contribute. Score agreement with edge weight +1/W for within, −1/B for across, zero otherwise. Average side scores within each represented sheet, then sheets equally. Distinct sites can contribute to many pairs. Every retained side contributes even if its score cannot move.

For the primary swap class require identical side, exact masked template (preserve the bench distinction), both opening and end flags and position among eligible sites on that line (first, interior, last, only). Physical-word sensitivity means the corresponding class among **all** recorded word slots, including ineligible intervening words. This refers to a recorded ordinal, not a verified ink coordinate. The code checks exact all-word index too as a distinction on inventions. Position classes need not refine one another. Do not select the more favorable result. A class lies entirely within one family, so no edge joins two members.

## Two different kinds of opportunity

Write wᵢⱼ for the signed weights, symmetric but counted only once. With binary choices x, exchanging same-class i,j changes the side score by

`(xⱼ−xᵢ) Σₖ≠ᵢ,ⱼ (wᵢₖ−wⱼₖ)(2xₖ−1)`.

The edge between the two exchanged sites would itself be unchanged. Hence the score is fixed under **every allowed permutation for every binary assignment** exactly when every such pair has identical weights to every third site. Sufficiency follows by composing transpositions. For necessity take opposite bits at i,j and set the other signs to the signs of the nonzero weight differences. The change is the sum of their absolute values. Positive sheet and side factors cannot cancel a swap confined to one side.

There is a shorter check under this enrollment.

* A class spanning paragraphs always moves for some assignment. Choose another family in i's paragraph. Its site has either a positive or zero edge to i, and a negative edge to j.
* Within one paragraph, two same-class sites on different rows have different weights only if either row contains a site from another family. A site on that row is excluded from one neighborhood and present in the other. On the same row the neighborhoods coincide.
* Consequently, a score can move **solely** because the different-line restriction excludes different neighbors. Even when opportunity exists, constant assignments or fixed choices within each class may give no change. Structural possibility says nothing about observed variation.

Now assign independent fair choices of .16 or .68 per paragraph and independent site draws conditional on those rates. Agreement has expectation .648 within and .5128 across, a difference δ=.1352. No independence between edges is needed for this calculation.

For class c let f(c,p) be the fraction of its sites in paragraph p. For distinct classes c,d put q(c,d)=Σₚ f(c,p) f(d,p). In a uniform permutation independently within classes, an edge's two sites draw from different classes. The probability their original paragraphs agree is q, **even if their original rows coincide**. Row eligibility applies to the fixed comparison positions. The bits move. The expected permuted agreement is .5128+δq. Therefore

**Expected score minus permutation mean = δ × (1 − mean q on within edges + mean q on across edges).**

Apply the same side and sheet averages to these quantities. Both terms (1−within mean and across mean) are nonnegative. If every class stays in its paragraph, the two means are one and zero. If c spans paragraphs p and r, choose a different family in p with class d. Its edge to a c site in r is across and q(c,d)>0. This proves strict positivity exactly for a class spanning paragraphs. The formula is an expectation under one stipulated model. It supplies neither power nor a physical interpretation.

## What the old counts guarantee

The [earlier margins](GC_COMPULSORY_CUTS_AND_PARAGRAPH_SCALE.md) and [published page arithmetic](LOCALITY_ORIENTATION_AND_TREND.md) suffice, without reading any positions. Here are bounds **before** any additional scope or quality losses.

| Reading | Contributing sides | Sheets | Within pairs at least | Across pairs at least | Guaranteed movable sides after position matching |
|---|---:|---:|---:|---:|---:|
| IT |64–86|30–38|472|6,028|0|
| ZL |40–65|21–30|128|631|0|

Every old triple supplies a within edge T,A and an across edge T,B. Their families differ. The two predictors share a family and give no eligible edge. For two disjoint triples on the same side there are at least **two more** across edges between their tokens. If the two target paragraphs differ, the two (T,A) pairs each contain two different families, giving at least two unequal-family cross-links. If the target paragraphs coincide, each outside B has a cross-link to at least one member of the other (T,A) pair. These counts do not overlap across unordered pairs of triples. A side with only one triple also has at least one extra across edge because B's paragraph must contain another family. Thus IT gives 472 + 2×2,773 + 10 and ZL gives 128 + 2×246 + 11. The script checks every two-triple partition using up to four paragraphs and three families. Introducing additional distinct families cannot remove an existing unequal-family link. These are floors, without an assertion of sharpness. The comparisons share sites, sides and sheets.

Ignoring position, every matched A,B is a class spanning paragraphs. But the old rule did not match position. An invented construction for any t triples puts target and donor on successive separate body rows of paragraph one, each the only eligible site and first word. Give each a distinct family. In paragraph two place each matching donor last after an additional eligible site of a new family, with a leading ineligible word. All flags match. The old greedy procedure can consume all t triples with no extra match. Every position-refined class is a singleton, under either position convention. Extra qualifying sides with zero old triples can have both families on a single row in each paragraph. Counts alone do not rule these configurations out. Conversely, splitting the two families over two body rows per paragraph at matching positions permits movement. None of this locates an actual page.

## Inventions and interpretation

[Reproducible checks](../tools/locality_all_pairs_inventions.py) run with `python -I -B -S tools/locality_all_pairs_inventions.py`. Across 144 six-site layouts and targeted cases, direct enumeration of every assignment and allowed permutation agreed with the transposition and compressed criteria. Summing over the paragraph rates and bit vectors reproduced the expectation. The checks include overlapping edges, same-row exclusions, merged families, singleton classes, both flags, position changes, sides lacking one edge class, constant bits and unequal numbers of sides. A sheet with one full-signal and one zero-signal side plus an unscoreable side, and another sheet with one zero-signal side, yields δ/4, not δ/3.

For two paragraphs each with two rows containing classes X then Y, the two within and two across comparisons reduce to (X₁−X₂)(Y₁−Y₂). The permutation mean is zero. Independent probabilities .2, .4, .6, .8 on four equally spaced sites give expected excess **.16** by smooth drift alone. An independently scheduled repeating two-zero/two-one phrase aligned with the blocks gives **1**. A constant slot pattern gives zero. Repeated phrases, strong template effects, legibility selection or editorial choices can survive or destroy the signal. Exact permutation inference requires joint invariance under the product of class permutations conditional on selection. Matching observable fields does not provide it. No conclusion about language, pronunciation, copying or an abrupt paragraph shift follows.

## Minimum future census and custody

2. **Input risk.** The original [connection](../tools/reader_vote_address.py) opens a mixed database, and its Python masking function receives strict words before erasure. The old record does not supply a reusable, approved masked site file. A future isolated custodian must verify version, split, side and sheet, each site exactly once, structural row and paragraph continuity in both readings, certainty, flags and eligible order separately per reading. Compute family components in the agreed scope before filtering, retaining no spelling, choices or cross-view links. Even templates or sparse incidence counts can fingerprint sites. Do not infer a release from the fact that focal flips [preserve selection](PARAGRAPH_LOCALITY_SWAP.md).
3. **Reduce locally.** Within a side, use only an anonymous class-to-family mapping and class counts per paragraph and row with row-to-paragraph membership. For different-family classes c,d, let N be the product of class sizes, P the sum of products of counts on the same paragraph, L the analogous sum for lines. Add P−L within edges and N−P across edges once per unordered class pair. Their q is P/N. Detect movement by paragraph spread and line co-occupancy above. For just the positive-expectation indicator, once both pair classes are verified, paragraph spread alone suffices. The full incidence calculation needs no bit, rate estimate or response count. One private sheet grouping suffices to combine side summaries. Require independent arithmetic and suppression of identifying small cells.
