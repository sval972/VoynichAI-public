_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# How many spellings must a fixed table miss?

17 December 2026. These are algebraic consequences of published development bounds. No underlying inventory, price file, location or certificate was opened. A miss means a distinct required spelling outside the entire output set. Extra generated spellings are free.

**At width 44 the agreed inventory must lose at least 63 distinct literal spellings, or 66 in compound units. Hand 3 alone must lose at least 13 or 16 on its own roster.** Separately, even a resetting two-state recoding of the agreed inventory must miss at least 275 of the particular 1,733 Vitruvius types. These are necessary counts. Reaching one of them need not make a table possible.

## Paying for exceptions

Use the [E2389 convention](E2389_THREE_STOCK_DECISION.md). A type is a concatenation of one beginning, middle and ending. Each role can contain arbitrary strings. Empty, if used, takes one place in that role. The maximum role size is the width. For a stock of distinct nonempty types suppose deleting **any** d distinct types still requires width at least L. The published lower proofs remove the most expensive charges first, so they cover arbitrary choices. This is different from computing a bound for one chosen deletion set.

Suppose a table with role sizes at most a, b, c misses e types and max(a,b,c) < L. If e ≤ d, delete all misses and enough other types to reach d. That contradicts L. Otherwise delete d misses. Reserve a place for empty in each role, whether already there or not. Provided each size is at most L−2, at width L−1 the residual places number at least

**R = (L−2−a) + (L−2−b) + (L−2−c).**

Assign each remaining exception **whole** to any one free place, taking empty in the other roles. This cannot break any earlier path. If e−d ≤ R, all survivors fit, a contradiction even at equality. Thus e ≥ d+R+1. At equal cap k the proposed d+3(L−k−2)+1 is valid. If some role is already L−1, the safe fallback is d+1 when the others also fit L−1. A role reaching L voids even that implication. Known empties save capacity. For a single receiving role only the other two need empty, which can improve very small residuals. These refinements are unnecessary below. This proof grants arbitrary padded strings to the *lower-bound model*, even when testing a more restricted proposed mechanism.

| Inventory | Types | Width floors for d = 0, 1, D | D | Miss floors respectively | Required misses | Earlier direct type floor D+1 |
|---|---:|---|---:|---|---:|---:|
| Agreed literal | 1,733 | 66, 66, 55 | 35 | 61, 62, 63 | 63 | 36 |
| Agreed compound | 1,733 | 67, 67, 56 | 35 | 64, 65, 66 | 66 | 36 |
| IT literal | 1,829 | 70, 69, 58 | 37 | 73, 71, 74 | 74 | 38 |
| IT compound | 1,829 | 71, 71, 59 | 37 | 76, 77, 77 | 77 | 38 |
| ZL literal | 1,818 | 70, 70, 58 | 37 | 73, 74, 74 | 74 | 38 |
| ZL compound | 1,818 | 72, 71, 60 | 37 | 79, 77, 80 | 80 | 38 |
| Hand 3 literal | 883 | 50 | — | 13 | 13 | 1 |
| Hand 3 compound | 883 | 51 | — | 16 | 16 | 1 |

For completeness, the same direct width-44 calculation on E2389's equal-size context panels gives 457 missing Caesar and 655 missing Vitruvius types using only their reported full bounds. The planted width-13 control fits. This is separate from the wider transported stocks below.

Use the maximum, never a sum. The improvements in type counts are 27/30, 36/39, 36/42 and 12/15 respectively. The IT and ZL comparison panels include disagreements. They are dependent. A repeated spelling costs one added place even if many tokens must change. In the other direction, one copy left untouched suffices to preserve the type.

Arbitrary deletion is essential. Eight binary triples fit width two. Add seven fresh one-character types, then deleting just the binary triples leaves seven single letters requiring width four (at width three at most six single letters fit across roles that also need empties). Yet the binary table misses only seven, below a purported nine for d=8. Several occurrences of one type cannot be counted as several distinct omissions. Two words can share a table cell, but placing a missed word whole in one role does not make the other two roles optional.

## What follows for spaces

On fixed tapes with all original sites still in scope, inserting one cut destroys at most one original occurrence and removing an original cut destroys at most two. Charge only an occurrence's internal or adjacent changed offsets, even if edits overlap. With i insertions and r removals, i+2r must reach the necessary number of disturbed occurrences. A moved boundary costs two offsets. From types alone this gives edit floors 32/33 agreed, 37/39 IT, 37/40 ZL and **7/8 Hand 3**. Insertions alone require the full type floors. For [E2389's earlier occurrence bounds](E2389_OCCURRENCE_ROBUSTNESS.md) the corresponding stronger disturbance counts were 79/81, 96/98 and 96/100, hence 40/41, 48/49 and 48/50 edits on those complete inventories. The new calculation improves the distinct-type guarantee only. It does not improve those occurrence guarantees.

[E2392](E2392_BOUNDARY_STOCK_DECISION.md) removed 157 lines and 321 agreed types. Its separate 483-line equal-stream problem retains the published 18/19 edit floors, 270/284 upper witnesses and [ambiguity](E2392_OPTIMAL_BOUNDARY_AMBIGUITY.md). No larger-roster floor was carried into it. [E2393](E2393_PRIVATE_HAND_STOCK_DECISION.md) supplies the Hand 3 bounds on 226 lines with 2,024 tokens. Other hands have no certified exclusion at 44. [E2394](E2394_MATCHED_HAND_STOCK_DECISION.md) found no exclusion at 44 in twenty size-matched subsamples and thirteen joint constructions. No Hand 3 full-block result transfers downward. Re-enrollment, reranking, reinterpreting compound units across edited joins, or dropping lines invalidates the fixed-tape argument. [E2390](E2390_STOCK_PAIRING_DECISION.md) tested prediction, and [E2391](E2391_STOCK_MARGIN_DECISION.md) tested altered inventories. Neither supplies new omissions here.

