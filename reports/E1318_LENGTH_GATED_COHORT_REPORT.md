# E1318 — Currier grouping predicts spelling better than length-based grouping

4 November 2026. Cycle 49 block 3. Freeze `86b524eecb`.
Outcome `ANNOTATION_ADVANTAGE_OVER_LENGTH_PARTITION`. Independent
`AUDIT_PASS`.

## Plain-language account

We asked whether word lengths alone can tell us which leaves
should share a spelling profile. For each leaf we used the
lengths to select the more likely of the two fitted profiles,
then grouped leaves with the same selection. The spelling
model considered both profiles within each group. We compared
that rule with grouping by the recorded Currier annotation
and with sharing one profile across the entire batch.

The length-based grouping helped compared with the single
batch profile. The annotation grouping still gained about
.260 bits per word over it in ZL and .203 in IT, with positive
uncertainty bounds in both. The length-based rule agreed with
22 of 39 known annotations in ZL and 25 of 42 in IT.
This rules out the tested length partition as a substitute
for the annotation partition at the preset margin.

These are reused training records, and the component profiles
were originally fitted using Currier annotations. The comparison
leaves other ways of using length and the historical source of
the distinction open. It meets no intermediate-breakthrough
standard. Next test whether seeing the spelling of one fixed
line per leaf helps predict its remaining lines without the
target annotation. Keep the calibration line out of the score.

## Frozen evidence

| Contrast, bits per noninitial word | ZL mean [95% range] | IT mean [95% range] |
| --- | ---: | ---: |
| ANNOTATED minus LENGTH | +.26004 [+.10595, +.40886] | +.20333 [+.06798, +.33510] |
| LENGTH minus COMMON | +.05561 [+.00090, +.12311] | +.10146 [+.00950, +.16691] |
| ANNOTATED minus COMMON | +.31566 [+.13556, +.46558] | +.30479 [+.12386, +.43621] |
| LEAF minus LENGTH | +.26822 [+.12015, +.41239] | +.22149 [+.09952, +.34616] |

All 682 ZL and 1,575 IT lines and 43/45 groups remained.
The length rule divided all five folds in both views. It
assigned 10/12 groups to bin A and 33/33 to bin B. Group
resampling was paired across laws within the original folds.
The observed length vectors define the candidate partition
and the conditioning event. The likelihoods score spelling
conditional on those lengths.

Seventeen checks and both preflights passed. Producer 12.96
seconds and auditor 12.20 seconds. The output digests agree.
Two archived TRAIN file passes closed. See [the protocol](../experiments/E1318_LENGTH_GATED_COHORT_PROTOCOL.md)
and the exposure and closure record.
