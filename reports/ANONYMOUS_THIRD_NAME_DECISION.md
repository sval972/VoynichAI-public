# Two anonymous clues recover letters, but a missing spelling can mislead

16 December 2026. **Park this rule.** With an intact dictionary the two-clue predictions gained 51 letters on Macer and 203 on Pliny over the better single-clue total. Removing the second clue's spelling produced **11 incorrect letters on four thirds**. That alone fails the [frozen decision](ANONYMOUS_THIRD_NAME_FREEZE.md). An apparent consensus can be wrong when the true map has been excluded.

## What was available

The exposed inventory contains 369 entry–name records and 354 normalized spellings. We selected one eligible spelling per entry, 265 different spellings among 275 entries. Macer's 75, Pliny XX's 95 and Pliny XXVII's 105 produced 25, 31 and 35 disjoint triples. The last two entries of XX were unused as queries. There were no equal clues and no third equal to its own clue. All 91 thirds occurred in the combined dictionary and also remained after deleting the second clue spelling. There is no out-of-dictionary target test.

The reader saw encrypted clues and admissible spelling sets. For each handle it required the same letter across every consistent full permutation. It abstained when there was no map. We [sealed all tables](ANONYMOUS_THIRD_NAME_SEAL.md) before supplying the third ciphertext. Grade applied each table directly, without looking up the third name. Prior exposure and deterministic keys make this a programmatic practice check.

## All 91 thirds

Each triple of numbers gives correct / wrong / abstained. Count letter positions and then distinct letter types **within each third**. The last column counts distinct target spellings fully recovered on every occurrence / with any error / entirely silent / otherwise partial.

| Clue information | 753 positions | 606 within-third types | Complete words | Words with errors | Silent words | 90 target spellings |
|---|---:|---:|---:|---:|---:|---:|
| Both anonymous | 511 / 0 / 242 | 390 / 0 / 216 | 9 | 0 | 3 | 8 / 0 / 3 / 79 |
| First | 225 / 0 / 528 | 169 / 0 / 437 | 1 | 0 | 41 | 1 / 0 / 40 / 49 |
| Second | 257 / 0 / 496 | 193 / 0 / 413 | 0 | 0 | 35 | 0 / 0 / 34 / 56 |
| Both plaintexts given | 533 / 0 / 220 | 409 / 0 / 197 | 10 | 0 | 0 | 9 / 0 / 0 / 81 |
| Second spelling absent | 21 / 11 / 721 | 11 / 9 / 586 | 0 | 4 | 85 | 0 / 4 / 84 / 2 |

Exactly 533 positions shared a letter with a clue. No additional last letter was forced by bijectivity. Supplying both answers reached this ceiling. With every true clue available, the true permutation is always in the allowed set, so every unanimous prediction is necessarily correct. The informative quantities are coverage and errors under omission.

Deletion left no consistent map on 83 offers. Two further offers had maps but no third-letter calls. Among the six remaining offers, the four errors were on two Macer thirds of length 7 (correct / wrong / abstained of 3 / 1 / 3 and 0 / 5 / 2) and two Pliny XXVII thirds of lengths 8 and 11 (1 / 1 / 6 and 3 / 4 / 4). Missing-clue errors occurred even on three thirds whose spelling appeared only once across the used entries.

## Dependence and gains

Gain compares to the better single total **in that row**. Paired gain instead allows the better single to vary by third after grading. It is a demanding descriptive comparator, unavailable to the reader.

| Source | Thirds | Positions | First | Second | Both | Oracle | Gain | Paired gain | Improved thirds |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Macer | 25 | 177 | 32 | 55 | 106 | 118 | 51 | 46 | 19 |
| Pliny XX | 31 | 284 | 112 | 84 | 197 | 202 | 85 | 56 | 25 |
| Pliny XXVII | 35 | 292 | 81 | 118 | 208 | 213 | 90 | 68 | 28 |
| Pliny combined | 66 | 576 | 193 | 202 | 405 | 415 | 203 | 124 | 53 |
| Both works | 91 | 753 | 225 | 257 | 511 | 533 | 254 | 170 | 72 |

For lengths 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 15, 16, 17 the corresponding paired gains were 10, 5, 29, 20, 25, 16, 18, 23, 6, 2, 2, 14, 0. One spelling appeared twice as a third. These two thirds contributed 17 correct letters and 9 paired gain, the other 89 contributed 494 and 161. Eight thirds repeated a name anywhere among the 273 used entries (38 correct, paired gain 17). Among the other 83, the paired gain of 153 splits into 34 on Macer and 119 on Pliny. Nine thirds had more than one record for their spelling in the full dictionary. These categories overlap. Shared vocabulary and aliases preclude treating these as independent plant identifications.

All numeric cases and source-by-length tables · [Code](../tools/anonymous_third_name.py). Grade exited 0 in 0.19 CPU seconds. A separate sum of the public rows checked every arm's position and type denominators, errors, whole words, gains, ceilings and the failed decision. No manuscript label, species identification or complete key follows.
