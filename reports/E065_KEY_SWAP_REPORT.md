# E065 - Dictionary scores around the correct key

## Plain-language explanation

We deliberately made each possible small letter-key error: swap two letters, leaving every other letter alone. We then counted dictionary matches and actual recovered words. The reassuring result is that the correct key won against every such swap when we pooled12,000 words in a spelling view. Across all eight views this covers2,489 different swaps.

Short passages were less reliable. Some500-word blocks gave more dictionary matches to a wrong key; Hebrew final-form-preserving text did so in11 of24 blocks. A higher dictionary score can therefore point in the wrong direction on a short sample, even though pooling these samples recovers a strong local preference for the right key.

This is not a solved cipher. We started near the answer and only checked keys differing by one exchanged letter pair. Next we will test whether a bounded search starting from genuinely unknown keys can find the right answer in known texts. Voynich remains undeciphered.

## Method and scope

The [protocol](../experiments/E065_key_swap_protocol_v1.md) freezes the complete one-swap neighborhood for each fit-derived alphabet. Every swap applies uniformly to all tokens in a block or aggregate scope. Pooled comparisons use the same key across all constituent blocks; they do not choose a different favorable key for each passage. All query characters fall within their corresponding fit alphabet in these controls.

The objective is only exact dictionary bag-hit count. Recovery uses the same highest-fit-frequency candidate and Unicode tie rule as E064. A wrong key cannot improve exact recovery over identity under these rules: if a swap changes the bag, the original target cannot be a candidate; if it leaves the bag unchanged, the candidate choice is unchanged. This algebraic limit is separate from the empirical dictionary-hit comparison. No native input, context redecoding, spelling edit, global key search or language selection.

## Pooled results

Each view has12,000 query occurrences. Margin is correct-key hits minus the best wrong one-swap score.

| View | Swaps | Correct-key hits | Minimum winning margin | Blocks with a better wrong key /24 |
|---|---:|---:|---:|---:|
| AR_LETTERS | 666 | 6959 | 35 | 6 |
| EN_ABJAD | 210 | 10710 | 16 | 2 |
| EN_LETTERS | 325 | 10332 | 12 | 0 |
| HE_FINAL | 351 | 7886 | 59 | 11 |
| HE_FOLDED | 231 | 8081 | 112 | 7 |
| LA_ABJAD | 153 | 9787 | 102 | 3 |
| LA_EXPANDED | 253 | 7800 | 101 | 0 |
| LA_LITERAL | 300 | 7788 | 37 | 0 |

Every swapped key is strictly worse in each pooled view: no higher scores, changed-bag ties or wholly invisible swaps remain at this scale. The correct key is the unique local maximum within the tested neighborhood. The smallest pooled margin is12 matches for ordinary English; this is not a confidence interval or a universal margin guarantee.

At500-token scale, a wrong swap can exceed the correct-key score by up to25 matches in HE_FINAL and26 in HE_FOLDED. Changed-bag ties occur in21/24 Arabic blocks and18/24 HE_FINAL blocks. Some short blocks also have invisible swaps, involving absent letters or equal within-word counts; such ties do not change any candidate bag. All comparisons and ties are preserved, including views with no better wrong key in any block.

Complete artifacts: alphabets and all pairs, 59,736 block/key scores, 22,401 aggregate/key scores, and 264 scope summaries. Identity predictions reproduce all96,000 E064 frequency-only outputs.

## Interpretation

Observation: pooled dictionary matching locally favors the correct supplied key strongly enough to distinguish every single-pair error in these controls. Observation: many short blocks have false improvements or ties. Inference: sample pooling is useful here, while dictionary-hit percentages alone remain insufficient evidence of correct recovery.

A local optimum can be hard to find and need not be the global optimum. Keys with several errors, different alphabets, broader dictionaries, morphological coverage, manuscript tokenization and alternate languages remain outside this experiment. These related translations and previously examined batches are adaptive controls, not independent confirmation. The result neither identifies Hebrew nor refutes arbitrary anagrams for Voynich. It supports a bounded unknown-key search control before any native decoding claim.

## Verification and resources

Twelve scientific fixtures cover involutions, equal-count invisible swaps, repeated letters, Unicode finals, frequency ties and a wrong key increasing hits while reducing recovery. Independent verification translates source strings and sorts their characters, reconstructs every block/key and aggregate/key score, and checks fit-derived alphabets, complete pair coverage, pooled comparisons, all96,000 identity predictions and prior hashes. [Validation](../results/E065/v1/validation.json). Production ran69.72seconds, writing1.09MB before validation; peak observed process working set was about950MB. No GPU/Azure or native holdout.

## Next step

[E066 design](../experiments/E066_design_brief.md): a bounded known-answer substitution-key search using only the dictionary-hit objective, with frozen starts, proposal schedule and computational limits. Preserve successes and local-optimum failures, and compare key recovery separately from word recovery. Deferred E029 mechanism lineage remains open; no new metric/normalization tuning is justified by this local key result.
