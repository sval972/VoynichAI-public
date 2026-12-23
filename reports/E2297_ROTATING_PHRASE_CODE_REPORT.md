# Rotating dictionaries could suppress phrases, but the tested schedules failed to retain enough short repetitions

## Plain-language account

We tested a writer who cycles through several dictionaries, giving the same word different, reusable spellings at successive positions. More dictionaries can make a repeated phrase look different. The manuscript also repeats single words and neighboring word pairs, so the same mechanism has to account for all three measurements.

On all 12 Latin passages per layout, **none of the tested fixed rotations matched all three measurements even once**. We also gave the algorithm 16 dictionaries and let it choose a starting point separately for every line after inspecting the actual phrase repetitions. That construction reduced phrase repetitions to the manuscript count in every sample. It retained only 12.0%–22.4% of the manuscript's single-word collision rate across the Latin samples and layouts. This establishes a tradeoff in the constructed assignments. A different optimization of the line starts could behave differently.

## Counts and bounds

| Layout | Native matches of one / two / three words | Required phases in Latin, lower-bound range | Samples requiring ≥4 phases | Latin samples where a 16-phase continuous stream met the phrase criterion alone |
|---|---|---:|---:|---:|
| FSG | 40,306 / 427 / 3 | 3–11 | 7/12 | 2/12 |
| IT | 36,351 / 353 / 0 | 3–12 | 10/12 | 0/12 |
| ZL | 34,567 / 327 / 0 | 3–14 | 10/12 | 0/12 |

All counts concern matching windows in different physical groups, on the 501-line common layout with each reading's own token boundaries. Rates for the first two comparisons use their respective numbers of possible cross-group window pairs. The exact lower bound allows arbitrary line starts and ignores some consistency constraints, so the minimum required in an individual sample could be higher. The four-phase criterion passed in IT and ZL. For Gothic, the minimum-phase bounds ranged from 2 to 8 over all layouts; only seven disjoint samples per layout were available. None of its tested schedules passed all three criteria in any sample.

Disjoint dictionary outputs mean each visible spelling identifies a phase. A repeated source word within one phrase can become two distinct visible spellings, and the calculation included those newly qualifying triples. The comparison concerns these two specified edited sources, a particular preserved token sequence and disjoint phase dictionaries. It cannot exclude overlapping dictionaries, freer encoding or a language.

## Verification and next question

The [protocol](../experiments/E2297_ROTATING_PHRASE_CODE.md) was frozen at `f18b452d6c5dfd1d343197c2c5b88397f7a1b347`. Direct recoding and dictionary counting matched every numerical schedule score, including the hindsight-assisted assignments. The summary SHA256 is `27c154119e989870c20eb6a84eab2975af0f75a89ea8fec90952a370c21a3ccd`. Each of six inputs was read once per phase and both phases closed.

Next test a source-independent implication directly on the manuscript. If word dictionaries are disjoint and advance once per word, every occurrence of the same recorded word has to fall at the same phase, even when each line is free to start at a different phase. Repeated words across lines can form cycles of incompatible position differences. Disjoint cycles give a certified minimum number of exceptions without proposing any plaintext or language.
