# Even ideal grouping leaves too few cross-work clues

16 December 2026. The [fixed practice](ANONYMOUS_FOURTH_DECISION.md) found only one group with two true cross-work clues. Could different groups cover the original workload? Even freely rearranging eligible entries and granting **every letter** of supported fourths falls short. Macer can cover **50** positions against 68 needed, Pliny **65** against 227. All recorded same-entry alternatives for clue use leave both maxima unchanged. This is a dictionary coverage shortfall before any key search. An out-of-model guess can still hit by chance.

| Source | Eligible entries | Group cap | Supported entries, first / any form | Maximum by number of supported groups starting at zero | One maximizing set of fourth lengths |
|---|---:|---:|---:|---|---|
| Macer |75|18|9 / 9|0, 14, 28, 40, 50|14, 14, 12, 10|
| Pliny XX |95|23|5 / 5|0, 17, 34|17, 17|
| Pliny XXVII |105|26|5 / 5|0, 17, 31|17, 14|

The two Pliny maxima add because no group or entry crosses books. The reference halves use 136 and 454 **original** positions. They do not measure accuracy on a different choice of fourths. The seven previously unused tails remain available for this deliberately optimistic bound.

### Certificate

Let N be the number of eligible entries, S the number with a clue form in the other dictionary, g the number of supported groups, t the number of supported entries spent as targets. Require 4g ≤ N, g within the original cap, 0 ≤ t ≤ g, t + 2g ≤ S, g − t ≤ N − S. For each such choice, sum the t largest fixed widths among supported entries and the g − t largest among the rest. No schedule with these counts can exceed this sum. Take those targets, assign two unused supported entries to each and use any g remaining entries for the last clues. This attains the sum. Any remaining disjoint full groups can be ignored. Here all three maxima spend **zero** supported entries as targets. Even without the split the g largest overall widths give the same upper bounds.

The counts and sorted width lists enable verification without spellings or entry IDs. [The calculation](../tools/fourth_capacity.py) checked constructions and agreed with 568 small direct enumerations. It reused only the pinned inventory and exclusion list. The generous version grants every listed form of an eligible entry for clue membership only. All target lengths still use the first eligible spelling. No prediction, cipher, lookup of a fourth for scoring, or grade was generated.
