_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# Historical calibration capacity and the six Gerard pairs

Vitruvius can supply one full-size calibration book without repeating a passage. Each page draws from one uninterrupted passage, and the pages progress in source order. Requiring a single uninterrupted passage for an entire book gives a different result. Three of the five authors can each supply 1,992 consecutive words, too few for either tournament reading mask. In the separate herbal pilot, none of the six chapter pairs produced incompatible prose predictions about the same visible trait.

## How much Latin fits?

The five inputs are Krohn’s 1912 edition of Vitruvius from the pinned Perseus TEI and four Latin Wikisource revisions. Both collections specify CC BY-SA 4.0. The revisions are Livy 278861, Sallust 280901, Caesar 247458 and Tacitus 169612. Column and copying controls previously used these editions. They supply different authors and works for this design, with prior exposure. E2405 uses four other source files. Only the five authorized bodies entered the new duplicate check, which found zero identical normalized 32-word windows within or between them. Shorter formulae may recur. Perseus attribution, version and hash · History revisions and hashes · [Earlier column roles](../tools/forward_column_controls.py) · [Earlier cycle control](CROSS_PAIR_CYCLE_DECISION.md)

The intake verified all 60, 61, 54 and 90 numbered chapters of the four histories. It retained paragraph body text, removed headings and numeric section locators, and treated marked lacunae, doubtful bracketed passages and unsupported alphabetic material as breaks. The Vitruvius projection traversed 799 paragraph elements in ten books. Book turns, quoted or foreign material, additions, deletions and gaps break the stream. Normalization follows the existing renderer. The counts depend on these editorial decisions. Every maximal run has a source range, an ordinal within its work and a length. [Source projection and actual renderers](../tools/phase1_latin_capacity.py) · Full run inventory

| Work | Body words | Runs | Longest run and source range | Complete layout rows from that run, plain / abbreviation / matched deletion / Naibbe / coordinate |
|---|---:|---:|---|---|
| Vitruvius | 56,886 | 441 | 1,102, VII preface §§1–16 | 183 / 183 / 183 / 459 / 252 |
| Livy I | 16,978 | 1 | 16,978, chs. 1–60 | 2,653 / 2,632 / 2,632 / 3,360 / 3,360 |
| Sallust | 10,501 | 21 | 2,016, chs. 51–53 | 308 / 307 / 307 / 737 / 424 |
| Caesar I | 8,095 | 21 | 1,732, chs. 40–49 | 271 / 269 / 269 / 648 / 364 |
| Tacitus I | 11,814 | 12 | 1,992, chs. 1–15 | 321 / 316 / 316 / 789 / 447 |

For 1,992-word windows, Livy supplies 14,987 possible starts or eight nonoverlapping passages, Sallust 25 starts or one passage, and Tacitus one start. Other works have none. Two authors can share a length of 2,016, four a length of 1,732 and all five a length of 1,102. Using exactly the first 1,992 words of the designated runs yields 303 common complete rows across the three authors and all five encoders. Even before the generated-word filters, only 154 IT and 72 ZL opportunities lie in that prefix. An optimistic bound credits every word a trailing space and allows the cheapest eligible rows to be selected anywhere. Among the four authors other than Livy, even the largest uninterrupted printed stock can fill at most 568 IT or 464 ZL rows. The minimums are 1,777 and 777. Exact window counts · Support and consumption at the common endpoint


The original instrument chooses a source start at each page. A second intake preserves uninterrupted text within each page and moves forward through the source for the next. All five encoders receive the same start and available passage on a given page. The allocator reserves the maximum number of source words actually consumed by any encoder before advancing. A short run cannot be joined across an editorial break to finish a page. The same 3,360 row widths, paragraph ends and page turns apply throughout. Naibbe reads full batches of at least 55 input characters and discards unspent codewords at page turns. Faster-expanding encoders use shorter prefixes of the common passage. Requiring identical consumed endpoints would change the resulting layout. Allocation and source offsets · [Allocator and support checks](../tools/phase1_latin_pages.py)

| Work | Whole pages / rows | Distinct source words reserved | Words consumed, plain / abbreviation / deletion / Naibbe / coordinate | Fewest assessable lines across modes, IT / ZL |
|---|---|---:|---|---|
| Vitruvius | 152 / 3,360 | 20,567 | 20,353 / 20,567 / 20,567 / 7,850 / 14,925 | 2,308 / 985 |
| Livy | 137 / 2,631 | 16,969 | 16,889 / 16,969 / 16,969 / 6,683 / 12,347 | 1,682 / 721 |
| Sallust | 95 / 1,450 | 9,408 | 9,340 / 9,408 / 9,408 / 3,759 / 6,791 | 885 / 386 |
| Caesar | 84 / 1,124 | 7,185 | 7,146 / 7,185 / 7,185 / 2,924 / 5,229 | 670 / 286 |
| Tacitus | 101 / 1,711 | 10,536 | 10,474 / 10,536 / 10,536 / 4,194 / 7,630 | 1,098 / 480 |


## Can Gerard’s descriptions discriminate between pictures?

The selection used the six lowest SHA-256 values over the paired scan addresses among 32 committed, within-book pairs. The vocabulary and rule came from three exposed chapters outside those 32 and were committed before accessing the selected passages. For each of 12 chapters the reader received the first 44 eligible words of its description or remedy. It could call leaf form, root form, flower arrangement and habit with qualifying words occurring within a nine-word window. Each competing description was the other chapter in the same pair. The scorer had no image, page, plant name, field label or pairing. Preselection · [Frozen text rule](../tools/phase1_six_text.py)

| Paired printed pages | Getty scan IDs | Concrete calls across both descriptions | Incompatible calls on the same trait | Concrete remedy calls |
|---|---|---:|---:|---:|
| 1336 / 1489 | 1379 / 1532 | 0 | 0 | 0 |
| 662 / 1024 | 705 / 1067 | 1 | 0 | 0 |
| 1005 / 1232 | 1048 / 1275 | 2 | 0 | 0 |
| 927 / 753 | 970 / 796 | 0 | 0 | 0 |
| 1225 / 634 | 1268 / 677 | 0 | 0 | 0 |
| 1534 / 1509 | 1577 / 1552 | 0 | 0 | 0 |

**Zero of six pairs could grade a choice between opposing predictions.** Descriptions made 3 calls in 48 fields and remedies made 0 in 48. An abstention supplies no evidence that the plant lacks the trait. The finite vocabulary, removal of title words and 44-word limit constrain this result. The calls were committed independently of image custody. The remaining 26 pairs stay reserved, and this pilot closes before visual grading. Forecast commitment · All six decisions

The twelve original Getty pages in the public-domain 1633 edition all have printed numbers matching the selected TCP page, and each TCP chapter has one linked figure block. A single block sometimes depicts several isolated pieces. Six crops were technically available, five uncertain and one excluded. Scan 1048 has handwriting touching the central tip. Removing it also removes part of the depicted extremity. Scans 970 and 1577 contain detached components, 705 has writing close to a pale tip, 677 has a close top edge and 1268 loses fine detail in pale printing. The custody records distinguish these cases from complete contours. They retain the original scan and first crop, every mask rectangle and final pixel digest. PNG cards contain only image chunks. An exterior canary left each first crop byte-identical. No card from this selection went to a grader. Source receipts · TCP chapter and caption ownership · Page-by-page audit
