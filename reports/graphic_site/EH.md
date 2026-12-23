# What could force agreement?

22 December 2026 • [Documentary decision](../E2447_GRAPHIC_RECORDS_DECISION.md) • [Finite checks](../../tools/graphic_limits.py) via `python -I -B -S tools/graphic_limits.py`. No new observations.

## E · What the denominator permits

The nested counts are 388 marked in at least one edition, 179 valid pairs with the same letters, 171 of those with two fields and 143 with one mark in each. The final group covers 36.86%, 79.89% and 83.63% of the preceding populations respectively, with 100% observed agreement. Among the **297** addresses with one recorded mark per edition before quality and equality, 143/297 (48.15%) supply a verified common coordinate. The remaining 154 do not supply a comparison under this definition. None of the rates fills in an unavailable index.

For a population of size N with m exact results among 143 and a **defined binary counterfactual** for every other record, the sharp total is m through m+N−143. Assign every unseen case zero or one, or any intermediate number. Thus if every single pair could independently be assigned a unique common string and recoded mark while preserving observed answers, the range is 143/297 to 1. If hard-to-read exclusions all failed, perfect selected agreement would coexist with fewer than half agreeing. If quality did not matter and every case passed, coverage would look identical.

There is no single index for a multiple or missing mark in this definition. A union-wide single-pair agreement rate is undefined. For a different administrative question, holding recorded multiplicities fixed and imagining only the 154 unresolved single pairs could gain unique common coordinates, coverage would range from 143/388 to 297/388 (76.55%). The other 91 cannot qualify. These bounds are logical extremes for that stipulated recovery indicator, without evidence that the extremes are physically feasible. Even more permissively forcing every record to contain an invented comparable mark would change the question. No recovery was attempted.

## F · Dependence through segmentation

For independent draws on permitted indices with probabilities p and q, agreement is the dot product Σ pᵢqᵢ. Uniform sets of sizes n and m sharing h have h/(nm), from zero on disjoint sets to 1 for a shared singleton. Identical k-way sets yield 1/k. On {1,2,3} versus {2,3,4} with weights (1/2,1/3,1/6) and (1/5,3/5,1/5), agreement is 1/6. A cap c per cell gives these tight ranges on the same sets.

|c|Minimum|Maximum|
|---|---:|---:|
|1/3|2/9|2/9|
|2/5|4/25|8/25|
|1/2|0|1/2|
|2/3|0|5/9|
|1|0|1|

Holding the other vector fixed makes each optimization linear. Move one vector to a vertex, then the other. A vertex has at most one entry strictly between 0 and c, since two such entries permit an opposing perturbation. Enumerating these vertices agrees with a direct 1/30 grid containing the vertices. Copying an allowed common placement with probability t on a common support yields t+(1−t)p·q. Alternatively both editors always choose the sole permitted division after letter two. Perfect location and category concordance occurs whether the obstacle is really there or always after letter three. Accuracy can thus be 1 or 0. No chance law fitted to A.

## G · One omission changes every rank

With sorted indices, multiset intersection counts shared values with minimum multiplicities. Pairing consecutive ranks requires exactly min(n,m) pairs and never skips internally. The tested alternative fixes k pairs in increasing index order, maximizing equal values first and minimizing total absolute distance second. It keeps all distinct optimal edge sets. Their intersection gives compulsory pairs. With free omissions and no reward for unmatched correspondences, all multiset intersections can be realized in order, with cost zero. The rest simply disappear.

* (1,2,3,4) and (2,3,4) have zero equal rank pairs but three forced exact matches if the first mark can be skipped. Removing the first of n consecutive marks can produce n−1 rank differences in either direction.
* (1,2,3) and (2,3,4) forced to three pairs have no exact matches and cost three. Two pairs recover two exact matches with zero cost.
* (1,3) versus (2) with k=1 has two optimal choices and no compulsory link. Free omissions give the empty pairing. (1,1,3) versus (1,3) has two ways to recover both values, only the final match compulsory. A missing row is unavailable even where an observed empty row has a valid empty pairing.

Dynamic programming and direct subset enumeration agreed on all 4,192 row-pair/cardinality conditions of length 0–4 over three positions, including 2,333 ambiguous cases and 2,251 compulsory links summed across cases. No multiple-mark observations used.

## H · Propagation under a single changed boundary

Use n≥3 letters, interior index x and a set S of divisions including x. Report letter fraction x/n, index scaled between first and last legal gaps (x−1)/(n−2), corridor fractions x/n and 1−x/n under unit widths, and ratio x/(n−x). A shift by d=|x−j| changes fractions by d/n, normalized position by d/(n−2) and ratio by nd/[(n−j)(n−x)]. Real width is unknown.

Left word count l is 1 plus divisions before x, right r analogously after x. Moving the marker to j while retaining ordinary divisions changes l by the number of ordinary divisions in [min(x,j),max(x,j)), and r by the count in (min,max], in absolute value. Each can change by at most d, jointly at most 2d−1 if landing on an ordinary division, otherwise each at most d−1. Filling intervening positions attains the bounds. Toggling one ordinary separator alone changes exactly one count by one. With w=l+r and change δ=±1, |Δ(l/w)| is r/[w(w+δ)] for a left toggle and l/[w(w+δ)] for a right toggle. The formulas are sharp equalities. Checked 29,692 ordered alternatives for n=3…10. The first invented assertion included the wrong endpoint when a marker merged with a division. The corrected half-open intervals were checked in both directions.

For eight repeated signs at x=4 with divisions {4,6}, the right has more words (1 vs 2). Insert ordinary divisions after letters 1 and 2 and the left has more (3 vs 2), with unchanged half-length stretches. One insertion can already turn a preference into a tie. Only the touched region changes in letters or segmentation. All later word ordinals can shift, both normalized shares change, and requiring a fixed run length can remove every matched comparison involving that row. For instance a two-by-two word pattern loses all exact-width counterparts after splitting one left word. No physical or prior letter result follows.
