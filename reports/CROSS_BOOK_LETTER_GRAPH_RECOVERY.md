# Recovering a shuffled-word substitution key across books

With 4,000 words of reference spelling and 4,000 differently enciphered fitting words from another book, the within-word letter pairs recovered every common letter in four historical editions. The recovered keys correctly supplied the complete unordered spelling of 1,090 of 1,311 unfamiliar Hebrew word types and 1,260 of 1,414 unfamiliar Arabic types. Ordering the recovered letters would be a separate task. The two-language pilot also accepted an absent language. There is no basis here for a native language identification.

## What was supplied

Genesis supplied a labeled alphabet and letter counts by word length. Leviticus calibrated refusal. Numbers supplied only shuffled words of opaque signs under one substitution and Deuteronomy supplied hidden grades under that same key. Each passage used its first 4,000 admitted words. The four editions share a biblical tradition. For a genre change, the English Genesis profile was used on Folger sonnets 1–77, grading on 78–154. No aligned verses, common plaintext words, dictionary or relative book addresses entered the fitter. The graph counts two different *positions*, including two copies of the same letter, so arbitrary permutations within words leave it unchanged. A bijection permutes both axes of the graph. Different books generally have different graphs.

E076 supplied a matching dictionary, E071 demonstrated persuasive wrong readings and E2293 matched pages through shared vocabulary. The ledger search located no earlier project test of this cross-book letter-pair objective with concealed word order. E053–55 supply the editions, original normalization, document memberships and source hashes. [Frozen rules](CROSS_BOOK_LETTER_GRAPH_FREEZE.md) · E053 sources · Folger edition receipt

## Known-language results

The source records identify the Open Scriptures WLC text, Van Dyck Arabic, the project's Latin Vulgate edition and the World English Bible. Hebrew final forms and the other E055 views were retained. The English sonnet adapter lowercases alphabetic words and removes internal apostrophes. Editions and rights · Input digests

The first two columns count correct values among signs contributing at least 1% of fitting letters and among rarer signs. Each held token denominator is 4,000. The final column compares the complete bag for distinct spellings absent from the concealed fitting passage.

| Challenge | Common | Rare | Correct held tokens, pairs | Unigrams only | Redistributed within length | Correct distinct types | Correct unfamiliar types |
|---|---:|---:|---:|---:|---:|---:|---:|
| Hebrew | 20/20 | 3/7 | 3,473 | 888 | 1,006 | 1,268/1,502 | 1,090/1,311 |
| English | 20/20 | 5/6 | 4,000 | 3,552 | 3,552 | 637/637 | 473/473 |
| Arabic | 25/25 | 7/12 | 3,694 | 745 | 396 | 1,452/1,612 | 1,260/1,414 |
| Latin | 18/18 | 5/7 | 3,977 | 1,533 | 1,533 | 1,375/1,384 | 1,115/1,121 |
| English sonnets | 21/21 | 1/5 | 3,950 | 3,950 | 3,409 | 1,151/1,196 | 631/664 |

Among unfamiliar **occurrences**, the pair method recovered 2,043/2,497, 1,375/1,375, 2,135/2,407, 1,971/1,977 and 783/821 respectively. Errors account for all remaining tokens in the biblical panels. The sonnets had 35 wrong calls and 15 abstentions overall, including 27 wrong and 11 abstaining unfamiliar occurrences. In each English fit one rare letter lacked a reference identity. Its absence in the held biblical sample allowed complete token recovery despite an incomplete key. On the sonnets the unigram baseline tied the pair method for total correct.

The two-tradition pilot and four-tradition expansion produced identical known-language grades for their common challenges. Exhaustive same-text controls had one valid key on the asymmetric example and six on the three-letter symmetric example. We checked the search's swap gains against explicit permutation scores. On the real texts four starts found one best key per pair fit. That search does not certify uniqueness. At grading the fitted loss beat the generating key's loss by 0.002816 Hebrew, 0.002754 Arabic, 0.000594 Latin and 0.000661 sonnets. The English biblical losses agreed. A wrong key with lower loss is direct evidence that optimizing this objective to completion cannot guarantee the true assignments. This oracle check allows padding for unmatched letters. [Implementation](../tools/cross_book_pair_keys.py) · All grades, losses and alternatives

## Could the reader refuse an absent language?

The reader compared anonymous profiles of the 16 most frequent signs each, retaining original length strata. The four-profile pair method gave the true reference sole first rank and accepted it on 4/4 biblical challenges and the one sonnet challenge. Removing the true reference yielded zero accepts on all five. Unigrams and length-preserving redistribution also ranked the true reference first on all five, with three correct releases, two refusals and zero false acceptances apiece. All comparisons used the method's own discovery-calibrated cutoff. Only one challenge in each direction was available per edition.

The initial **two-profile** pilot demonstrates dependence on the comparison set. It accepted the correct reference on all three challenges, but accepted English for Hebrew Numbers, and Hebrew for the English sonnets, when the correct reference was missing. English Numbers was refused. All three methods made those same two false calls. Adding the other two profiles tightened the calibrated refusal thresholds. Moreover, no outside-family language was offered as a fifth challenge. Original pilot

## Supervisory decision

Cross-book key recovery succeeded under a supplied language. Evidence for open-set identification depends on the calibration languages, and the additional pair evidence supplied no correct-token gain on the one different-genre challenge. The protected development layout offers only 3,020 IT or 2,902 ZL words in total across 43 sheets each. The largest sheet supplies 359 or 334. Even pooling every eligible word does not provide one 4,000-word fit, much less disjoint fit and grading sets of that size. The two editions overlap the same physical writing. Width-only counts

A prospective design would first calibrate at those attainable sheet sizes, freeze one key per fitting partition and evaluate the same mapping on held sheets. It would need disjoint historical genres, completely unrepresented languages, and writing with copying or an unrelated codebook as rivals. An independently assigned sign or held word would be needed to grade actual native key recovery. The present evidence supports reporting historical recovery and parking the native language claim. No registration is proposed.
