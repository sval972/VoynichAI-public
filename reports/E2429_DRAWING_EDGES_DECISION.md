_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E2429 | The letter after an interruption resembles a line start

22 December 2026 · Exploratory development · Closed


**The preceding position remains unscored.** Its calibration failed. There is no two-sided verdict and no estimate of how often a writer restarted. Word lengths, packing, transcription conventions and the selection of complete rows could all affect the result. No image inspection, physical measurements, new study, confirmation or rating changes.

[Admission and precedents](../experiments/DRAWING_EDGE_SUPPORT.md) · Registration · [Methods lock](../experiments/E2429_LOCK.md) · [Detailed tables](drawing_edge/tables.md)

## What passed

On ordinary rows from other physical sheets, estimate how often each literal letter occurs at the true start (p) and after a certain division (q). Weight sheets equally, rows equally inside sheets and ordinary divisions equally inside rows. Mix each distribution with 1% uniform mass over the 25-letter recorded alphabet. A letter's rating is p/(p+q). With equal priors it measures resemblance to those positions. A separate analogous rule rates ends in the known-position controls.

In each interrupted row compare its original first letter E, the first after the graphic interruption G, and the mean I of the first letters after all other certain divisions. Average rows within sheet and then sheets equally. E−I must reach .05. The line-start band requires 3(G−I) ≥ 2(E−I), the interior band 3(G−I) ≤ E−I. Never average row ratios.

| Reading | Rows / sheets | E | G | I | E−I | G−I | G−E |
|---|---:|---:|---:|---:|---:|---:|---:|
| IT |178 / 25|.57169|.52859|.41088|.16081|.11771|−.04310|
| ZL |109 / 21|.57075|.53807|.38151|.18925|.15656|−.03269|

All 25 IT sheet and 12 gathering omissions, and 21 ZL sheet and 11 gathering omissions, retained the start band with frozen fits. The smallest margins 3(G−I)−2(E−I) were .00681 and .05947. Leaving out the entire gathering in training gave G−I of .11891 and .15959. The 103 common addresses yielded .1502 and .1604. The start band also held in the certain-only, herbal P0 and two-same-side-reference subsets. A common address does not imply agreement on letters, words or exact interruption offset.

**Material qualifications.** Weighting rows directly gives E/G/I of .548/.510/.403 IT and .541/.496/.379 ZL. In the original split diagnostics IT TRAIN and VAL were both intermediate, as was ZL TRAIN. ZL VAL was in the start band on just nine sheets. A sheet can contribute to both split subsets and their equal-sheet means need not combine to the full estimate. In 2,000 fixed-fit sheet draws the central 95% ranges for G−I were [.082,.155] and [.101,.213]. Both training donors and gatherings are shared. These are sensitivities only.

The [sign and segment tables](drawing_edge/tables.md) keep the original role weights and mark absent cells. On the permitted side EVA m occurs at zero G and E positions and only one IT ordinary division. Its contribution to G−I is −.000388 in IT (−0.33% of the observed difference) and zero in ZL. This says nothing about m before the break. Four-, five- and six-plus-letter segments made large positive contributions in IT. Five-letter segments contributed +.1212 in ZL. Contributions combine how often a length occurs with its mean rating. No length-matched inference follows.

## Why only one side qualified

For each of 200 panels in each reading, every target slot drew ordinary rows from the same sheet, with replacement across slots. One control substitutes an interior cut on a uniformly selected row, excluding the first and last certain cuts from selection. The other substitutes the end of one row and start of another distinct row. We also crossed the entire flank triples. These are repeated samples of a limited stock of known locations.

| Reading and flank | Interior correct / opposite | Edge correct / opposite | Correct stable across omissions, interior / edge |
|---|---:|---:|---:|
| IT before |199 / 0|187 / 0|190 / 162|
| ZL before |169 / 0|**141 / 2**|108 / 59|
| IT after |195 / 1|196 / 0|185 / 193|
| ZL after |183 / 0|195 / 0|160 / 184|

The minimum was 160 correct, maximum ten opposite, independently per control and edition. Of the 57 other ZL known-end cases, 35 were intermediate and 22 lacked separation. Complete profile successes for interior/interior, edge/edge, edge/interior and interior/edge were 194, 183, 183, 195 in IT and 153, 138, 129, 164 in ZL. No profile had more than three wrong-extreme panels, but several missed 160 correct. The verified gate therefore released only the starting orientation. [Tables](drawing_edge/tables.md) include Wilson intervals, mixed profiles, stability, all sheet outcomes, reuse and diagnostic strata.

This design addresses a known issue. E739 described Molano Gómez's corridor definitions and E741 found limited matched support. [Earlier documentation](DRAWING_INTERRUPTION_PREFIX_FEASIBILITY.md) records Ponzi's observation on EVA m. [E2369](E2369_DRAWING_RESTART_DECISION.md) recognized only 21/200 edge and 26/200 interior panels under a different rule requiring agreed herbal words and exact length on the same leaf. Its target remains closed. This broader marginal comparison leaves word length and local layout free to differ. It cannot answer that earlier conditional question.

