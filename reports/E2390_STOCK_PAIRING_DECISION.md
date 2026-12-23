_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E2390 · Can learned word pieces predict which endings go together?

**Close the tested rule.** The learner picked the observed pairing on 77 of 151 IT offers (51.0%) and 45 of 76 ZL offers (59.2%). Both witnesses had adequate support. IT lost to both simpler models. ZL beat both, but fell one correct offer short of the registered 60% accuracy threshold. The required joint result failed.


| Witness | Held slots | Used / unused slots | Distinct offers / contributing sheets | Three stocks | Positional trigram | Nearest training spelling | Gain over better baseline |
|---|---:|---:|---:|---:|---:|---:|---:|
| IT | 5,770 | 302 / 5,468 | 151 / 16 | 51.0% | 53.3% | 54.0% | −3.0 points |
| ZL | 2,324 | 152 / 2,172 | 76 / 11 | 59.2% | 50.0% | 51.3% | +7.9 points |

The stock learner made a definite choice on every offer. IT trigram and nearest-spelling ties numbered 91 and 65 respectively; ZL had 46 and 44. Each tie earned half credit. There were 4,780 IT and 1,820 ZL slots in initial pairs before filtering novelty, distinctness and reuse. The final offers used 5.2% and 6.5% of held slots. ZL cleared the 60-offer support floor by 16. The five-point gain and 60% accuracy were required separately in each witness.

**Dependence on sheets.** Nine complete all-TRAIN sheets were reserved for fitting, including an empty sheet. Seventeen different sheets supplied the original VAL faces. Four sheets contributed 73.9% of IT and 69.2% of ZL held slots. Sheet 20:107 alone held roughly 30% of each. Omitting any one contributing sheet left IT behind its better comparator (−7.7 to −0.4 points). ZL stayed ahead (+6.2 to +15.5 points). Omitting 20:107 left only 55 ZL offers. These omissions hold the fit and accepted offers fixed. They describe concentration and do not alter the decision.

**What calibration covered.** In both structural masks, 20/20 fresh generated books with the specified three-stock dependency passed, and 0/20 passed under each of two nulls. Both nulls lacked a dependency across the cut. On the historical technical control, Vitruvius, stock accuracy was 71.9% versus 63.7% for the better comparator in IT-sized data and 66.2% versus 59.7% in ZL-sized data. Diplomatic charter spelling also carried predictive structure (71.4% versus 68.9%, and 69.3% versus 63.4%). A predictive advantage can therefore arise in ordinary writing. The models and known-answer results estimate neither a physical production mechanism nor a language. IT and ZL describe related readings of an exposed development panel. [Control design](STOCK_PAIRING_CONTROL_DESIGN.md) · Original external results · Historical context

**Decision for research.** These whole-sheet results give no joint basis for using this learner to select previously unseen spellings. The paired historical and token-error corollaries stand on their own. E2389's capacity certificates remain valid.

### All fixed-offer sheet omissions

Ties are shown in stock / trigram / nearest order among the remaining offers. Accuracies and gain are percentages and percentage points. Sheet IDs give quire and the smaller numbered leaf of the pair.

| Witness | Omitted sheet | Removed offers | Remaining offers / sheets | Stock | Trigram | Nearest | Gain | Remaining ties |
|---|---|---:|---:|---:|---:|---:|---:|---|
| IT | 1:2 | 1 | 150 / 15 | 50.7 | 53.3 | 54.3 | -3.7 | 0 / 90 / 65 |
| IT | 1:4 | 2 | 149 / 15 | 51.0 | 53.4 | 54.0 | -3.0 | 0 / 89 / 63 |
| IT | 3:17 | 2 | 149 / 15 | 51.0 | 53.7 | 53.7 | -2.7 | 0 / 90 / 64 |
| IT | 3:19 | 3 | 148 / 15 | 50.7 | 53.0 | 53.4 | -2.7 | 0 / 89 / 64 |
| IT | 3:20 | 4 | 147 / 15 | 51.7 | 53.4 | 54.4 | -2.7 | 0 / 89 / 64 |
| IT | 4:25 | 2 | 149 / 15 | 51.0 | 53.4 | 53.4 | -2.3 | 0 / 89 / 65 |
| IT | 4:27 | 3 | 148 / 15 | 50.7 | 53.4 | 54.4 | -3.7 | 0 / 88 / 63 |
| IT | 5:36 | 3 | 148 / 15 | 50.0 | 53.4 | 53.7 | -3.7 | 0 / 88 / 63 |
| IT | 6:44 | 10 | 141 / 15 | 53.2 | 53.2 | 54.3 | -1.1 | 0 / 84 / 61 |
| IT | 7:49 | 5 | 146 / 15 | 50.7 | 53.4 | 54.1 | -3.4 | 0 / 88 / 62 |
| IT | 7:52 | 3 | 148 / 15 | 50.7 | 53.4 | 54.4 | -3.7 | 0 / 90 / 63 |
| IT | 13:79 | 5 | 146 / 15 | 50.7 | 53.8 | 53.4 | -3.1 | 0 / 87 / 62 |
| IT | 15:87 | 6 | 145 / 15 | 51.7 | 53.1 | 54.8 | -3.1 | 0 / 86 / 61 |
| IT | 20:105 | 27 | 124 / 15 | 51.6 | 52.0 | 54.0 | -2.4 | 0 / 77 / 58 |
| IT | 20:106 | 34 | 117 / 15 | 53.8 | 54.3 | 53.0 | -0.4 | 0 / 73 / 50 |
| IT | 20:107 | 41 | 110 / 15 | 46.4 | 52.7 | 54.1 | -7.7 | 0 / 68 / 47 |
| ZL | 1:2 | 1 | 75 / 10 | 58.7 | 50.0 | 52.0 | +6.7 | 0 / 45 / 44 |
| ZL | 3:17 | 3 | 73 / 10 | 58.9 | 50.0 | 50.7 | +8.2 | 0 / 45 / 42 |
| ZL | 3:20 | 1 | 75 / 10 | 58.7 | 50.0 | 51.3 | +7.3 | 0 / 45 / 43 |
| ZL | 4:27 | 3 | 73 / 10 | 58.9 | 50.0 | 52.1 | +6.8 | 0 / 43 / 42 |
| ZL | 5:36 | 4 | 72 / 10 | 58.3 | 50.0 | 51.4 | +6.9 | 0 / 44 / 42 |
| ZL | 6:44 | 4 | 72 / 10 | 59.7 | 50.7 | 52.1 | +7.6 | 0 / 45 / 41 |
| ZL | 13:79 | 5 | 71 / 10 | 57.7 | 50.7 | 51.4 | +6.3 | 0 / 42 / 41 |
| ZL | 15:87 | 4 | 72 / 10 | 58.3 | 50.7 | 52.1 | +6.2 | 0 / 43 / 41 |
| ZL | 20:105 | 12 | 64 / 10 | 57.8 | 48.4 | 51.6 | +6.2 | 0 / 36 / 38 |
| ZL | 20:106 | 18 | 58 / 10 | 58.6 | 47.4 | 47.4 | +11.2 | 0 / 39 / 35 |
| ZL | 20:107 | 21 | 55 / 10 | 67.3 | 51.8 | 51.8 | +15.5 | 0 / 33 / 31 |
