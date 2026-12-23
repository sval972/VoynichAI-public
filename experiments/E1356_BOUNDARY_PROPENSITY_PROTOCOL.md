# E1356 — Does a shared space propensity improve complete-line production?

4 November 2026. Cycle 57 block 1. Freeze before new TRAIN passes.

E1355 retained within-line repeat concentration when it received
each line's single-step transition counts. Test a production law
that predicts those events. The candidate isolates a space
propensity shared within physical groups. E1142 and E1143 used
Currier-informed whole spelling profiles. E1174 varied all
transition rows and closed at its cost gate. This is a separate
fixed, unannotated, one-direction intervention.

Fit a first-order full line process on the two E1165 TRAIN
frames, excluding each evaluation fold. Predict the first glyph
and transitions to a glyph, space or line end. Start and space
can only emit a glyph. Use half-count smoothing over all
allowed outcomes, with the fixed 25-codepoint alphabet.
BASE is the pooled process. HIGH and LOW multiply the odds of
space versus a glyph by two and one-half at every preceding
glyph, preserving EOS probability and relative glyph weights.
Start and post-space rows stay fixed. Profiles have equal prior
weight after selection. Condition each profile and BASE on
at least two spaces before EOS, exactly matching eligibility
of at least three words. Compute the success mass by solving
the finite next-space system. The producer uses a linear solve
and the auditor uses positive mass iteration. Fits use the
available selected TRAIN rows without selection-aware refitting.

GROUP draws one profile per physical group and IID independently
draws a profile per line. They have identical one-line marginals.
Both predict glyphs, spaces, lengths and line endings. Score the
joint complete lines of held-out groups. Require a GROUP gain over
both IID and BASE above .02 bits per line with positive lower
bounds in both readings. Use 2,000 paired group resamples, seeds
1356000 and 1356001, equal group weights. Preserve both gains
and all groups. No alternative profile, tilt or fit search.

Generate 39 complete cohorts each for GROUP and IID with the
actual number of line opportunities per group only. Seeds are
1356010 plus 1,000 times reading index, plus 100 times model
index, plus cohort index, in GROUP then IID order. Each selected
profile generates until EOS, rejecting complete short lines.
Keep rejected-attempt counts and cap at 500 attempts and 4,096
characters per attempt. No target count, lengths or glyphs.
Reproduce E1354's exact within-line concentration residual and
also compare mean word count per line, using equal group weights.
A model meets the joint generation check only if both observed
endpoints are within the central 95% cohort envelopes and within
one residual repeat per 1,000 pairs and .5 words of their medians
in both readings. This is a diagnostic. Report the likelihood
and generation decisions separately, including partial outcomes.

Two literal SHA histories returned unknown within coverage.
Reconciled with E1165 and E1355. One checksum-verified pass per
TRAIN frame per phase. No raw, protected, historical, image or
external material and no earlier model or generator rerun.
Expected under three minutes per phase on local CPU, caps
300 seconds and 32 MiB. Preserve failure, rejected counts,
per-cohort hashes and partial progress. No cap, fit or seed
rescue.
