# Equal word draws match more often on the same leaf, until spelling shape is held fixed

## Plain-language account

If one word is sampled from a front and another from a back, a complete spelling match is more likely on the real leaf than on a crossed pair in all three readings. The advantage was about **two extra matches per 1,000 draws**. Both choices used the same number of draws from each face, so unequal amounts of surviving text alone do not explain this result.

We then supplied the word length and its first and last signs, using only shapes available on all four faces. In IT, the real leaf had the higher match probability, but its randomization result missed the required threshold. In FSG the estimate favored the crossed pairs. ZL had too few independent comparison strata with an informative shape. The three readings therefore give no common evidence for an additional exact-word preference after matching those opportunities.

## Exact expected matches per 1,000 draws

| Reading and restriction | Real pairing | Crossed pairing | Real minus crossed | Upper randomization tail |
|---|---:|---:|---:|---:|
| ZL, any token | 8.004 | 5.960 | +2.044 | 0.0025 |
| IT, any token | 7.974 | 6.017 | +1.957 | 0.0015 |
| FSG, any token | 9.646 | 7.739 | +1.907 | 0.0030 |
| ZL, same shape | 391.048 | 380.417 | +10.631 | 0.3355 |
| IT, same shape | 459.726 | 435.508 | +24.218 | 0.1575 |
| FSG, same shape | 571.617 | 578.458 | −6.841 | 0.6350 |

The shape-conditioned task supplies considerable information about the answer and has a different opportunity set. Its larger absolute match probabilities do not measure a larger leaf effect. Nine ZL pair comparisons from only two informative strata could distinguish identities within shape. IT and FSG had 16 and 26 such comparisons across four and seven strata. The full and single-leaf-omission ranges for the signed differences were +5.87 to +12.76 in ZL, +3.12 to +37.27 in IT and −11.50 to +8.14 in FSG. Uniform sampling over distinct types within each shape also left the identity question unsupported or unresolved. Each unrestricted omission stayed above one extra match per 1,000. These are physical-location and word-distribution results on TRAIN, without topic or headword labels.

## Verification and next action

The exact four-distribution expansion reproduced all matched and crossed probabilities. The randomization used 1,999 whole-face permutations within fixed local metadata strata, recomputing the common shape opportunities for each candidate quadruple. New result SHA256 f0c3293181add5f63be90c81464f47c7ba25d903823711f7d7d8d42a7af39b59. Freeze f845f729c19f07665100f3c5bd08b7e1fd0bebaf. All eight new source admissions closed. [Protocol](../experiments/E2270_BALANCED_LEAF_WORDS.md)

The next test should make the competing accounts predict complete words. Fit an open spelling distribution on other leaves, let a candidate front change the prevalence of word shapes or also the identity distribution within shape, and score its back without giving it the target words' lengths or ends. Check whether the correct front helps more than another nearby front and whether generated pages reproduce the relevant resemblance and repetition.
