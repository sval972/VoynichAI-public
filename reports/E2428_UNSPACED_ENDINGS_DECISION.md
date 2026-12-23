_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E2428 | The excess at line endings shrinks when reference spaces are ignored

22 December 2026 · Exploratory development · Closed

**Retire this comparison.** The last word was more often absent from the letters of other sheets than a word of equal length ending in the same character inside its own line. The excess was **4.03 percentage points in IT and 2.33 in ZL**. ZL fell short of the required three points. Neither reading beat enough rearrangements of the matched spellings. No follow-up proposal, change in ratings or conclusion about language or writing practice.

There is a narrower positive finding. If familiarity requires an entire word and the queries stay fixed, even the most favorable consistent interpretation of the doubtful reference spaces leaves an excess of at least **1.25 points in ZL**. This says how far recorded uncertainty can move this particular calculation. It cannot show why the excess arose.

Prior work · [Registration](../experiments/E2428_UNSPACED_ENDINGS.md) · [Methods and seeds](../experiments/E2428_LOCK.md) · [All breakdowns and omissions](unspaced_end/tables.md)

## The comparison

E1852 varied query divisions against fixed vocabulary. E1857 looked for combinations of two or three words and E1858 checked recorded alternative readings. E2312–13 had already studied different partitions of identical enclosed strings. E2427 documented shared variation across editions. Here the question is whether an exact spelling occurs on another sheet even if the match starts or ends inside a word and crosses any number of spaces.


| Reference inventory | IT final | IT interior | IT difference | ZL final | ZL interior | ZL difference |
|---|---:|---:|---:|---:|---:|---:|
| D · absent as a certain word |16.087|9.755|+6.332|16.376|13.240|+3.136|
| P · absent as any possible word |16.087|9.755|+6.332|14.493|12.324|+2.169|
| S · absent even inside unspaced lines |11.593|7.567|+4.026|11.386|9.054|+2.331|

D requires certain outer boundaries or line edges and no internal division of either kind. P permits any recorded doubtful division to be present or absent. It pools possibilities across readings. S permits arbitrary cuts in continuous letters. Each slot contributes only one absence indicator to each comparison, even if it matches thousands of times.

**Accounting for the D difference.** Four contributions add exactly before rounding.

| Reason a certain word is absent | IT | ZL |
|---|---:|---:|
| Possible with recorded doubtful decisions |0.000|+0.967|
| Outer boundaries available, but a certain internal division intervenes |+2.215|+0.251|
| Only found starting or ending inside a token |+0.091|−0.413|
| No occurrence anywhere in a reference line |+4.026|+2.331|

The last component is largest in both readings. Enlarging a reference set can reduce interior absence more than final absence. ZL illustrates this from P to S. The components give an accounting identity, without attributing causation to spacing.

## What failed

The fixed screen required S ≥3 and D positive in both editions, positive S under every specified deletion and the rebuild without gathering 20, and strictly beating at least 190 of 199 disruptions in each reading. Calibration passed.

| Test | IT | ZL |
|---|---:|---:|
| Rebuilt disruption wins, zero ties |181/199|147/199|
| Fixed-reference diagnostic wins, zero ties |181/199|147/199|
| One assessment sheet omitted, S range |3.169 to 6.502|1.077 to 5.024|
| One assessment gathering omitted |3.047 to 6.575|1.077 to 4.609|
| One terminal character omitted |3.219 to 9.731|−3.228 to 8.225|
| Rebuild without gathering 20, both queries and donors |6.866|0.747|
| 2,000 sheet resamples, fixed references, middle 95% |−2.635 to 9.750|−5.713 to 9.540|

Omitting the terminal character recorded as y in ZL left 115 lines across 34 sheets and reversed the sign. All single deletions held other reference sets fixed. The complete gathering 20 rebuild retained 326 IT lines and 208 ZL lines. The [appendix](unspaced_end/tables.md) gives every retained denominator. Resampling describes sensitivity to these sheets, with shared donors and editorial dependence.

