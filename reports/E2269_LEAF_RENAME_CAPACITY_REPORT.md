# The joint renaming restrictions force a majority of correct leaf pairings

## Plain-language account

The previous study could usually pair a leaf's front with its back by comparing their vocabularies. Randomly renaming words while preserving their shapes and frequencies across pages often worked equally well. We asked whether those renamings could have made the majority of answers wrong, even if chosen deliberately.

**They could not.** If a word can exchange names only with a word of the same length, the same first and last signs, and the same numbers of front and back pages containing it, at least **9 of 12 ZL, 17 of 21 IT and 24 of 35 FSG** choices must still be correct. The guaranteed majority survives removing any one participating leaf. The earlier strong control therefore could never have erased the majority signal.

Keeping only the word shape gives a different answer. We constructed one consistent renaming for every comparison within each local group that leaves only **1, 0 and 0** correct choices. Keeping only face frequency allowed **0, 1 and 1** correct. Both restrictions together force a consequence that neither restriction alone forces in these data. The constructions demonstrate possibilities. They do not estimate the chance of a deliberate arrangement or identify a writer's motive.

## Guaranteed and attainable scores

| Reading | Choices | Both restrictions, lower bound to best erasing map found | Worst single-leaf omission lower bound | Shape-only map found | Frequency-only map found |
|---|---:|---:|---:|---:|---:|
| ZL | 12 | 9/12 to 10/12 | 7/10 | 1/12 | 0/12 |
| IT | 21 | 17/21 to 17/21 | 13/17 | 0/21 | 1/21 |
| FSG | 35 | 24/35 to 25/35 | 20/31 | 0/35 | 1/35 |

Values in the map columns are attainable accuracies, with half credit for ties. The IT strict worst-case score is exact because the bound and the constructed map meet. The strict ZL and FSG global minima remain in the displayed intervals. Under the joint restriction, nine of twelve ZL pair outcomes, 19 of 21 IT outcomes, and 29 of 35 FSG outcomes had invariant signs. In FSG, five were necessarily wrong and 24 necessarily right. These are properties of the observed vocabularies and permitted permutations, conditional on the physical roster and scoring rule. They establish neither a particular topic nor which individual words matter semantically.

## Verification and next action

All 51 reading/mode/stratum combinations are represented by the per-stratum ledgers (3 ZL, 5 IT and 9 FSG strata, each under 3 modes). Every candidate mapping was checked bijective within the relevant classes and scored on all choices simultaneously. Exact per-pair overlap-vector enumeration succeeded on 12/12 ZL, 20/21 IT and 35/35 FSG under the joint restriction. Censored cases retained rigorous bounds and explicit feasible maps. Completing individual pair enumerations does not guarantee their most adverse choices can occur simultaneously. Both calculations agreed on SHA256 8f9dd92f8f9bcf881a7e3d16279d86c36fc169a6bfaf6dcefccd9e8c1f000320. Freeze 349968eb9e0bb545d271c3e09c1161fa21ad1ea2. Eight derivative admissions closed. [Protocol](../experiments/E2269_LEAF_RENAME_CAPACITY.md)

The frequency condition uses information about the true vocabularies of both fronts and backs. To test whether whole-word affinity survives without that supplied constraint, give the four faces equal opportunities within each word shape. Compare the exact chance of drawing matching words from the genuine and crossed pairs, with identical word lengths and boundary signs already supplied. This also tests the effect of unequal text coverage.
