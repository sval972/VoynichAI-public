_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# Do separated signs predict a missing letter in an unseen word?

**Historical decision, 2 December 2026.** Contiguous spelling context predicted the hidden sign more often than the separated-pattern learner in both Syriac and Quranic Arabic. It also nominated a training word with the correct annotated root more often in each language. Close this implementation for Voynich transfer. The experiment establishes how these predictors performed on written forms with their pointing removed. The two historical languages have independently annotated roots.

| Language and endpoint | Eligible types | Separated | Position | Immediate neighbors | Nearest spelling | Contiguous context | Separated minus strongest rival |
|---|---:|---:|---:|---:|---:|---:|---:|
| Syriac, exact sign | 1,800 | 417 (23.2%) | 250 | 430 | 545 | 553 (30.7%) | −7.56 pp |
| Syriac, nominated donor shares the known root | 1,619 | 285 (17.6%) | 2 | 136 | 333 | 441 (27.2%) | −9.64 pp |
| Arabic, exact sign | 1,592 | 278 (17.5%) | 176 | 359 | 392 | 405 (25.4%) | −7.98 pp |
| Arabic, nominated donor shares the known root | 1,387 | 212 (15.3%) | 2 | 150 | 257 | 364 (26.2%) | −10.96 pp |

**What the predictor saw.** The custodian held entire chapters aside, filtered out every held complete spelling already attested in the fitting chapters before capping the fit vocabulary, then exposed 6,500 shuffled fit types per corpus. For each new type an address-based rule hid one interior position. Inference received anonymous sign sequences with a single hole. The learner ranked candidate sign positions in training words using ordered matches with two or three visible anchors and at least one skipped position. Four rivals saw exactly the same input. Every method voted from its eight strongest training types including cutoff ties, abstained on tied sign votes, and nominated its highest-ranked donor supporting the winning sign. All methods excluded predictions that completed a fit type. This last restriction uses the stated new-type enrollment condition. [Frozen rules and prior comparisons](../experiments/ROOT_AND_ABBREVIATION_HISTORICAL_CONTROLS.md)


**Coverage and uncertainty.** The separated learner answered 1,436/1,800 Syriac and 1,287/1,592 Arabic questions. Abstentions earned zero. On new spellings with known roots it predicted 390/1,619 and 261/1,387 signs, respectively. On genuinely unseen roots it predicted 27/179 and 12/174. In each language one additional type had an ambiguous held root and one had a root supported only by ambiguous fit annotations. Arabic also had 29 types without a known root. After masking, 22 Syriac and 47 Arabic types had the same visible query as another type with a different answer. Thirty-four Arabic types each combined more than one source spelling under normalization. Suppressed vowels, marks and other distinctions outside the written target received no credit.

| Gain over the best rival, percentage points | 95% interval resampling chapters | 95% interval resampling root families |
|---|---:|---:|
| Syriac exact sign | −10.22 to −5.82 | −10.07 to −5.40 |
| Syriac root donor | −12.48 to −7.15 | −12.49 to −6.81 |
| Arabic exact sign | −10.91 to −5.77 | −10.47 to −5.56 |
| Arabic root donor | −13.70 to −8.41 | −13.75 to −7.90 |

The frozen criterion required a gain of two percentage points on both endpoints in each corpus and a positive lower limit under both clusterings. Each of 1,000 resamples recomputed the strongest rival. The historical panels covered 52 Syriac chapters and 23 suras. The root-donor comparison contained 549 known root groups in each corpus. These are chapters and related words within each edition, with shared textual history.

**Checks on the interpretation.** In each generated inventory, 96 known stems occurred with five fit templates and one held template. With the central sign hidden the separated learner abstained 96/96 times both for interleaved radicals and for intact stems with surrounding affixes. The contiguous rival recovered 16/96 in each. On the matched historical controls, tail exchanges preserved each position's adjacent-sign counts, endpoints, lengths and novel-type status. They changed 1,097/1,800 held Syriac forms and 886/1,592 Arabic forms. The separated and contiguous methods recovered 278 versus 421 signs in Syriac and 221 versus 332 in Arabic. Root labels on exchanged forms denote the donor construction only. Generated controls · Complete grades, coverage and cluster estimates

A second implementation reproduced all 20 model-by-panel sign, donor and coverage tallies. It verified the matched controls' exact length and positional sign and adjacent-pair margins on both fit and held partitions. Independent replay

The observable needed for transfer was an advantage on both exact sign prediction and independent root identification in held historical forms. Both comparisons favored a simpler rival. No native word selection, methods submission or study registration follows.
