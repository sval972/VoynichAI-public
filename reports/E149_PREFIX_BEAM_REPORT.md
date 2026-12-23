# E149: Probability-summing decoder known answers pass

2026-10-02. [Protocol](../experiments/E149_prefix_beam_protocol_v1.md), exact tiny cases, pruning controls, [summary](../results/E149/v1/summary.json), [verification](../results/E149/v1/validation.json).

## Findings

Ten frozen tiny logit cases cover 44 complete-sequence probabilities. Without pruning, the prefix decoder agrees with exhaustive path grouping, maximum log-probability error8.89e-16, and selects a sequence with optimal probability to numerical tolerance. Total probability mass agrees with one. Four beam-pruning cases respect stored probability lower bounds. Two extreme-logit cases remain stable, maximum log error4.55e-13. The frozen mathematical correctness prediction passes.

The exposed two-frame contrast is instructive: each step prefers blank with probability .6 over a label with .4. The best individual path is empty after collapse with probability .36, yet all paths producing the single label total .64. Probability summation correctly chooses that label. This is a canonical CTC distinction and a known-answer control, not a new method or manuscript discovery.

Blank-ending and nonblank-ending masses handle repeated labels separately. Pruned beams discard paths; their stored sequence masses are lower bounds and their selected output is approximate. Beam width does not certify exact MAP on long sequences or guarantee lower character error. No language model, lexicon, source character or phonetic prior was added.

## Verification and next step

Twenty-two fixtures pass. Independent path-product reconstruction checks44sequence probabilities, all normal MAP selections, four lower-bound cases and extreme scores against the separately verified forward recurrence. All9,508prior hashes pass. No real text/image or model fitting was used; caps are512time steps,30classes and beam256.

Next run a frozen beam1/8/32 diagnostic on the unchanged E145known-script weights/features, including mispaired-model and blank-image controls. This will be explicitly exploratory development, with every probability/error comparison retained. It will not retrospectively rescue E145/E146failures or establish a useful reader. [Next design](../experiments/E150_design_brief.md).

## Plain-language explanation

The decoder now adds up different ways the same complete answer could be produced. On tiny examples, we can list every possibility, and the new calculation matches them.

This matters because the best guess at each image step can give a worse complete answer than several less obvious paths added together. But limiting the search can still miss possibilities, and a more probable answer can still be wrong.

Next we will apply this verified calculation to the unchanged practice model. That will test how much of its poor output comes from the decoder, without training it again or claiming that Voynich has been read.
