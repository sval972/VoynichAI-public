# E–F · Is a continuous width of 360 required?

**Joint rounding explains more sizes, but cannot explain the collection.** Three different requests on three pairs do not work under any of the four conventions. A separate conflict remains even among the individually possible files. Seven need ceiling and one requires a convention other than ceiling. These are arithmetic limits under an unchanged field and isotropic scaling. They do not establish how the archive was produced.

## Which scales could produce both dimensions?

Write W=360, H for saved height and w,h for requested dimensions. For integer k the inverse rounding bands B(k) are

* floor [k,k+1), ceiling (k−1,k],
* half-up [k−½,k+½), halves-to-even [k−½,k+½] for even k and (k−½,k+½) for odd k.

The complete scale interval is B(W)/w intersect B(H)/h intersect (0,∞). Equivalently x=sw, in output columns, must belong to B(W) intersect (w/h)B(H). Endpoints survive only if included in both bands. A closed single point can work. A touch with an excluded endpoint cannot. First check x=W, then any x per rectangle, keeping the rounding rule uniform.

|Rule|Fixed / other / touch / gap, files|Same, distinct geometries|Possible among 16 outside / 15 flagged|Pairs with 0 / 1 / 2 incompatible|Unpaired|
|---|---|---|---|---|---|
|Floor|42 / 22 / 1 / 14|28 / 14 / 1 / 13|1 / 1|26 / 12 / 1|touch|
|Ceiling|21 / 54 / 0 / 4|13 / 39 / 0 / 4|12 / 11|35 / 4 / 0|other|
|Half-up|38 / 31 / 0 / 10|25 / 22 / 0 / 9|6 / 5|30 / 8 / 1|other|
|Even|38 / 31 / 0 / 10|25 / 22 / 0 / 9|6 / 5|30 / 8 / 1|other|

Exact aggregate counts include all restricted denominators and endpoint inclusions. The two nearest conventions change boundary membership but agree on the supported files. No compatible band is just a point. Requiring **one common continuous width** is even more restrictive. The maximum lower bound exceeds the minimum upper bound in all four cases. For example half-up would require x ≥ 402523/1117 and x < 245163/683 simultaneously. This condition never fixes a common scale across differing original widths.

Of 56 geometries, 41 work for all conventions, six only for ceiling, five for ceiling and both nearest rules, one for all except ceiling, and three for none. Thus the conflict *among individually possible cases* hinges on just one non-ceiling geometry. The floor touch is also a single geometry, the unpaired case. The failure of universal compatibility survives every pair, singleton and geometry deletion, even allowing the union of the four conventions.

## Minimum symmetric error in output samples

Let e bound the absolute errors on both axes. Then |wH−hW| ≤ (w+h)e by cancellation of s and the triangle inequality. Equality occurs at s=(W+H)/(w+h), balancing equal and opposite residuals. Independently, the distance between W/w and H/h must fit within e/w+e/h. The first contact gives the same minimum e=|wH−hW|/(w+h). This is a closed error budget. A real rounding rule may exclude a boundary.

|Weights|Minimum|Median|Maximum|Below / equal / above ½|Below / equal / above 1|
|---|---:|---:|---:|---:|---:|
|79 files|12/5543|1031/5416|930/1109|69 / 0 / 10|79 / 0 / 0|
|56 requests|12/5543|3198681/14896015|930/1109|47 / 0 / 9|56 / 0 / 0|

One geometry carries the maximum. Dropping its pair lowers the maximum to 3924/5495. All 38 other pair deletions and the singleton deletion preserve it. A symmetric budget below one does not imply floor or ceiling is possible. Those rules require a particular direction of error on both axes. The old one-row check remains a fixed-width check.

**Invented boundaries.** For source (1,1) and outputs (2,2), (2,3), (2,4), (2,5), e equals 0, ½, 1 and 1½. At ½ the touch at 2½ cannot round both ways under one rule. Source (5,3) to (2,2) has the same minimum ½. At s=½ the two coordinates are 2½ and 1½. Half-up fails but even succeeds. Source (3,1) to (1,1) at the same scale fails with both odd targets. Source (2,1) to (3,2) gives e=⅓.

[Offline verification](../../tools/archive_scale.py) covers 625 small input/output combinations under four rules, swapped axes and scaled inputs. On s=k/(4wh) every candidate endpoint is at an even k, so testing endpoints and adjacent lattice points detects even open intervals. The full small width range and all relevant transitions on the published dimensions agree with the rational bands. Replay with `python -I -B -S tools/archive_scale.py check` or use `test` for inventions only. This [separate exposed calculation](EXTENSIONS.md) changes no earlier decision.
