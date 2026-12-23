_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E2418 | More copies on the same line, fewer side by side, with both signs sensitive to the reading

21 December 2026 · Exploratory development · **Close both proposed requirements.** With the recorded divisions, both transcriptions concentrate repeated words on individual lines. Given those stocks, there are fewer immediate repeats than random ordering within equal lengths would predict. Allowing the specified alternatives can reverse either sign. Even the most favorable ordering contribution falls below the planned positive threshold. This comparison does not identify a way of producing the writing.

[Protocol](../experiments/E2418_REPEAT_ALLOCATION.md) · [Prior studies and admission](repeat_allocation/ADMISSION.md) · [Tables](repeat_allocation/TABLES.md) · All sheet and gathering omissions · Exact results

## What was compared

For each link of two consecutive lines, remove the outermost words of each line **after** choosing its divisions. Count exact neighboring matches within each remaining line (A). Three consecutive copies count twice. Then compare with placing the same occurrences randomly into slots of matching character length, first within their own line (L), then pooling both lines (P). No edge crosses the line break. If a length occurs n times and one spelling occurs c times, that spelling contributes c(c−1)/[n(n−1)] to the match probability on each adjacent pair of that length. Unequal lengths cannot match. A single occurrence has no same-length edge in its own pool.

Each figure below is a difference in adjacent matches **per 100 linked line pairs**. Average the links of each physical sheet, then weight sheets equally. In IT the measured, own-line and pooled rates are 13.803, 14.928 and 13.394. In ZL they are 13.810, 15.330 and 13.994. The raw measured sums were 160 and 163, counting a middle line on both links. Those sums are neither unique events nor the denominators of the displayed rates.

|Version family|Order A−L|Allocation L−P|Total A−P|
|---|---:|---:|---:|
|IT recorded|−1.125|+1.534|+0.409|
|ZL recorded|−1.520|+1.336|−0.184|
|IT own doubtful cuts|−1.125|+1.534|+0.409|
|ZL own doubtful cuts|−2.833 to −0.118|−0.674 to +2.447|−2.958 to +1.699|
|Full envelope|−3.864 to +0.368|−1.315 to +3.766|−4.130 to +2.937|

The allocation difference is positive in both recorded versions even after every single sheet and gathering deletion. **ZL spacing alone can reverse it.** ZL spacing alone keeps order negative. A positive order difference becomes possible only in the larger family. No linked IT row had an explicitly doubtful cut. The contributions sum to the total at each choice, but the two extreme paths may differ. Each total was optimized directly.

The prospective priority rule required a lower bound above +0.5 and strictly positive lower bounds after every individual sheet and gathering deletion. The respective least lower bounds after one sheet loss were −4.384, −1.951 and −5.262 for order, allocation and total. After one gathering loss they were −4.272, −2.355 and −5.367. None passes. For order the full TRAIN range was −3.000 to +0.765 and VAL −4.246 to −1.051. Allocation and total straddled zero on both splits. Original split labels retain exposure provenance. There is no independent validation credit.

## Where choices matter

The address ledger records source intervals, quality, ordered cuts on candidate lines, forward statuses, original splits and sheet mapping. Of 2,979 distinct addresses, one lacked a counterpart, 1,046 failed joint quality and 89 could drop below four words. Of 1,843 eligible lines, 1,563 participated in 480 uninterrupted runs (2–21 lines). The 1,083 links cover 45 sheets and 16 gatherings. TRAIN has 675 links on 35 sheets and VAL 408 on 23. Some sheets include both labels. Original consecutive numbering, adjacent source records, unchanged zone and [compatible continuation marks](paragraph_distance/provenance.md) in both readings are required. This is recorded layout. The two editions may share editorial errors.

For the 1,086 linked lines with identical unspaced text, both readings must mark a cut certain to fix it. All other recorded offsets are independently optional. Of those lines 314 have different recorded cut sets. For each of the 477 other lines take one whole recorded character sequence and vary only its own doubtful divisions. No character alignment or novel cut. There are 1,041 linked doubtful ZL divisions. Counts by number of optional offsets across the line's available streams, zero through seven, are 813, 452, 194, 78, 18, 5, 1, 2. There are 4,362 full versions and 11,002 neighboring version pairs. Some hybrid divisions may be implausible. These bounds cover only the specified alternatives.