## What the controls can recognize

For any score between zero and one, the largest difference of expectations under p and q is their total variation, half the sum of absolute probability differences. Put score one exactly where p exceeds q to attain it. With equally likely roles, optimal single-letter accuracy is (1+TV)/2. The common uniform mixture preserves the sign of p−q. For unsmoothed ratings the mean separation is half the sum of (p−q)²/(p+q), omitting zero denominators. This follows by writing p as half the sum plus half the difference and using the zero total signed difference.

| Orientation | Mean training TV | Best training accuracy and rule | Rule accuracy on held R | Held rating gap |
|---|---:|---:|---:|---:|
| IT end |.2323|.6162|.5850|.1055|
| IT start |.3341|.6671|.6406|.1481|
| ZL end |.2086|.6043|.6235|.0794|
| ZL start |.3342|.6671|.6473|.1624|

The ceilings apply to each fold's defining distributions. A separately observed sheet may be easier or harder. Recognizing aggregate profiles does not give precise site recognition. The [appendix](drawing_edge/tables.md) gives fold ceilings and the saved control receipts include all training p, q and ratings.

For a one-row draw with n cuts and sum u, average only the middle n−2 cuts to obtain expected G. Expected I is (u−G)/(n−1). Average these row results uniformly. For two distinct rows average (u₁+u₂)/(n₁+n₂) over their ordered pairs. E and G each average the sheet's outer score. Pooling cuts before selecting a row would give .55 instead of .40 for seven .6 cuts versus one .2 cut. Direct integration and sampled aggregate E, G, I differed by at most .00104 IT and .00275 ZL. Individual sheets varied widely. Expected starting separation for one-row draws ranged from −.136 to .291 in IT and −.148 to .371 in ZL.

Available ordinary rows per sheet ranged from 2 to 51 in IT and 2 to 49 in ZL. Only 4,301/35,600 IT and 2,401/21,800 ZL single-row draws came from the target side. For ZL paired starts, G−I was .144 with neither row from that side, .191 with one and .086 with both. Source counts and lengths vary together. See the pooled sensitivity cells by number of references, cuts, letters and same-side rows.

Inventions show the limitations. Merging two distinct signs made a perfectly distinguishable example lose separation. If short segments always score .8 and longer ones .2, changing only the length at G switches the call with E=.8 and I=.2. With those same endpoints, replacing a quarter of a .5 gap pool by rating-one paragraph starts moves G to .625 and switches intermediate to edge. An invented one-flank change left the opposite orientation interior-like. The two-sheet fixture with E/G/I (.9,.5,.3) and (.4,.4,.5) is interior-like pooled but fails upon retaining only the second sheet. No assumption of a uniform process is justified.

## Do neighboring rows put their breaks in similar places?

This separate check uses marker offsets without spelling scores. It includes paragraph-edge rows. Require consecutive original numbers and insertion order, compatible zones and paragraph flags, and + or * arrival. Among successive candidate rows on a side, IT lost 28 joins to gaps, leaving 185 ordinary and five paragraph joins. ZL lost 41, leaving 97 and three. The 190 and 100 retained links yield 112 and 63 disjoint pairs over all runs. In runs of at least three the counts are 177 links (99 disjoint) on 21 IT sheets and 81 (44 disjoint) on 15 ZL sheets. Both clear the minimum. Run histograms, loss records and exact witnesses.

For each run, subtract mean adjacent absolute difference from mean non-neighbor absolute difference in the fraction preceding the marker. Average runs within side, sides within sheet and sheets equally. Positive values indicate nearer positions in neighboring rows. Ranks include the original and ties among 999 seeded within-run reorderings.

| Frame | IT letters, rank / 1000 | ZL letters, rank / 1000 | IT certain segments, rank | ZL certain segments, rank |
|---|---:|---:|---:|---:|
| Full |+.01434, 1|+.00583, 52|+.00205, 381|+.02629, 6|
| No paragraph joins |+.01464, 1|+.00631, 37|+.00125, 463|+.02660, 2|
| Shared uninterrupted addresses |+.00381, 163|+.00367, 163|+.02877, 3|+.02415, 7|

There were no additional exact ties. Full letter contrasts after one sheet deletion varied from .00827 to .01553 IT and .00418 to .00723 ZL. The shared series has 75 links in qualifying runs on 14 sheets. The two position scales and selection give different conclusions about how unusual an order looks.

For four successive positions use |a−c|+|b−d|−|a−d|−|b−c|. In IT the 85 overlapping windows (36 disjoint) gave 21 negative, 38 tied and 26 positive values, mean +.00557 with the same hierarchy. ZL had 31 (13 disjoint), 8/12/11 and +.00073. For monotone positions the signed terms cancel. They can also cancel on a reversal such as 0,1,3,2. Among the 24 orders of 1,2,3,4 eighths only two give adjacent mean ≤1/8. A smooth trend alone can therefore look locally aligned.

