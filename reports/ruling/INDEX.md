_Edited archive copy. Some lines were omitted. See [edition notes](../../EDITION.md)._

# Can the surviving evidence show prior preparation of the writing space?

23 December 2026 · [Sources and access limits](SOURCES.md) · [Frozen design](PLAN.md), commit 5645b5e371 · Constructed books · All 1,362 integer tables

**Leave all four historical questions open.** The accessible [description](https://www.voynich.nu/descr.html) explicitly reports no apparent evidence of ordinary ruling or pricking. That weighs against conspicuous conventional traces. It supplies no calibrated search for faint, removed or lost marks. No additional controlled examination or independently labelled comparison series was verified. The authority of the conservation team and the existence of a condition report cannot fill that gap.

|Question|Support, contrary evidence and limit|Smallest useful independent publication|
|---|---|---|
|Fixed guide present?|No positive identification verified. Explicit visual negative above. Lost edges and faint relief limit it.|A documented preparation trace with material or relief evidence distinguishing it from a crease, offset, repair and backing. Angled light or relief could reveal preserved topography, not necessarily its cause.|
|Earlier than writing?|Conventional production order makes it possible. No direct order or contrary sequence established.|An independently interpreted intersection of an identified guide and original ink, documenting superposition and excluding later pressure. Visibility alone cannot time it.|
|Actually followed?|Regularity is compatible with a guide or freehand. No independently established alignment or disregard verified.|A trace measured independently of writing with prospective correspondence to multiple distinctive irregularities, testing also noncorrespondence. Alignment need not imply intent.|
|Area deliberately reserved?|The [earlier production account](../production_order/INDEX.md) leaves several orders compatible with recorded interruptions. No independent positive or contrary planning evidence here.|A dated relative sequence in which earlier frame limits demonstrably interrupt the planned grid and writing respects that boundary, with later erasure, trim and pre-existing occupants addressed. This would still be local.|

The [collation limits](../collation_audit/INDEPENDENCE_20261223.md) also stand. Repeated publications and facing surfaces do not establish independent preparation campaigns. No site, image, writing system or subject inference.

## C. Same observations, different histories

For each of two surfaces s=0,1 take margins [s,8+s] and heights i+3s. A tool scoring the full grid before use, a removable guide taken away after use and a freehand writer repeating a unit gap from a common origin all yield exactly these final coordinates. Every row and margin matches across the complete artificial books. Delete the right edge and all pricks in it from each history. The remaining observations are still identical and the original right limits need no longer even match. Conversely a fixed grid at i with writing at i+1/3 exists but is ignored. Regularity recovers the writing phase, not the physically supplied phase.

With relief seen on only one surface, direct scoring there with a faint opposite impression and a later local crease on that surface can produce the same one-sided report. A sensitive opposing-surface relief comparison could identify corresponding pressure, but a single pressure event can mark both surfaces. It would not date it. A preparation log, before-use record or unambiguous original intersection is a different observation. A removable guide and exact freehand can remain indistinguishable even under perfect final surface inspection.

## D. Invented regularity

[Code](../../tools/ruling_inventions.py) uses only heights for the two rules. A book call covers both surfaces together. Thirty-two books include paired controls. Counts below give false calls / negatives and misses / positives. All received decisions.

|Proxy and tolerance|Fixed trace|Advance preparation|Alignment|
|---|---|---|---|
|Successive gaps 1/8|6/20 and 8/12|4/16 and 10/16|6/20 and 8/12|
|Extrapolated grid 1/8|9/20 and 3/12|6/16 and 4/16|9/20 and 3/12|
|Gaps 1/16, 1/4|3/20 and 10/12, then 7/20 and 8/12|See tables|See tables|
|Grid 1/16, 1/4|6/20 and 6/12, then 12/20 and 0/12|See tables|See tables|

Equal totals for trace and alignment conceal different errors. The ignored rule and the used removable guide exchange labels. The skipped ruled position and a freehand doubled gap give exactly the same observations. With flat loss the surviving sequence 0,1,3,4,5,6,8,9 has early pitch 1. The later double gap misses by one pitch yet every point lies on grid. With drift the gap error is only 1/16 while five later steps accumulate to 5/16. The bend alone gives the intact grid pitch 51/50, largest relative gap error 13/204 and grid error 15/68, so the main proxies disagree. None of these are historical rates.

For fixed traces at 1/8 the gap error is 14/32 per book versus 256/576 weighted by retained rows. Grid errors are 12/32 and 216/576. Keeping intact cases only gives 8/16 and 6/16. Deleting one book gives 13–14 errors in 31 for gaps and 11–12 for grid. Counting two extra reports of the same correctly called book would reduce the apparent errors to 14/34 and 12/34 without new evidence.

## E–F. Preservation can change both the decision and its denominator

The independent fourteen cases distinguish earlier permanent ruling from later imitation. Unknown channels remain unknown. A corroboration rule with one explicit negative cannot have two positives. The table counts withheld positive and negative cases separately.

|Proxy|TP, miss, withheld of 8|False, TN, withheld of 6|Called|Miss among called positives|False among called negatives|All-book error range|
|---|---|---|---:|---:|---:|---:|
|Surface alone|5,1,2|3,2,1|11/14|1/6|3/5|4–7 / 14|
|Both indications|2,3,3|1,4,1|10/14|3/5|1/5|4–8 / 14|
|Regularity|5,2,1|3,2,1|12/14|2/7|3/5|5–7 / 14|

For example, surface misses range from 1/8 to 3/8 and false claims from 3/6 to 4/6 across *all* books in those classes. Assign all withheld cases correctly or all incorrectly to attain the extremes. The artificial row weights give total error intervals 1/3–1/2, 2/5–17/30 and 2/5–1/2 respectively. A single later imitation contributes one of six negative books but 36 of 84 negative rows. Removing damaged or inadequate observations gives book errors 2/8, 3/8 and 4/8. Repeating the first favorable report twice gives 4–7, 4–8 and 5–7 errors out of 16. On deleting one book, lower error counts are 3–4, 3–4, 4–5 and upper counts 6–7, 7–8, 6–7 out of 13.

Two artificial methods each miss two of four true rules. Shared failure misses two in both. Complementary failure misses none jointly. Treating them as independent predicts one joint miss in either case. Likewise, a later imitation reproduces both channels of an earlier real guide. Corroboration cannot alone establish timing.

## Restart and limits

```
python -I -B -S tools/ruling_inventions.py
python -I -B -S tools/check_ruling_tables.py
```

