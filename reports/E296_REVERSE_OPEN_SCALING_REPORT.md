# E296: dimensions and resource limits of exact dictionary-free evidence

Independent retention/tiny-reference audit PASS; 1/4 operational predictions PASS. 24/36 cases complete, 12 resource-limited, 0 time-limited. No limited case is called zero probability or a reading. [Protocol](../experiments/E296_reverse_open_scaling_protocol.md); [validation](../results/E296/v1/validation.json).

## Fixed study and observations

Four supplied alphabets of2/8/24/48 code points, consumption bounds2/8, zero or at most64 deterministic cyclic rules and two nonempty emitted units are fixed before execution. Every source row has EOS probabilityone-half and equal letter probabilities. This deliberately measures dimensions; it is not a realistic fitted source, historical cost estimate or translation accuracy. Each case constructs a new model and uses exact rational arithmetic. Limits remain10,000 action states/100,000 growth states/20seconds per case and900seconds total. All alternatives/path collisions remain present. Evidence-only is measured in32 cases, with4 additional tiny full-moment cases.

| Alphabet | Bound | Inventory | Observed length | Moments | Status | Seconds | Growth states or stop reason |
|---|---|---|---|---|---|---|---|
| 2 | 2 | NONE | 1 | False | COMPLETE | 0.000 | 6 |
| 2 | 2 | NONE | 2 | False | COMPLETE | 0.001 | 42 |
| 2 | 2 | RULES | 1 | False | COMPLETE | 0.000 | 6 |
| 2 | 2 | RULES | 2 | False | COMPLETE | 0.001 | 42 |
| 2 | 8 | NONE | 1 | False | COMPLETE | 0.001 | 30 |
| 2 | 8 | NONE | 2 | False | COMPLETE | 0.020 | 930 |
| 2 | 8 | RULES | 1 | False | COMPLETE | 0.003 | 72 |
| 2 | 8 | RULES | 2 | False | COMPLETE | 0.142 | 5256 |
| 8 | 2 | NONE | 1 | False | COMPLETE | 0.006 | 72 |
| 8 | 2 | NONE | 2 | False | COMPLETE | 0.086 | 5256 |
| 8 | 2 | RULES | 1 | False | COMPLETE | 0.006 | 72 |
| 8 | 2 | RULES | 2 | False | COMPLETE | 0.104 | 5256 |
| 8 | 8 | NONE | 1 | False | COMPLETE | 0.017 | 456 |
| 8 | 8 | NONE | 2 | False | RESOURCE_LIMIT | 4.415 | growth-state cap; evidence incomplete |
| 8 | 8 | RULES | 1 | False | COMPLETE | 0.039 | 624 |
| 8 | 8 | RULES | 2 | False | RESOURCE_LIMIT | 4.621 | growth-state cap; evidence incomplete |
| 24 | 2 | NONE | 1 | False | COMPLETE | 0.087 | 600 |
| 24 | 2 | NONE | 2 | False | RESOURCE_LIMIT | 1.665 | growth-state cap; evidence incomplete |
| 24 | 2 | RULES | 1 | False | COMPLETE | 0.081 | 600 |
| 24 | 2 | RULES | 2 | False | RESOURCE_LIMIT | 1.832 | growth-state cap; evidence incomplete |
| 24 | 8 | NONE | 1 | False | COMPLETE | 0.555 | 4056 |
| 24 | 8 | NONE | 2 | False | RESOURCE_LIMIT | 10.910 | growth-state cap; evidence incomplete |
| 24 | 8 | RULES | 1 | False | COMPLETE | 0.574 | 4152 |
| 24 | 8 | RULES | 2 | False | RESOURCE_LIMIT | 11.464 | growth-state cap; evidence incomplete |
| 48 | 2 | NONE | 1 | False | COMPLETE | 0.635 | 2352 |
| 48 | 2 | NONE | 2 | False | RESOURCE_LIMIT | 2.249 | growth-state cap; evidence incomplete |
| 48 | 2 | RULES | 1 | False | COMPLETE | 0.721 | 2352 |
| 48 | 2 | RULES | 2 | False | RESOURCE_LIMIT | 2.537 | growth-state cap; evidence incomplete |
| 48 | 8 | NONE | 1 | False | RESOURCE_LIMIT | 2.904 | action-state cap; evidence incomplete |
| 48 | 8 | NONE | 2 | False | RESOURCE_LIMIT | 1.854 | action-state cap; evidence incomplete |
| 48 | 8 | RULES | 1 | False | RESOURCE_LIMIT | 3.051 | action-state cap; evidence incomplete |
| 48 | 8 | RULES | 2 | False | RESOURCE_LIMIT | 1.847 | action-state cap; evidence incomplete |
| 2 | 2 | NONE | 1 | True | COMPLETE | 0.007 | 6 |
| 2 | 2 | NONE | 2 | True | COMPLETE | 0.003 | 42 |
| 2 | 2 | RULES | 1 | True | COMPLETE | 0.001 | 6 |
| 2 | 2 | RULES | 2 | True | COMPLETE | 0.005 | 42 |

Registered predictions:

- all36_classified_and_four_tiny_moment_cases_complete: **PASS**.
- small_alphabets_all_complete: **FAIL**.
- large_alphabet_bound8_all_complete: **FAIL**.
- all32_evidence_complete_within_worker_memory_time: **FAIL**.

Worker52.539s, peak56.2MiB. Closed guarded producer/audit times53.755/41.893s; no storage event. Completed probabilities are positive/belowone and conditional length posteriors normalize exactly. The4 small full-moment cases conserve action and consumed original counts. The independent forward reference exactly reconstructs8 tiny cases,152 original terms and256 writing paths. Larger-case probability arithmetic is not independently enumerated here; qualified E295 code hashes and operational outputs are verified. 34,524 previous hashes remain intact. All cases and incomplete stop reasons are retained.

## Inference and next decision

The immediate operational scaling gate fails. Increasing hardware or removing limits is not yet justified. Inspection of the implementation suggests repeated growth from individual incoming suffix states as a possible cost source; this is an algorithmic hypothesis, not a measured speedup. Qualify a new implementation that merges equivalent growth states across incoming states at fixed observation position/original suffix length/growth depth. Exact probabilities, first moments and all path labels must remain identical; original E295/E296 code/results remain unchanged. Only after independent qualification should a new matched resource study reuse the same cases and limits. No new native/historical/protected data, floating arithmetic, GPU, Azure, semantic mapping, publication/contact or reset.

## Plain-language explanation

**Question.** Can the correct new calculation handle larger alphabets and abbreviations?

**Approach.** Increase those dimensions in fixed artificial examples and stop cases when they exceed the saved limits.

**Findings.** Twelve cases reach their state limits; even some small alphabets become costly with longer abbreviations.

**Limitations.** These are computational tests, not manuscript readings. An unfinished calculation gives no probability or proposed word.

**Next step.** Test whether combining equivalent possibilities earlier removes repeated work while preserving every answer exactly.
