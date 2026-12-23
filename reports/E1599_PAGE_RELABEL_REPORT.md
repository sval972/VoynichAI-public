_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1599 — Nearby spelling families show an uneven residual after exact repeats

## Plain-language account

We asked whether near-matching spellings cluster on the same line simply
because some words repeat and the page uses a particular vocabulary.
We reassigned spelling labels within each page while preserving every
exact repetition and its position, the page's word frequencies by
position in the line, word lengths in both sign conventions and the
leading and trailing marks. We then counted pairs that differed by
exactly one edit in both conventions of the same reading.

ZL showed about 2.44 additional relatives per 1,000 word pairs. Its
lower range cleared the required margin of one, and all 199 rearranged
samples had fewer relatives. IT showed about 1.12 additional relatives
per 1,000, with a lower endpoint close to zero and four samples at least
as high as the original. The joint decision remains unresolved.

This comparison holds exact repetitions in place. It tests a different
question from simply counting all repetitions or comparing across whole
physical groups. The two transcriptions are related, and the difference
between their results could involve coverage or recording conventions.
The result does not identify copying, word boundaries or meaning.
The adjacent-pair diagnostic is larger in both readings, but its
descriptive status and the stronger joint nonpass stand. Move to an
observable that can distinguish stronger explanations.

## Frozen evidence and verification

`UNRESOLVED_PAGE_RELATIVE_PLACEMENT`, `AUDIT_PASS`, freeze
`cec68aa45b2f3aa65a0a003627d9b8e1d02ddd59`. Equal physical group rates per
1,000 original pairs. Ranges are fixed-data group resampling ranges.

| Witness | Channel | Original | Exact reference mean | Residual and 95% range | Draws at least original |
|---|---|---:|---:|---:|---:|
| ZL | All | 39.400 | 36.958 | +2.442 [1.119, 4.012] | 0 |
| IT | All | 37.072 | 35.949 | +1.123 [.002, 2.291] | 4 |
| ZL | Adjacent | 44.238 | 39.812 | +4.426 [.678, 8.775] | 2 |
| IT | Adjacent | 44.918 | 42.228 | +2.689 [.179, 5.244] | 5 |
| ZL | Nonadjacent | 37.431 | 36.119 | +1.311 [.373, 2.299] | 1 |
| IT | Nonadjacent | 32.156 | 31.840 | +.316 [−.777, 1.474] | 60 |

The 682/1,575 strict lines give 18,267/50,679 original word pairs and
663/2,119 pairs with genuinely variable reference eligibility, across
32/43 groups. Every fixed pair and all original identities are retained.
Four ZL and 14 IT groups have a negative primary residual. Both support
gates passed. The practical equivalence and dispersion rules also missed.
The statistic says nothing about dependencies between different pages,
whose label maps are independent. No certified intermediate breakthrough.

Both phases independently build edit edges and tally position pairs. All
398 assignment hashes, exact rates and group fractions agree. The maximum
fixed-resample difference was 2.665e-15. Producer 11.050 s and auditor
9.719 s, peak working set below 96 MB. Two derived TRAIN passes consumed
