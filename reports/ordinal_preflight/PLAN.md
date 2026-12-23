_Edited archive copy. Some lines were omitted. See [edition notes](../../EDITION.md)._

# Fixed ordinal opportunity and artificial line checks


After checking the registry, hypotheses, [evidence map](../../literature/notes/CAMPAIGN_EVIDENCE_MAP_2026-11-23.md) and nearby decisions, no equivalent test found. [E1766](../E1766_INTACT_LINE_DISTANCE_REPORT.md) moved intact inventories to assess word recurrence at different line distances. [E2005](../E2005_FACE_VS_POSITION_SIGN_SHARING_REPORT.md) compared ordinal line pairs across faces. [E2021](../E2021_LINE_ROLE_REVERSAL_REPORT.md) compared word matches across line ends and beginnings. [E2414](../E2414_PARAGRAPH_DISTANCE_DECISION.md) compared interior word returns around a mark at lag two, [E2418](../E2418_REPEAT_DECISION.md) immediate repetitions versus allocation, [E2420](../E2420_PASSAGE_DECISION.md) unspaced passage matches starting anywhere across gatherings. Here individual sign agreement at the same index would need to exceed adjacent offsets more for real partners than for other partners. No manuscript sign comparisons in this preparation.

## Geometry

After the group guard, verify pinned E2420 count-only support a928b2789a and E2414 geometry bb14fa0318. Project E2420 admitted line status and summed slot widths, ownership and ordering fields only. Ignore all earlier mobility, scores, word and mark outcomes. E2420 eligible means strict or spacing status including its original ≥15 requirement. Apply [E2414](../../experiments/PARAGRAPH_DISTANCE_OPPORTUNITY.md) status inside or break (both are consecutive). Missing addresses, placement, zone changes, orphans and excluded lines terminate runs. Take consecutive pairs from the beginning of each maximal run. Only then remove whole pairs with either width below 24, without shifting partners. Group remaining pairs by side and P class even when separate runs supply pairs. Require two or more. Keep the views separate. A common key is a pair of recorded locators with matching class. No cross-view identity is imputed.


## Artificial laws fixed before running

Use each view’s available retained length layout, with chronological row rank starting at 0 among **all** ordinary records on that side. If intake unavailable or no sets, substitute 16 sheets, two sides each, each with one set of four pairs in eight rows with lengths 24 through 31. Generate the full line in order. Keep 20 independent draws per view per mechanism. Use Python Random string seed ordinal/20261221/VIEW/LAW/REP for IT and ZL, LAW stationary, drift, template or copy, REP 0…19. Canonical order by side, class then line. No pilot selection.

At index i define pᵢ by a uniform draw from eight symbols with probability .6, otherwise use i mod 4. Thus even unrelated rows strongly favor the same index. Independently across indices and pairs:

* stationary draws both lines independently from pᵢ.
* drift keeps the uniform part and switches the preferred symbol from i mod 4 to 4 + i mod 4 with probability t, the row rank divided by the last rank on that side. Fresh draws at each position. The local vocabulary gradually changes with order.
* template draws a fresh hidden symbol from pᵢ per pair and index. Independently each of two scribes uses that symbol with probability sqrt(.10), otherwise a fresh pᵢ draw. No access to the other line.
* copy draws the first line from pᵢ and independently per shared position repeats that sign in the second with probability .10, otherwise drawing from pᵢ. Unpaired tails follow pᵢ.

Use the assigned zero-minus-neighbor contrast on each pair, subtract the exact other-partner average within set. Weight pairs equally per sheet then sheets equally. Check tiny permutations and an independent direct calculation. Report signs, means, SD and ranges by 20 draws, and all 20×20 descriptive comparisons of magnitudes to the copy case, counting ties separately. Compare signed contrasts and absolute size. These 400 comparisons reuse the same draws. No learned thresholds or additional lags. Any positive result remains vulnerable to shared templates.
