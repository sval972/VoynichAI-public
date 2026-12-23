# E2116 — One sign on each side nearly saturates a two-choice cut test

## In plain language

We joined two neighboring words and gave the models
all their signs and both word lengths, with the order
of the lengths hidden. The two possible length orders
put the space in two different places. Because both
options had the same signs and lengths, an uninterrupted
sign model with equal prior odds gives both the same
prediction. The stopped-word models could learn
which signs tend to occur right before and after a
recorded space.

The one-sign model selected the recorded cut about
99% of the time in ZL and 98% in IT. Adding another
sign of history gave no clear overall improvement.
It was equivalent in the separate test using pairs
that did not overlap. On pairs where both options
had the same number of familiar words, longer stopping
context did help. This is a narrow two-choice result
with both word lengths supplied. It leaves open the
full problem of identifying words in unspaced text.
Next we will ask whether neighboring close spellings
prefer a time direction, which would distinguish a
directed change from reversible reuse under stated
conditions.

## Frozen results

**CUT_GAIN_DEPTH_OPEN.** Both stopped laws beat
the equal-odds reference on the two candidate cuts.
The depth difference is open in ZL and practically
equivalent in IT under the .02-bit rule. All 2,278
and 6,219 pairs have two original INTERIOR words,
distinct widths of at least two and identical signs
and unordered widths across candidates. These cover
42 and 45 physical groups. Width-only corrections
cancel in the two-word product at identical role.
For order one only the immediate signs at the proposed
seam contribute relative odds. The higher-history
laws add terms using the left stop pair and next
two start signs. The rest of the complete score
cancels.

| Full contrast in equal-group bits per assignment | ZL [paired range] | IT [paired range] |
| --- | ---: | ---: |
| ADD_CHOICE | -0.00655 [-0.01725, 0.00276] EQUIVALENT | -0.00173 [-0.01442, 0.01052] EQUIVALENT |
| ADD_STOP | 0.02466 [0.00677, 0.04531] OPEN | 0.01135 [-0.00162, 0.02384] OPEN |
| CHOICE_ALONE | -0.01636 [-0.03792, 0.00091] OPEN | -0.00459 [-0.01662, 0.00636] EQUIVALENT |
| ONE_OVER_FAIR | 0.95241 [0.92921, 0.97216] POSITIVE | 0.91599 [0.88118, 0.94699] POSITIVE |
| STOP_ALONE | 0.01484 [0.00212, 0.03011] OPEN | 0.00849 [-0.00215, 0.01933] EQUIVALENT |
| TWO_OVER_FAIR | 0.96070 [0.94405, 0.97622] POSITIVE | 0.92275 [0.88939, 0.95017] POSITIVE |
| TWO_OVER_ONE | 0.00829 [-0.00736, 0.02883] OPEN | 0.00677 [-0.00690, 0.01971] EQUIVALENT |

Equal-group accuracy for ONE is 98.94%/98.06%.
TWO is 98.78%/98.38%. Every tie contributes half.
The positive fair comparisons are log scores, separate
from these accuracy summaries. The 1,271/3,405
nonoverlapping pairs support equivalence between
TWO and ONE and both models beat FAIR. The paired
fitting-stock count control retains 419/1,138.
The longer-stop increment at fixed longer choice
is positive in both matched views at +.08233
[.02856,.14733] and +.05284 [.02636,.08642].
The corresponding standalone stop increment is also
positive. Added longer sign choice remains open
there. The narrower supported stop comparisons are
companions, while the full depth decision stays open.

The complete line tapes preserve 4,318/11,101 adjacent
noninitial opportunities. The role rule removes
1,339/3,109, narrow width 61/167, equal width 640/1,606.
Original transcript positions and witnesses are separate.
The result compares recorded marks under an exact
two-option geometry and a fair width-order prior.
It supplies no outside evidence of physical spacing,
writing system, language or certified breakthrough.

## Verification and closure

Independent complete-word probability and local odds
calculations agree. Both checks verify the same
tape, both lengths and the candidate swap. A first
invented run used the wrong checkpoint counter name.
The original failure is preserved. Corrected full
invented geometry supports primary and disjoint
comparisons. Its stock-count companion lacks support,
while the native stock companion is assessable.
All 84 regressions pass.

Both strict derived E008 passes close with
independent receipt, source and score checks.
Producer 5.400 s and auditor 4.721 s, 87,387
encoded bytes, maximum audit difference 8.171e−14.
No native repair or raw, image, outside, historical
or protected access.

[Protocol](../experiments/E2116_WIDTH_ORDER_CUT_PROTOCOL.md) |
Closure |
[Strategy review](RESEARCH_REVIEW_20261117_GROUPS_GAPS_AND_CUT_RECOVERY_CYCLE.md)
