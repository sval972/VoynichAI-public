# E1372 — Shared edit families produce too much repetition

4 November 2026, cycle 60 block 2. All three joint generation criteria missed. Independent audit passed.

## Plain-language account

The shared substitution-family model scored the observed lines better than either independent word draws or a shared exact spelling. We asked whether it could also produce the right amount of repetition. Each model received the original number of tail slots and the same positions for unknown words. It generated every known spelling.

The shared edit model produced too many identical pairs and too much concentration of one-substitution pairs on individual lines. Sharing a single exact spelling produced more literal repeats and too few one-substitution relatives. Independent draws produced too few repeats. None of the three models reproduced both targets.

Next test whether changing the strength of the fixed edit family could match the observed rates of exact and one-substitution pairs at the same time. The expected rates can be computed for all strengths without fitting or searching a new model.

## Frozen results

Equal-group rates per 1,000 unordered tail-slot pairs. Generated values are medians of 39 cohorts. Concentration is the observed within-line substitution rate minus the expected rate from the group pool at the same length opportunities.

| Corpus or law | ZL concentration | ZL literal repeats | IT concentration | IT literal repeats |
|---|---:|---:|---:|---:|
| Voynich projected | 1.905 | 8.783 | 2.997 | 9.609 |
| Shared edit family | 6.825 | 18.135 | 9.899 | 21.672 |
| Shared exact spelling | −1.076 | 33.457 | −2.220 | 40.743 |
| Independent redraw | .026 | 2.075 | −.019 | 2.589 |

The EDIT lower bounds are 4.752 and 8.052 for concentration and 14.608 and 17.803 for repeats, above the respective manuscript values. The saved results retain every cohort range and the per-component flags. Raw substitution rates under EDIT are closer than those of the other two laws, while EDIT's group-pool expectations are lower than the manuscript's in both views. A closer raw rate therefore does not establish calibrated concentration.

## Eligibility, verification and limits

The result-only eligibility check independently replayed the original group ranges and verified that the projected score advantage survives the recorded numerical tolerance. E1371's original tie-count audit failure remains in place. No original pass was reopened. For this study the two implementations rebuilt the frozen off-fold kernels, reproduced 390 draw hashes and verified 264,069 generated projected lines. Production took 21.06 seconds and audit 53.71 seconds. All six registered passes are closed under freeze `010d58c99e`.

The comparison supplies tail lengths and known-slot positions and hides literal spellings outside the fitting vocabulary. It tests a finite generator on related TRAIN transcriptions. It does not establish a complete model of manuscript production, any language or a reading. The result falls below the intermediate-breakthrough standard.
