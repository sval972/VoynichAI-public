# Do adjacent repeats come in pairs on the same line?

21 December 2026 · Internal feasibility only · **Stop.** Even if one line in four alone could carry adjacent repeats, at four times the overall rate, the fixed comparison picked that up in only 596 of 4,000 IT inventions and 345 of 4,000 ZL inventions. Both had to reach 80%. We did not count a single actual pair of doublets. This cannot rule out a shared line effect.

## Why published forecasts can miss in either direction

Each row gives **observed / expected** counts unless marked as a rate. IT comes first throughout. These are reused estimates with different rosters, supplied information and weighting. Averages across rows would be misleading.

|Prior evidence|IT|ZL|What was asked|
|---|---|---|---|
|[E1208](E1208_MATCHED_LAG_REPEAT_REPORT.md), 8,832 and 3,577 opportunities at each lag|one back 93 / 36.04, two back 108 / 32.58|42 / 16.70, 44 / 12.88|Matched third through last tail targets with supplied line counts and initial cue. Two-back need not be an interrupted return. Both deficits, unresolved distance difference.|
|[E1211](E1211_PREFIX_REPEAT_CALIBRATION_REPORT.md), same denominators|93 / 90.92, 108 / 94.38|42 / 37.07, 44 / 38.30|With actual prefixes, sharing a latent word across the line recovers much of the shortfall. Equal-group intervals still span zero and extend past the tolerance.|
|[E2190](E2190_LEARNED_LEXICAL_TRANSITIONS_REPORT.md) adjacent, 12,388 and 4,741 links|151 / 70.91|69 / 28.18|Learned lexical transitions. The preceding word is on a [page and role tape](../tools/E2160.py), potentially across line breaks. Complete spelling and shape forecast.|
|E2190 interrupted, 12,121 and 4,514 triples|129 / 64.32|44 / 24.07|[Actual anchor, middle and final shapes](../tools/E2190.py), summing over middle spellings. Same outer shape and different middle shape in 936 and 315 cases, zeros elsewhere. Both E2190 excesses survive group checks.|
|[E2226](E2226_CURRENT_RECALL_MATCH_REPORT.md), standardized observed / EXACT rates|.01395 / .04888 (7 raw hits in 684)|.00490 / .05816 (1 in 254)|Only fitting-unfamiliar words returning to any same-width unfamiliar cached word in 512 retained addresses. Original first-word omissions. Equal weight to 17 matched width, pool-size and baseline-mass cells. Group ranges for the residual exclude zero on the negative side.|
|[E2227](E2227_REUSED_RECALL_CALIBRATION_REPORT.md)|148–164 common targets per fit|67–73 per fit|Reused transport failed the 150 gate. Overlapping fits, six cells. No endpoint estimated.|
|[E2412 strict](sheet_pair_coverage/development.md), adjacent within uninterrupted lines|177 / 186.45 of 19,502|73 / 89.32 of 7,640|Baseline already knows recent reuse and visible vocabulary. Complete predecessor component raises expectations to 186.47 and 89.34.|
|E2412 strict interrupted|169 / 157.98 of 16,828|73 / 74.42 of 6,484|[Two distinct previous words](../tools/sheet_pair_summary.py), no supplied answer width or signs. Added expectations 157.82 and 74.36.|

A law missing local reuse can underpredict returns. A recall mixture assigning extra mass even when an unfamiliar return is unlikely can overshoot in that narrower population. The E2412 counts even have different residual signs by event within IT. Those are pooled diagnostics. Its fixed-fit resampling ranges apply to mean log gains, not the residuals. E2412's gains trailed disruption in both readings. [E2413](E2413_REMOTE_WORDS_DECISION.md) had shuffled-topic positives, and [E2414](E2414_PARAGRAPH_DISTANCE_DECISION.md) had 19/20 joint positives on geometry alone. Neither is a test of repeat-link dependence.

## Overlap audit