## Re-encoding a complete inventory

Let each input word start in the same state of a deterministic machine with q states. It consumes each symbol once, may emit an arbitrary string including empty, and may emit a fixed string of its ending state. Choose any legal table division of every defined word. Beginning output depends on the first piece alone. Middle output depends on the entering state and middle piece. Ending output **including the terminal string** depends only on the entering state and ending piece, even when that piece is empty. The three output stocks therefore have sizes at most **(a, qb, qc)**. Undefined paths are dropped. Collisions only shrink the sets. Erased pieces still consume a role if used. No inverse decoder or one-to-one correspondence is assumed.

The [published 102/102/103 constructions](E2391_STOCK_MARGIN_DECISION.md) apply to both agreed conventions. The [matched Caesar and Vitruvius controls](E2389_THREE_STOCK_DECISION.md) each have 1,733 types and full width lower bounds 198 and 264. Use d=0 only. For example at two states, Vitruvius would allow role capacities 263 each before contradiction. Padding leaves 160, 58 and 56 places. Filling 274 misses would still fit, so at least 275 must be absent.

| Required exact panel | q | Stock ceilings | Miss floor | At most this many distinct panel types reached |
|---|---:|---|---:|---:|
| Caesar | 1 | 102/102/103 | 282 | 1,451 |
| Caesar | 2 | 102/204/206 | 0 (unresolved) | 1,733 |
| Vitruvius | 1 | 102/102/103 | 480 | 1,253 |
| Vitruvius | 2 | 102/204/206 | 275 | 1,458 |

These bounds hold even with a different optimal machine for each row. They concern missing **target types**. Many inputs can produce the same target. No Caesar two-state fit follows. Reversing every output reverses pieces and swaps roles, preserving width and padding totals. Reversing the inputs first swaps the source ceilings to 103/102/102, giving 276 for two-state Vitruvius instead. The weaker 275 covers either single global orientation. No freely varying direction is allowed. The implication runs from compact input stocks to output stocks only. A constant erasing map with a final fixed output compresses arbitrarily complex inputs to one type. Without reset the first factor may also depend on q starts. With nine first letters, two suffixes and empty last piece, let each suffix toggle the state without output and each initial letter emit a distinct single symbol by state. In paired order all 18 singles occur, exceeding even the sum 9+4+2. These claims identify neither Latin nor a translation.

## Separate zodiac consequence

Use only the [40-string floor](THREE_PIECE_STOCK_DECISION.md) on 59 selected distinct spellings and its [rendering argument](THREE_PIECE_RENDERING.md). A shared book of B distinct nonempty outputs in at most three pieces needs at least max(0,40−B) missed spellings, by adding each exception whole. Eight fixed panel descriptors plus thirty shared whole values allow at most 38 outputs, hence at least **two** misses. One optional fixed connector raises the ceiling to 39 and leaves **one** miss. Permuting the allowed pieces cannot rescue full coverage. No panel assignments were inferred.

[E474](E474_PANEL_AFFIX_VALUE_CAPACITY_REPORT.md) already required 93 distinct residual values on its 99 complete labels when each panel's prefix and suffix apply throughout. That is stronger for fixed external placement. If all 99 still obey the affixes, at least 63 distinct residual values must lie outside any 30. Excusing entire labels from the affix requirement can change the allowable affixes, so that subtraction cannot be asserted for arbitrary deletions. [E2315](E2315_CALENDAR_CAPTION_INVENTORY_REPORT.md) counts positions for a different repeated-list model. No cross-cohort pooling.

For sign first and unpadded decimal 1–30, take m sign choices, one token per sign, word-reset state, fixed deterministic transitions. Let A be the states reachable after a sign (size ≤ a=min(m,q)), D after a sign and 1 or 2, and T after a sign and 3. Then |D|≤2a, |T|≤a. Before digits 1–9, only A∪D can occur. Before 0, only D∪T can occur. Thus at most **m + 10 min(q,3a)** different output chunks suffice without a tail. With a final output, bundle it into the last digit. The same digit bound now applies to terminal digits, with at most **3a additional** plain nonterminal chunks for 1, 2, 3 after A. No fourth piece is needed. Empty outputs can be discarded. These are upper bounds, even when outputs merge.

| Sign choices | States | No tail · ceiling / misses | Terminal tail · ceiling / misses |
|---|---:|---:|---:|
| 8 | 1 | 18 / 22 | 21 / 19 |
| 8 | 2 | 28 / 12 | 34 / 6 |
| 8 | 3 | 38 / 2 | 47 / 0 |
| 12 | 1 | 22 / 18 | 25 / 15 |
| 12 | 2 | 32 / 8 | 38 / 2 |
| 12 | 3 | 42 / 0 | 51 / 0 |

Zero means no exclusion from this argument. A fourth field, different panel rules, zero padding or unbounded state carry can invalidate these counts. No actual numbers, signs, dates, reading direction or historical use were assigned.

## Independent arithmetic checks and decision

Run `python -I -B tools/stock_exception_arithmetic.py`. [Checks](../tools/stock_exception_arithmetic.py) include 10,240 inequalities by independent cuts versus generated stock sets and single-letter capacities, 13,122 deterministic machine cases including partial transitions and erasures, and 1,566 decimal reachability cases. The first run's extra assertion that the digit ceiling was always attained when signs collectively reached all states failed. If both leading states collapse to one before terminal zero, one reachable category is lost. Retained that counterexample and checked equality under identity leading transitions only. No change to the upper bounds.

