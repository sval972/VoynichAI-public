# E2436 | Can length patterns distinguish the recorded order?

22 December 2026 · Exploratory development · **Retire this criterion.** Neither reading favored the recorded order on average. The ZL control also failed. No inference that the exchanged order is historically preferable.

[Prior comparisons and decisions](ordered/PLAN.md) · [All components, omissions and Wilson ranges](ordered/B.md) · Exact scores, tables and attaining row choices

## Four rows at a time

On four successive uninterrupted records inside one marked passage, keep every original interior ordinal with certain divisions on both sides in all four rows. Require at least three. For any two rows compute matching frequency at like ordinals minus matching frequency at unlike ordinals. This removes a stock effect. With k slots, M aligned matches and T matches across the full square of comparisons, the difference is (kM−T) / [k(k−1)]. Compare the average for ab and cd with ac and bd, the outer links after exchanging b and c. Average all overlapping windows per physical sheet, then sheets equally.

|Reading|Windows / slots|Sheets / gatherings|Win / tie / loss|Difference|Worst sheet / gathering omission|Inclusive rank|
|---|---:|---:|---:|---:|---:|---:|
|IT|771 / 4,543|40 / 13|351 / 45 / 375|−.00847|−.01350 / −.01440|147/200|
|ZL|171 / 729|22 / 10|76 / 11 / 84|−.02861|−.03989 / −.04050|180/200|

Both missed +.05, positive omissions and a rank of 10 or better. Each draw shuffled every contributing row once across all usable ordinals, retaining holes and sharing the result across windows. Of 10,536/2,817 slots, 10,514/2,809 could change width and 7,155–7,462/1,859–1,974 changed per draw. No tied draws. Direct ordered pairs independently reproduced every contrast and disruption. The implementation also matched on all 4,096 binary three-slot examples.

Earliest disjoint windows gave −.01199/−.04198 on 316/91 cases. Removing openings and closings gave −.00259/−.02970 on 452/118. Strict only retained every IT window and 31 ZL windows, the latter at +.00752. Subsets reweight sheets. Prior screening of lengths and the earlier donor selection mean these measurements share exposure.

## Whole rows under disagreement

On the 161 windows with at least three eligible indices across all eight records, 20 sheets in eight gatherings, use precisely those common indices. IT alone gave −.01076 and ZL −.03297. The exact range allowing either complete width vector for each row was **−.06790 to +.03150**. Allowing inconsistent choices across windows would widen it to −.07982 to +.04319. Even that upper limit falls below +.05 on this subset.

Each window has 16 local choices. Scale it first by the reciprocal of its sheet's window count and of the number of sheets. Keep the best and worst total for each last-three state and extend by one row, recording the path. Advance across missing windows with zero contribution. Independent backward evaluation and substitution of both saved paths agreed. A six-row exhaustive check gave 12 paths attaining one and 52 attaining zero. The three individually possible rewards cannot be attained together. No index establishes physical identity.

## What the controls show

For independent fair column states with switch probability .25, same-column match probabilities are .75 at one step and .625 at two. Unlike columns have expectation .5. The expected gain is .125. Mean simulated gains were .12565/.11198 and the test detected 20/19 of 20 cases, jointly 19. Fixed columns cancel identically. Alternating them yields expectation −1, observed −1.015/−.993. The contrast of two adjusted fractions can exceed one in magnitude.

Independent fair draws gave 0/20 IT and **4/20 ZL** calls, zero jointly. At most one was allowed per reading. A separate direct enumeration of every shuffle for ZL seeds 6, 9, 13 and 14 verified ranks 2, 2, 1 and 1 out of 40. No retuning. The 95% Wilson range for 4/20 is 8–42%.

With independent observations but column-specific direction of linear drift, write the probability of five as .5 plus a fair column sign times b(t), varying from −.4 to +.4 over a run. The expected contrast is [b(a)−b(d)][b(b)−b(c)] = 3[.8/(run length−1)]². On these masks the expectation was .07823/.12530 and the simulated means .07637/.11703. Drift passed jointly 14/20 times. This would limit causal interpretation even with a positive development result. Proceed only to the separately assigned unspaced comparison.
