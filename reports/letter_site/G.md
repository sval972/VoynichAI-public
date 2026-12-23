_Edited archive copy. Some lines were omitted. See [edition notes](../../EDITION.md)._

# E2446 candidate | Do the editions differ more often in spacing beside a differing letter?


## F · Mathematical and invented checks

Let N and F be the number of exclusive space decisions on the two near and two far offsets. Row difference d=(N−F)/2 averages the two side-specific differences. The following sets exhaust possibilities at given total N+F, by placing between max(0,total−2) and min(2,total) discrepancies near.

|Total|Attainable d|
|---|---|
|0 or 4|0|
|1 or 3|−½, +½|
|2|−1, 0, +1|

With S sheets and r rows on a particular sheet, changing one binary decision at fixed eligibility changes the equal-sheet mean by at most 1/(2Sr), changing a whole row by 2/(Sr) and a whole sheet by 2/S. Each is sharp by switching an exclusive indicator or exchanging the two extreme arrangements. Removing a sheet changes the mean by the difference between that sheet and the retained mean divided by S, also bounded by 2/S. Removing a row where r>1 replaces the row by the average of the remainder in that formula for row replacement. A singleton removal is sheet removal. With 35 strict sheets and minimum r=1 the respective largest bounds are 1/70, 2/35, 2/35. No individual effect is estimated here.

A common row probability p for the four indicators gives zero expected difference by linearity, even if p varies arbitrarily between rows. Exact product checks at 1/8 and 7/8 agree. An independent indicator with probability 0.5 ± (distance from nearer end − 2)/10 at internal offsets on a nine-letter row gives ±0.30 in expectation when the letter differs at the middle position. Only position matters. On the masked roster a probability change confined to the outermost internal gaps can bias the contrast by at most the sheet average of (outermost far slots)/(2r), since all near slots are internal to those. The sharp magnitudes are 419/9800 strict and 93/3400 uncertain (4.28 and 2.74 percentage points). A larger edge region need not obey these bounds. The admission rule itself uses separators. For instance a row with one other fixed cut reaches the three-segment minimum only if an optional cut is present. Requiring both editions to qualify can remove disagreements or select for cuts at particular positions.

[Checks](../../tools/letter_tests.py) compare [indicator arithmetic](../../tools/letter_compare.py) with [full row enumeration](../../tools/letter_independent.py) on all 6,561 paired ternary configurations. Also tested reversal of order and edition, both/left/right/neither outermost, joint assignments over unequal sheet sizes, equality at the threshold, and an end-to-end invented aggregate and verification run. No control licenses a causal interpretation.

## G · Frozen procedure

* After one registration, repeat the guard before the sole measurement. Reconcile the whole E contract in memory using the same fresh source versions and two masks. Stop on any integrity failure. No E2445 outcomes or old payloads. Extract only the four positions of each E-admitted row. Parse via segment lengths and separately by scanning letters. Retain no case answers. No window selection, registration change or retry.
* Exclusive equals one when exactly one edition divides there. Order far left, near left, near right, far right. Tabulate counts by edition, near and far raw rates, the 3 by 3 row table, equal-row and primary equal-sheet mean of d. Show split, sheet, gathering, shorter-flank category, omit each sheet and each gathering. Empty results undefined. No sampling or independence claim.
* For each uncertain row the four slots are distinct. A comma has either state. All combinations extend to a whole row since plain separators have no fixed total. Sum attainable extrema with original positive weights, never borrowing eligibility or an extra assignment from another resolution. Verify the row vector jointly by exhaustive assignment and aggregate by a second set of direct inverse-sheet-size weights. In the saved tables counts ending in 0/1 denote min/max, fill0/fill1 resolve all doubt as no space/space. Rates and means give [minimum, maximum, fill0, fill1]. Each cell of the row table (near count followed by far count) gives separately attainable low/high counts. Cell extrema need not coexist. Report membership change from strict to combined at fixed fill0, then the effect of changing assignments on that same combined roster. No preferred fill.
* Flag only for separate joint uncertainty sensitivity in future documentation if strict equal-sheet d≥1/20, every strict sheet and gathering deletion remains positive, and the combined coherent minimum is positive. Otherwise retain separate counts. No follow-on study, independence claim, significance test or credit for confirmation.
* Verify from root with `python -I -B -S tools/letter_run.py test` on inventions and `python -I -B -S tools/letter_run.py verify` after completion. The shared G_attempt marker consumes the one run even on failure.
