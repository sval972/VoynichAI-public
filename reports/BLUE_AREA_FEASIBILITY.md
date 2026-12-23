_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# Can text predict which face shows more blue? | Held before registration


## Why the comparison stopped

We asked whether adding complete words to a predictor using layout, writing shape and production metadata improves the predicted difference in visible blue area between recto and verso of an unseen leaf. Hold out the entire physical sheet, including any conjoint leaf. Exploratory by construction, since these crops were inspected in November. The outcome would count **all** objects.

All 79 named files matched their original SHA-256, unique Yale single-side canvas and service, central crop URL, section, attribution and split. The initial header check at edc951f35d refused on f2v. In an independent [header and exposure census](../tools/blue_denominator.py), every JPEG was 360 pixels wide with an eight-bit three-component header. Fifteen heights differed from 360 × requested region height / requested region width by more than one pixel. Fourteen were shorter, one taller, the largest absolute difference 2.183 pixels (rounded, f16v). See side residuals and original slot masks.

The one-pixel tolerance was our prospective implementation check. The assignment did not specify a tolerance. Exact hashes establish continuity with the ledger. The residuals alone cannot show that Yale served the wrong area. Server resampling or rounding could explain them. The checks also cannot certify the precise transformation. We retained the original stop and did not enlarge the tolerance, select another subset or request replacement files. A documented dimension mapping for this service and version, or an independent scope decision about the sufficiency of the pinned URLs and hashes, would address this specific obstacle. No automatic launch.

## Reconciliation without outcomes

The [November acquisition](../tools/flower_palette_inventory.py) ended at leaf 56. The broader geometry allowed through 66. The only extra individual side was f57r (validation, hand 5/B, q8-1), with no paired verso here. No attempt to access its image. The other singleton was f1v. Thus 39 complete leaves remain before the word minimum. Fresh, indexed, development-only P0 intake checked 961 rows per witness on the 79 sides. IT had 4,118 local intact positions and ZL 3,423. Both views fell short of ten on the same 15 sides, losing 11 leaves. No words from drawing-interrupted lines contributed. See denominators for the exposure, layout counts and reasons.

| Group | Inventory sides | Listed | Header exceptions | Text pairs | Pairs without exceptions |
|---|---:|---:|---:|---:|---:|
| 1/A |71|71|15|25|14|
| 2/B |8|8|0|3|3|
| 5/B |1|0|0|0|0|
| TRAIN |47|47|9|15|9|
| q1 |11|11|3|2|0|
| q2 |10|10|5|3|0|
| q3 |16|16|2|8|6|
| q4 |16|16|0|4|4|
| q5 |8|8|0|3|3|
| q6 |8|8|1|4|3|
| q7 |10|10|4|4|1|
| q8 |1|0|0|0|0|
| All |80|79|15|28|17|

On the text criterion alone, 28 pairs on **19 sheets in seven gatherings** exceed 24/15/4. Ten sheets have one leaf and nine have two. Fourteen sheets carry TRAIN, twelve carry VAL, seven span both. The text-bearing pairs occupy 688 P0 rows per reading. Each sheet would contribute 1/19 (5.26%) to each mean error. Each leaf has at most that weight. This bounds structural mass only, not influence on refitting or on a ratio with a small denominator. The largest sheet supplied 365/3,577 IT and 325/2,978 ZL words. The units may still be dependent across sheets. Requiring both heights within tolerance leaves 17 pairs on 11 sheets in five gatherings, below both numerical minima for leaves and sheets. Six sheets then have two leaves. No score on either set.

[Per-sheet reconstruction](../tools/blue_denominator.py) prints the five columns above per sheet. Of 25 sheets, q1-1, q1-2, q2-2, q4-4, q5-3 and q8-1 lack a text pair. Height exceptions would eliminate all pairs on q1-4, q2-1, q2-3, q2-4, q3-2, q6-2, q7-3 and q7-4.

### What vocabulary coverage can the geometry certify?

