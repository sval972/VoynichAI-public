# E101 Local fragments and apparent order evidence

Completed 2026-09-30. Reordering intact two-word fragments retained the strongest finite order rank in all tested English and Hebrew groups, despite substantial displacement. This narrows what our contextual score can establish: local language fragments can suffice, without preserving their original larger order.

## Plain-language explanation

We cut known text into pieces and shuffled the pieces inside the original short passages. One version shuffled individual words; others kept pairs, four-word pieces or eight-word pieces together. We then asked our decoder whether the resulting order looked unusually good compared with more thoroughly shuffled alternatives.

Individual-word shuffles weakened the evidence. But every tested pair-preserving version still received the best rank, even though roughly nine out of ten word occurrences had moved. This does not mean the shuffled passages are entirely meaningless: they retain real words and small phrases. It shows why a strong score from this model cannot certify a coherent reading or translation. The next test will identify an exact mathematical limit of scores based on neighboring words.

## Frozen inputs and design

[Protocol](../experiments/E101_local_fragments_protocol_v1.md), [registration](../data/metadata/E101_preregistration.json), construction. We reused E097's candidate-only U requests for EN_LETTERS and HE_FINAL: 2,000 occurrences per view, four groups of 500, with the same book/block/verse boundaries. The models, languages, selected keys and dictionaries stayed fixed. No query plaintext targets entered generation or scoring. No native data or fresh holdout was opened.

Each view has the natural sequence plus two fixed-seed permutations for chunk sizes 1, 2, 4 and 8. Last short chunks remain intact. Every condition preserves each token occurrence, its candidate set and its length within its original segment. Thus the token/candidate multiset is identical; the original key-selection inputs are unchanged. No optimizer rerun or best-seed selection occurred.

Each condition was compared with 99 unrestricted within-segment shuffles and 99 shuffles preserving the **current reordered slot lengths**. The score is the product of maximum contextual path probabilities divided by the invariant unigram product. Rank 1/100 means none of these 99 references tied or exceeded the actual score. It is not a probability that the text is linguistic, correct or meaningful.

## Complete rank pattern

| Conditions | Group ranks per family | Best rank under ALL | Best rank under LENGTH |
|---|---:|---:|---:|
| Natural, both views | 8 | 8 | 8 |
| Single-word chunks, two seeds and both views | 16 | 0 | 0 |
| Two-word chunks, two seeds and both views | 16 | 16 | 16 |
| Four-word chunks, two seeds and both views | 16 | 16 | 16 |
| Eight-word chunks, two seeds and both views | 16 | 16 | 16 |

All 144 ranks, including the weaker individual-word cases, appear in the complete summary. These are dependent groups from two supplied-language texts and multiple related constructions, not independent false-positive trials.

## Actual displacement

| View and two-word seed | Token identities moved | Candidate values changed | Original adjacent pairs retained |
|---|---:|---:|---:|
| English 0 | 93.15% | 89.80% | 54.84% |
| English 1 | 94.30% | 90.95% | 54.63% |
| Hebrew 0 | 89.15% | 84.40% | 57.59% |
| Hebrew 1 | 89.75% | 85.75% | 56.68% |

The adjacent-pair denominator is 1,922 for English and 1,865 for Hebrew, excluding segment boundaries. Equal word candidates can hide identity movement, so both measures are retained. One of the 135 Hebrew segments is unchanged in two-word seed 0; none is unchanged in the other three two-word runs. No two-word segment fits wholly within a single chunk.

Large chunks have a stronger identity caveat. For eight-word conditions, 10/14 of 78 English segments and 55/62 of 135 Hebrew segments are identity permutations across seeds; 3 English and 14 Hebrew segments contain only one chunk. All conditions, not just the strongest examples, are preserved in the movement summary.

## What this establishes

Observation: all two-, four- and eight-word constructions keep the best tested rank under both reference families. Inference: substantial local transition evidence survives disruption of larger ordering, so these ranks do not validate whole-passage coherence. A stronger statement that the model accepts completely meaningless text would require independent evidence of meaninglessness; we do not make it.

The model uses neighboring-word probabilities, making this sensitivity plausible. Candidate ambiguity and unknown words complicate a simple attribution to retained pairs, and we have not estimated a causal contribution per surviving pair. E097 already separated order evidence from exact key recovery; E101 further separates it from preservation of the original larger sequence. No new language or cipher family is established.

## Verification and next decision

[Validation](../results/E101/v1/validation.json) replays all 383,400 exact paths, 7,200,000 prediction positions, 14,400 group products and 144 ranks with a separate full-path rational decoder. Fifteen scientific tests pass. Independent permutation and movement reconstruction verifies every actual control and reference; all natural actual paths match E097 exactly. Prior artifact hashes remain intact. Reference RNG differs from E097, so reference ranks are not claimed to be identical across experiments.

No failures required a protocol change. Raw sources and previous results remain immutable. Local CPU only; no GPU or Azure resources.

[E102 design](../experiments/E102_design_brief.md) tests an exact transition-preserving rearrangement certificate. It will state the boundary between a feasible path's preserved score and the optimum after re-decoding, and will not label artificial rearrangements as proven nonsense. We will then close threshold tuning for this local score and return to stronger structural or generative evidence.
