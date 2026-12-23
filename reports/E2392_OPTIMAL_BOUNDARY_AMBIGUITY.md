# Do the exhibited tables determine the divisions of a line?

**No. Even knowing the table and its minimum edit cost leaves multiple best divisions on 157 of 483 lines in literal units and 143 of 483 in compound units.** This calculation holds the two released E2392 dictionaries fixed. Every optimum retains all 3,147 original spaces. The ambiguity concerns where additional spaces go.

| For the exhibited dictionary | Literal units | Compound units |
|---|---:|---:|
| Minimum total edits | 270 | 284 |
| Lines with a unique optimum | 326 | 340 |
| Lines with several optima | 157 | 143 |
| Most optimal cut vectors on a single line | 72 | 120 |
| Offsets that are cuts in every optimum | 3,206 | 3,250 |
| Of these, compulsory new cuts | 59 | 103 |
| Offsets cut in some optima and uncut in others | 680 | 533 |
| Offsets never cut in an optimum | 14,922 | 12,953 |
| Total internal offsets | 18,808 | 16,736 |

For example, the two original literal cuts on f103r, line 34 are after units 5 and 10. Four distinct one-insertion solutions fit the same table. Two complete cut vectors are **[5, 10, 14]** and **[5, 10, 17]**. In compound units the original cuts are [4, 8], and two of four optimal answers are **[4, 8, 11]** and **[4, 8, 14]**. Offsets count from the beginning of the fixed stream. This example is the first locator in lexical order among ambiguous lines with the fewest cuts in the saved first solution.

Each distinct word obtainable from the three stocks enters a set once, regardless of how many internal three-piece parses it permits. At each possible line endpoint, dynamic programming keeps the lowest cost of reaching it. It sums the counts of the tied best predecessors and takes the intersection and union of their cut positions. Every segmentation follows one endpoint path. Different ways to assemble the same word cannot inflate the count. On every line, both the first and last optimal cut vectors replay as words in the table, and the first reproduces E2392's exhibited vector. Exhaustive enumeration checked all binary four-sign strings under multiple vocabularies and observed cuts, including an unreachable end and multiple stock parses of one word. Counts, exact panel products and cut vectors for all lines

The number of panel-wide solutions is the product of the per-line counts because the table is fixed and all line costs are additive. The counts do not estimate probabilities of readings. E2392's lower bounds across **all** possible width-44 tables remain 18 and 19. Its exhibited upper bounds of 270 and 284 concern these two particular tables. [E2392 decision](E2392_BOUNDARY_STOCK_DECISION.md)

An independent implementation agreed on all 966 line-and-convention results, including each offset classification and both panel count products. It passed 1,364 exhaustive synthetic fixtures. Independent replay