* [E1209](E1209_INVENTORY_ORDER_REPEAT_REPORT.md) supplied the line inventory. [E1210](E1210_LATENT_LINE_WORD_REPORT.md) shared a recurrent spelling. [E1337](E1337_SHARED_LINE_REUSE_RATE_REPORT.md) is closest in mechanism, a zero or 1/64 chance of reusing an earlier same-length word, shared within line versus redrawn at each slot. Its score difference was within margin. It did not compare pairs of separated adjacent equality indicators against different lines on the same face. [E1339](E1339_HISTORICAL_REPEAT_CALIBRATION_REPORT.md) matched individual immediate opportunities.
* [E1348](E1348_NESTED_REPEAT_MOMENTS_REPORT.md) compared three copies of one spelling, [E1349](E1349_REPEAT_PERSISTENCE_REPORT.md) halves of groups. [E1354](E1354_CONDITIONAL_CONCENTRATION_REPORT.md) and [E1355](E1355_FIRST_ORDER_CONCENTRATION_REPORT.md) found that conditioning on local character composition could retain concentration of within-line word pairs. [E1374](E1374_ONE_COUPLED_PAIR_REPORT.md) coupled one pair. Here even two different spellings can supply the two doublets.
* [E1892](E1892_JOINT_LOCAL_RECURRENCE_REPORT.md) joined exact and edit terms. [E1893](E1893_LINE_SHARED_RECURRENCE_REPORT.md) favored a shared spelling influence for held scores but missed adjacent familiar exact rates (IT .01842 observed vs .01023 shared median on 7,481 links, ZL .02003 vs .01101 on 2,560, equal-group). [E1894](E1894_GAP_INVENTORY_RECURRENCE_REPORT.md) supplied page vocabulary with width and role constraints. Exact rates across unfamiliar gaps were .01180 vs .01256 on 9,680 IT pairs, .01268 vs .01544 on 3,467 ZL pairs, intervals spanning zero for differences. [E1895](E1895_MATCHED_GAP_RECURRENCE_REPORT.md) matched the gap contrast. [E2191](E2191_SHARED_LINE_DONOR_REPORT.md) shared an earlier donor identity. I located no equivalent endpoint among these studies or in the report search for multiple repeats, doublets and repeat concentration. The underlying question of shared reuse is old.

## Layout and rarity

[Lock at 72b20ff665](../experiments/REPEAT_LINK_CAPACITY.md) · [code](../tools/repeat_link_capacity.py) · sheet table and simulation. The guard verified 74 development groups. Only the E2412 pinned geometry and public rates entered. In a run of m links there are choose(max(m−2,0),2) pairs of starts at least three apart. This leaves at least one untouched slot between doublets. For a face, subtract the sum of within-line link combinations from combinations over all links for the cross-line denominator. For hit pairs apply the same cross-line subtraction, and within each run subtract hit pairs one or two apart from all hit pairs. Tiny direct enumeration agreed on 2,440 assignments with omissions. Separate checks covered direction and sheet weighting.

|Reading|Sides / lines / sheets|Links|Separated / cross-line opportunities|Expected within / cross if independent|
|---|---:|---:|---:|---:|
|IT strict|145 / 2,512 / 46|19,502|44,287 / 2,862,089|3.648 / 235.761|
|IT both denominators|133 / 2,499 / 45|19,462|44,283 / 2,862,083|3.648 / 235.760|
|ZL strict|134 / 1,093 / 45|7,640|14,882 / 423,900|1.359 / 38.701|
|ZL both denominators|114 / 1,066 / 45|7,509|14,643 / 423,825|1.337 / 38.694|

Sheet vectors list contributing faces, faces with both denominators, then links, separated and cross counts on all faces, then those three counts on the subset. Expectations multiply opportunities by p², with p from all strict links in that view. All 114 comparable ZL faces also qualify in IT. The strict layouts share 1,090 line keys and 7,577 link-start keys by recorded address and kind. Common indices cannot certify physical identity or independent evidence.

When a face is active with chance 1/4 and all its links have conditional hit chance 4p, each pair has chance 4p². Line activation has that same effect within runs but cross-line pairs remain at p². Subtracting rates within face therefore has expected value zero for both rivals and 3p² for line activation (about 247 and 274 per million). Equal faces within sheet and equal sheets keep this expectation. Sparse faces and shared indicators make precision very uneven.

## Fresh invented evaluation

Calibrate once against both rivals as locked. The stricter cutoffs were 406 and 771 per million. Test on independent draws, sharing activation on common keys across witnesses but drawing independent conditional hits. Entries show calls per 4,000 and 95% Wilson limits in percent conditional on those cutoffs.

|Mechanism|IT|ZL|Both|
|---|---|---|---|
|Uniform|48 (0.91–1.59)|64 (1.26–2.04)|2 (0.014–0.182)|
|Page|155 (3.32–4.52)|196 (4.27–5.61)|8 (0.10–0.39)|
|Line|596 (13.83–16.04)|345 (7.79–9.54)|51 (0.97–1.67)|

Both rivals passed the empirical false-call gate, though the ZL page interval crosses 5%. In 1,092 uniform ZL draws there was no separated hit pair on any comparable side. Even under line activation the average number was just 5.42 there, against 5.36 with page activation. The screen fails sensitivity decisively. These invented indicators omit real role, vocabulary, mask selection and spelling dependence. No native co-occurrence claim, variant, study ID or nomination.

Reproduce from the repository root with `python -I -B tools/check_development_groups_20261220.py`, then `python -I -B tools/repeat_link_capacity.py check` and `python -I -B tools/repeat_link_capacity.py simulate` in a clean copy without the saved output. The simulation refuses to overwrite it.
