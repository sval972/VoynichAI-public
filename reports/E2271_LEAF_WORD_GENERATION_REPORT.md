# Opposite-side vocabulary improves complete-word forecasts but still misses how words recur

## Plain-language account

We had the front of a manuscript leaf and tried to predict the full spellings on its back. The models had to predict each word's length and boundary signs as well as its interior. All fronts and backs in the local comparison set were excluded when learning the background. Borrowing word shapes from the genuine front improved prediction over that background in every reading. Borrowing the identities of words inside those shapes improved it further in every reading.

The stronger comparison asked whether the **correct** front helped more than another nearby front with the same catalogue attributes. Shape-specific evidence cleared the threshold in ZL and FSG, while evidence for the particular words cleared it in IT and FSG. Neither layer cleared this stricter criterion in all three readings. Both layers did so in the historical FSG transcription.

The strongest generator did reproduce the fraction of words appearing on both faces in all three readings. It still generated **too few words unfamiliar to the fitting data, too few within-line repetitions, too few one-substitution pairs and too few adjacent exact-or-substitution pairs** in all three. A model that learns a useful page vocabulary can therefore predict words better while failing to reproduce their local arrangement and diversity.

## Predictive gains, bits per complete word

| Reading | Leaves / target words | Background cost | Shape gain / advantage over another front | Shape assignment tail | Added interior gain / advantage over another front | Interior assignment tail |
|---|---:|---:|---:|---:|---:|---:|
| ZL | 10 / 1,186 | 12.070 | +0.077 / +0.052 | .0085 | +0.115 / +0.076 | .0430 |
| IT | 16 / 3,130 | 12.485 | +0.124 / +0.063 | .0405 | +0.101 / +0.061 | .0020 |
| FSG | 28 / 3,877 | 11.838 | +0.134 / +0.059 | .0005 | +0.050 / +0.031 | .0180 |

The predeclared assignment threshold was .025, with a gain above .01 bits per word under each leaf omission as well. These are dependent views of one manuscript and different eligible leaves. Generation supplied the target's count of word slots per line. The procedure does not identify a semantic topic, language or body of independently read text.

## Generation and verification

In FSG, for example, 21.92% of observed words were unfamiliar to the fitting stock, versus a 12.89–16.17% generated envelope for the full model. The observed within-line exact and substitution rates were 1.44% and 3.00%, versus generated upper endpoints of 1.01% and 2.10%. The adjacent exact-or-substitution observation of 5.21% exceeded the 3.01% upper endpoint. The other two transcriptions show the same four discrepancies. The comparison used 99 complete panels for each law, averaging each rate by leaf. None of the nine model/reading combinations covered all five diagnostic envelopes.

Independent sequential marginalization checked each complete-word score against the mixture calculation. The producer and auditor matched every one of 16,038 generated verso hashes and all diagnostic counts, using the same generator and separate pair-count implementations. Output SHA256 7658a8b499600465d2cb2d86ce8dadd34a934af8a3bf7ce1368715cf611ffe00, freeze da985129f34689ecaebd092c9b85c2e63ce77eaa. All eight source admissions closed. [Protocol](../experiments/E2271_LEAF_WORD_GENERATION.md)

Next distinguish *which established word is reused* from *when a new spelling first appears*. Couple two generators so they introduce precisely the same new word at precisely the same position and share the same front-page information. One chooses words to reuse by cumulative frequency, the other favors recent occurrences. That comparison can isolate local reuse preferences without a change in vocabulary growth masquerading as a recency effect.
