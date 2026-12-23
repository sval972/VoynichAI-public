_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# Which adjacent positions correspond across two recordings?

21 December 2026 · Internal measurement · **The biggest strict loss came from requiring equal word counts.** Of 6,608 strict equal-rank matches, 6,593 survive every shortest literal comparison. Another 749 windows can be paired on lines with unequal counts. The local inventory has much more missing information. Preserve each reading's own population for analysis. Use this position-only index as a design resource, with recorded ambiguity and selection. No new study or score.

## Selection before comparing strings

[Original coverage](SHEET_PAIR_COVERAGE.md) · reconstruction with full strata. Each row counts adjacent windows. The last five columns partition each reading's own pool in order. Other record absent means the address is missing. No window means the record exists but has no usable pair. Unequal means both have windows but recorded slot counts differ. Veto means equal counts but the counterpart rejects this start.

|Mask|Own pool TRAIN + VAL|Absent|No window|Unequal|Veto|Shared ordinal|
|---|---:|---:|---:|---:|---:|---:|
|Strict IT|12,676 + 6,826|0|11,811|1,083|0|6,608|
|Strict ZL|4,977 + 2,663|10|22|1,000|0|6,608|
|Local IT|12,876 + 6,862|0|390|6,215|2,261|10,872|
|Local ZL|10,062 + 5,226|10|138|4,262|6|10,872|

[Earlier census](WHOLE_WORD_COPY_DISPUTE_FEASIBILITY.md) joined eligible P0/P1 records by locus. Its 1,096 shared (139 unequal) and 1,419 one-sided eligible lines reproduce from the pins. All shared kinds agree. E2412 additionally rejects six ZL annotation records here, three equal and three unequal. That leaves 954 equal and 136 unequal strict lines. For local eligibility 1,745 equal and 731 unequal lines have windows on both sides.

|Pool|TRAIN / VAL|Sheets|Largest sheet loss / top five|Hands 1, 2, 3, 4, 5, unknown|Sections B, H, P, S, T, unknown|
|---|---:|---:|---:|---|---|
|Strict IT|12676 / 6826|46|2014 / 7986|3986,4473,9673,195,46,1129|3387,4032,892,9379,488,1324|
|Strict ZL|4977 / 2663|45|799 / 3156|1666,1760,3657,128,15,414|1431,1669,307,3513,178,542|
|Local IT|12876 / 6862|46|2024 / 8021|4084,4527,9757,195,46,1129|3393,4094,910,9463,554,1324|
|Local ZL|10062 / 5226|46|1591 / 6237|3185,3433,7579,179,32,880|2567,3067,826,7344,425,1059|
|Strict ordinal|4208 / 2400|45|666 / 2703|1474,1505,3142,89,15,383|1226,1485,253,3021,151,472|
|Local ordinal|6994 / 3878|46|1050 / 4443|2259,2601,5271,106,20,615|1999,2358,448,5069,277,721|
|Strict aligned|4761 / 2581|45|771 / 3045|1598,1685,3522,119,15,403|1379,1599,292,3385,165,522|
|Local aligned|7519 / 4158|46|1239 / 4973|2225,2659,5881,137,20,755|2123,2268,431,5675,288,892|

Section uses the single agreed page code, leaving mixed or absent codes unknown. Local admission adds 236 IT windows but 7,648 ZL, including 3,922 ZL in Hand 3. Five sheets supply 42.6% of the local aligned inventory. The views and nested masks share material.

## Whole-line correspondence

[Locked rules](../experiments/ADJACENT_ALIGNMENT.md) · sensitivity and per-sheet counts. Align the two entire character sequences with spaces removed and first words retained. An optimal path must consume each IT character exactly once. Prefix and suffix distances tell which deletion or diagonal steps can do that at minimum total cost. A single possible diagonal and no deletion make that step compulsory. Require compulsory first and last diagonals in **both** words of an adjacent pair. For a disputed old match, compel all distinct endpoint steps together in order and minimize each intervening segment separately. Equality to the original optimum proves some path works. A cheaper unrestricted path or incompatible steps make that pairing impossible under the chosen rule. We checked the reverse orientation too.

