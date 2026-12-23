_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E2426 | Do words keep their relative place?

**Close this predictor.** When two different spellings had the same first sign, last sign and length, their usual locations on separate lines did not reliably predict which would come first together. IT earned 50.48% credit and ZL 40.95%. Both missed 56%. The artificial controls also failed a required safeguard before any real order was graded. No physical follow-up, sign reversal, alternative selection, rating change or general exclusion.

22 December 2026 · Exploratory development. [Registration](../experiments/E2426_SINGLE_OCCURRENCES.md) · [Prior work and admission](../experiments/SOLO_ADMISSION.md) · [Lock](../experiments/E2426_LOCK.md) · [Methods and checks](solo/METHODS.md) · [Tables](solo/tables.md)

## What could be learned

We hid the outer words and retained original interior slots, including holes. On a held sheet, a choice supplied two different spellings occupying the only two usable positions of their shape in a row. On fitting sheets, only lines with **one** usable occurrence of that shape taught the model. Each fitting comparison put both examples on the same page on separate lines of equal recorded word count. The assessment line could have a different count. Unlike E1580, the spellings never needed to appear together in training. Its unscored question remains closed.

The vote compares original slot indices, giving zero to equal positions. It averages over all within-cell comparisons, then equally across eligible counts, pages within sheet and source sheets. The sign selects the earlier spelling. An exact tie earns half credit. Average choices within assessment sheet and then sheets equally. Width in words does not locate a physical center. Variable spacing, missing words, scribal practice and division choices can change this ordering.

|Admission and losses|IT|ZL|
|---|---:|---:|
|Ordinary rows / rows without a double|2,978 / 2,525|2,979 / 2,597|
|Interior singles / distinct-spelling doubles|14,967 / 494|12,819 / 413|
|Neither / just one spelling available as fitting singles|17 / 103|14 / 93|
|Both somewhere → same page → same page and count|374 → 293 → 236|306 → 236 → 186|
|Supported lines / sheets / gatherings|224 / 29 / 13|178 / 26 / 12|
|Different spelling pairs / shapes|119 / 33|95 / 28|
|In gathering 20 / elsewhere|138 / 98|106 / 80|
|Forced ties from coincident slot multisets|5|2|
|Supported under strict complete lines throughout|235|58|


## Calibration and measured decision

Twenty paired seeds per law reused the observed spelling and slot inventories without real placements. The strong law with .90 transfer passed 20/20 jointly. Uniform random placement passed jointly zero times. Stable isolated preferences with fair joint orders passed twice in IT and twice in ZL, once jointly. The allowed maximum was one in **each** view as well as jointly. A local sheet convention passed once jointly. This calibration miss restricts all findings to description. A two-in-twenty rate has a Wilson 95% interval about .028–.301. At .60 transfer only seven paired seeds passed, just one with whole-line stability. No nuisance case survived both tests. [Exact funnels](solo/calibration.json) preserve failures and [tables](solo/tables.md) show uncertainty. Repeated training material, readings and arms remain dependent.

|Held-order result|IT|ZL|
|---|---:|---:|
|Equal-sheet credit / ties retained|.50481 / 23|.40950 / 13|
|Central 95% fixed-fit sheet resampling range|.39189–.61197|.29474–.52497|
|Disruptions strictly beaten, ≥190 required|102/199|10/199|
|Delete one assessment sheet|.48713–.52284|.38588–.42588|
|Delete one gathering|.48441–.52369|.35877–.45204|
|Delete one shape|.44520–.52855|.39384–.44204|
|Delete one unordered pair|.48117–.52284|.38588–.42588|
|Refit without gathering 20|.48613 on 68 choices, 22 sheets|.38443 on 65 choices, 18 sheets|

Every primary screen failed in both views. The disruption panel reassigned labels once per cell per replicate, shared by all fits. Of 3,285/2,716 positions in multitype cells, 1,609–1,816 / 1,339–1,487 labels changed. Disrupted forecasts included 14–40 / 9–35 ties. [Receipt](solo/result.json) gives every disrupted credit minus .50 and all fixed-forecast omissions. Exchangeability is unverified. Preserving a word bag does not ensure random positional assignments. Fixed-fit resampling cannot capture uncertainty from changing training sheets.

Counting absent evidence as half on all doubles gives .51412/.46606. On TRAIN the primary scores were .48135/.45335 and on released VAL .57205/.31638. Restricting training to the target count gives .56012/.46106. Strict filtering gives .51056/.43750. Those are locked diagnostics only. [Tables](solo/tables.md) include the adjacent, separated, masked and single-source subsets.

