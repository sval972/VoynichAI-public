_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E2425 | Can words warn of a paragraph ending one row ahead?

**Close this forecast without promotion.** On unseen physical sheets the words inside the present line made the next-line forecast slightly worse in both readings. The design detected a large artificial signal, yet gained only a little on a readable cookbook. This leaves weaker signals and other ways of organizing entries unresolved. Development exploration only, 22 December 2026.

[Registration](../experiments/E2425_ONE_ROW.md) · [Admission and precedents](../experiments/AHEAD_ADMISSION.md) · [Implementation lock](../experiments/E2425_LOCK.md) · [Full calibration, omissions, errors and matched ranks](ahead/tables.md)

## What was hidden

At the end of a usable nonterminal line X, forecast whether the next line Y will end a recorded paragraph. Neither Y nor the line after it (Z) entered the forecast. A separate grader checked that X and Y belong together and that Y's end and Z's opening agree about the break. This avoids the short closing line used by E2351 and the conspicuous initial studied by E2355. These are transcription conventions with shared editorial history. There is no independent physical ground truth here.


All five folds held physical sheets intact. Baseline logistic forecasts used paragraph age, coarse line number, hand, section, variety, line class, width, usable count, age by section and the histogram of first sign, last sign and spelling length. A fixed correction rewarded fitted spellings associated with unexplained marks relative to others of the same shape. Training excluded censored rows. An unseen spelling contributes zero. The correction did not change the baseline coefficients. Support and [training code](../tools/ahead_predict.py) include repeated tokens. The predictor sees no paired examples at inference.

## Decision on the held forecasts

Positive gain means better prediction in bits per graded row, averaged within then equally across sheets. Both readings had to improve by at least .005 and clear every other screen.

|Check|IT|ZL|
|---|---:|---:|
|Graded / positive on 45 sheets|1,745 / 345|1,581 / 325|
|Loss before → after|.552948 → .554603|.551081 → .551781|
|Gain|−.001655|−.000700|
|Fixed-fit sheet bootstrap middle 95%|−.003935 to +.000452|−.003548 to +.002677|
|Disruptions beaten, 38 required|8/39|13/39|
|Omit one sheet, fixed fits|−.002030 to −.001199|−.001839 to −.000177|
|Omit one gathering, fixed fits|−.002042 to −.000959|−.001993 to −.000010|
|Remove gathering 20 **before fitting**|+.000956|+.000913|
|Same-page, zone and age credit|.50544 → .49184|.49818 → .51299|

Gathering 20 supplied 234/345 and 230/325 marks. Leaving its evaluation rows out while keeping the fits gave −.002042 and −.001058. Removing it from all dictionaries and fitting too changed the sign on the remaining 39 sheets (1,041/893 grades). Both small positive refits pass the specified refit check. They cannot rescue the full result. Fixed-fit bootstrap ranges measure sheet composition only. Training folds overlap.

Both original split labels give negative gains (TRAIN −.001267/−.000258, released VAL −.001552/−.001532) as do common addresses (−.001986/−.000543). About 60% and 61% of fitting positions changed under within-shape disruptions. These are diagnostic rivals without an exchangeability guarantee. Ranking used all 1,263/1,181 opposing comparisons, half on ties, averaged within cell then within sheet then across 24/23 sheets. At most 241/226 pairs need no repeated X. The earlier- and later-marked strata both lose in IT and both gain in ZL. At age two, complete spans (3,5,1) force the earlier success at distance three. At distance four (4,3,1) and (3,1,4,1) reverse order. In a continuous trace the earlier span must last at least k+1, so a separation of k+1 fixes its length. Pair information could leak the answer. Only sealed individual forecasts entered this diagnostic.

## Missing answers and controls

There was no next projected row in 0/7 cases, and no Z after a valid first join in 79/72. Placement or continuity failed at X→Y in 42/57 and Y→Z in 55/62. No row tail was assumed negative. For each missing answer take the smaller or larger paired log gain for the **same** hypothetical binary label and use each sheet's prospective denominator, including sheets with only missing grades if present. This yields −.006813 to +.005478 IT and −.007388 to +.007587 ZL. These are mathematical extensions, especially when no next row exists. [Tables](ahead/tables.md) include both absolute-loss intervals. In IT and ZL each bounds array gives log scores for base and added, then paired gain and added versus each disrupted law. Separate extrema need not coincide across models. Small exhaustive checks included a never-graded sheet.

In an invented table with two copies of every binary feature and label combination, retain all agreements but only half the disagreements. Forecasting agreement at 2/3 versus chance gains .081704 bits on retained rows and loses .084963 on the complete table. The unknown-answer range is −.084963 to +.165037. Selection alone suffices. A second trap is changing the effective ridge penalty by duplicating a feature. The independent two-point solver check reproduced the duplicate-column effect. Holding the baseline fixed avoids that refit advantage but cannot guarantee calibration on new sheets.

