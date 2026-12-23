# E300: a separately predicted state budget

Independent retention/tiny-reference/counter audit PASS; 4/4 registered gates PASS. 36/36 synthetic cases complete, 0 resource-limited, 0 time-limited. Earlier E296/E298 failures remain unchanged under their original budgets. [Protocol/proof](../experiments/E300_observation_state_budget_protocol.md); [validation](../results/E300/v1/validation.json).

## Why this is a new operational study

The qualified shared-growth E297 kernel, exact source/writing probabilities, all36 inputs and every path remain unchanged. New declared budgets are60,000action/200,000growth states,60seconds per case and900seconds total versus10,000/100,000/20seconds previously. These changes are explicit, not rewritten old prediction gates. Prior peaks around56MiB and state-limit rather than timeout failures motivate the bounded additional work; hardware/GPU/Azure changes remain unjustified. Everycase is checkpointed with construction/scoring/total time and any late deadline overshoot. No incomplete case becomes zero evidence or a word.

For the48-character/bound8 cases, rules are at mosttwo characters. The automaton state is determined by the first two suffix characters, and positive wildcard paths reach every head. Independent counting predicts one-unit action/growth16,177/16,176 and two-unit50,785/163,632. The old action cap necessarily stops both; the old growth cap also stops the two-unit case. Four prospective formula comparisons, both rule inventories:

| Case | Predicted action | Actual action | Predicted growth | Actual growth | Complete |
|---|---|---|---|---|---|
| 28 | 16177 | 16177 | 16176 | 16176 | True |
| 29 | 50785 | 50785 | 163632 | 163632 | True |
| 30 | 16177 | 16177 | 16176 | 16176 | True |
| 31 | 50785 | 50785 | 163632 | 163632 | True |

Registered predictions:

- all36_classified_and_four_tiny_moment_cases_complete: **PASS**.
- all32_evidence_complete_within_worker_memory_time: **PASS**.
- all_four_exact_state_count_predictions_match: **PASS**.
- common_scientific_and_counter_outputs_identical_all6_rescued: **PASS**.

All30 common E298-completed scientific and growth/action counter vectors agree exactly. 6 previously limited cases now complete; 0 former completions are lost. Eight tiny forward comparisons/152 original terms/256 labelled paths verify exact probabilities/moments. Larger-case probability arithmetic is not newly exhaustively enumerated; unchanged qualified kernel hashes, full retained vectors and state-count formulas are audited. 34,659 earlier hashes remain intact.

Worker116.355s, peak58.1MiB, longest case45.260s. Closed guarded producer/audit wall times119.258/43.835s; no storage event. No corpus/native/protected input, probability/tolerance change, floating/beam approximation, source fitting, GPU/Azure, downloads, publication/contact or reset.

## Decision and limits

Synthetic execution under this new budget is **PASS**. It does not convert either old readiness failure into a pass or establish actual historical costs. Source rows here are uniform with EOSone-half; varied historical context denominators may make exact rational additions far more expensive. Only a separately registered small TRAIN-source historical resource pilot is justified if this synthetic budget passes. Word-mode search, dictionary/open residual partition, unknown literals/source language and semantics remain unresolved. Do not begin a broad historical fit or claim decipherment from dimension counts.

## Plain-language explanation

**Question.** Did the old limits stop cases that this exact method necessarily needed more states to represent?

**Approach.** Predict required state counts before execution, then test an explicitly larger fixed budget while preserving earlier failed results.

**Findings.** 4 of4 predicted counts match; 36 of36 cases finish under the new budget.

**Limitations.** These are artificial sources. A real training source may cost much more, and no original word or manuscript meaning has been recovered by this probability-only test.

**Next step.** Measure a small historical source on training-derived observations with strict time/memory limits before any fitting.
