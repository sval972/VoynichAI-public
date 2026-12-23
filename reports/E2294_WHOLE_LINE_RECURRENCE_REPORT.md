# No near-verbatim repeated whole line among 118,494 cross-leaf pairs

## Plain-language account

Could a writer have reused nearly intact lines across leaves? We first checked that the comparison could recognize a line when two editors recorded it differently. We converted an FSG line using rules learned on other leaves, removed internal spaces, and looked for any EVA line close enough to match. The test allowed about 15 changed characters per hundred. It recovered **93.0% of eligible ZL lines and 90.2% of eligible IT lines** with equal weight per physical group. When the actual line was removed from the held search collection, no other line qualified.

We then examined the 501 sufficiently long lines present in all three readings, from 38 physical groups. Across **118,494 pairs from different groups, zero pairs qualified in FSG, zero in ZL and zero in IT**. This is an exhaustive count on the retained training sample. Routine copying of intact or very lightly edited whole retained lines would have left matches under this criterion. Shorter phrases, changed line starts and endings, or passages rewritten more heavily could escape it.

## Calibration

| Reading | Correct locus accepted / eligible | Group-mean sensitivity [95% interval] | Different word counts, accepted / eligible | Different locus accepted after removing truth |
|---|---:|---:|---:|---:|
| ZL | 516 / 539 | 93.0% [87.1%, 97.1%] | 132 / 141 | 0 / 1,495 |
| IT | 1,202 / 1,278 | 90.2% [86.8%, 93.1%] | 325 / 366 | 0 / 1,495 |

Every accepted true match was unique within its held fold. In the naturally absent or ineligible subsets there were zero hits in 956 ZL and 217 IT queries. Exposure and filtering differ across readings. Intervals reflect resampling observed groups at fixed fits. Zero observed mistakes does not establish a zero false-match probability outside those folds.

The census required at least four words, three different word types and twenty native characters in every reading. All internal spaces could move. The corpus had already omitted each line's first word. Cross-leaf pairs excluded different lines in the same physical group. We assessed the complete retained *line*, not an arbitrary substring starting midway through it. These distinctions bound what the negative result says about a copying mechanism.

## Verification and next action

The producer used a three-character substring count filter and bit-vector edit distance. The auditor used four-character counts and full dynamic programming. Both reproduced every eligible locus, search hit, pair count and summary. The [protocol](../experiments/E2294_WHOLE_LINE_RECURRENCE.md) was frozen at `919713d554286f4f73fa6695ea5f0c7d617a1a29`. Summary SHA256 `c60a7f86f50776c05b47749f6fb19eb4fdac20f83082e578f8c1f84cdadd47cc`. All eight input admissions closed. This is a robust internal constraint on this class of templates, without independent novelty or meaning evidence.

Next ask whether shorter, three-word sequences shared between leaves require preserving the complete phrase. A model given every adjacent word pair and its position could force some or all of those recurrences. An exact lower bound and randomized reconnections of the same pairs can separate that possibility from an additional multiword dependency.
