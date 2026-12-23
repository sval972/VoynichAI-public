_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E027: fixed published-generator outputs miss neighboring-word dependence and vocabulary diversity

Completed 2026-09-20. [Protocol](../experiments/E027_comparison_protocol_v1.md), [results](../results/E027/v1/results.json), all contrasts, [verification](../results/E027/v1/validation.json).

## Plain-language explanation

The copying program can produce text with manuscript-like spellings, but resemblance is not enough. We tested whether it also reproduces several measurable patterns together, using equally sized samples from its two fixed outputs and from our existing manuscript training data.

The clearest mismatch is between neighboring words. In both tested outputs, a word's ending tells us much less about the next word's beginning than it does in the manuscript. This holds both before and after our fixed randomized comparison, across both sample sizes and all registered character representations. The program also repeats vocabulary more: manuscript samples contain a larger fraction of distinct words on average.

Patterns inside words are less decisive. Their comparison changes with how written symbols are grouped into units. This is a useful reminder that a plausible-looking word shape or a single uncertainty score cannot establish an explanation.

The surprising point for this project is that the original program already contains a rule using the previous word's ending, yet the tested outputs still fall well short on the broader neighboring-word measurement. We have not identified why that happens. The rule might activate infrequently, be filtered by later operations, or affect a narrower pattern; those are possibilities to investigate, not conclusions.

This constrains one concrete version and two selected outputs. It does not rule out every copying process, identify a language, or translate any text. The broad observation may overlap earlier work; publication novelty is not established.

## Design and support

E026 seeds 19 and 55 only; no new generation, parameter search, warm-up trimming or native holdout use. The displayed seed line is excluded, while all 11 internally remembered seed words can still influence subsequent output. Native values are the unchanged E015 saved training-only samples. All six transcription/spacing views in EVA and source-specific detailed STA are retained, including redundant IT controls.

Each line contributes disjoint four-word windows with incomplete tails excluded. Generated seed 19 supplies 2,186 windows / 8,744 candidate words and 2,079 tail words; seed 55 supplies 2,162 windows / 8,648 candidate words and 1,820 tails. Every generated form, including forms in tails, exactly maps and round-trips under both fixed STA maps. Generated IT/ZL-map statistics coincide here; they are sensitivity encodings, not independent observations.

Each generated artifact is explicitly one source group. E015's ten-native-group support flag remains false for it; the prospectively distinct fixed-document support gate requires sufficient windows and complete mapping, and passes. No artificial pages are counted as independent manuscripts. Samples use 128/256 windows (512/1,024 words), 32 samples each and 100 within-window right-edge references. Six generator configurations produce 384 analyses / 38,400 reference tables. Samples overlap; their ranges are descriptive rather than confidence intervals.

## Full registered contrast directions

All differences below are native minus generated. Forty-eight groups are 12 native configurations x two seeds x two budgets, with duplicate views/maps retained as controls, not independent evidence.

| Endpoint | Range of group mean differences | Direction across groups |
|---|---:|---|
| Mean units per word | +0.062622 to +0.603760 | Native larger in all 48 means |
| Distinct-word fraction | +0.033508 to +0.079834 | Native larger in all 48 means |
| Unit unigram entropy, bits | +0.052357 to +0.131299 | Native larger in all 48 means |
| Within-word conditional entropy, bits/pair | -0.131238 to +0.134407 | Mixed: native larger in 27/48 means |
| Raw neighboring-edge MI, bits/boundary | +0.136954 to +0.206217 | Native larger in all 48 means |
| Raw-minus-reference MI, bits/boundary | +0.130523 to +0.173352 | Native larger in all 48 means |

For both edge measurements every one of the 1,536 index-matched sample differences is positive; the smallest is +0.044619 raw and +0.039019 reference-relative. Index matching is bookkeeping, not a paired source experiment or an independence claim. Distinct-word differences sometimes reverse at individual samples (minimum -0.011719), despite consistently positive means. Do not turn these descriptive directions into unregistered p-values.

Generator mean reference contrasts range from -0.011523 to +0.001702 bits/boundary. The reference-relative result is about this registered within-window reference, not a universal absence-of-dependence claim. E016's scope sensitivity and E023's support warning remain relevant; we did not search alternative references for a preferred result.

At 256 windows in EVA:

| Text | Within-word conditional entropy | Distinct-word fraction | Raw edge MI | Reference contrast |
|---|---:|---:|---:|---:|
| IT strict manuscript | 1.986880 | 0.548370 | 0.288318 | 0.150201 |
| ZL strict manuscript | 1.933325 | 0.543335 | 0.268405 | 0.144014 |
| Generator seed 19 | 1.858500 | 0.487579 | 0.103165 | -0.006279 |
| Generator seed 55 | 1.859257 | 0.490112 | 0.103130 | -0.005201 |


The EVA figure displays one IT view because its three spacing-policy outputs coincide, and shows all ZL policies. Full representation/budget outcomes remain in the registered tables. No composite fit score or winning alphabet was selected.

## Verification and limitations

The numerical run took 40.81 seconds. Independent verification reconstructs all windows, sample selections, unit spans, token counts, 38,400 shuffled edge tables and values, all aggregate statistics and all contrasts. It uses the earlier independently implemented E015 arithmetic rather than the production scorer. All 25 relevant existing window, edge and unit tests pass as part of validation. Full independent verification took 42.97 seconds. All original result/source/protocol seals are checked.

An initial verifier completed numerical reconstruction but encountered Windows Errno22 during test-log flushing. The initial verifier and partial log are preserved. Recovery buffers test output before one write; no experiment output or scientific arithmetic changed. See storage note. The figure was visually inspected.

Only two fixed generated documents are tested. Their arbitrary seeds, initialization, length/profile mismatch, externally manuscript-informed rules, restricted-build adaptations and unverified original-binary equivalence limit generalization. Manuscript/historical source breadth remains limited. The generator was not trained or tuned to these measurements. Neither mismatch nor match identifies historical causation or semantics.

Next: [E028 rule-activation brief](../experiments/E028_design_brief.md). Trace the explicit previous-dy prefix proposal and its acceptance before attributing the aggregate mismatch to any single rule or modifying it. Keep these fixed outputs/results intact.
