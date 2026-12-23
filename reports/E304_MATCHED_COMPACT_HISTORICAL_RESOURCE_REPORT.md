# E304: matched historical resources with exact compact source rows

Independent arithmetic/retention/comparison audit PASS; 3/5 registered gates PASS. 4/12 cases complete, 2 state-limited/4 time-limited/2 memory-limited; full readiness **FAIL**. E301 original4empty completions/6timeouts/2memorylimits and full-readinessFAIL remain unchanged. [Protocol](../experiments/E304_matched_compact_historical_resource_protocol.md); [validation](../results/E304/v1/validation.json).

## Identical inputs and limits

The only implementation change is independently qualified E303 exact immutable source-row/value sharing. E297 growth/action logic remains inherited unchanged, and source130codepoints/12,675training word types/30supplied units/10fixed TOP1rules/EOS/order-two counts/smoothing/literals/weights/bound8 are preserved. Case/query order and bytes equal frozen E301; no folding, fitting, protected/native targets or original-word mode. Fresh source/model percase,60,000action/200,000growth/120second512MiBcase limits and1,800secondworker limit. Watches every128transitions and after constructor/scoring, checkpoints aftereachcase; overshoots and incomplete nonzero-unknown status are retained.

| Case | Original E301 | Compact E304 | Original constructor seconds | Compact constructor seconds |
|---|---|---|---|---|
| 0 | COMPLETE | COMPLETE | 27.909 | 1.973 |
| 1 | TIME_LIMIT | RESOURCE_LIMIT | 27.836 | 1.923 |
| 2 | TIME_LIMIT | TIME_LIMIT | 27.972 | 1.981 |
| 3 | TIME_LIMIT | TIME_LIMIT | 27.867 | 2.027 |
| 4 | COMPLETE | COMPLETE | 27.917 | 1.941 |
| 5 | MEMORY_LIMIT | MEMORY_LIMIT | 28.716 | 2.026 |
| 6 | COMPLETE | COMPLETE | 28.595 | 1.940 |
| 7 | TIME_LIMIT | RESOURCE_LIMIT | 28.847 | 1.889 |
| 8 | TIME_LIMIT | TIME_LIMIT | 28.441 | 1.932 |
| 9 | TIME_LIMIT | TIME_LIMIT | 26.947 | 2.005 |
| 10 | COMPLETE | COMPLETE | 28.376 | 2.012 |
| 11 | MEMORY_LIMIT | MEMORY_LIMIT | 27.288 | 1.943 |

Median empty-control constructor time28.146s→1.957s; ratio6.952%. 4 common complete vectors, including action/growth counts, are exactly identical; 0 previously limited cases rescued, 0 previously complete cases lost. Constructor savings do not establish complete inference. Full moment representations remain the old exact unnormalized first-moment calculation.

Numerical worker759.425s, peak512.8MiB; closed guard wall times762.044/43.969s, no storage event. These measurements compare this implementation on this machine and supplied source; they are not general runtime/space bounds. CPUonly, no GPU/Azure/downloads/publication/contact.

## Independent checks and limitations

Inherited fixed-word reference is rechecked on10,540 conditional probabilities against explicit labelled paths. Source counts/EOS lower bound reconstruct exactly from original training words. Completed empty probabilities, length normalization, conserved moment actions/lengths, frozen partial-original-word lowerbounds, resource outcomes, constructor medians and E301 matched vectors are audited without compact/reverse source probability imports. 4 source-word terms/4 partial bounds/4 empty probabilities/2 moment conservations checked; 34,844 prior hashes intact. The full large historical sum is not independently exhaustively enumerated; qualification lineage and partial bounds retain that limit. Missing/limited results are not assigned zero probability or decoded words.

Registered gates:

- all12_classified_four_empty_complete_reference10540_pass: **PASS**.
- all8_evidence_complete_positive_within_limits: **FAIL**.
- all4_full_moments_complete_conserve: **FAIL**.
- completed_empty_source_partial_checks_and_resources: **PASS**.
- all_four_old_complete_equal_zero_lost_and_empty_constructor_half: **PASS**.

## Decision

Separate successful construction improvement fromfailed full historical readiness. Preserve all E301/E304 outcomes and close broad deployment of this exact implementation if full readiness fails. Any next log-domain binary64 arithmetic must be a new approximation qualification with frozen error tolerances, underflow-safe support semantics, exact source lineage and unchanged state/path counts; no earlier exact result is rewritten. Larger graphs would need separately justified state budgets. Known language/literals/markers/rule proposals supplied here do not identify native Voynich language or meaning.

## Plain-language explanation

**Question.** Did storing duplicate probability rows once make the same real-source calculation practical?

**Approach.** Repeat the old cases and limits, changing only exact source storage.

**Findings.** Building the model takes1.96seconds instead of28.15. 4 of12 calculations finish, with0 rescues and0 losses.

**Limitations.** Faster setup can leave the main calculation too costly. Unfinished probabilities are unknown. The historical source's language and symbols are supplied; this is not a Voynich translation.

**Next step.** If complete inference remains impractical, qualify a carefully labelled numerical alternative against exact controls before further resource runs.