* Of 799 links offering variation on a fixed stream, 629 have such a choice on a line with the same stream in both readings. The full options, including character alternatives, can move order on 151 links and 25 sheets, allocation on 307 links and 37 sheets, and total on 333 links and 37 sheets. Sheet counts refer to variation in the coherent mean.
* Restricting both lines to identical streams removes 541 links and five sheets. The remaining 542 links (340 TRAIN, 202 VAL) span 40 sheets, 15 gatherings and 317 runs. Of these 399 offer cut variation. Order stays negative throughout (−4.029 to −1.085), with 52 variable links on 17 sheets. Allocation spans −0.949 to +3.535 (125 on 28), total −4.319 to +1.724 (136 on 28). This restricted evidence cannot certify the sign on omitted material. Pooling across lines presupposes comparable slots at equal lengths. Position, topic, format or writing sequence can defeat that reference.

## Why coherent choices matter

Keep the best partial sum for each last-line version, adding a transition for every allowed next version. All future contributions depend on the past only through that last choice. Induction gives exact extrema, with the lexicographically earliest complete index path on ties. Different runs can optimize separately because link denominators and sheet weights are fixed and positive. Subsetting breaks chains at missing links. A middle row is always realized once. L and P are local expectations for each link. They need no simultaneous random reallocation on a whole page.

In an invented run use interiors (xx, b, b), either (a, a, b) or (aa, b), then (xx, xx, xx). The first link's allocation maximum of 7/15 needs a cut that the second link's maximum of 1 forbids. Adding the two maxima gives 22/15. The attainable maximum sum is 1. Keeping triple (a, a, a) opposite (a, a, b) or (a, b, a) gives order +1/3 or −2/3 with allocation zero. Opposing the triple to (a, b, c) gives allocation +2/5 with order zero. Two (a, b, c) lines give −4/5 with order zero. Against (a, a, c), changing (a, a, b) to (aa, b) reverses allocation from −4/15 to +1/3.

[Independent checks](../tools/check_repeat_measure.py) passed 225 labelled-slot permutation cases and 750 path extrema, including conflicting optima and ties. The [reverse audit](../tools/repeat_reverse.py) rebuilt version sets and compared distinct occurrences using only saved widths and anonymous word IDs local to each run. It optimized from the opposite end, rescored all saved paths and checked every denominator, deletion and decision. It shares the recorded input and cannot independently establish a spelling or physical row. Audit hashes.

## Invented processes with identical available words

The [frozen exercise](../tools/repeat_process.py) gives each row three single-character and three double-character interior positions, a repeated spelling and a singleton at each width. The whole passage's inventory stays constant within each experiment. Exhaustive two-line expectations below are counts per link. For the uniform case there are (6!)² labelled assignments. The other two rows enumerate 1,296 permutations and 16 choices of which end holds each doublet.

|Process|A|L|P|Order|Allocation|
|---|---:|---:|---:|---:|---:|
|Random within length across both lines|16/15|16/15|16/15|0|0|
|Concentrate twins on one line, then randomize|8/3|8/3|16/15|0|8/5|
|Keep those stocks and put twins together|4|8/3|16/15|4/3|8/5|

In three-line runs the middle row counts twice. Each mechanism used 4,000 independent passages with two overlapping links. Under uniform assignment, the larger stock gives expected A, L and P of 2/3 per link (eight edges with probability 1/12). The other processes retain their two-line expectations.

|Mechanism|Mean order / allocation|SD of run mean order / allocation|SD if links were independent|
|---|---:|---:|---:|
|Uniform|−0.007 / +0.012|0.417 / 0.445|0.339 / 0.388|
|Concentrated|−0.009 / +1.600|0.810 / 0|0.662 / 0|
|Juxtaposed|+1.333 / +1.600|0 / 0|0 / 0|

The covariance term adds half the neighboring covariance to the variance of the two-link mean. In the concentrated case this covariance for order was 0.436. Full exact distributions and simulated moments. A fixed template writing a category twice then a terminator at each width and a rule copying the preceding category produce exactly the same visible sequence. With interiors (a, a, b, aa, aa, bb) and (c, c, d, cc, cc, dd), joining the first two single letters lowers A from four to three, order from 4/3 to 2/3 and allocation from 8/5 to 26/21. One wrong space can change both terms. Neither statistic establishes copying, intent or language.

## Closure and restart

Admission 0bc2f2ae13, registration and measurement freeze 212ae9eae4, verified outputs d54cdab6a6. The indexed E2412/E2414 guard admitted only the 74 authorized development groups for counting and one measurement. The post-count pass reconstructed the exact count bytes. No sealed groups, historical material, imagery, old grades or remote review. No rating change or follow-up score. [Independent flower planning](repeat_allocation/FLOWER.md) is metadata only.

