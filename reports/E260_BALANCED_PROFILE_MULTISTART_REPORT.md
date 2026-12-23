# E260 — Equal search budgets recover both old failed controls

2026-10-04. Joint registered predictions **PASS**. Both adaptive practice cases choose English uniquely and recover all four 120-letter messages exactly. All correctness checks pass. This resolves these two old closed-set failures under the supplied true-length and modern-family assumptions; it does not identify the manuscript's language or cipher.

## Question and frozen comparison

E249's English replica-1 cases chose Latin incorrectly; even their matching-English small-start choices failed. E257 showed that 32 blind common random starts could escape the matching-profile traps. E260 supplies exactly the same new starts to the Latin competitor, testing whether English remains preferred when both receive the same opportunity to search.

Seventy-two sealed E257 English trials are reused without replacement. Seventy-two new Latin trials use each condition's four original Latin starts plus the same 32 common keys. Thus each condition has 36 trials per profile, 144 profile/start records overall, and 72 new searches. Initial frequency keys follow the old model-specific rule. No new seed namespace, favorable restart selection, truth-key initialization, source fitting or stronger moves was introduced.

Score alone selects the best endpoint per profile and then the closed-set winner. All tied profiles are retained; deterministic display tie-breaking does not turn ambiguity into identification. Truth and character errors are used only for the later audit.

| Old request | Loss rate | Unique winner | Chosen errors | English chosen trial | New English exact | New Latin exact | Observed-key agreement | Possible-key agreement |
|---:|---:|---|---:|---:|---:|---:|---:|---:|
| 0 | 0.03 | EN | 0/480 | 5 | 10/32 | 0/32 | 100.00% | 95.24% |
| 5 | 0 | EN | 0/480 | 27 | 11/32 | 0/32 | 100.00% | 100.00% |

The English score is strictly greater in both conditions. No new Latin trial reads the exact truth, although the Latin model at the known true key reads exactly in both cases. That distinction separates search failure from the reading floor: a wrong source profile can still recover text when supplied the key. Unobserved component labels also account for the less-than-perfect possible-key agreement in the loss case despite exact reading.

## Audit and preserved limitations

All 150 overlapping scientific fixtures pass. The new auditor independently reconstructs the 32 common starts, original Latin starts, requests, key relabeling and source weights. Seventy-two qualified trial replays, 1,317 literal trajectory points, 18,216 independent conditional neighbors, 296 independent numeric message records and 16 qualified lexical calls agree. Source hashes, ties, selected scores, text metrics and closed-set comparisons match exactly; the old English hashes remain unchanged.

The primary phase took 8.01 minutes and the audit 11.05 minutes. Both guarded phases exited successfully with no physical storage events. This audit certifies the stated conditional moves, not all full-score neighboring keys or a global optimum. The reused English computation remains disclosed reuse, not a second independent run.

These are two previously examined conditions from one old English work, not two newly held-out works or 64 independent passages. The known true length of 120, known modern component family, candidate alphabet/rate and two supplied language profiles are extra information. Random starts are optimizer trials; their exact-reading fractions are not confidence that a historical theory is correct. No unknown-language refusal rule or manuscript acceptance criterion is calibrated here.

All original E249 failures, E254 trap certificates and E257 files are preserved. No native TRAIN representation, protected validation/test/CAL/FINAL text, physical glyph interpretation, sound value or translation changed. No GPU, Azure, reset, contact or publication was used.

## Decision and next phase

Retain the common-start procedure as a useful recovery control, with its equal-budget limits. Do not promote two rescued adaptive cases into broad solver reliability. E259's shuffled controls will test source-order sensitivity separately. The native writing-unit investigation now proceeds through the externally motivated, independently registered abbreviation-rival comparison, rather than applying a modern practice key to manuscript text.

## Plain-language explanation

**Question.** Did the earlier program choose the wrong language because it searched poorly?

**Approach.** We gave the two candidate models the same extra starting guesses on the two old problem cases, and checked all new calculations independently.

**Findings.** English won both comparisons and recovered the practice text exactly. The Latin model still found misleading alternatives.

**Limitations.** We created these practice ciphers and supplied facts that we do not know about Voynich. This is progress in testing the tool, not a translation of the manuscript.

**Next step.** Finish the shuffled-text controls and test a specific handwriting-based proposal about manuscript characters.