|Mask, substitution cost|Old supported|Some paths only|No path at optimum|Opaque|Added shifted on equal count|Added unequal count (shifted)|Total aligned|Both word spellings unchanged / at least one changed|
|---|---:|---:|---:|---:|---:|---:|---:|---:|
|Strict 1|6593|11|4|0|0|749 (339)|7342|6808 / 534|
|Strict 2|6422|178|8|0|0|716 (321)|7138|6799 / 339|
|Local 1|8759|20|84|2009|39|2879 (1387)|11677|10844 / 833|
|Local 2|8543|225|95|2009|34|2791 (1341)|11368|10827 / 541|

First four columns sum to the old denominator. Only supported plus added gives the new total. Local had 377 equal and 185 unequal lines with at least one opaque segment, carrying 4,583 IT and 3,005 ZL eligible windows. All were left unaligned. Among the remaining 1,914 local lines, 1,907 yield universal windows under cost one. Strict yields 1,088 of 1,090. Plain material touching doubtful spaces supplies character order only. On equal-count local lines, 25 IT and 39 ZL previously shared starts now pair with another rank under cost one (20 and 34 under cost two). No start has two universal partners in a given rule. Cost rules share 7,138 strict and 11,368 local windows, with 204 and 309 unique to cost one and none unique to cost two. This nesting is empirical. Neither cost assigned a different universal partner to the same start accepted by both.

## What this does and does not verify

[Previous rule](../experiments/E1603_SHARED_NEAR_PROTOCOL.md) used 679 common TRAIN tails with initial words removed. [E1660](E1660_PAIRED_STRETCH_REPORT.md) required spelling agreement for its main 67 informative words. [E1711](E1711_PREFIX_RUN_SEPARABILITY_REPORT.md) had 3,815 exact neighboring pairs in the earlier alignment. [E1327](E1327_COMMON_LOCATION_FITS_REPORT.md) showed that harmonizing training locations could shrink an apparent difference between models. [E2307](E2307_TRANSCRIPTION_CUT_ALIGNMENT_REPORT.md) mapped FSG cuts under learned conversion, a different directional question. [Span limits](SPAN_LIMITS.md) explain why even identical strings need not cover the same physical writing. This inventory extends the alignment scope, without revising any outcome.

On inventions, `ab|c|d` and `a|bc|d` have identical joined letters and counts but neither old window corresponds. Against `a|b|c|d`, the final two words of the first line do correspond despite different totals. If one unit emits a versus ab and the next emits bc versus c, the unique zero-cost path joins the b across true unit ownership and projects the first cut to the wrong place. Ambiguity or rule failure cannot settle which editor is right.

## Exposure and restart


Passed 57,800 binary-string partition comparisons against direct enumeration through four characters, plus reversal, long insertion, singleton, tie, segmentation, opaque, invalid-mask, excluded-address and mapping checks. Ran `python -I -B tools/check_development_groups_20261220.py` then `python -I -B -S tools/adjacent_inventory.py inventory` once. **Restart with verification only**, `python -I -B -S tools/adjacent_inventory.py verify`. The sorted 2,476-entry index digest is `7b84307f1ae9622023dc3aec35bc6f4fddaeaf0053f9003e26ccc9f3cffbc857`. Each entry stores address, provenance and both masks. Null alignment means opaque. Otherwise pairs are zero-based IT and ZL starts per cost, ambiguous lists give old ranks possible on some paths. Strict is the subset with both rules strict. No individual spelling flags or manuscript strings. Verification checks digest, keys, masks, exclusions, order, collisions and aggregate accounting from the index without reopening wording. No new registration or new experimental conclusion.
