# E065 design - Does dictionary matching favor the correct key?

## Plain-language explanation

Our last test supplied the correct letter key. Next deliberately make a small key error by exchanging two letters. Check every such exchange in each fixed alphabet and ask whether a wrong key can receive an equal or better dictionary-match score. A method that prefers a wrong key cannot be trusted merely because many words fit its dictionary.

## Prospective scope

Use existing fit lexicons and all frozen query blocks. Define alphabets only from fit characters; leave any query-only characters unchanged and report their occurrence coverage. Enumerate every unordered distinct pair in that alphabet, applying the same swap globally to every word in a query block. Correct key is identity in this known-answer setup; arbitrary within-word scrambling is already removed by exact bags. Preserve complete alphabets and pair inventories, no random selection or native text.

For each block and each swapped key, count exact bag hits, frequency-only exact target recoveries with frozen Unicode tie rule, and number of query word bags altered by the swap. Compare to identity without normalizing away absent words. Keep better/tied/worse dictionary scores separate; further distinguish invisible swaps (all observed bags unchanged) from equal-scoring swaps that alter observations. Dictionary-hit maximization is the only objective under audit, not the entire Hauer-Kondrak decoder or every contextual objective. A one-swap neighborhood cannot certify a global key optimum.

Preregister resource bounds, alphabet treatment, summaries and hand fixtures before outcomes. Independent reconstruction should transform sorted strings rather than count-tuples, confirm every key is a bijection/involution and verify all score comparisons. Report per-view/batch/book/block and pooled-key outcomes with no claim of independent samples. Retain cases where correct key wins as well as misleading scores. No GPU/Azure expected.
