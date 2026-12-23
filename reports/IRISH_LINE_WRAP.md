_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# Intact Irish word order at a fixed line width

20 December 2026 · **Neither transfer reached the smaller published E1847 gap.** Unfamiliarity at genuine simulated overflows was slightly lower than in equally wide body words. At the ends of uninterrupted runs it was higher. A [constructed sequence](LINE_END_EXCHANGE.md) shows that wrapping can give a large positive gap in principle. These results concern the size of the effect under one illustrative rule and one exposed external source.

[Freeze](../experiments/IRISH_LINE_WRAP.md) `d9bac4d26b` · A receiver · N receiver · aggregate commit `2e53b50939`. Existing [Irish IDT r2.19 TRAIN, Lynn and colleagues, CC BY-SA 3.0](../literature/notes/IRISH_IDT_TRAIN_2026-12-20.md). That note gives credits and the original access record. Rechecked SHA-256 `4d3bc888ae5ca154ca13ce2605eb13e0460890f0dd194968042676291e0bcea8` before this exploratory use. Re-exposed TRAIN for normalization, exact frequencies and ordered wrapping only. No new download, validation, test, native material or original study archive.

## Inventory and breaks

N denotes earlier NCII and A public administration. Use lowercase NFC ordinary alphabetic forms. Break at sentence boundaries, nonordinary or removed tokens and absent required spaces. Include isolated words in the fitting inventory. Never join across breaks.

| Pool | Sentences / represented | Input tokens | Apostrophe / dash / number / other symbol / uncertain losses | Ordinary tokens / types | Runs / one word | Adjacencies |
|---|---:|---:|---:|---:|---:|---:|
| N | 2,019 / 2,010 | 44,661 | 817 / 435 / 338 / 4,262 / 3 | 38,806 / 8,198 | 4,895 / 509 | 33,911 |
| A | 1,986 / 1,986 | 51,220 | 344 / 388 / 672 / 4,139 / 0 | 45,677 / 6,121 | 4,970 / 502 | 40,707 |

N→A fits on all ordinary N words, then wraps A. A→N reverses those roles. The chance of being absent from 3,000 fitting tokens is integrated exactly without sampling, using the [same formula](LINE_END_EXCHANGE.md) as E1847. A line starts with 48 normalized characters of space. Insert one space between words. Move the first word that would exceed the budget intact to the next line. Only actual overflows count in the primary. Each run's final fragment is a forced stop for this calculation, including any exactly full final fragment. No overlong word, interrupted fragment or skipped empty line at full capacity.

| Receiver and stop | Lines | <3 words | No matching body | Scored | Unequal | Candidates | Contributing runs / sentences |
|---|---:|---:|---:|---:|---:|---:|---:|
| A overflow | 3,641 | 0 | 1,983 | 1,658 | 1,486 | 2,345 | 1,329 / 1,175 |
| N overflow | 2,249 | 0 | 1,008 | 1,241 | 1,098 | 1,902 | 1,019 / 871 |
| A forced | 4,970 | 1,819 | 2,447 | 704 | 659 | 879 | 704 / 606 |
| N forced | 4,895 | 1,644 | 2,392 | 859 | 763 | 1,061 | 859 / 701 |

Compare the last word to the mean of all matching noninitial nonfinal occurrences on its line. Here width is one normalized character count, unlike the two widths of E1847. Unequal means at least one body value differs from the final. All scored lines count equally, even on ties. Both primary directions clear 150 scored and 50 unequal lines.

## Results

| Fit → receiver | Stop | Final | Body | Gap, percentage points | Independent exchange variance of mean |
|---|---|---:|---:|---:|---:|
| N → A | Overflow | .182386 | .183070 | −0.068 | .0000446604 |
| A → N | Overflow | .212225 | .224509 | −1.228 | .0000943183 |
| N → A | Forced | .376312 | .326853 | +4.946 | .0002009494 |
| A → N | Forced | .442868 | .397627 | +4.524 | .0002421821 |

Overflow minus forced gives −5.014 and −5.752 points. Fragments are selected by run boundaries, including punctuation and filtering. They have different lengths, width matches and vocabulary mixes. This contrast cannot isolate a causal effect of stopping.

**First-line alignment.** Give every run the same initial capacity k for each k=1,…,48, then continue at 48. If its first word does not fit, skip the empty partial line without consuming a word. All 48 settings supported scored overflows. Sum line differences across settings and divide by summed scored counts. These dependent variants reuse the same sentences.

| Receiver | Empty partial lines skipped in total | Scored per setting | Scored uses | Summed-ratio gap, points | Range, points | Negative settings |
|---|---:|---:|---:|---:|---:|---:|
| A | 19,319 | 1,432–1,801 | 78,631 | +0.390 | −0.774 to +1.434 | 10 |
| N | 15,610 | 1,054–1,520 | 63,300 | −1.122 | −2.211 to +0.352 | 46 |

The sign can change with alignment. No offset in either direction reaches +16.47 points, the smaller **point** comparison from [E1847](E1847_HISTORICAL_FINAL_NOVELTY_REPORT.md). E1847 used physical folds, a strict line roster, two recorded widths and equal group weights. Here two source pools supply fitting and receiving text, word order stays intact, positions are synthetic, and line weights are equal. Their scores need not be directly comparable or statistically independent.

**Exchange reference.** Fix the opposite fit and the k≥2 matched occurrences including the final. Under a uniform within-line permutation, each value x can be final with its occurrence weight. Its difference is k(x−mean)/(k−1). Expectation is zero. Variance equals the population variance of those k values times (k/(k−1))². Sum line variances and divide by the squared number of scored lines only under independent line permutations. Table variances use probabilities, not percentages. For two identical lines with possible differences ±1, independent signs give mean variance 1/2 but a single common swap gives 1. No assertion of independent observed lines or test of significance.

**Verification.** A second implementation parsed normalized runs from actual sentence offsets, packed the longest fitting prefix, checked both full-width populations line by line, recalculated probabilities by binomial coefficients and checked every offset denominator and sum. Separate enumeration checked small inventories, 15,360 short packing and offset combinations, exchangeable assignments, dependence, forced stops and hidden widths. Both independent runs agreed. Commands from the project root follow.

```
python -I -B -S tools/line_exchange_bounds.py
python -I -B -S tools/check_irish_line_wrap.py invented
python -I -B -S tools/irish_line_wrap.py A
python -I -B -S tools/check_irish_line_wrap.py A
python -I -B -S tools/irish_line_wrap.py N
python -I -B -S tools/check_irish_line_wrap.py N
```

