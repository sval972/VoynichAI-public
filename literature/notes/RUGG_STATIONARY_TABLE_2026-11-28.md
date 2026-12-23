_Edited archive copy. Some lines were omitted. See [edition notes](../../EDITION.md)._

# What can Rugg's illustrated grille produce?

The legible worked table in Rugg's 2014 instructions is an 11-row **section** with four sets of three columns. Its entries give a reproducible upper bound if that section supplies every piece for every recorded word. Taking the union across all four columns of each kind gives the following sets. The blank counts once in each slot where it occurs. [Rugg's procedure, figures before “Selecting syllables”](https://hydeandrugg.wordpress.com/2014/03/02/hoaxing-the-voynich-manuscript-part-7-producing-the-text/) · [Completed section](https://hydeandrugg.wordpress.com/wp-content/uploads/2014/03/slide05.jpg)

| Slot | Distinct pieces in the displayed section | Count |
|---|---|---:|
| Prefix | blank, o, qo, oqo, olo, y, or, ke, ol | 9 |
| Middle | blank, che, she, k, ke, kee | 6 |
| Suffix | blank, dy, dor, y, ldy, dar, ar | 7 |

Allowing every triple independently yields 378 triples and **368 distinct nonempty concatenations**. The all-blank triple emits no word. Other collisions include `ke` in either of the first two slots with the rest blank. A particular cut and track across the table may realize fewer words. The 368 is an upper bound for this section even if the operator changes grilles. The earlier 664 counts a different implemented surrogate. Both fall below the already published 1,808 distinct agreed types. [E2359 decision](../../reports/E2359_MECHANISM_DECISION.md)

For an arbitrary fixed inventory with positive slot sizes p, m and s, its product bounds the number of strings. At p+m+s ≤ 36 the arithmetic–geometric mean inequality gives pms ≤ 12³ = **1,728**, at least 80 short. Checking all nonnegative integer triples under that sum gives the same unique maximum at (12,12,12). This calculation includes permitted blanks in the slot counts. It assumes one output per recorded word and stable spelling.

Rugg's 2004 description gives **36 physical columns and 40 rows** in an illustrative layout. Several different strings can occur down each column. He reports preparing three tables and around ten grilles. His 2014 photograph shows a substantially larger handwritten grid, with overwritten or obscured cells. The small labelled section was specifically constructed to demonstrate the moves. His full instructions permit changing tables and adding invented words when a line is short. Neither the photograph nor the instructions establishes a project-wide limit of 36 slot entries or a single inventory for all words. The new bound describes the author's worked fragment and the stated stationary family. A certificate for a full production would require all its slot unions and evidence that every word came exclusively from them. This source check is closed. [Rugg's 2004 account, “The Cardan Grille”](https://voynich.net/Arch/2004/06/msg00339.html) · [Large table photograph](https://hydeandrugg.wordpress.com/wp-content/uploads/2014/03/slide01.jpg) · [2014 instructions, “Handling shortfalls” and “Further tables”](https://hydeandrugg.wordpress.com/2014/03/02/hoaxing-the-voynich-manuscript-part-7-producing-the-text/)

**Replay.** With the empty string representing the blank, form the set of `p + m + s` for the Cartesian product of the three listed rows, then discard the empty string. For the second check, enumerate p from 0 through 36, m from 0 through 36−p and s from 0 through 36−p−m.

