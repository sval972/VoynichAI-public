# E065 - Exhaustive one-swap dictionary-objective audit, v1

Frozen 2026-09-24 before key-perturbation outcomes. Follow E065 design brief.

## Population and hypothesis

Use the same eight E063 fit lexicons and 192 query blocks (96,000 occurrences); E064 frequency predictions provide an identity-key cross-check. No new text, target-driven alphabet choice, native text, normalization or language ranking. A correct supplied substitution key is represented by identity; every unordered pair of distinct fit-alphabet characters defines one wrong inverse key, applied uniformly within a query block. Exact anagram bags erase within-word order. The hypothesis under test is narrow: maximizing number of exact dictionary bag matches should prefer the true key locally. This can fail through higher-scoring wrong swaps or ties. Such failure does not refute every probabilistic/contextual decoder or language.

## Fixed key set and scoring

Fit alphabet = sorted union of code points in that view's fit word strings. Enumerate all combinations of two distinct characters, no sampling. Swap each pair bijectively; all other characters, including any query-only characters, stay unchanged. Report query-only character set, total occurrences and words containing them. Bag hit = transformed query bag exists in fit lexicon. Frequency prediction = maximum fitting count among compatible fit words, Unicode-lowest word on ties; empty bag predicts <UNK>. Exact recovery compares that output against original same-view normalized target. Oracle key is not used to add candidates. Count altered bags by transformed multiplicities differing from original; swaps can leave a bag unchanged when the two counts are equal, even if letters occur.

## Output and aggregation

Save complete alphabets/pairs, identity block scores, all swapped-key block scores (hit count, frequency correct count, changed-bag count), and all corresponding sums at book/batch, batch, and pooled-view levels. A pooled score applies ONE same swapped pair to every constituent block, not a per-block best-key mixture. For each scope compare identity with every swap: better; tied with changed observations; invisible (zero altered bags); worse. Invisible implies exact identity hits and recovery. Counts form an exhaustive partition. Save max hit score, all maximizing swaps, and min/max recovery among maximizing swaps; include identity separately so identity can be unique winner. A score maximum is only within identity plus one-swap neighborhood, not global certification. Keep original denominators and report complete per-block heterogeneity. No significance test or optimal alphabet/normalization selection.

## Predictions and correctness

Swap is an involution and preserves word length/multiplicity partition. Changed-bag target cannot be recovered by exact same-view bag compatibility; unchanged bags retain identical candidates and frequency outputs. Therefore wrong-key exact recovery cannot exceed identity recovery under this decoder. Dictionary hits can increase nonetheless (outcome to test, not assume). Synthetic fixtures: equal-count invisible swap with present letters; absent-letter invisible swap; repeated letters; a wrong swap increasing bag hits while decreasing target accuracy; bag-hit ties with altered bags; frequency ties; Unicode finals. Independently reconstruct every score by translating word strings and sorting characters rather than production count-tuple remapping, verify fit alphabets, pair coverage, candidate choices, pooled comparisons and identity E064 equivalence. Preserve hashes, failure artifacts and all negative outcomes.

## Resources

Local CPU expected under two minutes plus verification; no GPU/Azure. Cap 100 MB output, 10,000 swap pairs total and 250,000 block-key rows; fail instead of truncating. No full key search or contextual redecoding. Fresh result directory refuses overwrite. All files inside VoynichAI; main holdouts remain closed.
