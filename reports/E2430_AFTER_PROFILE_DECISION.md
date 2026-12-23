_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E2430 | What follows a recorded drawing interruption?

22 December 2026 · Exploratory development · Closed

**Retire the proposal to predict a distinct profile. Keep an after-interruption flag on the original line.** When we learned which initials favored this position from other gatherings, the position scored higher than both line starts and ordinary divisions in IT and ZL. But all four comparisons missed the disruption requirement. The simulation also missed its detection requirement. This leaves the profile useful for describing the records, with no warrant for a new forecast.

The older [E2429 decision](E2429_DRAWING_EDGES_DECISION.md) survives as an observation about the supplied markers. **Its classification is sensitive to marker location.** One adverse adjacent move in IT or two in ZL would suffice to change the full-frame verdict. There is no estimate here of how often such errors occur. No preceding-position analysis, joint restart claim, image work, rating change or confirmation.


## What transferred across gatherings

A gathering contains one or more parchment sheets. We kept together all observations from each gathering. E denotes a row start, G the initial after its graphic marker and I the initials following other certain divisions, except the last certain division. In each sheet and exact recorded segment length we needed all three roles. We kept every observation, weighting lengths by the smallest role count there, then sheets equally. This balances lengths and sheets across roles. It leaves varying effective counts, previous letters, repeated positions within a row and editorial decisions. These are two related transcriptions of the same material.

The prior tables and several possible denominators were already known. Requiring E and G on the same row at equal length would give 20 IT and 13 ZL rows. Including the last division in the chosen design would give capacities 101 and 56. The frozen comparison had 54 and 32 cells, 18 and 12 sheets, 10 and 9 gatherings, capacities 101 and 54. The E/G/I position counts were 126/136/601 and 71/71/263. All IT and 45/45/165 ZL positions came from rows without doubtful marks. Both editions retained G at 65 shared addresses. Agreement on the exact physical location is unknown.

For each held gathering, draw the straight segment joining the other gatherings' E and I frequency profiles. Use the direction from the closest point to G to rate all 25 initials from 0 to 1. A zero residual gives .5 everywhere. For residual v and closest point u, v·(u−r) ≥ 0 at either reference r, so v·(g−r) ≥ ‖v‖². Subtracting a constant does not affect a difference of means. Scaling by the positive range preserves the training advantage. The real question is what happens on the omitted gathering.

|Edition|E|G|I|G−E|G−I|Smallest gap after any one sheet / gathering deletion|
|---|---:|---:|---:|---:|---:|---:|
|IT|.52022|.61291|.50137|.09269|.11154|.05978 / .03605|
|ZL|.45381|.58425|.44507|.13045|.13918|.05284 / .10057|

The smaller full-frame gap cleared .05 in both. All refitted deletion gaps stayed positive. Individual gatherings varied. In IT four gatherings had at least one nonpositive contrast, in ZL two did. In each disruption, exchange G with one reference throughout any subset of gatherings, then refit every fold. Include identity and ties. No comparison was invariant to complementing all swap flags.

|Edition|G versus E, inclusive|Ties|G versus I, inclusive|Ties|
|---|---:|---:|---:|---:|
|IT|76/1024 (7.42%)|2|75/1024 (7.32%)|1|
|ZL|28/512 (5.47%)|2|39/512 (7.62%)|1|

Every rate exceeded 5%. Different selection and counts by role, reused lines and shared editorial history make exchangeability doubtful. These are benchmarks, with no population significance claim. Restricting the cells to each side and length gave capacities 78/36 on 17/11 sheets. Gaps were .05596/.07512 IT and .11816/.08158 ZL. Each edition lost positivity on one deletion and missed both disruption checks. No replacement comparison.

## Calibration came first

We simulated independent observations with exact role and length counts, a shared sheet effect, four artificial symbols and shared draws across editions at matching recorded indices. Each law had 40 seeds. When G followed E or I, each edition called 1/40 for each law and none jointly. A half mixture and a different reference at odd and even lengths each gave zero calls per edition. A 0/40 joint rate has a conditional 95% Wilson interval reaching 8.8%.

The strong planted distribution put .65 baseline mass on a symbol receiving .10 at both references, before a common 20% sheet effect. IT recovered 39/40 (87.1–99.6%), ZL and joint 31/40 (62.5–87.7%). The requirement was 32 per edition and jointly. Only disruptions failed on those nine joint misses. These simulated counts lack real sequential dependence and do not establish sensitivity at .05. Calibration closed promotion before the one descriptive comparison.

## A. Could mixtures reproduce the observed aggregate?

Total variation measures the mass that must be redistributed to turn one frequency profile into another. We compared aggregate G with the aggregate of mixtures of E and I at unchanged common weights. Minimizing separately inside each cell would answer another question.

|Edition|Original unmatched, one coefficient|Matched, one coefficient|One per sheet|One per sheet and length|
|---|---:|---:|---:|---:|
|IT|.252238|.241285|.154005|.116644|
|ZL|.259396|.254068|.185644|.153144|

