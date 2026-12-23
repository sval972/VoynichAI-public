_Edited archive copy. Some lines were omitted. See [edition notes](../../EDITION.md)._

# Five possible pairs · 21 December 2026

**Five disjoint sheet pairs at best, drawn from four gatherings.** One missing or tied pair leaves the ideal one-sided resolution at 1/16. Removing gathering 3 leaves only three pairs. This is a capacity calculation before seeing any trait. No drawing, ownership, spelling, reader or outcome was used.

Earlier work matched [entire configurations](../PHASE1_FINITE_VOCABULARY_AND_HERBAL_SUPPORT.md), [two leaves within one sheet](../PLANT_SWAP_DESIGN.md), or [opposite orientations](../unseen/FACES.md). Here two different sheets in one gathering supply **one side each**, with identical face, attributed hand in both sources, Currier variety, original split and width bin. Each side needs at least 44 locally usable E2412 positions in each reading. Bin = floor(smaller count / 44). All 80 sides have known, concordant hand codes. 37 pass width in both views, 10 pass only in IT and 33 fail in both. The 37 are on 18 of 25 sheets. No completion of missing fields.

| Gathering | Eligible sides | Sheets | Side alternatives | Distinct sheet edges | Disjoint pairs | Total after omission |
|---|---:|---:|---:|---:|---:|---:|
| 1 | 0 | 0 | 0 | 0 | 0 | 5 |
| 2 | 4 | 4 | 1 | 1 | 1 | 4 |
| 3 | 12 | 4 | 8 | 5 | 2 | 3 |
| 4 | 5 | 2 | 0 | 0 | 0 | 5 |
| 5 | 4 | 2 | 0 | 0 | 0 | 5 |
| 6 | 6 | 3 | 2 | 1 | 1 | 4 |
| 7 | 6 | 3 | 2 | 2 | 1 | 4 |
| 8 | 0 | 0 | 0 | 0 | 0 | 5 |

There are 13 eligible side pairs on nine sheet edges. All match hand 1, variety A, bin 1. In gathering 3 just four combinations can reach two disjoint pairs. Gathering 6 offers two choices on the same edge. Both choices in gathering 7 need the same sheet. There are 16 ways to reach five pairs. They are alternatives using the same material. The ledger retains every side and edge, its metadata, and all maximal-size choices by zero-based alternative index. Within each gathering the [counter](../../tools/ending_faces.py) enumerated subsets of sheet edges without reused endpoints, and independently selected one stratum per eligible sheet and summed the integer halves of the stratum sizes. The latter is exact since unused sheets can be assigned any eligible stratum without reducing the maximum. The two methods also agreed on 364 invented layouts.


Guarded [80-side input](../../tools/plant_swap_support.py), frozen by admission pins, after the 74-group check. No new image access. To check the saved ledger only, use `python -I -B -S tools/ending_faces.py verify`.
