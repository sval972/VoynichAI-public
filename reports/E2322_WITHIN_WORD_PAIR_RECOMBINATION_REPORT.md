# Adjacent sign pairs retain most of the observed whole-word reuse

## Plain-language account

E2321 showed that randomly putting signs into the right-sized positions loses a large amount of spelling information. This time we gave each reconstructed group every *adjacent pair* of signs at its exact place in the word. A beginning could be joined to another ending only where they shared the middle sign. Every resulting word kept its full rendering-width pattern in all three transcriptions.

Of 2,667 original words, **1,951 had already appeared in the same three recorded forms on other training folds**. Pair-preserving recombination predicts 1,911.35 such words on average. Within each group the original words contained **788 repeated occurrences beyond the first**, against an average of 762.84 after recombination.

| Outcome | Recorded | Expected | Excess, equal weight per changeable group | Required excess |
|---|---:|---:|---:|---:|
| Complete word attested on other folds | 1,951 | 1,911.35 | 0.98 percentage points | 3 points |
| Repeated occurrence within the group | 788 | 762.84 | 0.63 percentage points | 2 points |

Thirty groups contributed words that could change and 1,579 words fell in such cells. Both excesses were in the upper tail of random rearrangements (p = 0.0039 for each). **Neither met its registered effect-size threshold.** The small excesses suggest that longer word structure matters, while the original adjacent pairs already carry much of the information used in these two comparisons. The null received the actual pairs and their counts from each held group. It cannot establish that a writer generated words with a first-order rule.

Next determine how much reuse those supplied pairs mathematically force, and how much could vary under a different legal arrangement. Construct extreme arrangements and verify the boundaries on what is possible. That will show whether the small observed difference reflects a narrow range of possible vocabularies or a particular choice among many.

[Protocol](../experiments/E2322_WITHIN_WORD_PAIR_RECOMBINATION.md), freeze `c8baa76e2d693a53c9402fc591bb7c9eb1ca2b38`. Results, SHA256 `3aae53f53f8fbc59b203cb4e67edb56b1f47aaf481ddde9a74f7351f76f45338`. Exact lexical expectation and direct checks of reconstructed margins agreed with the audit. All eight input admissions closed.

## Cycle 46 review

The apparent ambiguity of exact transcription conversions was mostly resolved by taking the shortest source spelling, even for unfamiliar words. The strong ordering signal between recorded signs survived removal of every mechanically fixed within-sign contribution. Once all neighboring sign pairs were supplied, two whole-word reuse measures differed from the null by less than one percentage point per changeable group. These are limits and dependencies observed in the existing transcriptions; no new physical reading, language or meaning has been established.
