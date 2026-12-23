# H · Two causes with identical recorded frequencies

22 December 2026 · Inventions and the public [E](support.md) and [E2445](../E2445_EXCLUSIVE_DIVISIONS_DECISION.md) totals only. No G response enters these bounds.

Let A indicate that two entries differ on a letter and B that they differ at an associated space. In an easy half of records let each discrepancy have probability 1/4 and in a difficult half 3/4, independent within each half. The table in order 00, 01, 10, 11 is (5,3,3,5)/16. The identical table arises if A is fair and B depends directly on A, with probability 3/8 when A=0 and 5/8 when A=1. Even a complete joint table would not distinguish these histories. Now require agreement on the remaining letters of the row. Arrange such agreement in one fifth of each diagonal cell and every off-diagonal cell. The retained counts are (1,3,3,1) of 16. The conditional difference in B by A reverses from +1/4 to −1/2. This is a possible selection law, not evidence for an actual one. Requiring agreement including the focal letter instead removes all A=1 support.

## Sharp ignorance from the two earlier summaries

For rows with the same letter count, define A anew as any letter difference, B as any difference at the same internal index. This is a purely ordinal convention. In 414 of 523 unequal rows the two numbers of letters are equal. The other 109 (60 strict and 49 spacing) lack that common denominator. No mapping or rate assigned to them. Of 414, 222 qualify for E and 192 do not. Neither E's counts nor E2445 constrain how many of either part have B=1 beyond 0–222 and 0–192. The table gives extreme counts (B=0,B=1) for A=0 then A=1 and the attainable difference in rates, unequal minus equal.

|Quality|Smallest difference|Largest difference|Difference range|
|---|---|---|---|
|Strict|675,74 and 217,0|675,74 and 0,217|−74/749 to 675/749|
|Doubt|0,539 and 197,0|459,80 and 0,197|−1 to 459/539|
|Both|675,613 and 414,0|1134,154 and 0,414|−613/1288 to 81/92|

Total row discrepancies among the 1,702 equal-width records can thus range from 154 to 1,027 from these summaries alone. For the 119 strict focal rows the near and far counts are independently unconstrained from 0 through 238. For example, in a nine-letter invention keep two common cuts elsewhere, vary either pair of slots arbitrarily and change the central letter. This attains both ±1 extremes on the same row mask. A further unused uncertain mark can be resolved to agree in the doubt example. For nonfocal rows one may choose sufficiently long invented widths and letter changes preserving E classes while adding or omitting an isolated extra cut. These are bounds given the disclosed partitions, not guarantees about particular undisclosed lengths. Forcing an outcome on unequal widths would define a different question.

[Exact checks](../../tools/letter_histories.py) via `python -I -B -S tools/letter_histories.py` verify both histories, attainable four-slot contrasts and all binary allocations in small two-stratum tables.
