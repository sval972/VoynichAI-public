# Word repetition alone identified some known passages across readings

## Plain-language account

Two passages can use completely different spellings and still repeat the same words in the same places. We looked at the last six retained words on each of two consecutive lines. A match had to preserve every repetition after all words were renamed. To distinguish such a match from twelve mostly unrelated words, we required at least three repeat positions involving at least two different repeated words.

**Twenty of 30 known FSG passages with a corresponding IT passage were recognizable by this pattern alone.** Each identified exactly one passage in the full eligible IT catalogue. In ZL, three of five corresponding passages were recognizable, all uniquely. Five passages across four groups provide too little coverage for the registered sensitivity claim.

Across different physical leaves, the comparison found zero pattern matches in each reading. The search covered only 34 informative passages in FSG, 31 in IT and five in ZL. The null model also expected far less than one match. The observations therefore do not separate occasional re-enciphered copying from independently ordered lines. The two-line window is closed. The recognition of known locations is evidence about what the recordings preserve.

| Reading | All two-line frames | Informative frames | Cross-leaf comparisons | Pairs with compatible word counts in both rows | Expected matches after shuffling | Observed |
|---|---:|---:|---:|---:|---:|---:|
| FSG | 1,035 | 34 | 494 | 30 | 0.0188 | 0 |
| IT | 1,048 | 31 | 386 | 22 | 0.0188 | 0 |
| ZL | 155 | 5 | 9 | 2 | 0.0017 | 0 |

The constructed repeated passages yielded 1,188 exact cross-leaf matches despite a new vocabulary on each page. The shuffled control retained every row's word inventory and the overlap between the two rows, with zero hits. In the manuscript, each related recording has different eligible coverage. There is no language identification or evidence for a particular copied source.

Next test a different implication of locally renamed text. Even if a writer assigns a new dictionary to every single line and rearranges entire lines, a repeated source word must still have the same code within that line. Compare this necessary condition against historical passages at the same line lengths. Include comparisons between different passages of the same historical source to measure ordinary sample variation.

[Protocol](../experiments/E2302_RENAMED_PASSAGES.md), freeze `6cccfd40d7b6354c37d7fc77a4f99e74d46819f6`. The independently coded equality partitions and exact permutation probabilities agreed. [Result](../results/E2302/producer_summary.json) SHA256 `4270a485a5907bdc1bd17d7a5e3965b669d3efc502b2dd08ecbd2953f04be3eb`. All eight input admissions closed.
