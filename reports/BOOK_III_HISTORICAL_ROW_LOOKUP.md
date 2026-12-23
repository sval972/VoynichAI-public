# Can Hermes's modern key read a word copied from the 1613 table?

**A unique match can return the wrong plaintext letter.** Print page 463, right column, pairs `badan` with F. In the corresponding record of Hermes's unedited key the same word occurs at L. Searching every modern column still returns only L. The reader would have no ambiguity warning.

The unit is one of 3,168 printed cells. Only the word, plus its physical column in the first condition, goes into the lookup. The printed letter is used afterwards for grading. Blank candidate sets, several distinct candidate letters, and several matching cells all carrying the same letter have different consequences. No decoder training, spelling repair or modern-key supplementation was allowed. Both editions and their positional differences were known. The request and both lookup rules were committed before counting at `14959d8906`. [Frozen rules](../literature/notes/BOOK_III_ROW_LOOKUP_FREEZE_2026-11-28.md)

| Exact lookup result | Corresponding column known | Column unknown |
|---|---:|---:|
| Correct unique plaintext letter | 2,948 | 2,644 |
| Wrong unique plaintext letter | 40 | 36 |
| Several letters, including the printed one | 1 | 306 |
| Several letters, excluding the printed one | 0 | 4 |
| No modern match | 114 | 137 |
| Corresponding column absent from key | 24 | — |
| Unresolved historical reading | 41 | 41 |
| **All printed cells** | **3,168** | **3,168** |

After reconciling the five-cell reading, 3,127 cells supply 2,862 distinct exact spellings. Among correct unique decodings, the known-column set contains 2,699 distinct spellings and the unknown-column set contains 2,550. Among wrong unique decodings the counts are 39 and 35 distinct spellings respectively. The same printed spelling can carry different letters elsewhere. In the all-column search, 185 correct unique and five wrong unique results each come from multiple modern cells agreeing on a single letter. The 24 `vad` cells have no corresponding modern column. Every one also lacks an exact match when the entire key is searched.

| What the reader encounters | Printed locator and outcome |
|---|---|
| Absent spelling in an available column | Scan 465, left, X, `abrax`. Neither search finds a candidate. |
| Wrong unique plaintext | Scan 465, right, F, `badan`. Both searches return only L. The two five-row blocks for the n and s endings trade places in print and modern key. |
| Several possible letters in the same modern column | Scan 506, left, F, `baschar`. The modern record repeats it at F, G, H, I and K. |
| Knowing the column resolves an ambiguity | Scan 466, middle, Q, `pasal`. The modern column gives Q alone. Pooling the key gives L and Q. |
| Several candidates, all wrong | Scan 470, right, X, `medal`. The modern column gives L. Three cells across the key give L or Q. The next three printed rows show the same problem for `medel`, `medil` and `medol`. |
| Several matching cells falsely agree | Scan 480, middle, physical rank 23, printed Y, `medin`. All three modern hits say Z. |

The reference letter follows visible type. Scan 474 right rank 23 prints X in the usual Z position, scan 480 middle rank 23 prints Y there, and scan 485 right rank 24 repeats Z in the usual W position. Using physical rank alone would move two wrong unique cells to correct unique in each condition. The third spelling, `fodruy`, is absent either way. The duplicated *column* heading 2 on scan 477 does not shift the known-column alignment. Abbreviation strokes, the two prefix-only cells and a difference between prior readings of s/f in the first column of scan 490 prevent treating all compressed source entries as exact spellings.

**Admissible historical controls.** For a known-column control use only cells whose `known_verdict` is `correct unique`. For a control that withholds the column use only `unknown_verdict = correct unique`. Preserve the scan, physical column, printed selector and verified surface for each enrolled item. Check the complete modern candidate-letter set in the intended condition. For a test that requires independent observations, repeated carriers or repeated key entries need separate handling. A same-edition key or a corpus sampled from only successful cells answers a different question. The ledger records **every wrong unique case**, including exact word, printed letter and returned letter. The historical review left all five queried cells with unresolved exact spellings. Its additional alternatives change none of these classifications. Cell ledger

The numerical audit linearly scans all 3,144 modern key cells for each known spelling and checks every candidate set, hit count and verdict against the indexed lookup. For a one-cell replay, find every literal `badan` in the CSV, read its column header, and compare it with F beside the word in the printed right column. The census measures cross-decoding of these dependent sources with equal weight for each physical cell. It gives no estimate of accuracy for natural messages and uses no Voynich data. Historical key receipt · [Lookup](../tools/book_iii_row_lookup.py) · [Independent replay](../tools/book_iii_row_lookup_audit.py) · [Complete historical collation](E2373_STRASBOURG_PRINT_ADDENDUM.md)