### Width limits

With L and R positive counts and each letter allowed width 1 to b, the fraction of written extent before the interruption can range from L/(L+bR) to bL/(bL+R). The endpoints use opposite extremes on the two sides, and intermediate values follow by continuity. This excludes the interruption's own width and margins. It is not a page coordinate.

| b | IT attainable contrast | ZL attainable contrast |
|---|---:|---:|
|1|+.01434|+.00583|
|1.5|−.11730 to +.11229|−.13053 to +.09984|
|2|−.20430 to +.17705|−.21859 to +.15877|

Each row must use one position in every pair. The objective is linear within a fixed weak order, with extrema at interval endpoints or coordinates tied to those endpoints. Integrating signed costs of separating pairs at successive endpoint levels gives a dynamic program over nested sets. An independent implementation assigned coordinates in increasing order instead. All extrema matched explicit coherent witnesses, with no capped runs. The [pairwise outer bounds](drawing_edge/tables.md#width-uncertainty) are wider. Both signs are attainable even at 1.5. The width model is hypothetical.

## Separate visual planning with invented grades only

Use only the verified [ordinal metadata source](../tools/plant_swap_support.py) underlying the earlier five-sheet exercise. No images or real grades. Among 80 sides on 41 leaves two leaves lack the other face. Of 39 paired leaves, four fail the one-word requirement across both readings and faces. The remaining 35 satisfy recorded hand, variety, section, split and Davis consistency. Keep the largest minimum word availability per sheet, breaking ties by earlier leaf. No ties occurred. Six selections preferred a later leaf. This selects for text availability without establishing whether either drawing is usable.

| Minimum words per face and view | Eligible leaves | Selected sheets / gatherings | Strata 1/A TRAIN, 1/A VAL, 2/B TRAIN | Maximum orientations | Best minimum after one loss |
|---|---:|---:|---:|---:|---:|
|1|35|22 / 7|11, 8, 3|97,020|32,340|
|44|11|9 / 5|3, 3, 3|27|9|

At 44 words one selection preferred a later leaf. Raising the minimum drops 13 sheets. Given n discordant leaves and r positive rectos in each stratum, multiply the binomial counts C(n,r). A deletion multiplies that product by r/n or (n−r)/n for the removed orientation. Concordant or unavailable leaves change nothing. Balanced orientations using all leaves maximize the full count and its worst-case deletion count. Within each stratum the two adjacent binomial coefficients left by a deletion have their largest minimum at balance. This also improves the counts in other strata's deletion cases. One visible contrast per leaf does not license independent flips.

For prevalence p, face copying probability c and independent retention t, either discordant orientation occurs with probability p(1−p)(1−c)t². Sum the multinomial probabilities for configurations retaining ≥20 orientations under every single loss. Two exact counts, small enumerations and 20,000 seeded panels per cell were checked. Exact fractions and selections · [All probabilities and simulated counts](drawing_edge/tables.md#invented-orientations-probability-of-at-least-20-assignments).

At one word, full retention and independent faces, the robust probability is 0.150%, 13.57% and 44.14% at p=.10, .25 and .50. Even at .50 it falls to 1.36% with half copying and to 0.154% with half copying and 85% independent retention. At 44 words the probability is zero throughout. Shared loss by sheet, gathering or preservation could invalidate independent retention. Recto tendency can also vary with gathering and leaf order inside a stratum. These counts concern attainable resolution only. Actual disagreement, ties and statistical power are unknown. Keep the earlier visual decisions closed.

## Scope, controls and reproducibility

Guarded P0/P1 intake retained the original 47 TRAIN and 27 released VAL groups. Require valid placement, no linking or truncation, recognized tags only, literal PLAIN segments, raw marker recovery and an exact match with the stored separator stream. Keep doubtful cuts as recorded, never as ordinary control divisions. The two source views have shared editorial history and previous exploratory exposure. [Recorded conventions](E2416/recording.md) · Source and code pins · Structural exposure · [Counts](drawing_edge/counts.json).

| Stage | IT | ZL |
|---|---:|---:|
| Single ordinary interruption before alphabet and paragraph restrictions |297|293|
| Plain, including paragraph edges |286|202|
| Neither paragraph flag |211|150|
| Another certain division on both sides |187|117|
| No doubtful marks in this last group |187|73|
| Ordinary references, on 45 sheets in each |1,501|1,172|
| Targets with two same-sheet references |178|109|
| Narrower same-side reference count |66|35|



All measured stages spent. No restart of controls, target, geometry or ordinal intake. From the project root the following verification uses saved evidence only after the group guard. Stop on any failure.

```
python -I -B tools/check_development_groups_20261220.py
python -I -B -S tools/de_audit.py scores
python -I -B -S tools/de_verify.py
python -I -B -S tools/de_tables.py check
```

