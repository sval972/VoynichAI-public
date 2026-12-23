_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# Existing Vitruvius counts do not locate four strict letter trials

The pinned 1912 Krohn edition of *De architectura* has ten books, 56,886 usable words under the earlier B3 renderer and 441 uninterrupted renderer runs. Those runs can span editorial paragraphs. Only books II and VII have any run of at least 768 **words**. Their lengths assure ample text under the old rendering. Runs with fewer than 768 words can still have many more than 768 letters. The ledger gives no normalized letter width by paragraph or first eligible 768-letter location in any book. No absence of actual technical Latin passages follows. Numeric inventory · Edition and reuse receipt

| Book | Runs | Longest run, words | Largest run with identical starting and ending section, words |
|---|---:|---:|---:|
| I | 54 | 524 | 68 |
| II | 33 | 875 | 86 |
| III | 43 | 764 | 84 |
| IV | 26 | 522 | 46 |
| V | 49 | 717 | 62 |
| VI | 27 | 714 | 51 |
| VII | 26 | 1,102 | 64 |
| VIII | 33 | 660 | 45 |
| IX | 59 | 541 | 98 |
| X | 91 | 478 | 119 |

The body inventory records first section, last section and word count. The 152-page calibration layout records renderer consumption, with 20,567 distinct source positions reserved in that earlier design. Neither gives the letter reader's paragraph eligibility, individual widths or earliest qualifying offset. The renderer folds j/i, k/c and w/uu. The letter reader lowercases, expands ligatures, uses NFKD and retains a–z. Its previous paragraph selection also screened quotations, content in other languages, short paragraphs and outer boundary paragraphs. Applying it to TEI requires a declared treatment of foreign/quoted material, notes, additions, deletions and gaps without joining the surviving fragments. [Renderer](../tools/phase1_latin_capacity.py) · [Exact-letter reader](../tools/phase1_lock_calibration.py) · [Previous allocation and exposure](PHASE1_LATIN_CAPACITY_AND_GERARD_PILOT.md)

