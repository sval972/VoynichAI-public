_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E071 - Unknown-key transfer to reserved passages

2026-09-24. [Protocol](../experiments/E071_separate_passage_protocol_v1.md). The fixed decoder succeeds for Latin and nearly reaches its dictionary ceiling for English, but fails on the Arabic and Hebrew controls. This is a calibration limitation, not evidence against those languages in Voynich.

## Plain-language explanation

Previously, we let the program find a secret alphabet using a large passage and measured success on that same passage. This time it had a shorter passage to learn from. We locked its answer, then tested it on different passages it had not used for key search.

Latin's secret alphabet was recovered exactly. English's common letters were almost all correct, with errors among rare letters. Arabic and Hebrew did poorly. The Hebrew result is particularly instructive:523 outputs looked like dictionary words, but only5 were the actual words. A plausible-looking reading can be very wrong.

The experiment tells us our search is not yet reliable enough to apply confidently to an unknown manuscript. It also separates two problems: finding the alphabet and having the right words in the dictionary. Even a perfect Latin alphabet recovered only1,158 of2,000 words with this small dictionary and simple word-choice rule. Next we will test a fixed larger search budget while keeping vocabulary and scoring unchanged, then freeze the keys before opening another reserved passage.

## Design and isolation

The fitting dictionaries remain the10,000 GEN/EXO words per view established in E063. Key estimation uses LEV eligible-token positions4000:7000. Evaluation uses NUM and DEU positions4000:5000,1,000 words from each. All20,000 selected token IDs are disjoint from earlier E055/E057 query selections. The source books are previously prepared, related modern translations; this is not an independent historical corpus or main-manuscript holdout.

Four fixed E066 search starts per view receive only encrypted estimation bags and the fitting dictionary. Each runs5,000 proposals and up to25 greedy steps. The selected start maximizes estimation dictionary hits; ties prefer the lower index. Selected keys were timestamped and hashed before evaluation materialization. No vocabulary expansion, context model, spelling normalization or parameter tuning was added.

## Primary evaluation results

Each row covers2,000 evaluation words. Correct-key columns show what this same frequency decoder would achieve if supplied the true alphabet. Oracle coverage counts words present anywhere among their correct bag's dictionary candidates.

| View | Selected start | Correct symbols | Dictionary hits | Correct words | Correct words with true key | Oracle coverage |
|---|---:|---:|---:|---:|---:|---:|
|Arabic|0|7/37|443|35|1158|1207|
|English|3|23/26|1735|1709|1711|1724|
|Hebrew, final forms distinct|2|3/27|523|5|1230|1314|
|Latin, expanded ligatures|0|23/23|1215|1158|1158|1202|

Correct evaluation character mappings are Arabic2,176/8,728; English8,170/8,187; Hebrew1,257/7,814; Latin11,490/11,490. Full-alphabet exactness and frequency-weighted success are different quantities. English had one unseen estimation symbol; all26 symbols appear in evaluation. Its23/26 mapping nevertheless ties the true-key estimation bag-hit score, showing that good dictionary coverage alone need not resolve rare letters.

The known true-key estimation scores exceed the selected scores by669 Arabic hits and442 Hebrew hits. Therefore, better feasible keys demonstrably exist: these failures include search failure under the chosen objective. We do not claim the known true key is the global maximizer. Vocabulary and ambiguity impose additional limits even after search succeeds.

## All-start sensitivity and interpretation

Arabic evaluation correct-word counts across starts0-3 are35,80,0,12; English44,0,159,1709; Hebrew3,0,5,0; Latin1158,0,11,0. These secondary results do not change the selected keys. Selecting Arabic's best result by evaluation truth would violate the experiment; it remains a reported sensitivity only.

Only one of16 complete alphabets is exact. All16 searches reach a one-swap local optimum. This is substantially less robust than E066's longer pooled control. Passage length, composition and different cipher permutations all changed together, so their individual effects are not isolated. The comparison establishes a failure to generalize the earlier success claim, not its single cause.

No candidate language is favored or rejected for Voynich. These inputs already declare the correct source language and assume one-to-one symbols, stable word boundaries and bag preservation. Historical spelling, unknown segmentation, different cipher mechanisms and nonsemantic generators remain outside this result.

## Next step

[E072 design](../experiments/E072_design_brief.md) asks whether a preregistered tenfold proposal budget helps on exactly the same estimation requests. Another NUM/DEU interval will be opened only after new keys are frozen. This is adaptive method development, explicitly informed by E071, with a separate prospective evaluation interval. No main manuscript holdouts will be opened.

## Verification and operations

21 scientific tests pass. Independent string-bag replay checks all80,000 proposals,7,433 greedy neighbor scores,8,968 accepted states and11,924 final bag types.20,000 selected token identities,80,000 predictions and160 block summaries match independent reconstruction. All2,768 prior hashes are intact. [Validation](../results/E071/v1/validation.json).

