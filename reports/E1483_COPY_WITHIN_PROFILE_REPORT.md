# E1483 — Copying inside a shared spelling profile fails the joint test

5 November 2026, cycle 81 block 5. Freeze `bc01c55682`.
UNRESOLVED, independent AUDIT_PASS.

## Plain-language account

We asked whether directly copying or changing one word helps once a
spelling profile is already shared across the line. Each rival used
the same profiles and gave an individual word the same probability.
PROFILE generated words independently within the chosen profile.
COPY could repeat one word elsewhere in the line. EDIT could repeat
it or try changing one sign, using the previously fixed rule.

Copying helped prediction overall, but editing added very little
beyond copying. Neither established the required improvement on
unfamiliar words. The generated lines still had too few pairs that
differed in one sign. The combined editing model therefore failed
both parts of its registered test. This closes this particular
uniform-substitution version; it does not exclude every copying
or editing mechanism.

The stronger result from this cycle remains the shared spelling
profile's advantage over the earlier sparse pair. That advantage
survived a length control and transported to the exact reused
validation scope. The current models still fail generation checks.
No language, reading, historical copying event or intermediate
breakthrough is established. The next selection should test a
different source of dependence, such as ordered word junctions,
rather than tuning this failed editing rule.

## Frozen prediction results

Equal-physical-group bits per literal word, with paired 95%
descriptive resampling ranges. The primary criterion required
EDIT to beat both other laws by more than .01 bits with positive
lower endpoints in ALL and NOVEL in both witnesses.

| Contrast | ZL EVA | IT EVA |
| --- | ---: | ---: |
| EDIT−PROFILE, ALL | +.015074 [+.001972, +.028994] | +.010162 [+.001696, +.019208] |
| EDIT−COPY, ALL | +.001171 [+.000233, +.002281] | +.000792 [+.000192, +.001429] |
| COPY−PROFILE, ALL | +.013903 [+.001209, +.027604] | +.009370 [+.001212, +.018288] |
| EDIT−PROFILE, NOVEL | +.002917 [−.014285, +.025239] | −.001314 [−.017480, +.019607] |
| EDIT−COPY, NOVEL | +.001754 [−.000480, +.004599] | −.000332 [−.001638, +.001145] |
| COPY−PROFILE, NOVEL | +.001163 [−.015846, +.022689] | −.000982 [−.016655, +.019538] |

Both overall EDIT−PROFILE means exceed .01. Its increment over
COPY is below the margin, and all NOVEL intervals cross zero.
Most of its overall point gain is also available from literal
copying. These contrasts concern predictive laws, not a causal
allocation of actual manuscript words to production events.

## Generation constraints

Rates per 1,000 original within-tail pairs, averaged equally
over physical groups. Each generated value is the mean of 39
complete cohorts; brackets give their min/max envelope.

| Witness / law | Literal repeats | One-sign variants |
| --- | ---: | ---: |
| ZL observed | 9.276 | 19.655 |
| ZL PROFILE | 6.963 [3.768, 10.641] | 10.728 [6.951, 18.125] |
| ZL COPY | 12.613 [5.920, 22.088] | 10.624 [6.754, 18.303] |
| ZL EDIT | 12.699 [6.248, 21.809] | 10.850 [6.754, 18.448] |
| IT observed | 9.843 | 17.847 |
| IT PROFILE | 6.043 [4.370, 10.507] | 11.396 [7.594, 15.234] |
| IT COPY | 11.033 [7.907, 17.509] | 11.288 [7.608, 14.993] |
| IT EDIT | 11.332 [8.186, 17.023] | 11.610 [7.898, 14.954] |

No law passes the joint generation criterion. Every one-sign
variant envelope is below its observed value. EDIT's ZL repeat
mean also misses the allowed two-event distance. The fitted EDIT
identity weight is zero in all ten folds; its accepted-or-rejected
substitution component can itself retain the original word.
That boundary solution does not turn the failed variant check
into support for productive editing.

## Verification, exposure and closure

The support gates passed for both views before either fit.
ZL retains 682 lines, 5,000 words and 1,300 unfamiliar words in
43 groups; IT retains 1,575 lines, 12,676 words and 2,557 unfamiliar
words in 45 groups. Query annotations are absent. The actual first
word is hidden, tail counts are supplied, and word lengths are
predicted. NOVEL means absent from other-fold fitting tails and is
classified after scoring. The witnesses are related representations
of extensively reused TRAIN material.

Before source access, owned qualification checked normalization,
all word marginals, prefix integration, the zero-copy limit and
the equal-profile reduction to E1479. The complete owned producer
and auditor fit/generation pipelines agreed. Native production
took 28.20 seconds; audit took 33.81 seconds. All twenty mixture
fits passed their directional optimum certificate. Every first-tail
contrast is zero. All 234 cohort hashes and integer group counts
reproduce; stored rates were recomputed from those counts.

The six exact derived TRAIN passes and ten completed-fold progress
records per phase are closed. Original inputs and failed earlier
versions remain unchanged. No protected, raw, image or external
source was opened. Owned-output comparisons are not extra source
passes. No native phase or historical verifier was rerun.

[Protocol](../experiments/E1483_COPY_WITHIN_PROFILE_PROTOCOL.md) ·
Closure
