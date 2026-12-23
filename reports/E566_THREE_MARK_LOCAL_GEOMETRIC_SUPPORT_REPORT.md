# E566 — Only1603passes both fixed local context-location checks

P1/P2 both fail as universal all-three predictions. For1601and1602, the annotation→Yale neighborhoods have only two quadrants; their optical→Yale neighborhoods have only3and5checks, below8. These are coverage failures, not demonstrated coordinate errors. All observed local residuals remain small, but sparse or one-sided evidence does not satisfy the fixed support rule. No radius, count, quadrant or residual gate was changed.

Only1603passes both maps. Its annotation neighborhood has53checks/four quadrants, p95=0.278274/max=0.357540originalYalepixels; its optical neighborhood has15/four quadrants, p95=2.222790/max=2.563963. This supports locating a context, not calibrated uncertainty or pixelwise connector alignment. The prior E552 low margin at1603remains failed; the new result does not regrade it.

| Mark | Map | Checks | Quadrants | p95 Yale pixels | Maximum | Decision |
|---|---|---:|---:|---:|---:|---|
| 1601 | annotation_to_primary | 21 | 2 | 0.245749 | 0.254782 | REFUSE |
| 1601 | optical_to_primary | 3 | 2 | 1.274729 | 1.275989 | REFUSE |
| 1602 | annotation_to_primary | 9 | 2 | 0.117774 | 0.122351 | REFUSE |
| 1602 | optical_to_primary | 5 | 4 | 1.995579 | 2.076572 | REFUSE |
| 1603 | annotation_to_primary | 53 | 4 | 0.278274 | 0.35754 | PASS |
| 1603 | optical_to_primary | 15 | 4 | 2.22279 | 2.563963 | PASS |

The original three conditional H−y boxes were fixed before local selection; coordinate author intent and ink ownership remain unresolved. Centers use pixel-center conventions. Every odd-grid geometric-check target point within inclusive250Yalepixels is retained, with no residual trimming. Original maps were composed without fitting a new transformation. No new image/source/manual view occurred; failures were not dropped to claim an all-three pass.

Eight source-free fixtures pass. Outputs were frozen before independent scalar inversion/composition/selection/quadrant/residual/sorted-quantile checks across all six neighborhoods/106selected rows, within1e-8. Original feature arrays and matrices are shared inputs, not independent feature detection. Both physical disk guards are clean, seconds only. No protected corpus or language/meaning claim.

## Plain-language explanation

**Question.** Is the picture alignment supported close to each of our three already selected marks?

**Approach.** We checked a fixed-size neighborhood around each mark, requiring enough matching details on several sides and small location errors. We kept every check point.

**Findings.** Only1603has enough well-distributed checks in both links of the image chain. The other two lack enough balanced local evidence, even though their measured errors are small.

**Limitations.** Passing lets us locate a surrounding image patch. It does not certify individual-pixel comparisons or prove whether an apparent gap is a physical separation.

**Next step.** Separately freeze a limited optical-context view for1603only, retaining1601/1602failures. Keep raw16-bit pixels, display conversions and any rotated display separate. Compare appearance cautiously, without moving boxes, choosing a new mark or rewriting the earlier failed connector test.
