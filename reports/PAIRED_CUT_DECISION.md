# A reader learned the paired boundaries in both planted systems

17 December 2026 • **Pass on exposed historical practice.** From paired word endpoints alone the learned inventory gave the exact unique segmentation on all 381 new Latin word types in both systems, and 820 or 821 of 827 Gothic types. It made no false unique call on the deliberate mismatches. This earns a proposal for an independent controlled test only. It does not support reading a manuscript or establish that two views are necessary.

[Freeze and mathematical checks](../experiments/PAIRED_CUT_PRACTICE.md) e695089442 • Anonymous counts • Previously exposed UD r2.15 Latin ITTB and Gothic PROIEL TRAIN, CC BY-NC-SA 3.0. One run, 27.83 CPU seconds, peak working set 92,188,672 bytes. No cap hit. All six arms verified by second cut recursion and independent planted inversion. An initial post-run table-check command had an indentation error. Corrected on the saved aggregate alone. All denominators and decisions verified. No repeat.

## What the reader had to recover

Each letter generates a pair of strings, with lengths (1,1), (1,2) or (2,1). In expansion the longer side changes with the letter. In merger different letters can give exactly the same spelling on one side. In both arms the pair of images distinguishes all the planted letters. The learned reader knows neither the alphabet assignment nor the boundaries inside a word. It starts with every piece on a feasible training path, counts expected uses over 20 rounds, then keeps pieces with at least two units of capped support across distinct training types. At test it accepts every valid segmentation equally. A cut is a pair of interior offsets present on **every** complete path. No path gives no cuts. One unique path is correct only when every cut matches and none is added.

Each language supplied 8,000 fitting and 3,540 test occurrences. Latin had 1,703 fitting and 900 test types, with 381 new types in 532 occurrences. Gothic had 2,342 fitting and 1,424 test types, with 827 new types in 995 occurrences. Every new type was multi-unit, so the secondary all-type and primary denominators and results coincide. Identity, expansion and merger reuse the same words. The grading unit is a distinct new paired type, with no frequency vote.

| Language / arm | Full paths = exact unique | Exact | Forced correct / called / true | Precision / recall | Unique false / invalid |
|---|---:|---:|---:|---:|---:|
| Latin literal sanity |381/381|100%|2854 / 2854 / 2854|100 / 100%|0/381|
| Latin expansion |381/381|100%|2854 / 2854 / 2854|100 / 100%|0/378|
| Latin merger |381/381|100%|2854 / 2854 / 2854|100 / 100%|0/373|
| Gothic literal sanity |820/827|99.15%|5590 / 5590 / 5633|100 / 99.24%|0/826|
| Gothic expansion |820/827|99.15%|5590 / 5590 / 5633|100 / 99.24%|0/825|
| Gothic merger |821/827|99.27%|5595 / 5595 / 5633|100 / 99.33%|0/825|

The four nonliteral rows each cleared ≥100 positive and negative types, ≥80% exact, ≥95% precision, ≥75% recall and ≤5% false unique. No learned positive had ambiguous paths or an incorrect unique path. Every miss lacked a complete path. No invalid negative even had a path. Eight Gothic invalid negatives per arm contained a new handle, zero in Latin. The zero false-call result thus also holds after subtracting these eight.

## What was learned and what was supplied

| Language / arm | Candidate pieces → retained (true) | True fit book | Isolates | New types solved by isolates | Disrupted fit exact / wrong / ambiguous / no path |
|---|---:|---:|---:|---:|---:|
| Latin literal |4733 → 21 (21)|21|5|1|1 / 41 / 127 / 212|
| Latin expansion |3164 → 21 (21)|21|5|1|242 / 1 / 77 / 61|
| Latin merger |2408 → 21 (21)|21|5|1|257 / 0 / 61 / 63|
| Gothic literal |6942 → 40 (40)|44|2|0|7 / 61 / 210 / 549|
| Gothic expansion |5283 → 41 (41)|44|2|0|579 / 0 / 39 / 209|
| Gothic merger |4127 → 42 (42)|44|2|0|329 / 2 / 320 / 176|

Three Gothic candidates per clean arm were within 1e−10 of the floating-point support cutoff, none in Latin. The frozen binary64 comparison was retained. The exact integer cut claims condition on that retained inventory. Latin merger lost eight distinctions on the left and one on the right when counting new pairs minus distinct single-side forms. Gothic merger lost three and two. Other arms lost none.

