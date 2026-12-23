# E1372 — Generate projected lines from the frozen family models

Cycle 60 block 2. Freeze before archive and frame passes.

## Decision

E1371's producer cleared the predictive gate and the original independent calculation compared all line scores before stopping on a secondary tie-sensitive sign count. Verify the gate on the sealed result before opening any frame. This is an eligibility check for a new generation question, without reopening or passing the old audit. Test whether the score advantage predicts an adequate amount of within-line one-substitution concentration and literal repetition. Park fitting another family strength and generation of unseen spellings.

## Eligibility and sampling

Check the original failure location and recorded line-score tolerance, reaggregate each winning contrast from the 2,257 archived line scores, and independently replay the two 2,000-draw group ranges. Treat differences within one billionth of a bit per original slot as numerically unresolved signs. A generation-eligible result must pass all original score margins even after subtracting this tolerance. Keep the failed original receipt. Reconstruct the frozen count vocabularies and reversible one-substitution kernels from the same off-fold populations and verify original line identities and vocabulary metadata.

Generate 39 complete projected cohorts per view and law. Supply the original tail slot count and original known/UNKNOWN mask to every model. This conditions on the mask and isolates clustering among known forms without estimating unseen spellings or their frequency. Known spellings are generated and never given to a sampler. Each line shares an anchor for EDIT and EXACT. For each known slot, EDIT draws from the frozen reversible kernel around the anchor with probability 1/4 and from the fold base otherwise. EXACT uses the anchor for that component and REDRAW draws from the fold base at every known slot. Use common uniform variates per line and slot with seeds 1372000 + 1,000,000 times the view index + 1,000 times fold + cohort. No retries, tuning or censored draws.

## Endpoints

Use every unordered pair of tail slots in a line as denominator. Count exact known-word repeats and single equal-length substitutions between known words. UNKNOWN never matches any slot. For each corpus and group, count how many of its within-line known pairs have each shared length. Multiply those opportunity counts by the exact probability of a one-substitution pair among distinct labeled occurrences drawn from the group's known pool at that length. Subtract the expected count from the observed substitution count to obtain line concentration. Aggregate equally across original groups. All rates per 1,000 original tail pairs. Use all cohorts and central 95% finite reference ranges.

A law is adequate on this projected joint target only when both original concentration and literal-repeat rate lie inside the corresponding envelopes, with absolute median gaps at most two per 1,000 in both views. Report every miss, including a joint UNDER or OVER when both views are outside in the same direction and both median gaps exceed two. Keep raw substitution rates and group expectations as diagnostics. This tests model calibration conditional on known counts and mask, without validating production of unseen words, counts or meanings.

## Access and audit

One verified E1371 producer-result read per phase and one verified read of each E1165 TRAIN frame per phase, six passes total. Stop before frames if the eligibility check fails. Construct cumulative probabilities with exact weights, draw against the floating-point cumulative table, and use an independent table search in audit. Keep exact rational reference counts and draw digests with no saved spellings. Scientific fixtures cover probabilities, no UNKNOWN equality, exact arithmetic and separate draw paths. Cap phases at 180 seconds and combined output at 16 MiB. Preserve original failures and stop on new failure. No raw text, protected roles, external access, images, page reading or prior verifier replay.
