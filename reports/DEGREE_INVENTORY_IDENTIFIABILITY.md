# What would identify a numeral?

**In an ideal unordered decimal inventory, only 3 and 30 are individually recognizable.** A correct complete cyclic order removes the ambiguity even without a known start or direction. With slots tracked, nine missing labels can introduce a disagreement outside the original unordered orbits. With no order, one can suffice.

Mathematical controls only. Grant exactly one encoding of each integer 1–30, perfect removal of any prefix, intact words and one fixed symbol permutation. Each convention is known in advance. Global reversal means reading the symbols of every word in reverse. Reversing traversal of a circle is a separate choice.

| Convention | Symbol permutations preserving set | Fixed values | Fewest true value anchors needed | Reversed-writing solutions | With cyclic order |
|---|---:|---|---:|---:|---:|
| Unpadded decimal | 1,440 | 3, 30 | 5 | 0 | 1 |
| Two-digit decimal | 1,440 | 3, 30 | 5 | 0 | 1 |
| Roman additive | 1 | All 30 | 0 | 0 | 1 |
| Roman subtractive | 1 | All 30 | 0 | 0 | 1 |

### Exact groups

Any two keys fitting the same complete set differ by an automorphism, and composing any one fit with any automorphism gives a fit. In unpadded decimal, only zero lacks a single-digit label. In both decimal conventions digits 1 and 2 start ten two-digit labels each, digit 3 only one. In padded decimal zero starts nine. The remaining six digits can be permuted arbitrarily. These constraints are sufficient by inspection of the complete rows, so the group is S₂ × S₆ fixing 0 and 3. The 9 value orbits are

- {1,2}, {3}, {4–9}
- {10,20}, {11,22}, {12,21}, {13,23}
- {14–19,24–29}, {30}.

The same leading and trailing digit permutation must be used. Each point anchor fixes at most one digit from 4–9. Four anchors leave a transposition, and five suffice, for example 14, 5, 6, 7, 8. The first also fixes 1, hence 2. These are deliberately selected anchors. Five arbitrary anchors need not suffice. Reading every word backward fails because start and end multiplicities of the two-digit inventory have different multisets.

For Roman I,V,X the total symbol counts are 60,15,33 with additive 4 and 9, and 42,15,36 with subtractive 4 and 9. Each convention therefore fixes every letter, and all orbits are singletons. Reverse writing preserves total counts, so it would have to use the identity. Reversing VI in additive or VIII in subtractive produces an absent form. This calculation grants the convention, without historical variants or punctuation.

For either decimal convention every induced value permutation fixes 3 and 30. No nonidentity rotation fixes a slot, and two fixed slots of a reflection must be opposite. These two are not. The intersection with the 60 rotations and reflections is just identity. This determines the abstract correspondence conditional on the model, without a physical starting mark.

### Lost labels in unpadded decimal

Compare two possible explanations. In the first, surviving labels form any subset. A competing permutation must take each survivor to some member of the complete inventory. Its image is automatically distinct, and any remaining slots can be missing. Demand an actual disagreement outside at least one survivor's original **full-set** orbit. This excludes unused-key changes. The deletion counts below minimize over masks, so being above a threshold does not make every mask ambiguous.

| Information retained | Same writing orientation, max survivors / minimum deletions | Reversed writing, max survivors / minimum deletions |
|---|---:|---:|
| Unordered | 29 / 1 | 14 / 16 |
| Cyclic gaps, traversal direction known | 18 / 12 | 8 / 22 |
| Cyclic gaps, opposite traversal alternative | 21 / 9 | 9 / 21 |

Known gap sizes and unknown orientation allow either traversal row. Global writing reversal as an additional uncertainty leaves the first failure thresholds unchanged.

- Unordered, remove 30 and exchange 3 and 4. Every other string maps into the set, including 3→4. Completeness forbids such a conflict. Independently, enumerate 209 partial bijections of special digits 0–3 to special digits. For r specified special-to-special images there are (6!)²/(2+r)! completions of that exact pattern, totaling 10!. The rest are equivalent under independent permutations of ordinary digits on input and output, which preserve orbits and commute with reversal. In the reversed case at most nine singletons survive. Only two final digits allow all ten tens, plus the single exceptional 30. The two original full rows therefore give at most five reversed matches, and original 30 at most one. Reaching six would require 0 mapping to 1 or 2, losing one singleton. Thus 14 is sharp. One attaining permutation in 0–9 order is 1045236789.
- With known cyclic gaps compare a survivor at value v to 1+((t+d(v−1)) mod 30), d=±1. For the 21-survivor reflection use t=10, d=−1 and substitution 0219876543. Keep 3–9, 13–19 and 23–29. For example 3 becomes 9. For the 18-survivor rotation use t=29, d=1 and 0129345678, keeping 4–9, 14–19 and 24–29. The code supplies witnesses for the reversed-writing cases too.
- Exact check for each alignment: remove incompatible lengths and internally inconsistent digit equations. Two remaining slots conflict if their combined equations are not a partial injection. Pairwise consistency suffices because the union then extends to a full permutation. Branch on excluding a conflicting vertex or retaining it and deleting every neighbor, requiring a surviving out-of-orbit conflict. An independent search branches on the image of each input digit or dropping all slots using it. Both searches agree on all 120 alignment and writing cases, including those with no conflict. Complete-set checks use positional signatures and direct reconstruction, independently checked against the decimal group or all six Roman permutations. Pointwise stabilizer search verifies the anchor minima.
- If only the cyclic sequence of survivors is supplied, missing spacing is unknown. For example, delete 3,13,23,30 and exchange 3 and 4. The image remains increasing in survivor order and 4 becomes 3. Thus the nine-deletion protection cannot be used in this weaker setting. This is an example, not an optimized bound for unknown gaps.

[Reproduce on inventions](../tools/degree_symmetries.py) with `python -I -B tools/degree_symmetries.py`. The first run stopped before the cyclic comparison because the independent routine unpacked dictionary keys as pairs. Corrected its iteration and checked the complete suite.

### What is missing

The [calendar inventory](E2315_CALENDAR_CAPTION_INVENTORY_REPORT.md) tested full spellings. [Anonymous slots](ZODIAC_ANONYMOUS_SLOT_LIMIT.md) have arbitrary index symmetry without a dictionary. [Unordered hull matching](UNORDERED_HULL_LATIN.md) and [ordered pairs](COMMON_HULL_DECISION.md) study more general encodings. [Granted numbers](BRUMBAUGH_NUMERAL_FREEZE.md) concern an inverse with collisions. [Earlier calendar rotation](ROTATED_CALENDAR_RULES.md) and [planetary rulers](E2378_ZODIAC_PLANETARY_TERMS_DECISION.md) do not supply the needed layout. The [ownership and order audit](ORDERED_PANEL_POSITION_FEASIBILITY.md) established zero of four required series. Its nominal locators do not verify independent numeral boundaries, complete coverage, objects, direction or surviving slot gaps. No real observation was read here. Even the rigid Roman examples require independent grounds for a numeral field, a spelling convention and a single permutation. A separately documented assignment of objects to slots and traversal or sufficient true value anchors could then test the predicted correspondence. No numeral identification follows here.
