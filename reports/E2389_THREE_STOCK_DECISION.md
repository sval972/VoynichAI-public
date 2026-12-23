_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E2389 decision · 1 December 2026

**A single table with 44 entries per role is too small for the agreed spellings on this development panel.** At least one of its prefix, middle or suffix stocks needs **66 entries under literal EVA**, or **67 when the established compound signs must stay intact**. Explicit dictionaries of width 103 suffice under both conventions. The exact minimum remains between those bounds.

### What the comparison allowed

Rugg illustrated 11 rows with four prefix–middle–suffix triplets per row. We allowed an arbitrary string in each cell, any choice of two cuts per word, and free recombination across all rows. An empty string occupied an entry whenever used in a role. The table could also generate extra words. This gives the stationary fragment more freedom than a physical grille. The previous exclusions of specified cell contents did not settle this version.

One pooled table had to reconstruct the distinct agreed spellings on 26 complete eligible parchment sheets. Of 17,595 structural slots on 1,999 potential prose lines, 4,980 slots on 640 lines satisfied the paired strict-line rules (28.3%). IT and ZL agreed at 4,796 of them and differed at 184. Equal line counts and word ranks can still misalign a pair. Strict enrollment may favor regular spellings. The two witnesses are related, and the TRAIN and VAL sheets had prior research exposure.

### Certified bounds

Width means the size of the largest of the three dictionaries. The first interval comes directly from each panel. The second also uses checked inclusions between panels. In the last two columns only the lower bound changes. The full constructive upper remains valid after deletion.

| Panel | Distinct types | Direct interval | Interval after transfers | Lower after any one omission | Lower after any 2% omissions, rounded up |
|---|---:|---:|---:|---:|---:|
| Agreed, literal | 1,733 | 66–104 | **66–103** | 66 | 55 (35 types) |
| Agreed, compound | 1,733 | 67–103 | **67–103** | 67 | 56 (35 types) |
| IT, literal | 1,829 | 70–108 | 70–108 | 69 | 58 (37 types) |
| IT, compound | 1,829 | 71–109 | 71–109 | 71 | 59 (37 types) |
| ZL, literal | 1,818 | 70–109 | 70–109 | 70 | 58 (37 types) |
| ZL, compound | 1,818 | 72–110 | 72–110 | 71 | 60 (37 types) |

The registered joint rule required the lower bound to exceed 44 in **both agreed panels**. It also clears 44 in every reported deletion sensitivity. The one tightening comes from expanding the compound cover into original characters. Its three stocks have 102, 102 and 103 distinct pieces. The audit reconstructed each enrolled type under that transfer. A spelling seen at 121 agreed slots admitted another division at the same constructive compound width. This illustrates why a feasible cut supplies no independent word-part interpretation; the optimum itself is unknown.

### Why the lower bound holds

Every legal division of a word incurs a charge on its three pieces. For a proposed width, the checker calculates the cheapest division for each word and the most the three stocks together could pay. When the sum of cheapest divisions exceeds that budget, every possible segmentation at that width fails. For omissions the checker first removes the most costly words. All these comparisons use integers. The upper proof works in the opposite direction by supplying actual stocks and a split that exactly reconstructs each type. The search only proposed certificates. A separate SQL join rebuilt the frame inventory, and a checker independent of the optimizer replayed the charges, reconstructions and panel transfers. [Registered design](../experiments/E2389_THREE_STOCK.md) · [Revised rules](../experiments/E2389_R02.md) · Audit

### Context and execution

The planted three-stock generator recovered its known optimum of **13** for 1,733 types. On equal-size Latin inventories, the certified intervals were **198–290** for Caesar and **264–380** for Vitruvius. These context samples differ in spelling, alphabet and genre. They establish no language decision. Each source passed byte verification against its receipt in `forward_column_controls.words` before normalization. All nine panels ended normally. The ledger charged 96.4 seconds of search, with a maximum observed combined working set of 454.0 MiB. No panel reached a cap.


**Decision.** Close E2389. Reproducing every enrolled spelling with one stationary table under these rules requires greater capacity than the illustrated fragment. Larger or changing tables, different transcription units, and rules that edit or insert words fall outside the result. Explaining how words were physically produced, predicting spellings on new sheets, or assigning meanings would each require separate evidence.
