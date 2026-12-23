_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# Corresponding page inventories can teach a productive sign conversion with all word positions hidden

## Plain-language account

Imagine two editors record the same manuscript in different alphabets. For training, we tell the computer which collections of words came from corresponding pages. We hide the word order, give it no alphabet key, and supply no example of a word paired with its spelling in the other reading. It proposes word correspondences from where the words occur, then learns how individual signs expand. On other physical leaves it must predict the entire second spelling from the first.

With only the page bags, it spelled **67.5% of new ZL words and 76.6% of new IT words exactly**. Both the input word and the correct answer were absent from their respective training vocabularies. Matched line bags also worked. Pairing the wrong pages, shifting the lines within each page, or supplying only corpus-wide word frequencies produced zero exact answers for their respective controls.

This is a reproducible intermediate result about key recovery. Correct physical correspondence contains enough information to learn a substantial part of these editors' recording conventions. It relies on two readings of the *same text*, and the page bags were constructed from lines known to be present in both sources. A historical text in an unknown language supplies a different problem. The experiment assigns no sounds or meanings to Voynich signs.

## Exact held-word accuracies

| Training information | ZL, 43 groups / 544 words / 532 types | IT, 44 groups / 1,263 words / 1,204 types |
|---|---:|---:|
| Known word ranks, positive reference | 76.7% | 78.1% |
| Matched unordered lines | 74.4% [68.3%, 80.3%] | 75.5% [70.7%, 80.0%] |
| Wrong line within page | 0% | 0% |
| Matched unordered pages | 67.5% [61.1%, 73.8%] | 76.6% [71.9%, 81.0%] |
| Wrong page from another physical group | 0% | 0% |
| Only total word frequencies | 0% | 0% |


The learner provisionally associates words only when their document count profiles are unique mutual best matches. Names and spellings within each alphabet are used to decompose those provisional word pairs into sign conversions. Errors in the proposed dictionary are possible. The final assessment compares predictions with equal word ranks, where offsetting word divisions remain possible. Both editorial readings refer to the same physical manuscript.

## Verification and next study

The [frozen study](../experiments/E2292_BAG_READING_CODE.md) is at `732fef374b1e80f7067cff2b9519d5d7d9489e60`. The producer used pairwise minimum counts and the auditor reconstructed the same table by summing shared count thresholds. They agreed on every provisional dictionary, derived code, held prediction and summary, SHA256 `0f45426b4f362670fe388cad3934d1db7327d0dcc7091d059eb67723f95cb675`. All four input admissions in each phase closed. The f111r.14 mask and protected data remained outside evaluation.

Next remove two supplied facts: the true page pairing and selection of the same underlying lines. Use complete eligible page inventories from each reading independently. Hide page names and order, match the pages using only their internal vocabulary relationships, and test whether the resulting alignment still teaches a productive converter. A supplied-page reference on the identical independent rosters will distinguish loss of text coverage from failure to recover page pairing.
