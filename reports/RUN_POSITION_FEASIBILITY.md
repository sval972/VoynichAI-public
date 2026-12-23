_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# Can interior word positions distinguish a fresh run after a drawing?

21 December 2026 · **Stop before registration and target measurement.** Only nine IT records on three sheets and one ZL record on one sheet had the required ordinary comparisons. The test needed 40 on 12 in each reading. The known-role challenge also failed. **No spelling beside a drawing or in an interrupted row was scored.** The question about the writing remains open.

## What was available

The [layout lock](../experiments/RUN_POSITION_OPPORTUNITY.md) separates this question from E2369 and the earlier echo check. The two immediately adjacent words and the two outermost words were masked before forming observations. Only interior slots could contribute. The [restricted reader](../tools/run_position_scope.py) uses the existing 74-group guard, pinned source IDs, split and Davis sheet/hand metadata, indexed queries and read-only snapshot protections. The 92 section-H sides in this metadata rule differ from the older 80-side picture roster with additional filters. The count assumption of 80 was corrected against section metadata before any record read. The original section rule stood. No assumption of independently located baselines, word divisions or drawing placement.


|Stage|IT|ZL|
|---|---:|---:|
|Herbal P0 projected|1,103|1,103|
|Multiple interruptions / vertically doubtful tag|62 / 0|61 / 0|
|Exactly one aligned tag before quality checks|285|290|
|Lost to placement / linkage or truncation|12 / 2|12 / 2|
|Lost to annotation / uncertain divisions|0 / 0|5 / 101|
|Lost to short stretch / empty usable interior|141 / 0|93 / 3|
|Admissible drawings, TRAIN + VAL|78 + 52|41 + 33|
|Distinct sides / sheets|37 / 21|31 / 20|
|Full ordinary row available|58|26|
|Left / right short source available|48 / 22|25 / 8|
|Two distinct short rows available|20|7|
|Full only / two short only / neither|49 / 11 / 61|25 / 6 / 42|
|Both constructions, TRAIN + VAL|3 + 6|0 + 1|
|Supported sides / sheets / sheets after one omission|7 / 3 / 2|1 / 1 / 0|

Single-marker losses are sequential. The 756 IT uninterrupted candidates lost 15 to placement, two to linkage/truncation, 280 to paragraph edges and three to shortness. Of 752 ZL candidates, losses were 15, two, nine annotation, 256 paragraph edges, 156 uncertain, four short and one incomplete. This leaves 456 IT and 309 ZL lines over 26 sheets each. The control rows exclude both marked openings and endings. The absence of a tag is not proof of a historical interior.

The opportunity table counts same-sheet, same-hand herbal P0 controls at exact slot counts a+b, a and b, with every required mask position present. When a=b, two distinct short rows are required. At 70 common drawing addresses 65 agree on both stretch sizes on 19 sheets. No supported address is common. [Third-reader evidence](run_position/third_reading.md) supplies no independent marked positions for this comparison.

## How much could the classifier see?

Number slots from zero. The left half keeps i from 1 through a−2. Left distance is unchanged. The two right distances are a−1−i and a+b−1−i. Since b≥3, the latter always caps to three. They differ exactly at a−2 or a−3 when retained. On the right only a+1 and a+2 can differ. Thus each half of width n has at most min(2,n−2) informative positions before missingness. The exact count is the intersection with its mask. Every other word contributes exactly zero regardless of spelling, yet stays in its half denominator. A geometrically different class still need not have a different fitted probability.

|Frame|IT left / right|ZL left / right|
|---|---|---|
|All admitted, moving / available|241/391 and 193/219|132/201 and 104/115|
|Both ordinary constructions|17/29 and 11/12|2/2 and 1/1|

Every admitted row had some movement on both halves. Among supported IT templates five were 6+3, two 5+3, one 4+4 and one 3+5. ZL had one 4+3. IT sheet counts 4, 3 and 2 imply a concentration equivalent of 81/29 = 2.79 sheets if weighted by row. ZL has one. Actual scoring weights sheets equally. Distinct clusters are at most three and one. No independence across neighboring sheets is established.

