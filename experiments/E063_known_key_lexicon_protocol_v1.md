# E063 - Known-key exact-bag vocabulary audit, v1

Frozen 2026-09-24 before corpus outcomes. Implements the preserved E063 design brief.

## Question and estimands

With the substitution key already inverted, how often does a fixed fitting lexicon contain the exact normalized query word, and how often does a bag match mislead? No native text, mapping search, spelling changes, language ranking, model fitting beyond counts, or context decoding.

## Inputs and population

Use only results/E055/v1/selected_blocks.jsonl.gz and results/E057/v1/selected_blocks.jsonl.gz, hashed in preregistration. All eight named views remain separate. Pool E055 GEN/EXO fitting blocks (10000 tokens/view); query every non-fit block from E055 (B055) and E057 (B057), 500 tokens/block. Require 192 query blocks, 96000 query occurrences and 80000 fitting entries. Preserve candidate language, view, book, role, batch, block, token index and original token ID. Assert fit/query book-role separation and within-view query ID disjointness across batches. This is an adaptive known-answer pilot on related translations, not new independent confirmation. Main native holdouts remain closed.

## Exact rule

Bag = sorted (Unicode code point, multiplicity) tuples, no further normalization. Lexicon = distinct fit words grouped by bag, with complete lexicographically sorted candidates and fit occurrence counts. A target is its SAME-VIEW normalized word; abjad output is not vowel restoration. For each query save target, bag, all candidates and counts, target-in-vocabulary and one exhaustive category: no_candidate, unique_correct, unique_wrong, ambiguous_target_present, ambiguous_target_absent. No fit-count winner is chosen in this audit.

## Summaries and predictions

Report each block, each view/batch/book, each view/batch and each view pooled over both batches. Keep original denominators; each block has 500 tokens. Include five category counts, bag-hit count, target coverage / strict lexicon oracle ceiling, misleading bag hits, candidate-list size total/max, unique query types/bags and fit vocabulary/bag counts. Equal-block category rates must equal pooled rates because block sizes are fixed; show both as exact numerator/denominator pairs. Unique type/bag counts are separate unweighted inventories, not token accuracy. Algebraic predictions: target coverage = unique_correct + ambiguous_target_present; bag hits = all but no_candidate; misleading hits = unique_wrong + ambiguous_target_absent = bag hits - target coverage. Folding/deletion may change ambiguity but no directional statistical test or preferred view is selected. View selections can differ after empty-token removal; no paired causal interpretation.

## Correctness and execution

Scientific fixtures cover stop/pots, wrong-only anagrams, missing bags, repeats, frequency ties/inequality without candidate deletion, Unicode final forms, exact-length distinctions and role/ID checks. Independent verifier uses sorted-character bags and direct string counts, not production bag/category functions; reconstruct all lexicons, occurrences and summary rows, set identities and input hashes. Preserve failures. Freeze protocol and source input hashes before outcomes; runtime records implementation hashes. One local CPU run, expected under 60 seconds, hard output budget 100 MB and 96000 query rows. No GPU/Azure. Stop safely on failed invariant or budget; never overwrite existing output. Tests may precede run. All outputs inside VoynichAI.

## Interpretation boundary

A dictionary hit is not correct recovery. Even the oracle cannot recover an absent target with a strict fixed vocabulary. These known-key necessary conditions do not establish a Voynich key, language, semantics, or the validity of arbitrary anagrams. Any contextual decoder requires separate preregistration of target, vocabulary, unknown-word handling, language model and metrics.
