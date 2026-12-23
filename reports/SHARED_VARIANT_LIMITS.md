# How much extra freedom would absorb the joint count contradiction?

17 December 2026. [Aggregate source](SHARED_PARITY_COROLLARY.md) and released counts only. For the same retained spans let K fixed joint parity vectors generate the base renderings. Allow a fixed offset pair and arbitrary additive deviations within d independent binary directions. Then the augmented rank ceiling increases from K+1 to K+d+1. Even if the extra directions occur very often, one alternative spelling of one unit supplies at most one difference vector. At K=26 even **two** independent toggles still require at least 88/1,460 IT and 28/648 ZL remaining exceptions under group-specific maps. These constraints refer to retained paired counts, with [physical coincidence unverified](SPAN_LIMITS.md).

## Exceptions or additional directions

For a budget of e arbitrary exceptions, the other rows require at least the indicated d, and at least max(0,F(K)−e) of those other rows must depart from the base prediction. The two requirements apply together. They do not add. F(K) is the reported lower bound for the base model strengthened by disjoint strata. A row departure requires at least one changed event if variants alone are responsible. Even numbers of identical changes can cancel.

First three count columns are minimum rows still exceptional with zero, one and two additional directions. Last two columns give the d floor and minimum number of rows needing deviations, each in **0%, 1%, 5%, 10%** arbitrary-exception order. Budgets round down to 0/14/73/146 IT and 0/6/32/64 ZL. Common means the same pair of maps and offset everywhere, local means private maps and offset per physical group with the same caps. No pooling.

| Pair / maps | K | Base | +1 | +2 | d required | Rows with deviations |
|---|---:|---:|---:|---:|---|---|
| FSG/IT common |20|470|434|398|18/15/12/10|470/456/397/324|
| |22|398|362|326|16/13/10/8|398/384/325/252|
| |24|326|290|254|14/11/8/6|326/312/253/180|
| |26|254|218|182|12/9/6/4|254/240/181/108|
| |30|112|77*|54|8/5/2/0|112/98/39/0|
| FSG/IT local |20|316|284*|255|16/13/9/6|316/302/243/170|
| |22|255|225*|197|14/11/7/4|255/241/182/109|
| |24|197|169|142|12/9/5/2|197/183/124/51|
| |26|142|115*|88*|10/7/3/0|142/128/69/0|
| |30|43|22*|17|6/3/0/0|43/29/0/0|
| FSG/ZL common |20|175|159|143|17/15/10/7|175/169/143/111|
| |22|143|127|111|15/13/8/5|143/137/111/79|
| |24|111|95|79|13/11/6/3|111/105/79/47|
| |26|79|63*|47*|11/9/4/1|79/73/47/15|
| |30|27|21|16|7/5/0/0|27/21/0/0|
| FSG/ZL local |20|103|93|83|15/12/8/4|103/97/71/39|
| |22|83|73|63|13/10/6/2|83/77/51/19|
| |24|63|53|44|11/8/4/0|63/57/31/0|
| |26|44|35|28|9/6/2/0|44/38/12/0|
| |30|16|10|5|5/2/0/0|16/10/0/0|

Stars give conservative floors where the precise packet arithmetic is censored. All entries are necessary lower bounds only. Even a zero never certifies a fit. Minimum effective dimensions K+d at the four allowances are at least IT common 38/35*/32/30, IT local 36/33/29/26, ZL common 37/35/30/27 and ZL local 35/32/28/24. The IT common 1% inversion might require 36 by the packets. The summaries alone support the weaker 35. Subtract K, stopping at zero.

## Why interpolating conservatively works

For a fixed set of disjoint packets the floor at integer h is a sum of max(0,r−1−h). It is nonincreasing, integer, convex. A maximum over the same family of valid packings preserves these facts. From h to h+1 its drop is at most floor(N/(h+2)) since each positive term in an optimizing packing needs at least h+2 rows. In the local sum the drop is at least the number of groups with positive terms at h. Threshold inversions are inequalities on either side of the recorded crossing.

[Independent script](../tools/parity_flexibility.py), `python -I -B tools/parity_flexibility.py`, considers all integer continuations on 20..38 meeting these constraints, published knots and inversion brackets. Forward states keep current value and preceding drop, backward pruning retains extendible states. Checked against small exhaustive sequences. At each h take the larger of the ALL floor and the sum of EQUAL and UNEQUAL floors. Only the latter two are disjoint. This strengthens for example common ZL at K=30 from 23 to 27. Neither the individual partitions nor actual ranks at new sizes were queried. No assumption of linear interpolation, attainment or exact latent dimension.

## What counts as a change

* Adding a second fixed rendering to one unit in one transcription gives at most one direction, including when it is an erasure. One linked change of both readings is also at most one. Independent left and right changes can supply two. Repeated uses do not add dimensions. One rule affecting many kinds can add many directions if its difference depends on the kind. A row mode switching entire maps may have that same effect, unlike a single row offset toggle.
* With a free fixed offset, a menu of m joint prefix offsets adds at most m−1 dimensions by centering on one. Separate menus of sizes a,b add at most a+b−2, or fewer when restricted. Without fixing the menu, a d-dimensional offset variation needs at least d+1 choices. That many need not suffice for a particular cloud of rows. Two additive switches allow four offsets in a plane. A three-choice menu spans at most a plane. By contrast three independent event toggles can span three directions.
* A different unrestricted joint offset on every row explains any count pair, eliminating this test. Arbitrary changes in just one reading still leave the other's marginal constraint. Parity measures no order, letter identities or physical alphabet size. When the shifts must come from an extra prefix of the very same source, the shared-unit assumption also constrains the marginal ranks.