[Calibration](ahead/calibration.json) passed exactly as specified. Joint calls out of 20 were 20 for the .80/.20 planted contrast, zero under random or position-only choices, and one under persistent page style. The position rival also passed once in ZL alone. The style case reached the allowed maximum. A single call in 20 gives a Wilson interval about 1–24%, so this exercise establishes neither tight false-call control nor sensitivity at .005 bits.

Farmer used the [pinned 1910 direction paragraphs](../literature/notes/E2412_COOKBOOKS_20261221.md), no headings or ingredients. Eight-word wrapping of 688 first instruction paragraphs yielded 4,348 rows with all 688 final rows excluded as X. Of 3,660 forecasts, 31 lacked a verifying Z at a chapter boundary, leaving 3,629 grades and 623 positives on 31 contributing chapters. The chapter-number folds gained +.001093 bits and beat 38 disruptions. Every chapter omission was positive (+.000439 to +.001658), while the fixed-fit resampling range crosses zero. Only 974/21,960 interior occurrences were unseen on fitting chapters. Endpoints reflect the recipe projection, row positions are artificial, and these observations do not supply a manuscript threshold.

## Independent opportunity checks

History used only traceable past spans and grade availability. No association with real grades was measured. At least two complete prior paragraphs were available on 839/762 prospective and 786/706 graded rows. Among graded rows some earlier lengths equal k+1 and others differ in 411/380 cases on 19/18 sheets. Requiring this variation in the last two leaves 252/239 prospective and 235/223 graded across 19/18 sheets. Gathering 20 supplies 177/178 of those grades. Distinct sheets remain clusters even when histories overlap.

In an illustration with one independent sign per unit, 75% chance of a positive sign and an inclusive one-sided .05 binomial screen, independent pages (43/40) would give 94.9%/94.6% power, independent gatherings (nine each) only 30.0%, requiring eight positives. This planning assumption is invented. For target length three the last-length indicator minus its past fraction cancels on exchanging prior lengths under symmetry. All 18 short histories give mean product zero with the outcome. Repeating identical lengths provides no variation. Giving equal weight to (2,3,3) and (3,2,4) gives +1/4, reversing the two prior spans gives −1/4. Keeping only histories whose last length-three status agrees with the outcome gives +1/9 even from the symmetric population. A page boundary or failed join clears the history, so neither a hidden first span nor a cut trace can supply a complete prior length.

Drawing census followed a [separate structural freeze](../experiments/AHEAD_DRAWING.md). The projected flags preserve categories but cannot independently certify precise placement within a row or what the drawing depicts. Both views had zero displaced markers in this projection. Clear / ordinary single / ambiguous / linked counts were 2,572 / 297 / 65 / 44 IT and 2,546 / 293 / 96 / 44 ZL. After two consecutive clear rows, 97/98 opportunities lack a next row, 23/22 encounter gaps, 2/2 change zone, 6/26 are ambiguous and 5/4 linked. Among 2,214/2,149 comparable windows, 33/32 next rows have a single ordinary interruption. At 2,138 shared positions both record it 29 times, IT alone once and ZL alone three times. Break labels can also differ.

|Same side and zone|IT pairs / sheets|ZL pairs / sheets|Worst remaining pairs after one gathering, IT / ZL|
|---|---:|---:|---:|
|All|29 / 20|28 / 18|22 / 21|
|No intervening break|19 / 12|20 / 12|12 / 13|
|At least one break|5 / 5|3 / 3|4 / 2|
|Break before current row only|0 / 0|0 / 0|0 / 0|
|Break before next row only|2 / 2|0 / 0|1 / 0|
|Both|0 / 0|0 / 0|0 / 0|

Each count pairs opposing outcomes without repeating forecast centers. They are ceilings for tighter comparisons. The full frame contains 151/173 overlapping contrasts. Greedy chronological selection first requiring no shared line constructs five pairs per view, a lower bound only. No spelling comparison, drawing prediction, image access or second study.

## Custody and restart

The E2412 indexed reader and E2414 checked projection reproduced all approved masks and effective zones within the 74-group guard. Census retains split, fold, age, sheet, gathering, hand, section, exclusions and overlap. Source lines, uncertainty and split remain linked by the pinned E2412 exposure and E2414 geometry in admission. Only authorized development, exposed Farmer and inventions. Earlier closures unchanged. No review pending.

One native start, complete. The [frozen arithmetic](../tools/ahead_grade.py) and [read-only receipt audit](../tools/ahead_replay.py) agree on all decision checks, IDs, gains, losses and matched credits. Native gradient maxima below 8×10⁻⁸. No fitting or intake restart. To verify the saved result locally run the following commands in order, stopping on any error.

```
python -I -B tools/check_development_groups_20261220.py
python -I -B tools/ahead_replay.py
python -I -B -S tools/ahead_tables.py check
```

