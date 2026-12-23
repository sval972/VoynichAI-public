_Edited archive copy. Some lines were omitted. See [edition notes](../../EDITION.md)._

# What the shared coordinate can support

22 December 2026 • [E2447 decision](../E2447_GRAPHIC_RECORDS_DECISION.md) • [selection](EH.md) • [independent evidence](IL.md) • [held geometry](OP.md). Everything below the decision is planning on inventions. Run `python -I -B -S tools/graphic_links.py` and `python -I -B -S tools/graphic_widths.py`.


## Q · Two consistent arrows can both be wrong

Each block has three ends on each side. Two are linked by identity and one on each side remains unlinked. A mistake exchanges the two partners. Both wrong directed links survive inversion and backtracking. Editorial tags are independent fair labels even if link identities are copied. This challenge concerns the membership graph, distinct from binary decisions about ordinary spaces.

For a block error probability p and a probability t of taking the first editor's graph, agreement is t+(1−t)[p²+(1−p)²]. Joint error is tp+(1−t)p². We checked all branches directly. With independent mistakes conditional on difficulty, average over p. Relative to using mean p, agreement rises by twice its variance, joint error by its variance. If an alignment error is inherited by all six blocks on a sheet, the graph can agree everywhere while each link's marginal error remains .2. Independent tag agreement remains .5.

|History|Expected agreement / joint error|Observed fractions|A error|Tag agreement|
|---|---|---|---:|---:|
|Independent p=.2|.68 / .04|.6748 / .0400|.2015|.5143|
|Copy identities t=.5|.84 / .12|.8358 / .1152|.1992|.5045|
|Propagate one sheet alignment|1 / .20|1 / .1980|.1980|.4997|
|Hard .4, easy 0, equal mix|.76 / .08|.7638 / .0790|.1932|.5022|

100 invented books of 10 sheets per mechanism, seed 22122601. Fractions refer to the two active links per block. Counting agreed empty positions would further raise apparent concordance.

## R · Which errors an audit can count

For an existing A link i with known review probability πᵢ>0 and a correct independent audit, summing reviewed errors divided by πᵢ estimates total errors without bias by linearity, even when errors share a sheet. Divide by the known link count for a rate. At π=0 no such recovery is possible. A ratio with an estimated denominator does not automatically inherit unbiasedness.

Eight links in four two-link blocks, two errors in a hard agreement and two in a hard dispute. The two easy blocks are correct. Budget two inspected links. Complete enumeration gives:

|Rule|Inclusion|Possible panels|Expected total|Variance|Chance of seeing no errors|
|---|---|---:|---:|---:|---:|
|Uniform|1/4|28|4|48/7|3/14|
|One each easy and hard|1/4|16|4|0|0|
|Only disputed|0 or 1/2|6|2|4/3|1/6|

The zero variance here depends on perfectly separated strata. Disputes alone estimate the disputed subtotal. Removing both agreed errors changes the full count to two while every possible dispute review stays identical. An unlinked third portion can hide a partner in any subset of four blocks even with all A links checked. To count these omissions, audit complete independently enumerated blocks with known nonzero inclusion and a unique home for each true link. One uniformly sampled block weighted by four recovers the total in expectation for every 0–4 configuration in the check. Missing blocks in the frame remain invisible.

Separate illustration with 32 links, four per sheet, eight wrong on two sheets. Eight disputed links include four errors. Budget four, 10,000 samples per design, seed 22122602.

|Sampling|Mean estimated total|Variance|Zero errors %|
|---|---:|---:|---:|
|Uniform links|7.92|43.40|30.36|
|Two per difficulty stratum|8.03|29.74|23.07|
|Disputed only, restricted subtotal|3.99|2.27|1.48|
|One random whole sheet|8.08|193.22|74.76|
|One per four distinct random sheets|8.09|27.20|20.72|

Inclusion is 1/8 except disputes at 1/2 and zero elsewhere. The single-sheet design's exact variance is 192 and chance of missing all errors 6/8. Low coverage is a problem even under unbiased sampling. An adjudicator inheriting the same error would violate the audit assumption.

## S · Even a perfect graph leaves width uncertainty

Let each artificial sign have a positive integer width interval, each side have independent unused space 0…s, and the measured spans be L and R. For each internal k, sum lower and upper widths separately on prefix and suffix. Retain k iff each span lies between its corresponding lower sum and its upper sum plus s. Integer intervals have no holes under addition. For a single shared width per sign class use the joint reachable set of (left,right) sums, adding (prefix count × width, suffix count × width) per class. Keep a k only if one joint point fits both slack intervals. Direct enumeration of all assignments and padding agreed on 102,000 small cases, including inconsistencies.

A sufficient uniqueness condition is a feasible k with L above the k−1 upper sum plus slack and below the k+1 lower sum. Monotonicity excludes every other split. The right side may identify a split even if this left-only condition fails.

* Six identical signs with widths one or two and spans (4,4) admit {2,3,4} independently. Sharing one integer width admits nothing with zero slack, only {3} at one, and {2,3,4} at two. With fixed unit widths, changing slack from one to two also widens {3} to {2,3,4}.
* Three repeats of a short–long pair with widths 1–2 and 3–4 at spans (6,8) admit {2,3} independently and only {3} jointly with slack one. Empty sets indicate inconsistent assumptions. Real widths need not be integer or class-constant.
* One five-unit sign followed by four unit signs at spans (5,4) gives {1}. Proportional rounding gives 3. Fitting the widths from boxes cut at the editor's desired split would bake that very association into the feasibility test.

No sample proposal, release, observation or further registration.
