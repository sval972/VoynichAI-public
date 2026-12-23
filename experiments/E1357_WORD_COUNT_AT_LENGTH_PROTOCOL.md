# E1357 — Separate the free-line word-count error from line extent

4 November 2026. Cycle 57 block 2. Freeze before new input passes.

E1126 found that RESET and CONTINUOUS generated both more words and
more glyphs per line than Voynich. E1128 compared alternative
budgets in complete likelihoods. E1356 found too many words in
a different generation comparison. This study uses only E1126's
archived complete lines to ask how much of their word-count gap
persists at the same glyph length. If it persists, fixing extent
alone cannot repair the observed-space count for these laws.

Use the original 2,257 E1165 TRAIN lines and all 39 E1126 cohorts
per reading and model, with the original folds and identities.
Count complete words and nonspace codepoints, including first
words. Pool the 39 cohorts for estimating each model's conditional
word count within physical group and exact nonspace length.
A common cell has at least one observed and five generated lines.
Require at least 70 percent of observed lines covered for each
model and at least 25 common groups in each reading. A common
group has at least half its observed lines in common cells for
both models. Preserve counts, generated support and all nonoverlap.

In each common group, weight model-minus-observed mean word count
at each common length by that group's observed frequency among
matched lengths. Average these group contrasts equally. Bootstrap
whole groups 2,000 times, seeds 1357000/1357001, shared between
models within each reading. This uncertainty is conditional on
the fixed archived cohorts and admitted groups. The matched
length analysis does not supply actual lengths to the generator.

For the original full group mean difference, decompose the
common-cell contribution exactly. Multiply the mean of the two
length frequencies by the word-count difference for the
conditional component, and the mean of the two cell word counts
by the length-frequency difference for the length-distribution
component. Preserve unsupported cells as a signed nonoverlap
remainder. Retain each component for every group and assert
their exact sum equals the full gap.

For either model, conditional excess requires both means above
.10 words per matched line with positive lower bounds. Near
zero requires both central ranges entirely within ±.10.
Otherwise unresolved. Withhold effects if joint readiness fails.
The two model versions and their selected line scope limit
interpretation. A small conditional gap cannot establish an
adequate production model, physical length or language.

One checksum-verified pass of each of the two E1165 frames and
780 sealed E1126 checkpoints per phase. Two literal frame SHA
histories were unknown within coverage and reconciled with
E1165 and E1346. Bind checkpoint digests to the unchanged E1126
seal. No raw, protected, image, historical or external input,
new generation or model fit. Verify exact decomposition,
source identities, support and resampling. Local CPU, expected
under one minute per phase, caps 300 seconds and 32 MiB. Save
numeric aggregates and read journals. Preserve all original
failures and retire unused passes without a tolerance rescue.
