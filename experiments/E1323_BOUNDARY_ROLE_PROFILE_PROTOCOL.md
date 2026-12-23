# E1323 — Can broad boundary roles explain class-specific spelling?

4 November 2026. Cycle 50 block 3. Prospective TRAIN-only experiment.

## Candidate decision

E1149–E1151 and E1321–E1322 leave a specific confound. Their simpler rival
uses one class-specific multiplier for each sign everywhere. A class could
instead favor a sign mostly at word beginnings. That creates a profile
difference between contexts even if the finer neighboring-sign rules are
shared. Test that rival on the same held-out TRAIN folds at exact tail lengths.

Select a four-role weight model. It gives each profile class a separate
multiplier for each permitted outcome at line onset, immediately after a
space, after the first sign of any word, or after at least two signs of a
word. Both classes retain the same underlying GLOBAL row at every context.
Compare against the original constant-weight rival and the original full
context profiles. If the new rival closes the gap and improves on constant
weights, broad position is sufficient within the measured resolution.
If the full model retains a clear gain, broad position alone is insufficient
for these fixed alternatives. Reverse evidence and uncertainty are reported
separately. This comparison does not identify a historical writing rule.

E1194 tests joint versus separate effects inside words without profile
classes. E1197 tests whether compound transcription units explain that
interior result. E1198 and E1215 give event predictors position or length
while addressing a different question about interior transitions. E1222
fits common position weights in a two-sided event model. None of these
comparisons lets each of the original two profile classes shift its overall
weights by a causal boundary role in the complete E1150 tail law. A new
end-relative tilt would require a different generation rule and is deferred.
A new validation read before this TRAIN test adds exposure without settling
whether the new comparison is promising. No novelty claim is made.

## Model and scoring

Use the immutable E1151 parameter bundle and the exact E1165 TRAIN frames.
Match E1321 population and excluded fits. Retain all 682 ZL lines in 43 groups
and 1,575 IT lines in 45 groups, with 25,823 and 63,791 tail glyphs. Check
unique line identities, split and fold, exclusion from the fitting groups,
and original alphabet. Use only literal-EVA tail spellings and lengths,
with the entire first word integrated and original total word count charged.

For each witness, fold, and A/B class, split the original E1149 fitting
table by role using only prefix state. The four role assignments are
`(START,START)`, preceding unit SPACE, current word age one represented
by `(START,glyph)` or `(SPACE,glyph)`, and all remaining glyph pairs.
Keep the original GLOBAL row probabilities and the original 20 total
pseudoevents apportioned across contexts by global counts. Fit with the
original iterative proportional fitting tolerances. For outcomes forbidden
throughout a role, set the inactive multiplier to one. Use the last
supported outcome as that role's fixed gauge. Independently reconstruct
per-role fitted target and prediction margins from TRAIN counts and
exact saved weights. No role pooling, alternative partition or rescue fit.

Retain E1321 scoring and class prior. Integrate one A/B class shared by
all lines in a group, then divide the spelling mass by the length mass
separately for each model. The model has its own original-total-count
normalizers, with exact first-word integration. The common count vector
mass cancels here because each TRAIN group uses one fixed excluded fit.
Require original FULL minus EMISSION joint and conditional means to
reproduce E1321 to 1e-8. Separate producer and auditor spelling, absorption
and shape paths. The audit receives the fitted vectors from the producer,
checks the independent first-order optimality conditions, and recomputes
predictions. It does not perform a second model search.

Report paired FULL minus ROLE and ROLE minus EMISSION contrasts at fixed
lengths with joint, length-only and pooled diagnostics. Use 2,000 physical
group resamples per witness, same index draws for both contrasts, PCG64
seeds 1323000 and 1323001, and linear central 95% ranges. FULL retains
advantage if both FULL minus ROLE means exceed .005 with positive lower
bounds. ROLE has advantage over FULL at the mirrored criterion. ROLE is
sufficient at the chosen resolution if both FULL minus ROLE ranges lie
within ±.005 and both ROLE minus EMISSION means exceed .005 with positive
lower bounds. Otherwise unresolved. Report technical or support failure
without interpreting it as scientific equivalence.

## Exposure and operating limits

All three known SHA lookups are unknown within index coverage. Manual
reconciliation identifies the E1151 parameter-only bundle, E1165 frames
and E1176/E1198/E1321 exposure and closure records. Each exact file gets
one producer and one auditor pass in this study. No historical verifier
with additional source reads. No raw source, images, STA, VAL, FINAL,
provider TEST, external requests, or change to earlier passes.

Local CPU, 480 seconds and 32 MiB aggregate output per phase, with
exclusive source and phase markers. Validate code on owned inputs before
new reads. Preserve failures, retire unused passes and keep no text,
per-line predictions, or length vectors in the output. Retain group
identities, support, numeric fit weights, margins and aggregate scores.
