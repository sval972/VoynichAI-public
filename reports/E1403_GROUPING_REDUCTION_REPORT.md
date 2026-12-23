# E1403 — Currier A/B predicts how much grouping shortens a word

4 November 2026. Cycle 66 block 3. Freeze `7bbd53ba91`.
COHORT_GAIN. Independent AUDIT_PASS.

## Plain-language account

Counting glyph combinations as single units shortens some words more
than others. We asked whether Currier A/B helps predict how many units
grouping saves for a word of a given literal length and line position.
For each test group we trained three forecasts on other folios, using
its own cohort, both cohorts together, or only the opposite cohort.

The matching-cohort forecast beat both alternatives in both
transcriptions. The benefit over pooling came mainly from Currier A.
This helps explain why grouped line lengths could be easier to predict
from Currier A/B in E1402, though this word-level test does not quantify
how much of that line-level gain it accounts for. The difference could
reflect which spellings recur in each cohort. The next test should
evaluate the fixed forecasts on spellings absent from all fitting
folios.

## Evidence

Positive differences favor the matching cohort. Values are equal-group
mean bits per scored word with paired group resampling ranges.

| Witness | Scored words | Matching minus pooled | Matching minus opposite |
|---|---:|---:|---:|
| ZL | 5,206 | +.064537 [.023903, .107119] | +.230753 [.157457, .307688] |
| IT | 12,889 | +.079471 [.041850, .116267] | +.226466 [.168076, .284917] |

Both witnesses passed all support and decision gates. The pooled
comparison gains for A were +.098090 ZL and +.124912 IT. For B they
were +.010851 and +.005631. Word-weighted matching-minus-pooled
gains were +.017910 ZL and +.014883 IT. This weighting difference
matters because the registered endpoint gives each physical group
equal weight. Descriptively, the mean reductions by A and B were
.732 and .507 in ZL and .726 and .480 in IT. Those averages are
unadjusted for length and position.

All 2,257 line identities and exclusion reasons were retained. The
scored lines met the same grouped eligibility and label rules as
E1402. One-character words were excluded from the score because
their reduction is fixed at zero. The forecasts supply exact literal
length and one of five position categories. Positive gain constrains
the shared categorical law tested here. Repeated vocabulary,
differences in spelling, other line-position distinctions and cohort
confounding remain possible. The witnesses transcribe the same
manuscript. This is an audited training result and does not meet the
intermediate-breakthrough standard or establish a historical glyph.

## Verification and access

Source-free checks exercised alignment, overlap of position categories,
normalization, allowable reductions and separation of fitting folds.
Producer counts excluded the query fold directly. The auditor
subtracted query-fold counts and calculated exact ratios before
taking logarithms. The independent paths agreed on word scores,
group summaries and the outcome. Four sealed TRAIN archive passes
are closed. The receipts contain source and output hashes.
