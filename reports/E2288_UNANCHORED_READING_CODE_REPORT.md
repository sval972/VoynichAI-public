# Predicting an unfamiliar word across manuscript transcriptions

## Plain-language account

Can one editor's way of writing a Voynich word predict how another editor wrote it, even if neither spelling has been seen before? We learned a short replacement for each FSG sign on four sets of leaves. On the fifth we gave the predictor just the FSG word. We rotated through all five sets, keeping the two EVA comparisons separate.

On words new in both readings, the replacements produced the complete ZL spelling 76.7% of the time and the complete IT spelling 78.1% of the time, giving each physical group equal weight. A model restricted to retrieving complete known words could never supply these new spellings. The result gives us a measured way to investigate whether apparent patterns in the manuscript depend on how its signs were recorded.

The remaining mismatches could include editorial variation, different word boundaries, or limits of the single-sign rule. The transcriptions concern the same manuscript and share editorial history. Matching them establishes neither the sound nor the meaning of a sign. Next investigate what disagreement any fixed set of sign replacements must leave, even with the best choice of replacements.

## Held-group results

| Reading and test | Physical groups | Held material | Width | Nearest word | Single sign | With preceding sign |
|---|---:|---:|---:|---:|---:|---:|
| ZL, unseen FSG | 43 | 583 words, 568 types | .000 | .003 | .742 | .742 |
| ZL, unseen on both sides | 43 | 544 words, 532 types | .000 | .000 | .767 | .767 |
| IT, unseen FSG | 44 | 1,451 words, 1,367 types | .002 | .008 | .750 | .720 |
| IT, unseen on both sides | 44 | 1,263 words, 1,204 types | .000 | .000 | .781 | .748 |
| ZL, unequal word counts | 33 | 158 lines | .736 | .156 | .086 | .086 |
| IT, unequal word counts | 44 | 403 lines | .728 | .147 | .092 | .096 |

The first four rows give exact word accuracy. The last two give character edit errors per target character after joining words, where smaller is better. The 95% group intervals for single-sign accuracy on doubly unseen words were .702–.827 and .734–.822. Both unseen-word tests met the registered thresholds in both readings, including the source-type and group omissions. Adding the previous sign had no qualifying gain. Unequal-line error intervals were .056–.121 and .076–.110. The advantage over nearest-word retrieval fell short of the registered .10, leaving that comparison unresolved.

Equal counts can hide offsetting changes in word division. The eligible word-rank pairs are observations about recorded spellings. We neither verified physical word boundaries nor consulted images. The f111r.14 exclusion, separate recorded alphabets and original training folds were preserved. Source descriptions and their editorial relationships are recorded in [the corpus notes](../literature/notes/corpus_sources.md).

## Reproducibility and interpretation

The [registered protocol](../experiments/E2288_UNANCHORED_READING_CODE.md) was frozen at `26b27a28b334532f30feb1f14bdb004f2c063aff`. The producer and auditor independently reconstructed all neighbor ties with different edit-distance algorithms and agreed on the [full summary](../results/E2288/producer_summary.json), SHA256 `3b378c4448390c422196a4dda9c9057eebdcaf1dc57ba2d5f7e9ffb6a875fa63`. Runtime was 18.93 and 63.88 seconds, respectively. Each of the four input admissions for each pass is spent. All results concern development material. This is a reproducible internal demonstration of productive transcription correspondence. External novelty and historical interpretation remain unestablished.
