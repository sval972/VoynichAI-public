# What an unordered spelling can recover on an unfamiliar word

The character-pair reader placed the correct spelling first more often than the position-by-length reader among unfamiliar word types in all four editions and in English poetry. The gain did not make a confident unfamiliar reading reliable. On 972 sonnet word types absent from its Genesis dictionary, it made **31 correct calls, 29 wrong calls and 912 abstentions**. It also made hundreds of confident wrong calls on complete passages given a deliberately wrong key. Close the claim that this reader can validate an unknown spelling or key. Retain the exact historical ranking capability.

## Which information reached the reader

Genesis supplied 4,000 reference words. The original graph reader saw 4,000 independently enciphered Numbers words, or 4,000 words from the first half of the sonnets. Its previous archive retained grades and losses rather than the key itself. Before ranking any held order, we reconstructed its key using the unchanged fitter, deterministic salt, fitted alphabet and tie rule. Every prior pair-method loss, count of fitted best keys, and the original bag grades for all four type/token cohorts agreed. The main Deuteronomy/sonnet grades reuse the earlier bag challenge. The extra Deuteronomy block takes the next 1,000 admitted tokens of the same work; it supplied no threshold. Different translations share a scriptural tradition, and the sonnets are one poetry collection. The word grades come from the published editions. [Original results and source receipts](CROSS_BOOK_LETTER_GRAPH_RECOVERY.md) · [Freeze](HISTORICAL_WORD_ORDER_FREEZE.md)

For the bigram reader, every arrangement of a known bag has the same product of conditional-probability denominators: it leaves the start state once and each letter state once per occurrence. The integer numerator includes the final transition into the end state. The dynamic program retains the two highest-scoring distinct completions of each remaining-count/last-letter state. An exact score tie abstains. Position-within-length uses the same search with its own smoothed weights. Direct enumeration checks both rankings, multiplicities, end effects, ties and budget refusal. A lookup baseline returns only reference-dictionary spellings ranked by frequency. This is the frequency-lookup comparison on these exact bags and this restricted reference; E079 additionally used a larger dictionary and a contextual Viterbi reader. E079's expanded Latin view also differs. No true held neighbors, matching verse, contemporary spelling dictionary or source text was supplied to the reader. [E079](E079_CONTEXT_ORDER_REPORT.md) · [Algorithm](../tools/held_word_order.py)

Confidence was selected on the first 1,000 Exodus words using known bags and the complete word population. The smallest acceptable likelihood ratios for the bigram rule were 16 in Hebrew, Arabic and Latin and 8 in English. The ten-percent calibration error criterion was not a guarantee on novel word types. Before refusal, the dictionary cannot produce any correct absent spelling. It performs well on the many already attested words. In Latin, position alone recovered 1,431/4,000 unique top choices correctly versus 1,370 for the character-pair model. On the different-genre test the latter's accepted longest correct run was seven words, versus three retaining the random supplied order. In both Hebrew and Arabic that run measure tied the random-order baseline on the main passage.

**A real collision.** In the first English held block the same five letters give five instances of *heart* and five of *earth*. A bag-only reader must miss at least five of those ten. The modal ceilings below use the actual held answers retrospectively, with no abstentions and a perfect key. For distinct spelling types the ceiling is the number of different bags. Even a perfect order model cannot make one bag stand for both orders at different occurrences without additional evidence.

The graph key correctly identified all common fitting letters in each challenge. Its correct/total rare-letter counts were 3/7 Hebrew, 7/12 Arabic, 5/7 Latin, 5/6 biblical English and 1/5 English sonnets. The exact-bag diagnostic separates those losses from ordering errors. Wrong-language reference alphabets were frequency-rank renamed to hide the visible script difference. None of their models achieved the calibration error budget at positive coverage: all their selective calls abstained; their pre-refusal wrong ranks are shown below. The two-letter wrong-key control used the genuine order model and its frozen confidence cutoff. For example it made 444 confident errors across 4,000 sonnet words. This control directly shows why a fluent-looking output cannot authenticate the key. A manuscript reading would require an independently identified sign, aligned written word, or comparably discriminating labeled context, preferably with a second unseen occurrence that distinguishes the rival orders.

The tables retain every held item. Each before-refusal top call must be uniquely ranked and within the search budget. The full JSON records include exact ties, noncoverage reasons, type and occurrence grades under each reference- and fitting-novelty definition, and all run lengths by method. Runs stop at edition gaps and verse or sonnet boundaries. The no-order type comparator uses the first occurrence of each distinct true type, as it can receive a different random order on each occurrence. [Table reproducer](../tools/summarize_held_word_order.py)

