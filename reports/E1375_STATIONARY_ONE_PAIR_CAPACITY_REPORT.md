# E1375 — One pair has enough capacity if the pairing rate can vary

4 November 2026, cycle 60 block 5. Independent audit passed.

## Plain-language account

The previous one-pair models predicted close to the observed number of literal repeats but too few one-substitution pairs. We asked whether this shortfall is unavoidable when a line can have at most one linked pair. We calculated the full range of repeat and substitution rates possible without changing any individual word's probability.

The original pairing schedule has enough capacity for the ZL point estimates at the preset tolerance. It falls just short in IT, where even the best permitted substitution rule misses one of the two rates by more than two events per 1,000 pairs. When the pairing probability can vary within the one-pair limit, both observed point targets lie inside the attainable region. This establishes capacity. It leaves open whether a prospectively specified rule can use that capacity and predict the lines.

The next cycle will look beyond the projected word inventory. It will screen a family model that assigns probabilities to literal spellings absent from fitting, so unfamiliar words become an explicit prediction.

## Frozen comparison

Equal-group rates use the original known-slot positions and all original tail pairs as denominator. The discrepancy is the smallest achievable maximum absolute error across the repeat and substitution rates, in events per 1,000.

| Quantity | ZL | IT |
|---|---:|---:|
| Minimum discrepancy with original pairing schedule | 1.360 | 2.214 |
| Minimum discrepancy with flexible at-most-one pairing | 0 | 0 |
| Observed minus fixed expected combined rate | +2.720 | +4.428 |
| 95% resampling range for the combined shortfall | [−1.931, 7.473] | [.769, 8.240] |

With the original schedule, every selected pair is either equal or one substitution apart, so changing the kernel reallocates the same combined probability. The IT point shortfall exceeds four events per 1,000, enough to force at least one coordinate outside the two-event tolerance. The resampling range leaves uncertainty about that point exclusion across groups.

## Verification and limits

The producer computed the maximum transferable substitution mass on each fold's vocabulary graph. The auditor rebuilt those graphs independently and verified an integer flow and an equal-capacity cut for every fold. A separate directional-bound calculation verified the attainable regions. All ten fold certificates and eight registered passes are preserved under freeze `4f32e6c197`. The first source-free preflight failed because SciPy was unavailable. The final implementation removed that dependency before freezing or opening the study inputs.

The flexibility is mathematical. It supplies neither a predictive pairing probability nor a historical kernel. The projected slot counts and masks remain supplied, the related TRAIN transcriptions remain reused, and no coupling was selected. The result falls below the intermediate-breakthrough standard.
