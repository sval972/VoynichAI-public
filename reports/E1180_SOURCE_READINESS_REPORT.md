# E1180 source readiness — 1 November 2026

## Plain-language account

**Question.** Can the existing frozen models support a test that receives neither
word spaces nor word counts? **Approach.** Preserve the original models and TRAIN
line population, remove the first word and spaces from query records, and extend
the original models' count-probability tables. Do not calculate manuscript scores.

**Finding.** Source validation and independent numerical audit passed. All 2,257
lines and 88 leaf groups were retained: 25,823 ZL and 63,791 IT visible tail letters.
Some compatible latent counts exceed 64; the largest needed count is 109. These
are query table extensions, not a change to the models' infinite count support.
Producer 55.582 seconds; auditor 20.254 seconds; 1,983,865 decoded input bytes per
phase. All six new source-stage input passes are consumed and closed.

**Limitations.** This is readiness, not new manuscript evidence. No likelihood,
gain or bootstrap was computed for actual letter strings. Both witnesses remain
separate; training annotations and the original selected population are inherited.
No protected data, raw transcription, images, teacher or nested bindings were used.

**Next step.** Run the complete procedure on invented strings with these exact
length/group/fold templates and frozen parameters. This is the second and final
preparation-only block: execute native scoring if qualified, otherwise park this
exact plan. No retiming, reduced cohort, count cutoff or faster auditor rescue.

## Verification and provenance

Source freeze d2deca46dc; protocol E1180_WORD_COUNT_HIDDEN_PROTOCOL.md. Original
parameter packet and parent checksums retained in the new derived bundle. Original
cached probabilities through 64, first-word end and unnormalized arrival agree with
both extended kernels within frozen tolerances. Independent linear absorption and
forward-mass absorption agree; no fitting or parameter repair. Source diagnostics,
geometry, code bindings, outputs and closure are in results/E1180/source and
data/metadata/E1180_source_exposure_and_closure.json. Original input scopes unchanged.
Four source-free scientific tests passed before source activation; two additional
pipeline checks passed before cost activation, including exact fractional priors,
full leaf mixtures, fixed-count coefficient equivalence and uncounted mask sums.
Official core allowance after source audit: 26% used, 74% remaining; secondary null.