## Ordinary calibration

[Freeze](../experiments/RUN_POSITION_CONTROLS.md) · [all lengths, gains, half-scores and reuse](run_position/tables.md) · complete receipt. On each held sheet, training excludes all its siblings. We used only first and last sign and width capped at eight. Global add-one smoothing covers all 5,000 feature cells. Each position class, indexed by the two capped distances, borrows 32 observations from that global law. The same shrinkage applies to an exact total-length comparator. Report log2 differences per usable word, averaging by row then sheet. This is a compatibility score, not a joint probability.

|Role|IT vs global / length / permutation|ZL vs global / length / permutation|
|---|---|---|
|All interiors|+.675 / +.165 / +.087|+.760 / +.043 / +.025|
|Second only|+.535 / −.075 / −.036|+1.012 / +.166 / +.430|
|Penultimate only|+.475 / −.085 / −.200|+.566 / −.327 / −.172|
|Both, length three|+.352 / 0 / 0|−.300 / 0 / 0|
|Deeper|+.765 / +.299 / +.141|+.728 / +.070 / −.132|

The permutation baseline averages a fixed slot's log score over every observed interior word on its own row. Each is equally likely there under uniform permutation, so this gives the exact average without changing any inventory. At width three only one slot remains. Position gains over this baseline were positive on 19/26 IT and 15/26 ZL sheets overall. Both lose on penultimate words on average. The deeper comparison reverses between readings. Width matters too. At width four permutation gains are +.355 and +.319, at ten −.159 and −.184. Width fourteen has one sheet per reading. There is no reliably measured common cutoff. A positive global comparison alone can reflect different smoothing in sparse tables.

For 200 matched panels per construction and reading we compared within-stretch versus continuous position probabilities on the same retained slots. Average over words in each half, then rows within sheet, sheets and finally halves. A full call needs both half signs and every omitted-sheet combined sign to agree. Undefined omissions withhold. C means position as part of one continuous ordinary row and R position on a shorter row. A hybrid takes a different source for each half.

|Known case|IT continuation / reset / withhold|ZL continuation / reset / withhold|
|---|---:|---:|
|CC|60 / 0 / 140|0 / 0 / 200|
|RR|139 / 0 / 61|0 / 0 / 200|
|RC|26 / 25 / 149|0 / 0 / 200|
|CR|134 / 0 / 66|0 / 0 / 200|

The pure target was 160 correct and at most ten reversed, with at most ten full calls per hybrid. IT failed both pure sensitivities, reversed 139 true resets and made 51 and 134 hybrid calls. Left scores averaged negative even under true resets. ZL lost its only sheet on omission, so zero false calls provide no assurance. Its two raw signs agreed with reset on 34 RR panels and continuation on 52 CC panels. The 200 panels reuse a very small set. IT CC used 11 distinct records in total and averaged 6.345 distinct records per nine templates. One supplied 600 uses. ZL CC had only four possible full-row choices. No amplification of independent evidence by resampling.

**Falsification on inventions.** Across four invented sheets, planted position profiles yielded 200/200 correct per pure arm with no hybrid calls. Flat and outer-edge-only profiles gave all abstentions. A gradient across normalized row position also permitted perfect recovery. More importantly, letting all interior words on width-three rows share one feature and all width-six interiors another, with no ordering within either, gave the same perfect classification. Short and long rows expose disjoint distance classes in this fixture. Its gain against within-row permutation is exactly zero. Even the flat fixture gained 4.726 bits against the global table through smoothing alone. Detection of ordinary roles would not prove a restart at an obstruction.

[Separate accounting](../tools/check_run_position_controls.py) reconstructed pools, training tables, sampled choices, scores, denominators, reuse and all decisions. [Layout-only paragraph expectation](run_position/layout_expectation.md) independently explains why a symmetric earlier comparison can reward position classes. Neither calibration authorizes scoring interrupted records. **No new ID, rating, methods request or finding about writer intent.** The missing evidence is adequately distributed matched ordinary examples and a demonstrated ability to distinguish both known cases from one-sided alternatives.
