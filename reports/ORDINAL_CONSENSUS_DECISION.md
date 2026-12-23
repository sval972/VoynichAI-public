# Can unordered Roman fields recover their numbers?

**Park the practice rule.** Both planted encodings gave 101 correct numbers, zero wrong and 17 silences among 118 occurrences when any one spelling could be outside the vocabulary. Cancer reached **6/14**. The [frozen rule](../experiments/ORDINAL_CONSENSUS_PRACTICE.md) required at least 7 there, as well as half in each other section, no wrong numbers and improvement over fields considered alone. One shortfall is decisive. No tuning or second attempt.

## What was granted

The [previously exposed five Lapidario sections](ZODIAC_DEGREE_NUMBER_EVIDENCE.md) supply the Roman fields, isolated in advance. Retain duplicates in the grade. Remove periods and ordinal notation and fold j to i. Each section gets its own planted key and writing direction, separately for a symbol permutation and for a non-prefix uniquely decodable book. Both the residual and automaton tests verified the keys. The reader receives only a set of distinct encoded strings and the 36 permitted additive and subtractive forms of 1–30. It gets no counts, ranks, values, ordering, other sections or assignments to slots.

The [two exhaustive readers](../tools/ordinal_consensus.py) agreed on every partial book in both directions, for full and omitted sets. A used emission must be a substring. Missing source symbols can have arbitrary fresh emissions. A prediction must survive all legal books including those fitted without its own entire type. A failed parse or disagreement vetoes a call. No artificial corruption was planted in the one-type arm. This measures the price of allowing an unknown exception. [Mathematical proof and limits](VARIABLE_NUMERAL_IDENTIFIABILITY.md).

## Results per arm

Each cell is **correct / wrong / silent**. The following table holds separately for the permutation and the variable-length arm. All entries and support counts agreed between them. These are two encodings of the same fields, not independent replications. The isolated-field baseline for both scores and both arms is 0 / 0 / N in every row, because any one string can stand for either I or V.

| Section | N / types | Clean, transmitted | Clean, rubric | Allow one, transmitted | Allow one, rubric | Fit records |
|---|---:|---:|---:|---:|---:|---:|
| Cancer | 14 / 13 | 14 / 0 / 0 | 13 / 1 / 0 | 6 / 0 / 8 | 5 / 1 / 8 | 16 |
| Virgo | 26 / 25 | 26 / 0 / 0 | 25 / 1 / 0 | 26 / 0 / 0 | 25 / 1 / 0 | 26 |
| Libra | 28 / 28 | 28 / 0 / 0 | 28 / 0 / 0 | 28 / 0 / 0 | 28 / 0 / 0 | 29 |
| Scorpio | 26 / 26 | 26 / 0 / 0 | 26 / 0 / 0 | 26 / 0 / 0 | 26 / 0 / 0 | 27 |
| Sagittarius | 24 / 24 | 24 / 0 / 0 | 24 / 0 / 0 | 15 / 0 / 9 | 15 / 0 / 9 | 26 |
| Each arm | 118 / 116 section types | 118 / 0 / 0 | 116 / 2 / 0 | 101 / 0 / 17 | 99 / 2 / 17 | 124 |

Each full set gave one compatible oriented partial book. No deletion had empty support. Fit records count the full and each one-type-deleted scenario separately, even when they yield the same book. There are no votes. Coverage equals correct plus wrong in the indicated columns. All eight and nine silences occurred in the two sections with more fit records than scenarios. The allowance improved on isolated fields everywhere but failed minimum coverage. Both known discrepancies survived even under the allowance. The edition transmits 19 at Cancer rubric 29 and 15 at Virgo rubric 25. Reading a number faithfully does not determine its correct place.

## Evidence and limits

One pass at a167cc1776, 1.2031 CPU seconds, 1,426,009 matching/join work units. Anonymous counts SHA-256 3eed8df66e1599206d2cd2b553aa73bd4e90e60cd90e071fb90d6a01eb1c97b0. Section denominators, totals and decision independently recomputed from counts. [Source, licence and version](../literature/notes/LAPIDARIO_SOURCE_RECEIPTS_2026-11-27.md) verified for the existing Kasten, Nitti and Jonxis-Henkemans OSTA diplomatic edition, CC BY-NC-SA 4.0. Only enrolled ordinal fields used. No independent evidence that a manuscript contains a numeral field, follows this convention, has reliable boundaries or uses a uniquely decodable substitution. No transfer.