## What changing the transcription can do

Of 2,978 common ordinary addresses, none conflicted on P class or sheet. One address occurred in only one view. Across 157 lines supported in both, the views retained 166/165 choices and earned .46835/.44970. Requiring identical counts, positions and spellings left 111 choices on 21 sheets with credit .40250/.39469. **All 111 recorded orders agreed**, but the two sets of fitted votes, including ties, agreed only 75 times. Changing the fitting evidence alone can change a forecast.

Keeping each forecast system fixed, allow a whole IT or whole ZL record at each common line, including an empty contribution. No mixing individual choices within a line. Exact possible mean credit runs from **1931/8400 (.22988) to 46477/65780 (.70655)**. Twenty-three sheets are compulsory and eight optional. The minimum keeps five optional sheets and 204 choices, the maximum three and 207. The [witness counts](solo/result.json) give the credit fraction, chosen denominator and second-reading option count per included sheet. Two independent solvers agreed, including on disappearance. This is an adverse choice calculation. These extrema neither estimate transcription errors nor describe a model refitted on a hybrid manuscript.

## Concentration and planning limits

The 2,609/1,797 training cross-products are dependent. Dropping the last source loses 75/56 choices, including 12/7 initial ties. Among choices retaining evidence, some one-source removal reverses 40/28 signs, produces ties from 36/21 decisive votes and breaks 8/6 ties. These sets can overlap. [Source bounds](solo/result.json) cover every supported choice with a null for no remaining evidence. At most .33922/.37030 of evaluation weight sees one source sheet. With original weights and half for a lost last source, its removal can move credit by at most .04747/.05615. The most frequent pairs occurred 12/9 times and the largest individual pair weights were .05280/.04615. The heaviest shapes carry .15279/.19634. Tied mass is .10495/.07238.

Ideal planning calculation for reaching .56 alone, IT / ZL. One shared success draw per unit, no ties. Integer convolution uses outward weight bounds for lines.

|Independent unit|Chance .50|Chance .60|Chance .75|
|---|---:|---:|---:|
|Line|.158–.181 / .165–.189|.734–.768 / .729–.763|.9994–.9997 / .9992–.9995|
|Sheet|.229 / .279|.637 / .674|.984 / .985|
|Gathering|.350 / .381|.581 / .600|.878 / .877|

Shared pairs and reused fitting cells can introduce dependence across these units as well. The calculation is neither the probability of passing all screens nor a significance test.

## Readable practice and drawing capacity

Only existing [Latin ITTB and Gothic PROIEL TRAIN](../experiments/E2412_EXTERNAL.md) and [Farmer directions](../literature/notes/E2412_COOKBOOKS_20261221.md) were used. The original exposed streams fill 25,723/26,176 slots in source order before masking, preserving case. The [tables](solo/tables.md) separate absent support from wrong calls. Latin had 15/8 supported choices with .426/.214 credit, Gothic 11/5 with .682/.400. Farmer had 243/191 choices with .513/.414, but one pair accounts for 224/179 of those. Only nine/five different pairs contribute. The filtered TRAIN streams omit sentence initials and can join different passages. The cookbook projections reach instructions 554 and 563 respectively, ending within each last instruction. Reflow ignores recipe and chapter breaks. Neither imposed page nor slot is the original layout. These few dependent controls cannot certify reliable detection in readable writing.

Exact packing reverified E2425's structural totals, retaining the same zone and membership rules. Select opposing outcomes on one side while prohibiting **any** shared row among selected triples. Two interval algorithms agreed with full enumeration on small examples. Each entry gives maximum pairs, contributing sheets and worst remaining capacity after one gathering removal.

|Window pool|IT|ZL|Identical common status|
|---|---:|---:|---:|
|All|21 / 16 / 15|21 / 15 / 15|18 / 14 / 12|
|No break|13 / 8 / 7|15 / 9 / 9|12 / 8 / 6|

Per-sheet counts and gathering omissions are in the linked file. The shared frame contains 2,083 windows, 1,428 without breaks. This closes the earlier gap between five constructed pairs and 29/28 overlapping-history ceilings. It supplies no picture measurement, word association or physical validation.

## Custody and restart


Both measured stages are spent. **Do not launch again.** For read-only verification run in order, stopping on error.

```
python -I -B tools/check_development_groups_20261220.py
python -I -B -S tools/solo_replay.py
python -I -B -S tools/solo_tables.py check
```