Each rearrangement uniformly shuffled the final and matched interior spellings on each participating line, keeping the rest of the letters and all divisions in place. Rebuilt donors change even at matches straddling a moved word. IT changed 260–316 lines (median 294) and left 582–700 of 1,291 slots unchanged (median 638). ZL changed 167–209 lines (188) and left 369–452 of 828 slots unchanged (412). Rebuilding altered 191 IT and 192 ZL scores relative to fixed donors despite identical win counts. The comparison assumes exchangeable roles for this specific reference exercise. Real line positions may violate it.

## Coherent reference choices

Every queried word supplies a certain occurrence for other sheets. A spelling queried on several sheets must therefore be familiar. For one-sheet spellings, sum the signed slot weights, omit those certain elsewhere, and distinguish impossible from optional references. In one stretch between certain cuts, enumerate all divisions of its doubtful marks and retain which relevant words occur together. Combine compatible sets by union in connected components. This permits one choice per mark even when the same line is used many times.

IT has no doubtful decisions and stays at +6.332 points. In ZL, 118 types occurred as queries on multiple sheets, 168 others were certain elsewhere, 97 were impossible as recorded words, and 14 were optional. Those 14 touched 15 stretches and formed 14 separate components. Five had negative weight, nine positive. No cap was reached. The **exact range is +1.253 to +4.052 points**. Each end is achievable with one global set of decisions. A separate [witness check](../tools/ue_witness.py) verified both complete vocabularies and proved optimality because even allowing independent choices per slot could do no better here.

In general P can combine incompatible occurrences. For example a single block b,a,a can supply ba or aa depending on which doubtful separation is kept. It cannot supply both. The [exhaustive fixtures](../tools/check_ue.py) recover signed extrema −1 and +1 for this trade-off. Neither the all-certain difference nor the pooled possibility difference necessarily bounds a signed comparison.

## Remove the query divisions and check selection

For the independent five-letter diagnostic, compare the last five letters to every nonoverlapping interior five-letter span ending with the same sign, excluding a span starting at the first letter. Use only S. The sign remained positive.

| Frame | Lines / controls | Sheets | Final absent | Interior absent | Difference |
|---|---:|---:|---:|---:|---:|
| IT |1,710 / 5,193|44|16.337|7.389|+8.948|
| ZL |1,338 / 4,064|44|15.494|9.458|+6.036|
| IT without gathering 20 |1,045 / 3,001|38|18.770|9.909|+8.861|
| ZL without gathering 20 |803 / 2,330|38|18.210|13.032|+5.178|

The width, matched positions and sample all change. Quality admission still uses the editions. This cannot replace the primary result. Length-only matching gave +9.119 and +8.101 points in S, both-end matching +2.505 and +0.247. With strict rows throughout, IT was unchanged and ZL gave +4.583 on 242 rows.

The most conspicuous selection difference concerns continuity. Where the next ordinary row passed a conservative address, source-order, zone, mark and quality check, S gave +1.260 IT (501 lines) and −0.225 ZL (256). Where continuity was unknown it gave +15.741 (44) and +8.667 (96). Missing verification cannot identify an actual interruption. TRAIN and released VAL also differed, especially ZL (+6.520 and −3.140). Each subset uses its own sheet weights. The [structural tables](unspaced_end/tables.md) retain P class, width, number of controls, original split and donor locations including mixtures. Among 545 IT and 352 ZL endings only 11 and four respectively matched exclusively at reference line ends. Most matched at more than one location category.

## The two recordings share only part of the evidence

Of 2,979 ordinary addresses ZL had one with no IT counterpart. 1,932 passed both quality filters and matched P class. Another 577 differed in letters. Of 1,355 equal streams, 1,042 had neither query, 67 only IT and six only ZL. Among 240 joint queries no final spans differed and 15 had different control spans. This leaves 225 rows (298 controls) across 38 sheets, all P0, including 166 strict ZL and 59 waived. Requiring identical slot boundaries throughout gives 179 rows on 36 sheets, including 152 strict ZL and 27 waived.

