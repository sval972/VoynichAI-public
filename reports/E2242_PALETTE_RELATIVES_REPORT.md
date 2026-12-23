# E2242 | The spelling shortage survives a broader definition of one edit

## In plain language

We asked whether a known shortage of similar spellings was an artifact of counting only words differing in one typed letter. A previously documented convention treats some groups of letters as a unit. We counted distinct words in the same record that can be related by inserting, removing or replacing one such unit. Each transcription supplied its own fixed unit list. We applied the same list to its manuscript words and to all 19 saved generations from each of three models.

The manuscript had about 58–59 related pairs per 1,000 possible pairs after giving each physical group equal weight. The model that chooses a word category before choosing whether to invent, edit or recall a spelling produced about 32–34. The deficit survives in all four combinations of the two fitted and observed readings. The lowest endpoint of the four descriptive ranges is 14.99 per thousand, above the prespecified practical margin of five. Five to eight of the 43 individual groups go in the opposite direction, depending on the comparison.

This rules out a shortage confined to the original *measurement convention* for these fixed generated texts. The two measures overlap. A separate analysis is needed to determine how much of the broader shortage comes from additional pairs. These results concern extensively reused training pages. They give no independent evidence of copying, word meanings or the physical units of the script. No intermediate breakthrough is established.

## Evidence

Rates below are per 1,000 original within-record occurrence pairs, averaged equally across the 43 physical groups. Exact copies are excluded from the numerator. The four combinations are related. The group ranges condition on the fitted models and saved cohorts and omit fitting, simulation and campaign-selection uncertainty.

| Fit / reading | Model | Observed | Generated | Shortfall | Group range | Deletion range | Negative groups |
|---|---|---:|---:|---:|---|---|---:|
| IT / IT | POOL_BASE | 59.16 | 35.21 | 23.94 | 13.21 to 35.46 | 20.42 to 25.30 | 7 |
| IT / IT | PROFILE_FRESH | 59.16 | 31.99 | 27.17 | 17.63 to 38.17 | 24.27 to 28.91 | 4 |
| IT / IT | POST_EVENT_IDENTITY | 59.16 | 34.03 | 25.13 | 15.06 to 36.85 | 21.97 to 26.98 | 8 |
| IT / ZL | POOL_BASE | 58.11 | 35.79 | 22.32 | 12.81 to 32.56 | 19.18 to 23.59 | 7 |
| IT / ZL | PROFILE_FRESH | 58.11 | 30.21 | 27.90 | 18.71 to 38.46 | 24.31 to 28.94 | 7 |
| IT / ZL | POST_EVENT_IDENTITY | 58.11 | 31.85 | 26.26 | 17.16 to 37.41 | 22.54 to 27.82 | 7 |
| ZL / IT | POOL_BASE | 59.16 | 35.14 | 24.01 | 13.02 to 35.59 | 20.74 to 25.53 | 6 |
| ZL / IT | PROFILE_FRESH | 59.16 | 30.21 | 28.95 | 19.27 to 40.17 | 25.71 to 30.42 | 5 |
| ZL / IT | POST_EVENT_IDENTITY | 59.16 | 32.92 | 26.24 | 15.89 to 38.43 | 22.69 to 28.43 | 5 |
| ZL / ZL | POOL_BASE | 58.11 | 34.53 | 23.58 | 13.99 to 33.91 | 20.04 to 24.69 | 7 |
| ZL / ZL | PROFILE_FRESH | 58.11 | 30.75 | 27.36 | 17.66 to 37.85 | 24.08 to 29.10 | 7 |
| ZL / ZL | POST_EVENT_IDENTITY | 58.11 | 34.11 | 24.00 | 14.99 to 33.38 | 21.06 to 25.82 | 7 |

Each primary comparison passed the same support and positive-deficit rules. The ZL reading has 896 broad and 283 typed pairs among 18,108 opportunities. IT has 938 and 295 among 18,494. These pooled counts and the equal-group rates answer different summaries of the same 679 locations. All 2,257 source records, omissions and uncertainty were preserved. Neither transcription is an independent sample. The pairwise rule allows differing choices of segmentation from pair to pair.

## Verification and source closure

Freeze 89a9b15c914551692496dc146003ba6f3c4e69d1. Producer, auditor and output reconstruction took 74.4, 68.1 and 67.5 seconds. All 9,804 group/model/cohort rows and 1,138,974 previously generated words were recounted. Typed counts, widths, identities and copied contents reproduced. The largest producer/auditor difference was below 1.4e-17. The three original sources were each admitted once by the producer and once by the auditor. Split/fold metadata had six decodes. Verification used new aliases for generation and definition data. Report production also read the newly verified main output to export count rows and summarize endpoints. No protected source was admitted. All unused recovery passes are retired.

The full local table is results/E2242/group_cohort_counts.tsv.gz (9,804 rows, SHA256 ee813c272e86961fd704140d8509a04c7d735791b13ff8e14c9d52e546dad775). The integer ledger retains each original denominator and zero, both nested numerators, each model and each saved cohort. The larger new archive preserves original frames and masks. See data/metadata/E2242_numeric_summary.json and E2242_closure.json.

The next question is whether the newly admitted pairs themselves are underproduced, allowing the least favorable complete fit/reading choice for each group. This can be tested from the new count table alone under a fresh frozen scope.
