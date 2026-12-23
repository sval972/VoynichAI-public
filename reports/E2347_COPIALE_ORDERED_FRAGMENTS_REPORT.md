# The historical page-only keys predict short, verifiable pieces of an unseen answer

## Plain-language account

Knowing some letter values is useful only if they yield the right letters in the right order. We applied the already saved Copiale keys to the original sequence of cipher signs on pages excluded from fitting. Every unknown sign interrupted the prediction. We then compared fragments of at least four letters with the published German answer. Fragments had to fit without overlap, in their original order. We also tried another answer line of similar length on the same page.

| How the key was learned | Held pages | Long fragments | Predicted long letters that fit | That fit a wrong line | Share of the full German answer covered |
|---|---|---:|---:|---:|---:|
| Corresponding page totals | Even | 316 | 97.6% | 1.7% | 7.1% |
| Corresponding page totals | Odd | 333 | 81.3% | 3.2% | 6.6% |
| Corresponding line counts | Even | 2,052 | 73.0% | 1.6% | 45.1% |
| Corresponding line counts | Odd | 1,856 | 70.9% | 1.6% | 42.9% |

The page-only keys passed the prespecified fragment test in both halves. They made relatively few claims. The line-trained keys covered much more of the answer but missed the 80% threshold for how much of their own proposed material could be placed. Placement somewhere in the correct line gives an upper bound on exact historical positions. The wrong-line control shows that such placements were uncommon by chance in this comparison.

On the rare stretches where *both* methods proposed at least four letters for the same signs but disagreed on content, there was one disputed stretch on even pages, matching PAGE alone, and 49 on odd pages, matching LINE alone. These cases give no split-stable preference. If every predicted fragment, including one- to three-letter pieces, must fit jointly, PAGE was compatible with 461/508 even and 227/509 odd lines; LINE with 104/508 and 120/509. Unknown material could fill any gaps. Compatibility is weaker than a complete reading.

## Cycle 53 review

E2343–46 measured line-edge spelling and tested hidden positions. A subsequent inspection found that the EVA helper omitted the inherited linked-fragment flag on rows with an ordinary locator. Treat the original EVA and shared-roster results as provisional until the effect is measured. The FSG corpus eligibility explicitly checked the flag. E2347 independently establishes a historical lesson: corresponding pages can yield correct ordered fragments without supplying line matches, but an attractive partial key may cover only a small fraction of the answer. No equivalent plaintext for Voynich is known. No independently certified Voynich breakthrough.

[Protocol](../experiments/E2347_COPIALE_ORDERED_FRAGMENTS.md), freeze `9bb786dcf5c5b931ad9caf9b052f0f02a3a5257e`. Page-derived fragments, line-derived fragments, audit receipt, digest `653eeb7b71a22d17b85d2b217d7c02d117b5c84db6b4fe4c83445817aaeaf96d`. Each of 1,017 cipher intervals was read only at the documented TRAIN coordinates and reconciled with authenticated field counts. Fourteen total file admissions closed. Next resolve the eligibility issue and pursue a distinct manuscript-relevant question while that correction is pending.
