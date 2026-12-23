# Two reference matches can survive substantial reading errors

**Park this cutoff for identifying a key.** With the true spaces supplied, swapping two letters in at least 40 of 576 positions still passed in **118/178 Guizot cases (66.3%)** and **143/174 Sallust cases (82.2%)**. In 111 and 139 of those passes respectively, every apparent matching type retained its correct spelling. A handful of surviving words can therefore conceal many errors elsewhere.

The rule requires two distinct complete word types of at least four letters found only in the corresponding reference, on at least three of four suffixes. With correct letters and spaces, Guizot had 5, 3, 5 and 3 such types in order. Sallust had 5, 4, 5 and 5. The checks reproduced the [original counts](EXPOSED_REFERENCE_WORD_CAPACITY.md) and all 80 segment round trips. One global swap per trial changed letters across all four suffixes while keeping the true spans. A separate trial kept letters fixed and rotated the 143 interior gap labels within each suffix by a common offset, retaining ambiguity. The text itself never wrapped.

| Author | Alteration | 0 qualifying suffixes | 1 | 2 | 3 | 4 | Passes |
|---|---|---:|---:|---:|---:|---:|---:|
| Guizot | All exchanges | 2 | 11 | 56 | 97 | 159 | 256/325 |
| Guizot | ≥40 letters changed | 2 | 11 | 47 | 89 | 29 | 118/178 |
| Guizot | Gap rotations | 139 | 3 | 0 | 0 | 0 | 0/142 |
| Sallust | All exchanges | 0 | 7 | 24 | 43 | 251 | 294/325 |
| Sallust | ≥40 letters changed | 0 | 7 | 24 | 43 | 100 | 143/174 |
| Sallust | Gap rotations | 135 | 7 | 0 | 0 | 0 | 0/142 |

### How many apparent matches changed spelling?

Each denominator counts distinct matching types pooled over the four suffixes within a trial, then summed over trials. Each numerator counts the ones whose spelling differs at the same original span. A spelling can recur across trials.

| Author | Exchanges | Changed / matches | Changed / matches in passes | Passes with any changed match |
|---|---|---:|---:|---:|
| Guizot | All | 15/3,591 | 11/3,106 | 8/256 |
| Guizot | ≥40 changes | 14/1,562 | 10/1,173 | 7/118 |
| Sallust | All | 12/3,903 | 5/3,718 | 4/294 |
| Sallust | ≥40 changes | 12/1,658 | 5/1,473 | 4/143 |

The material subset uses every normalized gold position, including segment edges. The [earlier spacing experiment](PRACTICE_SPACE_WRONG_KEYS.md) counted changes to available decoder predictions, giving different denominators. Among gap rotations even the strongest cases qualified on just one suffix. This distinguishes the specified displacements on these exposures with letters supplied. Local boundary mistakes, other orderings and independent works remain untested.

The alternatives repeatedly perturb the same passages. These fractions describe finite sets of transformations. They give no independent error rate, authentication of a translation or permission to test a manuscript. No new scoring or review follows from this result.

[Frozen method](../experiments/EXPOSED_VOCABULARY_SPECIFICITY.md) and [code](../tools/exposed_vocabulary_specificity.py) at 5c7f9f4473 · Counts including per-suffix totals. One 3.11-second count run produced 4,064 bytes. No text, keys or predictions were exported.
