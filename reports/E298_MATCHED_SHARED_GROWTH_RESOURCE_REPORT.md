# E298: matched resource comparison after shared-growth qualification

Independent retention/tiny-reference audit PASS; 4/5 registered gates PASS. The new method completes30/36 cases versus24/36 originally, rescues6 earlier resource limits and loses0 prior completions. Full resource readiness is **FAIL**. [Protocol](../experiments/E298_matched_shared_growth_resource_protocol.md); [validation](../results/E298/v1/validation.json).

## Matched inputs and results

All36 synthetic dimensions, source rows, units, rules, weights and observations match E296 exactly. New construction per case, exact rational arithmetic,10,000 action/100,000 growth caps,20seconds per case and900seconds total remain fixed. Original failures remain failures in the preserved old files. No incomplete result is imputed a probability or word.

| Alphabet | Bound | Rules | Observed length | Moments | Old status | New status | Old seconds | New seconds |
|---|---|---|---|---|---|---|---|---|
| 2 | 2 | NONE | 1 | False | COMPLETE | COMPLETE | 0.000 | 0.001 |
| 2 | 2 | NONE | 2 | False | COMPLETE | COMPLETE | 0.001 | 0.001 |
| 2 | 2 | RULES | 1 | False | COMPLETE | COMPLETE | 0.000 | 0.000 |
| 2 | 2 | RULES | 2 | False | COMPLETE | COMPLETE | 0.001 | 0.001 |
| 2 | 8 | NONE | 1 | False | COMPLETE | COMPLETE | 0.001 | 0.001 |
| 2 | 8 | NONE | 2 | False | COMPLETE | COMPLETE | 0.020 | 0.007 |
| 2 | 8 | RULES | 1 | False | COMPLETE | COMPLETE | 0.003 | 0.003 |
| 2 | 8 | RULES | 2 | False | COMPLETE | COMPLETE | 0.142 | 0.033 |
| 8 | 2 | NONE | 1 | False | COMPLETE | COMPLETE | 0.006 | 0.006 |
| 8 | 2 | NONE | 2 | False | COMPLETE | COMPLETE | 0.086 | 0.017 |
| 8 | 2 | RULES | 1 | False | COMPLETE | COMPLETE | 0.006 | 0.006 |
| 8 | 2 | RULES | 2 | False | COMPLETE | COMPLETE | 0.104 | 0.012 |
| 8 | 8 | NONE | 1 | False | COMPLETE | COMPLETE | 0.017 | 0.025 |
| 8 | 8 | NONE | 2 | False | RESOURCE_LIMIT | COMPLETE | 4.415 | 0.216 |
| 8 | 8 | RULES | 1 | False | COMPLETE | COMPLETE | 0.039 | 0.045 |
| 8 | 8 | RULES | 2 | False | RESOURCE_LIMIT | COMPLETE | 4.621 | 0.473 |
| 24 | 2 | NONE | 1 | False | COMPLETE | COMPLETE | 0.087 | 0.091 |
| 24 | 2 | NONE | 2 | False | RESOURCE_LIMIT | COMPLETE | 1.665 | 0.362 |
| 24 | 2 | RULES | 1 | False | COMPLETE | COMPLETE | 0.081 | 0.099 |
| 24 | 2 | RULES | 2 | False | RESOURCE_LIMIT | COMPLETE | 1.832 | 0.363 |
| 24 | 8 | NONE | 1 | False | COMPLETE | COMPLETE | 0.555 | 0.555 |
| 24 | 8 | NONE | 2 | False | RESOURCE_LIMIT | RESOURCE_LIMIT | 10.910 | 2.785 |
| 24 | 8 | RULES | 1 | False | COMPLETE | COMPLETE | 0.574 | 0.582 |
| 24 | 8 | RULES | 2 | False | RESOURCE_LIMIT | RESOURCE_LIMIT | 11.464 | 2.482 |
| 48 | 2 | NONE | 1 | False | COMPLETE | COMPLETE | 0.635 | 0.662 |
| 48 | 2 | NONE | 2 | False | RESOURCE_LIMIT | COMPLETE | 2.249 | 2.573 |
| 48 | 2 | RULES | 1 | False | COMPLETE | COMPLETE | 0.721 | 0.685 |
| 48 | 2 | RULES | 2 | False | RESOURCE_LIMIT | COMPLETE | 2.537 | 2.630 |
| 48 | 8 | NONE | 1 | False | RESOURCE_LIMIT | RESOURCE_LIMIT | 2.904 | 2.957 |
| 48 | 8 | NONE | 2 | False | RESOURCE_LIMIT | RESOURCE_LIMIT | 1.854 | 1.823 |
| 48 | 8 | RULES | 1 | False | RESOURCE_LIMIT | RESOURCE_LIMIT | 3.051 | 3.090 |
| 48 | 8 | RULES | 2 | False | RESOURCE_LIMIT | RESOURCE_LIMIT | 1.847 | 1.893 |
| 2 | 2 | NONE | 1 | True | COMPLETE | COMPLETE | 0.007 | 0.016 |
| 2 | 2 | NONE | 2 | True | COMPLETE | COMPLETE | 0.003 | 0.001 |
| 2 | 2 | RULES | 1 | True | COMPLETE | COMPLETE | 0.001 | 0.002 |
| 2 | 2 | RULES | 2 | True | COMPLETE | COMPLETE | 0.005 | 0.006 |

Registered predictions:

- all36_classified_and_four_tiny_moment_cases_complete: **PASS**.
- small_alphabets_all_complete: **PASS**.
- rescues_at_least6_resource_limits_with_no_lost_completions: **PASS**.
- common_scientific_outputs_identical_with_strict_growth_reduction: **PASS**.
- all32_evidence_complete_within_worker_memory_time: **FAIL**.

All24 common completed scientific vectors agree exactly in evidence, conditional length posterior, action states and any conditional moments; 8 have strictly fewer shared intermediate growth states. Eight tiny independent forward cases/152 original terms/256 labelled paths agree exactly. Larger-case arithmetic is not independently enumerated here; unchanged qualified E297 kernel hashes and retained operational records are checked. State definitions and timing variation are explicit; no general wall-time speed or historical performance claim.

New worker24.621s versus old52.539s, peaks56.4/56.2MiB. Closed guarded wall times new producer/audit27.365/41.911s; no storage events. 34,592 earlier hashes remain intact. Completed and limited cases, constructor/scoring times, timer overshoots and paired metadata are retained. No native/historical/protected data, floating approximation, source fitting, GPU/Azure, downloads, publication/contact or reset.

## Interpretation and next decision

Partial improvements do not establish full readiness. Shared growth reduces duplicated work, but required action states and per-case time limits remain separately capable of stopping exact inference. Preserve every failure; do not start a broad historical fit if the readiness gate fails. Next summarize the audited supplied-information/recovery/support limitations in a preserved new internal methods edition, then register the next necessary numerical representation or bounded historical resource study. An observation probability is not an exact most-probable original, language identification or translation.

## Plain-language explanation

**Question.** Does the optimization make the same larger examples affordable?

**Approach.** Repeat identical examples with identical stopping limits and verify that every answer available from both methods stays exactly the same.

**Findings.** The new calculation finishes30 cases instead of24; it rescues6 earlier limits. The table keeps the remaining failures visible.

**Limitations.** These are artificial resource tests. Finishing more calculations does not tell us what the Voynich words mean or whether all historical cases will finish.

**Next step.** Use the remaining failure type to choose a new registered implementation study; preserve the full readiness result and document the verified method in the internal paper.
