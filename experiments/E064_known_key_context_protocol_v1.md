# E064 - Fixed known-key contextual decoder, v1

Frozen 2026-09-24 before model/query outputs. Follow-up to E063.

## Question and predictions

Can fit-only adjacent-word context improve exact normalized-word recovery over fit frequency when the substitution key is supplied and word order inside each word is erased? Context can change choices only in ambiguous E063 bags. Neither decoder may exceed E063 target-coverage ceilings. Unique-candidate outputs must agree; unknown output cannot count as correct. No positive gain is assumed; report gains and regressions in every named view/batch.

## Inputs and segmentation

Use exactly E055 fitting selections and E063 query occurrence/candidate ledgers, hash frozen in registration. No additional text, vocabulary or native data. Eight views independent in code, not independent statistical samples. Fit GEN/EXO selected tokens only; segment at each book/verse ID boundary and fitting block edge. Query uses original 500-token blocks, additionally segmented at each book/verse boundary. Verse key = first three vertical-bar-separated components of preserved token ID; require four components and nonnegative numeric source-token index. Do not bridge different verses, blocks or books. Abjad-deleted tokens are already absent from these normalized sequences; do not reconstruct source words. Query segments can begin/end inside verses. No end-of-sequence probability: score only the conditional probability of the observed-length sequence given start.

## Models fixed in advance

Vocabulary = all distinct fit strings plus reserved unknown sentinel <UNK>; start context <BOS> is not a possible word. Reject input collisions with sentinels. Unigram u(w)=(count(w)+1/2)/(N+K/2), K=fit vocabulary size+1. Unknown has fit count zero. Count within-segment transitions including BOS -> first word, excluding EOS. Context count C(a) is number of outgoing observed transitions, not unigram frequency. Bigram P(w|a)=[C(a,w)+20*u(w)]/[C(a)+20]. This is a normalized distribution including UNK; an unseen context backs off exactly to u. Parameters 1/2 and20 are fixed baselines, not selected on queries.

## Exact inference and unknown policy

Each query position permits exactly E063 compatible fit words, sorted by Unicode. If empty, the sole candidate is <UNK>. Never add the target or <UNK> to a nonempty candidate bag. Unigram independently chooses highest fitting count, breaking ties by ascending Unicode. Bigram uses exact rational dynamic programming to maximize product P(w_i|w_{i-1}) within a segment; no beam, log rounding or epsilon ties. For equal exact products choose lexicographically smallest predecessor at each node and smallest final word; equivalently reverse-lexicographic path tie choice. Preserve number of optimal paths per segment, exact best score numerator/denominator, predicted path and candidate sets. Fit counts and smoothing do not use query targets. Score exact equality with same-view normalized target only after decoding. No vowel restoration, language selection or key optimization.

## Outputs and analysis

Save fitting unigram/transition sufficient statistics; complete segment outputs/scores/tie counts; each occurrence's two predictions and correctness; block, book/batch, batch and pooled-view summaries. For each summary record original n, E063 oracle ceiling, unigram/bigram correct, gains (wrong->correct), regressions (correct->wrong), changed outputs, no-candidate count, and correctness by each E063 category. Also save ambiguous-target-present opportunities and unresolved oracle deficit. Do not drop OOV words or count merely compatible words as recovered. No significance claims from related translations; per-book/batch heterogeneity is descriptive. All view variants reported, no winner chosen.

## Correctness, resources and stopping

Synthetic tests: smoothing mass, unseen-context backoff, BOS/verse reset, no cross-book transitions, final word having no outgoing count, unknown singleton, context-sensitive ambiguous pair, exact ties/count, repeated letters, brute-force path optimum and tie choice. Independent verifier reconstructs counts and uses separate rational dynamic programming with full path tuples (reverse-lex tie ordering), verifies probabilities/scores/all96,000 predictions, candidate constraints, summary identities and prior hashes. Test-only fixtures use exhaustive enumeration. CPU expected under three minutes, 100 MB output cap; no GPU/Azure. Each fresh output directory refuses overwrite. Preserve partial results if an invariant/resource limit fails; no silent parameter changes. Large fraction integers use local Python integer serialization limit disabled intentionally for exact scores. This is a known-answer adaptive control, not evidence of a Voynich key or translation.
