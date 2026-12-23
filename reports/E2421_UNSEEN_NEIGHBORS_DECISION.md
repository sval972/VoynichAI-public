_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E2421 | Can shared neighbors place an unseen word pairing?

**21 December 2026 · Exploratory development · Closed.** Retire this predictor. Given two words to put into two gaps, it often favored the right order. In one reading it made costly confident mistakes. In the other it fell short against deliberately disrupted predictions. No nomination, change of ratings, language claim or follow-up variant.


## What was new

We required direct evidence to be absent for both offered words at both gaps. Each surviving clue was a neighboring word on a specified side. Imagine that one candidate and a third word both have the same right neighbor elsewhere. That third word may have appeared with the clue. We combined all such paths from other sheets with the general frequency of the clue. A model restricted to direct counts and that same frequency gives exactly equal odds because its direct counts are all zero.

This differs from hiding names throughout a page (E2274) and forecasting a next word (E2412). We supplied the two choices, matched on length and outer letters, and two intact positions on different lines of one page side in the same prose class. Either candidate could eliminate a clue, including by a near spelling. A missing path never removed an offer. Count-only ledger.

|Local reading|Possible pairs|After distinct names and shape|After fitting support|Both gaps retain a clue|Center-disjoint|Sheets|
|---|---:|---:|---:|---:|---:|---:|
|IT|2,266,776|22,970|17,820|10,018|2,080|44|
|ZL|1,148,664|13,082|10,391|5,830|1,427|41|

A position was reused up to 27 times in IT and 24 in ZL. We downweighted reuse by the higher of the two position counts, then gave each sheet equal weight. Gatherings 20 and 13 supplied 8,774 and 5,131 of the two raw totals respectively, but only 11 sheets in each. One sheet alone supplied 1,929 IT and 1,077 ZL questions. Shared fitting data, vocabulary, lines and question positions make the comparisons dependent.

## Decision

Positive bits mean more probability on the true assignment on a logarithmic scale. Pooling preserves clue direction, length and end letters. The disruptions shuffle the identity of the last word supplying each path's final step within spelling-shape and frequency bins. Wins are descriptive.

|Panel|Accuracy, half credit for ties|Bits vs equal|Bits vs pooling|Worst sheet deletion vs equal / pooling¹|Disruption wins|
|---|---:|---:|---:|---:|---:|
|Required in each local view|≥55%|≥.010|≥.010|both positive|≥38/39|
|IT local|54.9467%|−.03200|+.02208|−.03927 / −.00127|38/39|
|ZL local|60.5888%|+.01434|+.10131|+.00632 / +.08302|36/39|
|IT strict|54.9769%|−.02844|+.02372|−.03548 / +.00090|39/39|
|ZL strict|55.6818%|−.02759|+.11214|−.04928 / +.04311|20/39|

¹ Separate minima, possibly different omitted sheets. Every fold showed prediction movement. Even the least disruptive individual fold and draw changed 265 IT and 124 ZL local predictions respectively or more. The 34 and 26 raw ties were retained. The empty path counts were 3,415 of 55,606 and 2,242 of 32,102 candidate–clue cells.

IT lost to equal odds after **every** single sheet or gathering omission. ZL's positive gain over equal odds turned negative (−.00283) without gathering 2. Fixed-prediction 95% sheet resampling ranges for that gain were [−.06833, +.00917] and [−.03547, +.06189]. They hold the shared fits fixed. They cannot establish independent replication or significance.

**Why accuracy can mislead.** In the highest confidence band, IT averaged 80.3% confidence and 42.1% correct (534 questions), ZL 81.6% and 42.6% (309). One mistake cost up to 5.23 or 5.59 bits versus simply giving each order half. Multiplying clues can count dependent evidence repeatedly. Missing direct links can also select rare contexts differently across the readings. In ZL, questions with any scarce clue lost .02648 bits against half, while those with all clues observed more than twice gained .03355. IT lost in both groups.

Original TRAIN and released validation rows gave −.04755 and −.02296 bits against half in IT, −.00429 and +.02940 in ZL. The 3,937 shared local position pairs favored the predictor in both (+.01909 and +.03861). Shared indices do not verify that word divisions coincide. Requiring strict rows instead reduced IT to 9,844 questions and ZL to 1,609. These subsets have different weight distributions, masks and opportunities. None can replace the primary result. Spelling regularities, local writing or transcription conventions and frequency remain plausible influences.

## Controls and integrity

Known-answer cases by seed · [Frozen diagnostics](unseen/DIAGNOSTICS.md). With two disjoint groups, the planted assignments gave 3,903 correct and 97 ties, all ties without paths. Only one of four cells had a path on 973 offers. Mean accuracy across 20 seeds of 200 was 98.79% (sample SD 0.50 points), mean gain +.655 bits (SD .015). All 20 passed the partial screen. With independently shuffled memberships and random assignments there were 1,867 correct, 1,918 wrong and 215 ties (122 without paths), with 563 one-cell offers. Accuracy averaged 49.36% (SD 2.88 points), gain −.096 bits (SD .034). Five seeds still beat at least 38 disruptions. Zero passed the partial screen. This verifies a strong signal and illustrates the risk of relying on disruption wins alone.

|Readable source and layout|Questions / disjoint / sheets|Accuracy|Bits vs equal|Bits vs pooling|Wins|
|---|---:|---:|---:|---:|---:|
|Latin IT|481 / 229 / 26|63.20%|−.04341|−.09260|12|
|Latin ZL|268 / 146 / 22|58.78%|+.07227|+.01875|32|
|Gothic IT|461 / 224 / 25|60.72%|+.02485|+.00398|27|
|Gothic ZL|247 / 128 / 20|57.98%|+.05330|−.05094|31|

Latin ZL alone cleared both gain minima. No readable panel cleared the disruption rule. Gothic IT gained .077 bits over half on common clues and lost .031 on scarce ones. Gothic ZL went from +.113 to −.157. Both Latin panels had positive gains for scarce clues, and Latin IT lost on common clues. The high-confidence band lost to equal odds on all four. Reuse reached 7–13 offers per center. All readable panels showed movement, with much smaller opportunities than the manuscript. Just one Latin position pair and no Gothic pairs coincided across layouts.

Only the pinned r2.15 TRAIN surface projections were used, with original case, first 25,723 eligible slots for IT and 26,176 for ZL, with the original local masks and sheet folds. Filtering and reflow can create false adjacency and break natural sentences. Layouts share material. [Pins, eligibility and credits](../experiments/E2412_EXTERNAL.md) for UD Latin ITTB (Roberto Busa SJ and ITTB) and Gothic PROIEL (Wulfila Project, Dag Haug and PROIEL), CC BY-NC-SA 3.0. No new acquisition or text redistribution. Failure even on readable writing prevents a general exclusion of word roles.


