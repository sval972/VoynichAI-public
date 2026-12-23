# E1342 — Does the ending cue persist beyond the next word's first glyph?

4 November 2026. Cycle 54 block 2. Freeze before new input passes.

The association between a previous terminal y and the following
initial q survives several controls in E1109/E1111. A cue acting
only through the initial glyph predicts no extra predictive benefit
once that glyph is supplied. A cue tied to the immediate neighboring
word may also predict the second glyph. A slower line-level effect
could instead make endings from either distance useful. This test
distinguishes these predictive implications under a single fixed
estimator. It does not identify a historical causal direction.

E1272 tested the preceding penultimate glyph as a cue for the next
first glyph. E1268 and E1271 concerned line breaks. E1262 fixed both
edge pairs to study the interior and E1176 tested a whole-word
successor table. E1266/E1267 conditioned on whole line inventories.
This test supplies the initial glyph and forecasts the second in
ordinary within-line triples. E1341 stays closed.

Use the exact E1272 derived TRAIN frames, grouped glyph segmentation,
source exclusions and five physical-group folds. In each line, score
every word from the third onward with at least two grouped glyphs.
Earlier words can be singletons. No gap or line crossing. Baseline
context is the actual first glyph of the target word, length capped
at three for all three words, and whether the target ends the line.
NEAR and FAR add a binary cue, literal grouped terminal y of the
immediate predecessor or the predecessor two words back. Use E1272's
exact normalized smoothing and its pooled baseline EDGE. The same
pooled probability vector is recovered when the cue-specific vectors
are averaged with their fitting-context frequencies. No fit to
evaluated groups, new smoothing or subgroup.

Before effects require at least 400 targets with both cue cells seen
at least five times in their other-fold training tables, in at least
20 groups. Require at least 200 such targets with discordant cues and
different NEAR and FAR forecasts, in at least 15 groups. Score every
eligible target including baseline fallbacks if both readings pass.
Retain all eligible and excluded identities and per-target forecasts.
Use equal physical group averages of mean log-score gains in bits per
target with 2,000 fixed whole-group draws, seeds 1342000/1342001.
Use the same indices for all contrasts in each reading.

Immediate-specific gain requires NEAR minus EDGE and NEAR minus FAR
both above .01 with positive lower bounds in both readings. Measured
gain is within the preset margin if both NEAR minus EDGE and FAR minus
EDGE ranges lie fully in ±.01 in both readings. Otherwise unresolved.
This is an adaptive TRAIN comparison. Whole-word meanings and a
broader carry process remain open. No alternate thresholds or retry.

Two SHA lookups returned unknown within index coverage. Reconciled
with E1165, E1268, E1272 and E1341 metadata. One pass per frame per
phase, no raw, protected, historical or new source material. Check
actual frame-style list inputs and tuple-valued glyph sequences in
fixtures. Local CPU, forecast under 30 seconds per phase, cap 300
seconds and 16 MiB per phase. Preserve failure and retire unused
passes.