## Unfamiliar reference spellings, distinct types

| Challenge | Types | Graph bigram top correct | Position top correct | Oracle bigram top correct | Bigram accepted right/wrong/abstain | Unseen bags, types | On unseen bags, right/wrong/abstain |
|---|---|---|---|---|---|---|---|
| Hebrew | 1203 | 166 | 148 | 223 | 28/26/1149 | 1115 | 27/25/1063 |
| Hebrew +1,000 | 374 | 74 | 48 | 84 | 11/6/357 | 342 | 10/6/326 |
| Arabic | 1320 | 167 | 116 | 181 | 18/12/1290 | 1277 | 18/11/1248 |
| Arabic +1,000 | 394 | 59 | 42 | 66 | 11/4/379 | 384 | 11/4/369 |
| Latin | 1062 | 78 | 60 | 79 | 3/2/1057 | 1046 | 3/2/1041 |
| Latin +1,000 | 338 | 30 | 24 | 30 | 1/0/337 | 331 | 1/0/330 |
| English | 380 | 47 | 36 | 47 | 12/14/354 | 373 | 12/12/349 |
| English +1,000 | 143 | 25 | 10 | 25 | 5/7/131 | 140 | 5/6/129 |
| English sonnets | 972 | 133 | 91 | 135 | 31/29/912 | 949 | 31/28/890 |

## All held tokens, refusal and contiguous reading

| Challenge | Tokens | Bigram right/wrong/abstain | Position right/wrong/abstain | Oracle right/wrong/abstain | Budget abstentions (bigram) | Longest accepted run, bigram / given order |
|---|---|---|---|---|---|---|
| Hebrew | 4000 | 527/69/3404 | 481/82/3437 | 623/53/3324 | 0 | 4 / 4 |
| Hebrew +1,000 | 1000 | 133/19/848 | 122/20/858 | 156/15/829 | 0 | 3 / 3 |
| Arabic | 4000 | 621/44/3335 | 553/37/3410 | 695/47/3258 | 0 | 3 / 3 |
| Arabic +1,000 | 1000 | 158/13/829 | 111/10/879 | 169/12/819 | 0 | 2 / 3 |
| Latin | 4000 | 163/30/3807 | 801/56/3143 | 165/30/3805 | 26 | 2 / 4 |
| Latin +1,000 | 1000 | 32/9/959 | 171/33/796 | 33/9/958 | 10 | 2 / 2 |
| English | 4000 | 1677/75/2248 | 1436/66/2498 | 1677/75/2248 | 4 | 8 / 3 |
| English +1,000 | 1000 | 379/25/596 | 342/18/640 | 379/25/596 | 1 | 7 / 3 |
| English sonnets | 4000 | 1150/163/2687 | 969/86/2945 | 1150/162/2688 | 4 | 7 / 3 |

## Collision limits and wrong controls

| Challenge | Ambiguous bags / affected tokens | Modal ceiling tokens / types | Bigram / position / dictionary top correct | Wrong-language top correct / wrong | Wrong-key confident right/wrong | Shuffled-reference confident right/wrong |
|---|---|---|---|---|---|---|
| Hebrew | 72/756 | 3855/1427 | 1402/1268/1704 | 442/3550 | 501/146 | 0/0 |
| Hebrew +1,000 | 13/130 | 975/503 | 383/333/443 | 102/893 | 131/36 | 0/0 |
| Arabic | 43/241 | 3928/1567 | 1552/1267/1717 | 320/2738 | 428/210 | 0/0 |
| Arabic +1,000 | 3/15 | 993/533 | 402/324/432 | 55/707 | 104/50 | 0/0 |
| Latin | 17/418 | 3947/1367 | 1370/1431/2270 | 315/3376 | 107/138 | 5/0 |
| Latin +1,000 | 8/133 | 972/497 | 338/348/563 | 74/850 | 24/27 | 1/0 |
| English | 13/187 | 3959/624 | 2702/2211/3114 | 901/3019 | 1358/357 | 82/2 |
| English +1,000 | 4/29 | 994/294 | 672/538/761 | 223/754 | 325/82 | 14/0 |
| English sonnets | 21/199 | 3944/1174 | 2178/1712/2080 | 747/3128 | 850/444 | 140/2 |
