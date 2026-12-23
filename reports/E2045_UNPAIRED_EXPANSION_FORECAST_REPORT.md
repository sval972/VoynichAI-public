_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E2045 — Written relatives help predict documented expansion fragments

## In plain language

We gave three methods the recorded location of an abbreviation
and asked them to predict the two characters restored there.
One method used ordinary written character-pair frequencies at
the same position and word width. The others also learned from
unpaired written words that differ at a matching site. The latter
methods assigned higher probability to the documented answer,
including when the short spelling was absent from the training
pages. Most exact guesses were still wrong. Next remove the supplied
location and score where the change belongs as well as its output.

## Frozen findings

The paired edition supplies 9,231 exact one-to-two cases on 123
page events. These include all 6,105 edge cases from E2039.
The absent-type subset has 1,507 cases on all 123 pages. Six
answers contain a character outside their fitted alphabet, all
in the full cohort. They retain the common OTHER category.
The primary comparison has 8,419 responsive cases in all 123
groups. All six comparison gates pass.

| Cohort | Cases | Adjusted minus frequency | Raw minus frequency | Adjusted minus raw |
|---|---:|---:|---:|---:|
| All marked cases | 9,231 | +0.420 [+0.398, +0.442] | +0.494 [+0.477, +0.513] | −0.074 [−0.084, −0.064] |
| Absent written types | 1,507 | +0.633 [+0.586, +0.681] | +0.619 [+0.570, +0.666] | +0.014 [−0.003, +0.031] |

Effects are equal-page bits per case with fixed group intervals.
The primary result is **ADJUSTED_SIGNAL**. The all-case
adjusted gain remains +.417 to +.422 under every page deletion.
Raw gains more on this cohort under the registered loss. The
direct adjusted/raw comparison is open for absent written types.

| Cohort | Model | Exact top guess | Wrong top guess | Abstained |
|---|---|---:|---:|---:|
| All cases | BASE | 888 | 6,635 | 1,708 |
| All cases | RAW | 1,304 | 7,128 | 799 |
| All cases | ADJUSTED | 1,333 | 7,194 | 704 |
| Absent types | BASE | 128 | 1,319 | 60 |
| Absent types | RAW | 256 | 1,196 | 55 |
| Absent types | ADJUSTED | 267 | 1,185 | 55 |

The adjusted model gives the correct literal top guess for 14.4%
of all cases and 17.7% of absent-type cases. The frequency model
gives 9.6% and 8.5%, respectively. Adjusted reduces full-cohort
abstentions and raises the number of wrong live guesses there.
Probability forecasts and exact recovery remain separate outcomes.
The known mark location, exact one-to-two geometry and case
eligibility are supplied. Learners receive only other-page
written spellings, with the queried type's own edit evidence
removed when it appears in fitting. The expansion characters
enter scoring from the documented same-occurrence edit.

## Verification and limits

Both archives agree byte for byte at
`ff1f7212bb0dafcf3d7d1a0e3000474e81584918c11f80dd443a6cffb7d483fa`
under freeze `4593ec0829b2d096567a604a87d020b9e3168d6a`.
Training joins converge from opposite index directions. Exact
normalization and owned controls cover complete support, missing
output characters and chance agreement. Output-only verification
rebuilds all case counts, source receipts, exact guessed/abstained
totals and all group comparisons. Producer and auditor ran
21.22 and 26.30 s, both below 265 MiB.

Both exact E013 derived historical passes are consumed and closed.
Menota version 0.9.9, CC BY-SA 4.0. The archive has 59,158
accepted and 4,068 excluded original records. This is a reused
edition and cross-validation within it. No native Voynich,
raw source, protected text, image or prior result body entered.
No manuscript reading or independently confirmed intermediate
breakthrough follows.

[Protocol](../experiments/E2045_UNPAIRED_EXPANSION_FORECAST_PROTOCOL.md) |
Closure
