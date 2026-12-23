_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# Most automatic changes spoiled words that were already correct

**15 December 2026 · Park this spelling predictor.** No Latin dossier or French group gained more correct changes than errors. The two-frame reader beat the frequency rule, but lost to leaving words alone and to changing only words with a single longer candidate. These comparisons held after removing any one group's scores.

In Latin, 977 of 1,687 calls changed a word that the editor left alone. In French, 1,019 of 1,248 did. The reader restored some exact longer forms, yet seeing the same spelling relation in two other frames rarely identified a word that needed that change. Even with no penalty for refusals, the total net was −1,239 and −984 respectively.

## Which words were offered?

Every fitting word was a query. The reader saw only anonymous written words from **other** fitting groups and one query at a time. For each distinct longer word, one and only one site had to replace one symbol by two to four, retaining at least one symbol. The primary method required exactly one candidate with the same replacement on two other distinct literal flank pairs. Each supporting relation also had to have a unique site. A selects the sole candidate without requiring supporting frames. B selects the unique most frequent candidate. All methods leave the spelling unchanged on abstention. Unseen means the exact short input was absent outside its own group. This subset overlaps the full table.

| Scope | Words | Changed | Candidates 0 / 1 / multiple | With two frames 0 / 1 / multiple |
|---|---:|---:|---:|---:|
| Latin | 9420 | 4039 | 3930 / 1140 / 4350 | 5411 / 1687 / 2322 |
| Latin unseen | 3081 | 1354 | 2201 / 380 / 500 | 2609 / 296 / 176 |
| French | 10103 | 1787 | 3100 / 777 / 6226 | 4447 / 1248 / 4408 |
| French unseen | 3524 | 706 | 2097 / 458 / 969 | 2650 / 477 / 397 |

## Exact changes and errors

C counts exact restorations. W counts wrong changes when a change was needed. F counts false changes to unchanged words. Net is C minus W and F. Precision divides C by calls, coverage divides calls by all words, and recall divides C by all changed words. A dash indicates undefined precision. The final column counts correct calls whose target was written elsewhere but never independently unchanged there.

| Scope | Rule | Calls | C | W | F | No call | Net | Precision | Coverage | Recall | No unchanged witness |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Latin | Two frames | 1687 | 224 | 486 | 977 | 7733 | -1239 | 13.28% | 17.91% | 5.55% | 0 |
| Latin | A sole | 1140 | 195 | 382 | 563 | 8280 | -750 | 17.11% | 12.10% | 4.83% | 0 |
| Latin | B frequent | 4597 | 294 | 1389 | 2914 | 4823 | -4009 | 6.40% | 48.80% | 7.28% | 0 |
| Latin | Copy | 0 | 0 | 0 | 0 | 9420 | 0 | — | 0.00% | 0.00% | 0 |
| Latin unseen | Two frames | 296 | 47 | 88 | 161 | 2785 | -202 | 15.88% | 9.61% | 3.47% | 0 |
| Latin unseen | A sole | 380 | 56 | 128 | 196 | 2701 | -268 | 14.74% | 12.33% | 4.14% | 0 |
| Latin unseen | B frequent | 714 | 69 | 263 | 382 | 2367 | -576 | 9.66% | 23.17% | 5.10% | 0 |
| Latin unseen | Copy | 0 | 0 | 0 | 0 | 3081 | 0 | — | 0.00% | 0.00% | 0 |
| French | Two frames | 1248 | 132 | 97 | 1019 | 8855 | -984 | 10.58% | 12.35% | 7.39% | 0 |
| French | A sole | 777 | 62 | 102 | 613 | 9326 | -653 | 7.98% | 7.69% | 3.47% | 0 |
| French | B frequent | 5887 | 215 | 601 | 5071 | 4216 | -5457 | 3.65% | 58.27% | 12.03% | 0 |
| French | Copy | 0 | 0 | 0 | 0 | 10103 | 0 | — | 0.00% | 0.00% | 0 |
| French unseen | Two frames | 477 | 65 | 44 | 368 | 3047 | -347 | 13.63% | 13.54% | 9.21% | 0 |
| French unseen | A sole | 458 | 47 | 75 | 336 | 3066 | -364 | 10.26% | 13.00% | 6.66% | 0 |
| French unseen | B frequent | 1101 | 69 | 164 | 868 | 2423 | -963 | 6.27% | 31.24% | 9.77% | 0 |
| French unseen | Copy | 0 | 0 | 0 | 0 | 3524 | 0 | — | 0.00% | 0.00% | 0 |

