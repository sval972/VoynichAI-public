_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# Blind location | A pass on inventions with a missing real-world reference


## Fresh opportunity

The ZL-only count confirms 1,273 marked rows with 1,888 doubtful divisions among 2,979 ordinary records. Interruption removed 142 rows and 201 marks, locator veto 14 and 22, and annotation veto 12 and 15. This leaves **1,105 rows on 131 faces and 45 sheets** (1,097 P0, eight P1). Of these, 727 had one mark and 378 had several. Among 1,650 marks, 224 were first junctions, 326 last and 1,100 interior. Another doubtful junction lay one position away for 356 marks and within two for 507, including those 356.

|Original label|Ordinary|Marked|Retained|Retained marks|Two each way|Also single reference|
|---|---:|---:|---:|---:|---:|---:|
|TRAIN|1,862|817|704|1,059|541|456|

Within one recorded side in source order, 975 retained rows had two consecutive numbers above, 1,002 two below, and 879 both (1,313 marks). Of those 879, 874 had the same P class throughout and 786 had no structural veto on any flank. The layout cannot certify that numbers refer to neighboring physical rows. These diagnostics do not filter the frame.

The counter required an exact plain face label, one unique canvas and service, one consistent image reference and dimensions. Among 169 sides, 35 panels or composites were set aside and six lacked a unique exact label. Those losses cover 107 and 22 retained rows respectively. Single catalogue references cover 976 retained rows (1,452 marks). The intersection with both neighbors each way covers **794 rows on 92 faces and 38 sheets**. A reference does not certify that a future image is safe to expose or contains one isolated panel. Side, sheet, section including unknowns, split and losses are in the count file. The 74-group guard passed. Only the pinned E2412 ZL layout projection, permitted structural metadata and existing catalogue metadata entered. No IT choices, trace packages, E2417 roster, historical payload, pixels or new source were used.

## Can the locator work without division labels?

After ten clean engineering rows the [procedure and assessment](blind_location/PLAN.md) were frozen at 694d2943e4. In each condition 100 independently generated rows supplied paired edits. A separate process estimated slant and row bands, then matched two-dimensional shapes in order with free horizontal spacing. It withheld ambiguous origins. Every adjacent endpoint pair was assessed, including refusals. The comparison interpolated uniformly between detected row ends.

|Condition|Rows found / 200|Both endpoints correct, all seams (95% paired bootstrap)|Wrong among calls|Strict order / 100|Unresolved|
|---|---:|---:|---:|---:|---:|
|Clean|200|100% (100–100)|0%|100|0|
|Ordinary interference|200|98.95% (97.24–100)|0.29%|99|0|
|Repeated shapes|200|90.88% (86.52–95.00)|8.77%|87|1|
|Contact and overhang|198|96.74% (94.40–98.48)|2.61%|100|0|
|Missing and extra component|200|79.08% (77.88–80.16)|10.36%|84|10|
|Distractor only|198|98.94% (97.00–100)|0.67%|0 larger, 99 ties|1|

Clean and ordinary cleared 90% recovery and at most 5% wrong among calls. Ordinary interpolation recovered 45 of 2,094 seams versus 2,072 by shape. Interpolation deliberately predicts equal endpoints, so it always predicts tied separations. All five four-pixel planted differences cleared 80 strict wins including failures. A correct order can occur with mistaken locations. The distractor left true separation fixed and earned 0.500 with half for unresolved (0.495–0.505 extremes). All outputs were byte-identical after hidden-label reversal, renaming and reversed presentation. The same pixels with two possible origins 30 pixels apart yielded the same correct row and refusals at both affected seams. Repeating a shape or losing ink still caused frequent confident errors.

[Complete counts, signed and absolute errors, paired ranges and both methods](blind_location/TABLES.md) · Decision checks. [Independent readback](../tools/blind_audit.py) reproduced public input and output digests, endpoint counts, order, selected ranges and gates. Tiny checks covered 729 optimization tables and 75 scoring cases. The synthetic replay checks deterministic information flow. They cannot establish adversarial filesystem isolation or transfer across hands.

## How much can one bad location matter?

On an originally fixed sheet with N pairs, C calls, total called credit S and at most B wrong called **pairs**, full credit lies in [max(0,S−B)/N, min(N,S+B+N−C)/N]. Each wrong call can move at most one point and unresolved credit lies between zero and N−C. Count missing labels as unresolved when membership is fixed. The limits are sharp for unconstrained binary credits. If the label also determines membership, the denominator is unknown. For n fixed members of total credit s plus up to u optional members, with at most b corrupted fixed credits, the outer limits are max(0,s−b)/(n+u) and (min(n,s+b)+u)/(n+u) for n>0. A newly possible sheet spans zero to one. Average sheet bounds with the original weights, preserving completely lost sheets.

A site error can affect every incident pair. Use the weight of their union, bounded by the sum of the largest incident weights for the allowed number of bad sites, capped at one. In an invention, one kept value measured as 10 instead of zero against omissions 1 through 9 turns zero wins into nine. With a true kept value of 4.5, refusing the five higher omissions makes 4/9 look like 4/4. The [exact checks](../tools/blind_limits.py) enumerate 1,457 binary patterns with error budgets and check unequal sheets and shared endpoints. In the earlier published frame 18 equal sheet weights mean one fully affected sheet can move the average by 1/18. Several sheets in one gathering can move it together. Synthetic error rates give no bound on real errors.

## What is missing?

* [E134](E134_IMAGE_LINE_REPORT.md) certified zero of three rectangular crops as clean. [E1274](E1274_SINGLE_CUT_PHYSICAL_REPORT.md) located two rows using their text but neither disputed seam was decisive. [E2214](E2214_FULL_ROW_PHYSICAL_BOUNDARY_REPORT.md) located two rows, with unresolved internal controls and an absent flank. These give failure examples, no independent position labels.
* The [earlier search](20261123_WORD_BOX_DISCOVERY_REPORT.md) did not establish an independent instrument. The [historical study](HISTORICAL_PREWORD_ROOM_2026-11-30.md) had ruling and line evidence, but all 224 inspected annotation strings covered entire lines. The exposed locator found 3/4 and 2/4 starts on two leaves, with zero complete automatic contrasts. Neither historical nor native checks establish a reference for the intended adjacent bodies under touching or loss.


The assessment is complete. Verify saved inventions only with `python -I -B tools/blind_audit.py audit` and `python -I -B -S tools/blind_limits.py`. Do not rerun the challenge or reopen the earlier comparison.
