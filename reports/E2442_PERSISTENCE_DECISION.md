# E2442 | A positive expected signal was too hard to detect

22 December 2026 · Exploratory development · **Stop before manuscript spacing measurement.** The procedure detected the prescribed persistence in both editions in just 13 of 40 paired invented books. It needed 32. Retire this predictor. No evidence against actual persistence follows.

[Plan and expectation](space_budget/B.md) · Layout · Calibration with all failures · [Independent checks](../tools/sp_audit_b.py)

## Which rows?

On freshly guarded development metadata, quality removed 466/1,035 rows IT/ZL. Missing matching metadata removed 148/121 more, length 251/210 and broken or short runs 682/1,002. The 1,431/611 participating rows (892/396 TRAIN and 539/215 released VAL) have 54,813/22,856 internal positions after trimming. In order of one through four uses, row frequencies are 634/322/178/297 and 368/132/60/51. All 750/254 windows, 40/30 sheets, 13/12 gatherings and 311/134 maximum disjoint sets match expectations. Per-run earliest blocks attain the sum of floors of run length divided by four, the separate upper bounds. Outside gathering 20, 512/182 windows remain.

On 592 common row addresses, 552 lengths and 453 complete trimmed strings match, giving 16,619 directly corresponding internal positions by literal agreement. For the 248 common windows the corresponding numbers are 590, 550, 452 and 16,568. Only 92 whole windows have identical cores on all four rows. This verifies positions under an editorial rule only. The count file gives each omitted gathering's rows and positions. No earlier order votes or actual spacing outcomes entered.

## Simulations

Each book used one sequence per row, whole-gathering training exclusion and shared permutations of all internal positions within each run. The two views share random streams by index, with consumption depending on layout. Calls out of 40, with 95% Wilson intervals conditional on this design.

| Mechanism | IT | ZL | Both |
|---|---:|---:|---:|
| Independent .22 | 2 (.014–.165) | 0 (0–.088) | 0 (0–.088) |
| Persistent .07/.37 | 26 (.495–.779) | 18 (.307–.602) | 13 (.201–.480) |
| Linear .10 to .34 | 10 (.142–.402) | 14 (.221–.505) | 2 (.014–.165) |

The corrected planted expectations .003427 and .003417 were independently verified by propagating Markov innovations. Simulated means were .003323 and .002677. Both raw means were positive in every planted book. The size, omission and shuffle requirements failed in 0/2/14 IT and 5/12/21 ZL books, with overlapping failures. Both-edition failure counts were 5/13/27. The independent audit regenerated all trials, checked training and held losses, predictions, every deletion and all 9,360 perturbed values. No manuscript label release, refit without gathering 20 or other real sensitivities are authorized after this failure.

The correction removes a linear trend in expectation under equal noise. Unequal independent variances contribute (inner sum − outer sum)/15, so .003 more variance on each interior row can alone equal the threshold. For mean residuals (0,d,d,0), the effect is 7d²/15. Alternation (0,d,0,d) gives −.8d². Even an affine trend changes under internal swaps. The drift checks show why the positive direction alone would not establish behavioral persistence.
