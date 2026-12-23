_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E2420 | Short exact matches recur, but neither reading passed the controls

21 December 2026 · Exploratory development · **Retire this comparison.** No length change, shortlist, rating change or confirmation.

Both transcriptions give many of the same matches. **195 pairs of line addresses** matched across gatherings in both readings. All 195 shared at least one identical 15-character sequence, without requiring the match to start in the same place. Yet more than four fifths of all matched pairs in each reading connect just gatherings 13 and 20. Shared vocabulary and patterns within lines remain plausible explanations. The matches do not establish shared expressions, their boundaries, copying direction or meaning.

## One fixed comparison

[Question and freeze](../experiments/E2420_PASSAGE.md) · [Prior work and admission](passage/ADMISSION.md) · Exposure and line counts · Independent audit output

We stripped divisions within each admitted line, then looked for any 15 consecutive characters anywhere in a line from another gathering. A line counted once regardless of its number of partners. Each gathering had equal weight. We kept the original reference lines fixed even when shuffling the queries. One control preserves every three-character count and the two end characters at each end. The other preserves the side's words, outer words and the length and end characters in every slot.

The first four columns of measurements are per 1,000 lines with equal gathering weight. SD describes variation across the 199 shuffles. Ties count against the screen.

|Reading and control|Observed|Shuffle mean|SD|Excess|Draws ≥ observed|Worst omission excess|
|---|---:|---:|---:|---:|---:|---:|
|IT character|52.695|47.662|7.490|5.033|43|+0.999 without 13|
|IT word|52.695|47.543|3.328|5.152|14|+0.975 without 20|
|ZL character|40.290|38.797|6.859|1.492|54|−0.352 without 20|
|ZL word|40.290|35.835|3.217|4.455|20|+1.055 without 20|

All four exceed the allowed nine draws. Only IT cleared the size minimum of five against each control. Deleting a gathering from both queries and donors left ZL below the character control without 4, 13, 19 or 20. Both controls varied. IT word exchanges changed an average 1,946.3 lines (range 1,892–1,981) out of 2,195 movable. ZL changed 1,438.8 (1,402–1,480) of 1,633. Character shuffles changed 2,240.7 (2,215–2,277) and 1,728.8 (1,709–1,748). Rigid lines stayed in the denominator. Shared reference lines, overlapping starts, common gathering conditions and two records of the same pages preclude an independent-trial interpretation.

## Concentration and coverage


|Description|IT|ZL|
|---|---:|---:|
|Distinct repeated 15-character strings|322|236|
|Pairs of matching starts|582|403|
|Maximal runs after merging consecutive starts at identical relative offsets|303|210|
|Distinct maximal run strings|241|166|
|Run strings occurring once / maximum repetitions of one|203 / 8|135 / 6|
|Line pairs / between 13 and 20|294 / 252|206 / 180|
|Gathering pairs|21|13|
|Disjoint line-pair bounds|114–142|80–105|
|Disjoint gathering-pair bounds|5–7|3–5|

The greedy disjoint matching gives the lower bound. Its endpoints touch every eligible edge, bounding how many disjoint edges can exist, as does half the count of participating vertices. Physical or textual independence may be lower still. Identical templates account for 62 and 44 extra maximal runs beyond one per distinct string. None of the maximal runs fit inside one identical repeated word on both lines. Runs span 15–23 characters. Among the two locations of each run, 307/606 IT and 202/420 ZL both start and end inside a word. Only 18 and 9 touch certain interior divisions at both ends. The local positions give both original addresses, zero-based start and exclusive end, line length and boundary status per location, single-word flag, shared address pairs and literal agreement. No proposed reading.

The [artificial experiments](passage/COVERAGE_AND_CONTROLS.md) recovered every planted pair before letter changes. Even without copying, a common positional template averaged 389.85 hits on 400 lines against 265.06 and 272.60 under the controls. Sparse insertion could be obscured by unrelated matches. The failed screen cannot exclude all forms of reuse.

## Closure and restart

