# E102 Exact transition preserving decoder collisions

Completed 2026-09-30. We constructed reordered requests that preserve an optimal path's directed word transitions. Across eight fixed conditions, every re-decoded segment had exactly the original maximum probability. This is a constructive limitation of the frozen first-order decoder, not a translation result.

## Plain-language explanation

Our current context model scores each word using the word immediately before it. Repeated words can act as junctions: we can rearrange the pieces joined at those junctions while keeping every scored neighboring pair. The model then sees exactly the same ingredients for a good score, even though many words have moved.

We tested this on four known-language controls. About 36–60% of word occurrences moved, and about 29–54% of candidate lists changed position. Nevertheless, every segment kept exactly the same best score. This does not prove that the rearranged passages are meaningless. It proves that this model cannot distinguish some different larger arrangements from their score alone. We will stop tuning a translation-acceptance threshold for this local score and return to broader structural comparisons.

## Conditional guarantee

[Protocol](../experiments/E102_transition_certificate_protocol_v1.md), [registration](../data/metadata/E102_preregistration.json). Let the original optimal path be w1,...,wn, with BOS as w0. Under the fixed model its probability is the product of P(wi | w(i-1)).

Give each token occurrence a directed edge from its preceding decoded word to its own decoded word, retaining the occurrence's ID and full candidate set as the edge label. A complete directed Euler trail from BOS traverses every edge once. Its destination sequence has exactly the same transition multiplicities as the original path. Each destination remains a permitted candidate for its attached token. Hence:

- The constructed feasible path has exactly the original optimal probability.
- The reordered request's new maximum is **at least** that probability.
- Its unigram denominator is unchanged because the token/candidate multiset is unchanged.

The guarantee is a lower bound on the new optimum, not a theorem of optimum equality. A synthetic ambiguous-candidate fixture demonstrates strict increase. The empirical equality below is therefore a measured outcome. The model, segment resets, candidate sets and score definition are all part of the claim.

For an abstract illustration, `a b a c a d` and `a c a b a d` have the same directed neighboring pairs and first word. The construction exploits that kind of repeated junction; it does not posit that either sequence is a historical text.

## Frozen construction

Four E097 U requests were reused: Arabic, English, Hebrew and Latin, each with 2,000 occurrences in four 500-token groups. All inputs are previously consumed modern development controls. No query plaintext targets were read. E079 models and original E097 maximum paths stayed fixed.

Two predeclared seeds per view shuffled outgoing edge lists, followed by deterministic edge-labeled Hierholzer traversal. Every original segment and every occurrence remained present. Identity outcomes were retained; there was no best-seed selection, rejection sampling or uniform-trail claim. This is an adversarial construction using the decoder's chosen path, not an independent historical generation model.

## Complete outcomes

Counts are out of 2,000 occurrences per row. Candidate lists can repeat, so moved identities and changed values differ.

| View | Seed | Identities moved | Candidate values changed | Witness words changed | Segments with equal / greater maxima |
|---|---:|---:|---:|---:|---:|
| Arabic | 0 | 934 | 757 | 758 | 134 / 0 |
| Arabic | 1 | 936 | 750 | 751 | 134 / 0 |
| English | 0 | 1,159 | 1,030 | 1,030 | 78 / 0 |
| English | 1 | 1,196 | 1,076 | 1,076 | 78 / 0 |
| Hebrew | 0 | 755 | 616 | 617 | 135 / 0 |
| Hebrew | 1 | 712 | 587 | 587 | 135 / 0 |
| Latin | 0 | 930 | 788 | 788 | 123 / 0 |
| Latin | 1 | 986 | 836 | 838 | 123 / 0 |

All 940 segment maxima and all 32 group maxima are exactly equal before and after rearrangement. Full group results include identity segments, actual value changes, retained adjacency, rational ratios and score hashes. Aggregate retains every condition. No semantic accuracy or finite-reference rank was assigned.

## Interpretation and research decision

This extends E081's dictionary-score collision result to a concrete limitation of contextual decoding. It does not mean context is useless: earlier controlled tests found predictive gains. It means favorable local evidence can leave larger sequence structure unidentified, and cannot alone establish a readable manuscript interpretation.

The artifacts are constructive counterexamples to score-based uniqueness, conditional on these input/model choices. They are not a general estimate of error rates or a claim about how Voynich was produced. Language, key recovery, coherence and historical mechanism remain separate questions.

Close local-score acceptance-threshold tuning. The [next design](../experiments/E103_design_brief.md) reuses our established neighboring-edge predictors on the broader Latin and English source controls, with separate source-group fitting/evaluation and the existing budget controls. Native results will be reused from sealed training-only analyses; main native holdouts stay closed.

## Verification

[Validation](../results/E102/v1/validation.json): 15 scientific tests; a separate recursive construction replay; exact edge counts and feasible-path probability checks; 1,880 full-path optimum verifications across 32,000 prediction positions; all 6,121 prior hashes. Every original/reordered candidate assignment and permutation is verified. The synthetic fixture explicitly prevents confusing the lower-bound theorem with universal equality.

No protocol change, scientific failure, raw-source replacement, GPU, Azure resource, or background job. All results and code are preserved locally.
