# E1496 — Full word-combination rules cause the unfamiliar-word cost beyond alphabet

5 November2026, cycle85block1. **STRUCTURE_NOVEL_COST, AUDIT_PASS.**
Frozenb193c1423ea25c5a7e27ab43032d812610f85a5c before native access.

## Plain-language explanation

The full grammar restricts both characters and their combinations. We asked
whether its unfamiliar-word loss was merely a consequence of its character set.
An alphabet-only control permits any nonempty string over the same nineteen
literal characters. It uses the same baseline, latent prior and escape estimator
as the full grammar; all uncovered words retain positive probability.

The alphabet-only model forecasts almost the same as the original baseline.
The full grammar's extra combination rules improve overall scores but worsen
unfamiliar-word scores relative to that control: .0920ZL/.1259ITbits per word
lost, with wholly adverse ranges. The primary structural-cost criterion passes.
This attributes the tradeoff to this complete word-structure restriction beyond
the literal alphabet restriction, under the frozen fitting construction.

All three generators still fail. This is a conditional model distinction, not
a discovery of the manuscript's real alphabet, language or meanings. A rendered,
externally manuscript-fitted rule source and adaptively reused related TRAIN
witnesses remain. No certified intermediate breakthrough or family-wide grammar
rejection. The result does not authorize escape-strength or rule tuning.

Next test whether the fixed unfamiliar-word loss remains on exact local word
agreements across transcriptions. This can separate an agreement-robust model
failure from a discrepancy concentrated in disputed readings, without new fit
or image/source access. Shared transcription errors would still remain.

## Primary and secondary scores

Equal physical-group bits per original tail word,2,000paired fixed-score group
resamples. FULL−ALPHA is the primary NOVEL contrast; signs below retain the
stored ALPHA−FULL orientation for easy direct comparison.

| View / stratum | ALPHA−FULL | ALPHA−BASE | FULL−BASE |
| --- | ---: | ---: | ---: |
| ZL ALL | −.073409 [−.094501,−.050285] | −.000045 [−.000122,.000019] | .073365 [.050224,.094453] |
| IT ALL | −.039604 [−.050985,−.028278] | −.000031 [−.000093,.000011] | .039574 [.028272,.050956] |
| ZL NOVEL | .092029 [.034375,.154311] | −.000376 [−.000842,−.000049] | −.092405 [−.154591,−.034452] |
| IT NOVEL | .125905 [.090698,.160178] | −.000095 [−.000233,.000027] | −.126000 [−.160396,−.090730] |

ALPHA−FULL has12/43ZL and5/45IT negative NOVEL groups,38/43 and37/45 negative
ALL groups. No universal pointwise advantage. Full-versus-base point means
exactly reproduce E1495; new descriptive ranges do not replace its original
seed. Alphabet-only effects are very small, not evidence of general equivalence.
All2,257lines/17,676tail words/3,857novel words remain.

## Generation and numerical verification

| View / law | Repeats | One-sign variants | FULL-grammar acceptance |
| --- | ---: | ---: | ---: |
| ZL observed | 9.276 | 19.655 | 959.652 |
| ZL BASE | 6.157 | 10.482 | 865.887 |
| ZL FULL | 7.785 | 13.387 | 960.319 |
| ZL ALPHA | 6.132 | 10.945 | 867.589 |
| IT observed | 9.843 | 17.847 | 950.875 |
| IT BASE | 5.992 | 10.834 | 882.566 |
| IT FULL | 6.817 | 12.584 | 946.370 |
| IT ALPHA | 5.936 | 11.031 | 882.254 |

Rates per1,000pairs for first two columns, per1,000words for acceptance, equal
groups. Every law fails the joint envelope/2/2/10margin criterion;234complete
cohort hashes remain. Matching character support does not generate the observed
word combinations. Finite cohort differences alone do not imply different
expected statistics where an escape coefficient returns the baseline.

The infinite alphabet language is normalized by finite-state absorption.
Independent LU/SVD solves agree under the original strict1e−10 full-result
check, maximum1.87e−12 in word scores. Positive expected-duration supersolutions
give certified inverse-norm bounds with conservative residual roundoff allowances;
the tests include a full-size rare-stop case. All finite/source subset and
probability/stopping checks pass. No solver or threshold rescue after access.

Producer60.44s/auditor77.14s, localCPU with one BLAS thread. Archives under2.5MB
uncompressed. Six new TRAIN and two owned DFA reads consumed/closed. No new
protected, source/cached body, raw/image or old native phase. No model refit
from protected outcomes, publication/contact/cloud or source exception expansion.
