# E250 — A tighter correct bound skips very few practical candidates

2026-10-04. All seven integrity gates pass; joint practical predictions **FAIL**. The available-target bound safely prunes10/7590candidates(0.1318%), compared with1for the old bound. It costs1.1851times as much cumulative bound evaluation time on this run. Correctness and strict improvement therefore do not establish useful practical pruning at the registered10%target.

## Unchanged neighborhood and paired comparison

This uses the two exact E240legacy unrestricted endpoints, original books/streams/current keys and original unnormalized trigram weights. It does not use the normalized E249/E254objective or supplied lengths. Each endpoint has253swaps and3542directed three-cycles:3795moves. Two cycle orientations share cleared positions, yielding2024unique partial-key groups percase and4048total.

Old and new bounds are evaluated on the same partials, alternating evaluation order. Constructor timing is separate. The new local factor respects unused global targets, but different factors can still choose incompatible completions, leaving a relaxation. Its cache is cleared pergroup to bound memory; old static maxima remain. This exact policy is part of the registered timing comparison.

| Endpoint | Old prunes | New prunes | New /3795 | Old bound time | New bound time | Original selected move |
|---|---:|---:|---:|---:|---:|---:|
| LA | 1 | 5 | 0.1318% | 180.20s | 217.11s | None |
| EN | 0 | 5 | 0.1318% | 243.58s | 285.10s | 3035 |

Eachcase prunes3swaps and2cycles under the new bound. All bounds are no looser than before, every skipped candidate is provably no better than the unchanged original baseline, and the selected best improving move/score is unchanged. Latin retains no improving move; English retains move3035. E240's incomplete reading recovery is unchanged.

## Practical predictions and interpretation

| Prediction | Outcome |
|---|---|
| strict_pruning_increase_both_cases | PASS |
| at_least_ten_percent_total_candidates_pruned | FAIL |
| new_bound_time_no_more_than_twice_old | PASS |

The new bound prunes strictly more in bothcases and costs less than twice the old bound time, but skips far fewer than10%ofallmoves. The extra cost is approximately18.51%for bound evaluation. This is one CPU run, with shared external workload and alternating order, not a general performance law.

All previously sealed fullscores are reused rather than reparsing everycandidate. The sole old pruned candidate's missing score is independently reconstructed. Counts describe counterfactual full reparses that could be skipped; this experiment did not measure an end-to-end search speedup. No supplied-length, larger beam, normalized-score, full-local/global or native decipherment result follows.

## Independent verification

All140overlapping fixtures pass. Independent literal substring/barrier graphs calculate all4048old/new mass and best bounds. New local maxima are rebuilt from all compatible whole-key completions, rather than production factor/Compiled implementations. All22264compatible completion-score envelopes and7590decisions/metrics/choices are checked. The old relaxed maxima and original missing score are independently reconstructed; allpriorinputs/seals exact.

Guarded primary16.11min/audit21.98min, no physical storage events. No new corpus/native/CAL/FINAL, model tuning, GPU, Azure, reset, contact or publication.

## Decision and next step

Keep E248's mathematical qualification and E250's practical failure together. Do not plan a large search on an assumed pruning benefit from this bound. Any stronger bound or alternative traversal needs its own cost/correctness controls. E254's smaller normalized supplied-length full-swap diagnosis proceeds without pruning, avoiding a performance assumption. Historical writing-system and family support remain separate unresolved requirements.

## Plain-language explanation

**Question.** Can the improved bound cheaply tell us which key changes are not worth trying?

**Approach.** We checked the same7590candidate changes with both bounds and independently verified every skipped candidate.

**Findings.** The improved bound was safe, but ruled out only10candidates. Computing the bounds also took more time in this run.

**Limitations.** We did not measure a complete decoder speedup, and these are two familiar practice endpoints under the older scoring system.

**Next step.** Keep the correctness result, but do not assume it makes a much larger search practical. Finish the focused failed-endpoint diagnosis and continue native writing-rule checks.

[Protocol](../experiments/E250_paired_available_bound_pruning_protocol_v1.md), case rows, [audit](../results/E250/v1/validation.json).