On the 225 shared positions S differed with each edition's own donors (+4.420 IT, +2.391 ZL). Restrict donors to the 1,355 equal letter streams and S agrees exactly (+2.573). On the 179 stricter rows the corresponding results are +2.096 and +0.118 with own donors, +1.357 in both with common donors. With common donors on the 225, five queried slots had D availability only in IT and four had P availability only in ZL. The independent legal-reading check traced every difference to a contributing donor with different recorded boundaries or certainty. Agreement after forcing identical letters and offsets is a consistency check. The two recordings cannot serve as independent validation.

## What the controls established

On the masked layouts with the same widths, ending characters and shared random draws where applicable, private tokens were much more frequent at endings in the planted case (.65 versus .10). Ordinary tokens could still be unique to one sheet. All 20 paired draws passed jointly. The uniform .20 rival gave one call per edition, zero jointly. The sheet-specific .10 or .60 rival gave one call per edition and one jointly. This meets the 16 and one limits. The joint Wilson 95% ranges are respectively 83.9–100%, 0–16.1% and 0.9–23.6%. Mean planted S differences exceeded 53 points. This establishes sensitivity to a large constructed difference only.

The [invented readable stream](../tools/ue_controls.py) held 400 draws per sheet on 16 separate sheets. At width 39, greedy whole-word wrapping admitted 183/890 lines (20.56%). Cutting the identical stream at fixed columns admitted 82/864 (9.49%). Exchangeable matched roles retained 183/890. Fixed columns gave D +0.893 points, the others zero. Every S comparison and all 199 rearrangements per panel tied at zero with either reference treatment. The small common vocabulary saturated substring support. These examples demonstrate changed selection without establishing a systematic direction for S.

An exact example explains the ambiguity. At width 11 the text “mix rye bread” yields “mix rye bre” under column cutting, while whole-word wrapping moves bread to the next line. Against “meal rye” the ending bre is unfamiliar and rye familiar. Against “meal bread” the signs reverse. Equal conditional absence probabilities would give zero expected difference. The examples do not identify the cause of the manuscript pattern.

## Exposure and restart

Admission 2847b4e06f, registration bd4d70a191, lock 7cbd059269, controls 1f175a0cef and sole measurement b353a0ecd4. Input pins, [masked opportunity](unspaced_end/counts.json), losses and outcome-free diagnostics check document the sequence. The 74-group positive list and E2412 indexed reader, E2414 order checks and E2418 strict/spacing definition applied throughout. Each edition supplied all admitted P0/P1 rows. Of 2,512 IT and 1,944 ZL donors, 545 IT lines (746 comparisons, 43 sheets) and 352 ZL lines (476 comparisons, 39 sheets) supplied primary queries, each spanning 15 gatherings. Of those, 219 and 144 were in gathering 20. ZL included 1,093 strict and 851 waived donors. Among the latter 556, 196, 79, 14, 3, 2 and one had respectively one through seven doubtful divisions. IT was strict throughout.


The direct isolated auditor command failed at import before reading receipts. [Failure and correction](unspaced_end/audit_entry.md) preserved. The local wrapper provided the same module path as the pre-freeze tests. The unchanged auditor verified exact inventories by all legal readings and direct substring search, omissions, common matches, 199 rebuilt and fixed disruptions per reading and the decisions. Additional independent arithmetic verified both coherent endpoints. No documentary or simulated measurement repeated.

All measurement stages spent. No pending review. To verify saved receipts only, stop if any command fails.

```
python -I -B tools/check_development_groups_20261220.py
python -I -B -S tools/ue_check_saved.py test
python -I -B -S tools/ue_check_saved.py audit
python -I -B -S tools/ue_witness.py
python -I -B -S tools/ue_tables.py check
```