Single-coefficient distances are piecewise linear. Endpoints and every in-range frequency crossing suffice, with all points between tied optima retained. The matched optimum gave E weights .492646 and .458547. For each flexible region we exhibit a feasible mixture and a bounded letter score. Its G mean minus the weighted sum of each unit's larger reference mean bounds every mixture distance below. Exact arithmetic made this lower bound equal the achieved distance throughout, including deletions. Free-cell distances ranged .0950–.1434 IT and .0762–.1941 ZL including the full frame. These are finite observed distributions. Sampling alone can leave large gaps. There is no estimate of a special-word fraction or exclusion of heterogeneous mixtures.

Using the larger observed reference **in each cell** with the held scores reduced the advantage to .00431 IT and .04010 ZL. The noisy maximum favors the references. Even two independent fair binary observations have expected maximum .75. Conversely a changing mixture can beat both pooled means. With E/I scores .85/.40 and .15/.60 in equal strata, G scores .7375 and .4875 lie between the local references yet beat both pooled means by .1125.


## B. Same-row scalar comparison

Keep the original ordinary-start rating fixed. On the same row compare G with every other ordinary certain division of the same following length except the final division. Average within row, within sheet and then between sheets. Ties and repeated forms remain.

|G−I|Original|Keep qualifying sheets|Also keep qualifying rows|Also drop final cut|Also match length|
|---|---:|---:|---:|---:|---:|
|IT|.11771|.12091|.14172|.15638|.17602|
|ZL|.15656|.15185|.20215|.21786|.21744|

Selection explains much of the increase, especially in ZL where length matching itself changed the gap by −.00042. There were 175 comparisons on 109 IT rows (23 sheets) and 90 on 57 ZL rows (18 sheets). Including final cuts would have admitted 124/70 rows. Matched deletion ranges were .15271–.18965 and .19045–.24583. The 51 shared rows gave .22519/.22991. Rows without doubtful marks gave .17602 on 109 IT and .24111 on 36 ZL rows. Equal recorded length need not mean equal width in ink.

## C. Marker sensitivity

Keep the complete old lists, including the last cut. Place the marker one certain cut earlier or later while leaving a further certain cut on each side. A reduction d in G raises I by d/m for m ordinary cuts. Thus band margin 3G−2E−I loses d(3+1/m) and separation margin E−I−.05 loses d/m, before weighting. Each row can choose one feasible move independently. Sum the largest positive weighted losses until they strictly exceed the margin. No smaller set can do so. For the fewest sheets, group losses before sorting. Equality still passes.

The original band margins .03150 and .09118 could fall to −.02779 and −.06493 using one and two adverse adjacent changes respectively, on one and two sheets. All 38 IT frames including omissions can lose the band to one change. In ZL 11 of 33 can lose it to one, the rest require two. Allowing any interior eligible cut leaves those row minima unchanged. No legal allocation defeats separation in any of the 38 or 33 frames under either rule. Attaining choices use zero-based row and start-list indices with E at zero. These are hypothetical errors, with no evidence any occurred.

## D. How much independent localization would suffice?

Under perfect detection, uniform sampling of n among N movable rows misses k fixed errors with probability C(N−k,n)/C(N,n). The table gives the smallest n reaching at most 5% miss probability. Sampling sheets instead assumes full verification of all their eligible rows and uses the fewest affected sheets, allowing clustered errors.

|Adjacent moves|Movable rows|Minimum errors|Random rows needed|Random sheets needed|Highest-leverage rows to verify perfectly|
|---|---:|---:|---:|---:|---:|
|IT full|177|1|169|24 of 25|83|
|ZL full|107|2|83|16 of 21|36|

The last column instead guarantees safety against all remaining adverse choices by removing the largest losses until the residual sum fits the margin. With wider moves it rises to 116 and 52. Separation needs zero checks under these models. For the entire claim including any omission, a single fixed error can matter in either edition. On the original movable frame the requirement becomes 169/177 and 102/107 rows or 24/25 and 20/21 sheets. There is no sum across alternatives for detecting a fixed set. These bounds do not guarantee validation if hard cases are refused, mistakes go unnoticed, or marker errors occur outside the allowed changes.

[Corridor definitions](E739_CORRIDOR_MEASUREMENT_DEFINITIONS_REPORT.md) distinguish finding the row, counting the written stretches and locating the principal break. [The implementation](E740_CORRIDOR_STATIC_METHODS_REPORT.md) relies on supplied spans and a transcription marker. Even a correct interrupted run can leave the first stroke uncertain through touching, omission or ambiguous attachment. [Map provenance](trace_separation/LINEAGE.md) and [location limits](trace_separation/LOCALIZATION.md) give no independent assurance that the same stroke is chosen under every admissible alignment. The five-sheet and 44-word stops stand. No physical validation is authorized here.

**Next decision.** Preserve the position as a nuisance field. The cross-gathering rule failed, and the earlier scalar finding remains conditional on the recorded marker. No further study proposed.
