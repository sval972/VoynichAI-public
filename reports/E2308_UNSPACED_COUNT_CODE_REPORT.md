# Character counts on corresponding lines recover most unfamiliar word spellings

## Plain-language account

We removed every training space from two recordings of the same manuscript. For each matching physical line, the main learner was given only the number of times each sign occurred in each recording. It learned how many of each target letter a source sign usually produced. It received no training example of a word translated between notations and no character positions for this step.

On physical groups held out from fitting, it predicted the **whole multiset of letters** in unfamiliar words with 88.3% accuracy in ZL and 87.1% in IT, giving each group equal weight. When training paired the wrong lines but preserved each correct target character count *in total length*, the control got zero entire multisets right. Thus the composition of corresponding lines carries substantial information about the recording conventions.

| Quantity | ZL EVA | IT EVA |
|---|---:|---:|
| Held words whose source and target forms were both unfamiliar | 544 in 43 groups | 1,263 in 44 groups |
| Correct complete letter multisets, pooled | 468/544 | 1,071/1,263 |
| Correct multisets, equal-group mean | 88.28% | 87.09% |
| Weakest equal-group accuracy after omitting one group | 88.00% | 86.79% |
| Correct complete spellings, pooled | 430/544 | 978/1,263 |
| Correct spellings, equal-group mean | 77.85% | 78.09% |
| Correct multisets after pairing wrong equal-length lines | 0/544 | 0/1,263 |

To order the letters within each sign's predicted rendering, one method used only common substrings of the joined target lines. Another could consult corresponding character positions on fitting lines whose predicted total length matched. **The two made identical whole-word predictions on every held case**, including 360 ZL and 793 IT words that contained a sign mapped to more than one distinct target letter. The preregistered advantage for knowing paired character positions failed. Counts alone cannot specify whether a rendering such as `ab` should be ordered `ab` or `ba`; the target-only method did have information about target character order.

The test uses extensive TRAIN material, known line correspondence in fitting, and recorded equal-count word ranks for scoring after fitting. The editions are related. The estimator need not give the globally best count fit or the only possible key. It establishes productive recovery of a transcription convention. It supplies no agreed physical alphabet, word meanings or phonetic values.

The first invented positive failed because both initial optimization runs placed almost the whole output alphabet on one input sign. That failure remains archived. A count-only initialization qualified on controlled examples before any native input was opened. [Protocol](../experiments/E2308_UNSPACED_COUNT_CODE.md), freeze `34e9e2d12efa2d9c590f16798d28b84173e0854e`. Independent checks agreed on every held prediction and every reported quantity. [Summary](../results/E2308/producer_summary.json), SHA256 `5aa909816d1432ee7cfde7d99cd7e4d88c36a6973b76f822ca718104d6a3a7f9`. All eight input admissions closed.

Next withhold the common passage itself. Compare learning from two disjoint sets of lines on the same physical page with learning from corresponding lines, aggregating character counts to pages and preserving the amount of material. This distinguishes style or vocabulary shared across the page from direct evidence based on the same text.