* **Oracle.** The true fit inventory gave 381/381 and 823/827 exact paths in each language's three arms, respectively. It forced 2,854/2,854 and 5,610/5,633 true cuts, no incorrect cuts, zero false calls. Three previously unseen letter types affected four Gothic words with 23 cuts. Only an extended oracle granted those additional pieces solved them. Relative to the learned book, the fit oracle recovered three more Gothic words and 20 cuts for literal and expansion, two words and 15 cuts for merger. No ambiguity remained in this particular planting.
* **Isolated pieces.** Every path was correct. One Latin path gave two of 2,854 cuts, no Gothic path gave any. No false calls. Precision with no calls is undefined. Isolates added no unique correct word missed by the learner.
* **Diagonal.** In literal arms gave the fit-oracle positive scores but accepted 381/381 Latin and 818/826 Gothic negatives. In expansion and merger respectively, 46 Latin and 97 Gothic positives per arm got paths, every one wrong. Correct/called cuts were 84/486 Latin, 183/986 Gothic, recalls 2.94% and 3.25%. It accepted 46/378 and 44/373 Latin mismatches, 96/825 in each Gothic arm.
* **One side with its true inventory.** Both the fewest-piece and shortest-viable-next baselines, left and right separately, matched the fit oracle for **own-side** positive coverage, exactness and cut counts in all arms. In each four-letter group, long pieces start with a dedicated marker absent as a singleton. Even merging two identities leaves the visible division unique. Combining these two baselines by rank would already locate paired cuts on valid pairs. Neither alone tests whether the counterpart is correct. The learned reader gets no such inventory.
* **Disrupted training.** The last table scores the same genuine queries after wrong same-length pairings in training. Full paths are the first three terms of each breakdown. In expansion and merger it still got 63.52% and 67.45% exact in Latin, 70.01% and 39.78% in Gothic. The corresponding correct/called cuts were 2092/2112, 2062/2074, 3960/3966, 3485/3501. Simple edge structure can persist with broken training. No disrupted fitting result replaces the primary negative test.

## Mismatches and repeats

Rotating distinct right spellings of equal visible length preserves repeat patterns. The following are type counts except the last column. True legal substitutions never count as false opportunities, even if the substituted word was otherwise unobserved.

| Language / arm | Changed fit / legal | Changed held / legal | Invalid held occurrences |
|---|---:|---:|---:|
| Latin literal |1703 / 0|381 / 0|532|
| Latin expansion |1702 / 0|378 / 0|528|
| Latin merger |1702 / 2|376 / 3|520|
| Gothic literal |2342 / 0|826 / 0|994|
| Gothic expansion |2339 / 0|825 / 0|993|
| Gothic merger |2339 / 2|825 / 0|993|

All three legal held changes were other genuine Latin held pairs. Of the legal fit changes, two Latin and one Gothic were other real fit pairs. None of the changed fit pairs collided with eligible held pairs, none of the changed held pairs coincided with real fitting pairs, and no invalid held pair appeared in disrupted training. Unchanged types are the differences from 1,703/381 or 2,342/827. All negatives use the unchanged, correctly trained reader.

## Next decision • proposed independent challenge only

A stronger test would make **both** single-view cuts ambiguous. For instance three invented units X,Y,Z could emit (a,x), (aa,y), (b,xx). Initial sign pairs are distinct, so paired parsing is unique. Yet XYXZ and YXXZ have the same left spelling, and XYXZ and XYZX have the same right spelling. Both competitors have the same number of units as the truth and different cuts. This is a structural departure from the marker construction.

Before any such test, independently specify new texts or invented sources, assignments and a second family with ambiguity persisting past the first sign. Blind the learner to the planting. Keep the exposure split, full denominators, all-path predictions, invalid-pair checks and disrupted training. Predeclare the comparison with independently estimated one-sided inventories as well as oracle ones. Require adequate support specifically where each side has competing divisions even at the correct unit count. Report joint gains there separately with all generated items retained. Do not tune on this practice or reuse it as confirmation.

A third spelling is not determined. Any reassignment of third-side images preserves both observed tapes. An independent forecast would require a separately learned relation to the third system, independently established endpoints, a withheld third reading and a test of identity and cuts beyond shared editorial decisions. Historic full-row work establishes documentary possibilities, not that answer key. **No manuscript run, release or new study is proposed here.**