The [independent audit](../tools/blue_support_audit.py) reconstructed denominators and varied only invented labels. No protected text projection. Earlier E2412–13 reports use other populations and denominators. Exact word coverage on a held sheet cannot exceed coverage of the corresponding first/last/width shape. Both can range from zero to all 3,577 IT and 2,978 ZL tokens given only these counts. One different uniform word per sheet with different edges gives zero for both. Changing just the middle within a single shape permits complete shape coverage with zero word coverage. A universal word gives both complete coverage.

Only q1 lacks another text-bearing sheet in its gathering. Up to 3,393 IT and 2,835 ZL positions could be covered **only** by a different sheet in the same gathering. Giving every gathering its own uniform word and shape attains these ceilings. The minimum is zero. On the 17 unflagged pairs the ceilings are 2,339/2,508 and 1,983/2,113. The missing observation is the aggregate fraction of held tokens with a fit-side match, compared with a match outside the entire gathering, separately for exact word and shape. Obtaining that requires registered scope. No such read here.

## Could the proposed code recover a strong invented link?

[Fixed rules](../experiments/BLUE_SYNTHETIC.md) at 071196b3b5, [generator](../tools/blue_sim.py), [sheet-held kernel](../tools/blue_kernel.py) and [separate linear audit](../tools/blue_linear_check.py) at c11fdcca69. Every usable slot on the **28 text-only layouts** received an invented form. Each synthetic face has one random binary state. In 34% of positions, a two-word code carries a noisy copy of that state while keeping the same edge shape. All arms have the same generating laws for words. Only the planted outcome follows the signed state difference. The other outcomes use independent noise, hand and gathering effects, or a function of text amount correlated with shape. These are limited alternatives.

A hit needs at least 10% lower equal-sheet squared error, retaining positive gain on every fully refitted sheet deletion and under gathering holdout. The gate requires 32 joint hits on the plant and at most two per rival. Percentages in the last columns are means of the 40 individual relative reductions. The two readings share synthetic outcomes.

| Invented mechanism | IT hits | ZL hits | Joint /40 | Joint 95% Wilson | IT gain | ZL gain |
|---|---:|---:|---:|---:|---:|---:|
| Planted |40|40|40|91.2–100%|70.17%|53.71%|
| Noise |1|1|0|0–8.8%|−2.13%|−1.53%|
| Style |1|0|0|0–8.8%|−7.92%|−9.17%|
| Geometry |0|0|0|0–8.8%|−6.48%|−5.50%|

A single hit has Wilson range 0.4–12.9%. These are simulation intervals under the stated laws only. Direction successes out of 1,120 leaf predictions per view, baseline → full, were IT 542 → 816 and ZL 553 → 804 on plant, 568 → 550 and 563 → 557 on noise, 851 → 841 and 860 → 840 on style, and 922 → 919 and 906 → 910 on geometry. No ties in these draws. The deterministic sign fixture initially made ordinal a cue to sign, then exposed numerical residues up to 1.11 × 10⁻¹⁶ for theoretical zero scores with constant metadata. Before simulations the fixture isolated the cue and the direction diagnostic counted magnitudes ≤10⁻¹² as ties. No change to squared errors. Reversals, held-only words, changes to held outcomes, and zero baseline checks passed.

All 160 case receipts preserve signed synthetic outcomes, predictions, losses, deletions and decisions. A separate primal weighted solver agreed within 10⁻¹⁰ on every fit of the first case per mechanism and view. Independent arithmetic recomputed decisions for all cases. The four local batches took 29–31 seconds each. This passes the invented benchmark. A two-word code with such high prevalence may be far easier than a natural association. No real-data power claim, evidence for semantics, automatic rating change or alternate color.

### Reproduce without any source access

Run from the repository root. The summary and denominator commands below use saved structural counts and invented receipts. The RGB check creates all pixels in memory. The simulation subcommands plant, noise, style and geometry refuse to replace saved cases.

```
python -I -B -S tools/blue_denominator.py
python -I -B -S tools/blue_support_audit.py
python -I -B tools/blue_rgb.py
python -I -B tools/blue_sim.py check
python -I -B tools/blue_sim.py summary
```
