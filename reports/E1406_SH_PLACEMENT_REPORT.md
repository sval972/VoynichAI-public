# E1406 — The observed h difference is mainly linked to c

4 November 2026. Cycle 67 block 1. Freeze `dfe3fffd96`.
UNRESOLVED. Independent AUDIT_PASS.

## Plain-language account

Every `h` in an eligible word belongs either to a group that contains
`c` or to `sh` under the fixed grouping rule. We verified the split
for all 18,095 words from the shortening study. Currier A had more
`h` than B in both transcriptions. Nearly all of that difference
tracked the number of `c` characters. The average difference in
`sh` was small and pointed in opposite directions.

We also tested whether knowing Currier A/B improves predictions of
`sh` after word length, line position, and the numbers of `c` and
`s` are supplied. The separate forecasts did not consistently beat
pooling. The remaining question is whether giving the original
shortening forecast the `c` count also removes its advantage from
knowing Currier A/B. The count split alone cannot settle that.

## Evidence

Equal-group observed A minus B differences per word, unadjusted for
word length and position:

| Witness | Literal h | Obligatory c-linked h | Optional sh |
|---|---:|---:|---:|
| ZL | +.171396 | +.173602 | −.002207 |
| IT | +.202086 | +.192374 | +.009712 |

The c-linked term accounted for 101.3% of the ZL mean difference,
with a small opposing sh term, and 95.2% of the IT difference.

The forecast scored all opportunities where the supplied counts
allowed a positive `sh` count. All support gates passed. Values are
equal-group bits per opportunity with paired resampling ranges.

| Witness | Opportunities | Positive sh count | Matching minus pooled | Matching minus opposite |
|---|---:|---:|---:|---:|
| ZL | 991 | 738 | +.044010 [−.052643, .160584] | +.224534 [.059214, .447277] |
| IT | 2,383 | 1,732 | −.020770 [−.138001, .076677] | +.076798 [−.105208, .257137] |

Neither the gain criterion nor the small-gap criterion passed.
Word-weighted gains versus pooling were +.003647 ZL and +.003535 IT,
reported descriptively. The interval widths leave room for
cohort effects. Other letters, word composition and annotations
may matter. This is a result about an operational parser on reused
training folios and falls short of an intermediate breakthrough.

## Verification

The producer counted grouped tokens. The auditor independently
counted literal substrings. They verified the word identity and
the earlier h totals, fit through direct and subtractive fold
counts, and agreed on line-level scores and summaries. The ledger
preserves all 2,257 line identities. All six registered TRAIN
archive passes are closed.
