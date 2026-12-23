_Edited archive copy. Some lines were omitted. See [edition notes](../../EDITION.md)._

# What uniformity means here


## D · Which alternatives exist in the catalogue?

[Scope and histograms](BASE.md) · [pair decompositions](PAIRS.md). Denominators below are respectively represented gatherings, represented sheets, repeat-bearing sheets and same-sheet panel pairs. A setting qualifies if the gathering contains two labels differing as indicated. For the last three conditions require different H and equality on the stated other categories. The fourth column counts pairs **in** this setting, regardless of their endpoints. For the last two columns check each endpoint for another sheet in that gathering carrying a qualifying alternative. The two endpoints need not share an alternative. No reassignment.

|Scope and difference|Gatherings|Sheets|Repeated|Pairs in setting|Either end supported|Both ends supported|
|---|---|---|---|---|---|---|
|All H or L|5/13|14/43|13/42|48/178|48/178|48/178|
|All I|4/13|12/43|11/42|45/178|42/178|38/178|
|All HLI|8/13|24/43|23/42|92/178|89/178|85/178|
|All H matching I|4/13|12/43|12/42|47/178|47/178|47/178|
|All H matching L or matching L and I|0/13|0/43|0/42|0/178|0/178|0/178|
|TRAIN H or L, also H matching I|2/13|7/34|7/34|17/81|17/81|17/81|
|TRAIN I|3/13|9/34|9/34|14/81|14/81|12/81|
|TRAIN HLI|5/13|16/34|16/34|31/81|31/81|29/81|
|TRAIN H matching L or both|0/13|0/34|0/34|0/81|0/81|0/81|
|Released VAL, all rules|0/12|0/24|0/23|0/33|0/33|0/33|

Preserving the split of **each endpoint** while keeping all 178 pairs, either/both counts are 29/17 for H, L or H matching I, 36/12 for I and 65/29 for HLI. H matching L or both remains 0/0 counts. The number of sheets with at least two eligible endpoints becomes respectively 7, 7, 14 and 0. If the two endpoints themselves must share a split, only 114 pairs remain (81+33). The same 17, 12, 29 and zero have both ends supported. The contributing split is always TRAIN.

**H exclusions in order.** Across all 43 sheets each has another sheet represented in its gathering. Eight gatherings have just one H (29 sheets, 130 pairs). Five have multiple H (14 sheets, 48 pairs), including one sheet with just one panel. Requiring a shared I costs two sheets but just one pair. A shared L eliminates all 48 pairs. TRAIN alone has three sheets alone in their gathering (8 pairs), another 24 in single-H gatherings (56 pairs) and 7 with alternatives (17 pairs). In VAL five sheets are alone (4 pairs, one singleton), the other 19 give 29 pairs and lack an alternative hand. This describes opportunity, never probability of observed agreement.

## E · Whose share changes with counting?

Give each admitted panel one vote or average H proportions within each occupied sheet or gathering, then equally across those units. Mixed units split their one vote by their own panel counts. Entries ordered H1, H2, H3, H5. A split's contribution to the combined mean uses the **combined** denominator in each unit. It differs from averaging split means.

|Weight|TRAIN alone|VAL alone|Combined|
|---|---|---|---|
|Panel|(54,16,17,0)/87|(36,4,10,1)/51|(90,20,27,1)/138|
|Sheet|(21,7,6,0)/34|(17,2,4,1)/24|(26,8,8,1)/43|
|Gathering|(22,8,9,0)/39|(9,1,1,1)/12|(103,21,28,4)/156|

|Weight|TRAIN contribution|VAL contribution|
|---|---|---|
|Panel|(54,16,17,0)/138|(36,4,10,1)/138|
|Sheet|91/258, 13/86, 5/43, 0|65/258, 3/86, 3/43, 1/43|
|Gathering|203/520, 17/156, 1/7, 0|421/1560, 1/39, 10/273, 1/39|

For occupancy n one sheet carries n/138 by panels, 1/43 equally, and n(n−1)/356 by within-sheet pairs. At n=1 and 6 the final weights are 0 and 15/178. A gathering with n=3 or 21 carries 3/138 or 21/138 by panels and 1/13 equally. For all within-gathering pairs the weights are 3/802 or 210/802. For comparisons between sheets subtract each sheet's own pairs from the numerator and use 624. Group size alone is insufficient for that weight. The equal-sheet H2 and H3 tie despite seven more panels for H3 illustrates weighting alone.

Exact omission ranges cover every one of the 43 sheet and 13 gathering omissions across both splits simultaneously, retaining no-change deletions for an absent split. Each mean is normalized anew. No listed ratio becomes undefined. Missing H5 has share zero when the denominator still exists. Its combined panel share ranges 0–1/132 dropping a sheet and 0–1/117 dropping a gathering. Combined H1 panel share ranges 7/11–45/67 and 37/61–10/13. Within-sheet H and L discordance stays zero under all weights and deletions. Combined I pair discordance stays positive (1/172–4/163 and 1/160–2/75). Pairs with an alternative H in the gathering stay a minority (6/43–48/163 and 12/77–8/25). The matching-L restriction stays empty. Fractions `nearby` divide supported pairs by **all** within-sheet pairs. An agreement fraction conditional on that empty opportunity would be undefined. `coverage` counts units offering any pair among occupied units. `units` counts mixed units among those offering a comparison, `pooled` weights pairs and `equal` averages within-unit rates. Entries are separate extrema.

## F · Verification and restart

Run in the project root, no external dependencies. The published modes check all four pinned files first. No earlier producer is imported.

```
python -I -B -S tools/check_profile_coverage.py published
python -I -B -S tools/check_profile_pairs.py published
python -I -B -S tools/check_profile_weights.py published
python -I -B -S tools/profile_alternatives.py
python -I -B -S tools/profile_weights.py
```