Every exact call had an independent unchanged attestation elsewhere in this fitting sample. That check was made after prediction. The earlier [conditional ceilings](H003_WRITTEN_FRAME_CAPACITY.md) used knowledge of the answer. The two-frame method realized 224 of the 496 Latin and 132 of the 422 French opportunities. Neither denominator was used to select or reveal queries.

## Group coverage and decision

Each primary mean gives equal weight to every group's net divided by all its words. The unseen subset is descriptive. A positive required at least two positive groups per collection and strict advantage over each comparator on all words, including every deletion. No training or prediction was repeated for the deletions.

| Scope | Rule | Groups | Any call | Any exact | Net positive | Mean per word |
|---|---|---:|---:|---:|---:|---:|
| Latin | Two frames | 20 | 20 | 19 | 0 | -0.14036 |
| Latin | A sole | 20 | 20 | 19 | 0 | -0.08054 |
| Latin | B frequent | 20 | 20 | 19 | 0 | -0.42707 |
| Latin | Copy | 20 | 0 | 0 | 0 | 0.00000 |
| Latin unseen | Two frames | 20 | 19 | 13 | 0 | — |
| Latin unseen | A sole | 20 | 20 | 11 | 0 | — |
| Latin unseen | B frequent | 20 | 20 | 11 | 0 | — |
| Latin unseen | Copy | 20 | 0 | 0 | 0 | — |
| French | Two frames | 6 | 6 | 6 | 0 | -0.09593 |
| French | A sole | 6 | 6 | 6 | 0 | -0.06798 |
| French | B frequent | 6 | 6 | 6 | 0 | -0.56145 |
| French | Copy | 6 | 0 | 0 | 0 | 0.00000 |
| French unseen | Two frames | 6 | 6 | 6 | 0 | — |
| French unseen | A sole | 6 | 6 | 5 | 0 | — |
| French unseen | B frequent | 6 | 6 | 6 | 0 | — |
| French unseen | Copy | 6 | 0 | 0 | 0 | — |

| Collection | Two frames minus | Mean gain | Single omission range | Positive omissions |
|---|---|---:|---:|---:|
| Latin | Copy | -0.14036 | -0.14307 to -0.13853 | 0/20 |
| Latin | B frequent | 0.28671 | 0.28361 to 0.28920 | 20/20 |
| Latin | A sole | -0.05983 | -0.06174 to -0.05683 | 0/20 |
| French | Copy | -0.09593 | -0.09921 to -0.09346 | 0/6 |
| French | B frequent | 0.46552 | 0.45379 to 0.48105 | 6/6 |
| French | A sole | -0.02795 | -0.03252 to -0.02490 | 0/6 |

## Scope and verification

The [protocol and scripts](../experiments/H003_ANONYMOUS_RETRIEVAL.md) were frozen at `74483f7ef3`. The [written-only process](../tools/h003_retrieve.py) checked the original digests and retained 1,954 Latin and 2,722 French fitting runs. It sealed both ordered call streams at `82b12e0c89` before the [grade process](../tools/h003_retrieve_grade.py) freshly verified both seals and projected fitting editorial words. The [separate check](../tools/h003_retrieve_checks.py) reconciled all denominators with earlier counts and recomputed exact rational contrasts, omissions and the decision. Invented exercises covered 2,187 multisets, 120 relabelings, both side orders with unreadable excluded arrays, group exclusions and ties. Commitments · Numeric group results

