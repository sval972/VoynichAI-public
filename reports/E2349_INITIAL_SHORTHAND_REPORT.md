# Full spelling was distinguishable in matched passages, but a lone unknown passage remained ambiguous

## Plain-language account

We took 56 passages from seven known sources. For each passage we created three streams of equal length: all letters from a continuous part of the passage, the first letter of every word, and the last letter of every word. We erased word spaces and tested how well each letter predicts the next in the other half of its stream. A consistent renaming of the letters leaves that calculation unchanged.

**Full writing scored higher than both shorthand versions in all 56 comparisons.** The smallest paired difference was 0.067 bits per transition in the Arabic medical text. But the manuscript would supply only one unknown stream. To simulate that situation we froze one cutoff using Arabic and Latin Genesis and Exodus, then used it on works outside the fitting set.

| External work | Full streams correctly called | Initial streams correctly called | Final streams correctly called |
|---|---:|---:|---:|
| Latin scholastic text (ITTB) | 8/8 | 8/8 | 5/8 |
| Arabic medical text (Ibn Baytar) | 5/8 | 8/8 | 8/8 |
| Gothic (PROIEL) | 8/8 | 7/8 | 7/8 |

The fitting ranges already overlapped. The lowest full-spelling score was −0.208 bits and the highest shorthand score was −0.009 bits; the prescribed midpoint was −0.108. Negative scores mean that learning adjacent-letter transitions predicted the other half worse than learning letter frequencies alone. The eight external mistakes were three genuine Arabic full-letter samples, three Latin word-final samples, one Gothic initial-letter sample and one Gothic final-letter sample. All 24 external matched comparisons still favored full spelling.

A paired contrast can survive a change of work even when it cannot identify the process behind an unpaired sample. Full spelling uses fewer source words to produce the same number of signs, and the projections omit editorial material by their original rules. This result does not qualify a manuscript classification. Park this classifier. Next test what the lengths and final words of actual manuscript lines can tell us about marks that transcribers recorded between them.

[Protocol](../experiments/E2349_INITIAL_SHORTHAND.md), freeze `fdb0e5b39aa6ae9131448c5358701c920aec3fd2`. [Scores and all seven sources](../results/E2349/producer_summary.json), SHA256 `360bdec2dc97eb0cbcb9f322c568e120088a5cfd82e9cc027b81a0fd200994ce`. The two calculations agreed on every score to ten decimal places and all 56 paired comparisons were checked from the output. Four FIT books and three development/training streams per pass are closed. No intermediate breakthrough.
