# E1217 — Does the local spelling and stopping law predict the word-end advantage?

Cycle 30 block 2. Freeze before new input passes. See the
[decision](20261104_CYCLE30_NATIVE_EDGE_EXPECTATION_DECISION.md).

E1213 and E1215 found an END-over-START advantage on matched interior
glyphs with supplied length. E1216 shows that this direction can arise
under local stopping, without choosing the length beforehand. Its
documentary word law and population tables cannot establish adequacy
on native text. Test the native AGE_SEP law against the actual E1213
statistic. This is an expectation check, separate from the failed E1214
replacement likelihood. No E1214 pass, output or algorithm is reopened.

For each admitted tail word supply its grouped length and the preceding
word's final grouped glyph. Sum over all glyph paths of the current
word under the frozen E1193/E1198 AGE_SEP emissions and stopping law,
conditional on stopping at the supplied length. At differing E1213
positions use the log ratio END over START from that word's original
off-fold E1213 tables. Both tables have the same two-glyph history.
The producer contracts unconditioned prefix and completion masses
around each scored transition. The auditor accumulates expected
log-score rewards backward. Divide by the probability of the supplied
length. Verify every scored position contributes that same mass and
skip structural-zero contexts by construction. No simulated words.

Compare the resulting expectation with the archived E1213 observed
END over START score on each line. Use no current-word glyph identity
for the expectation. The archived score is the only observed score
and is never recalculated. Match the event digest and every line's
target count, preserve zero-target lines and retain all exclusions.
Treat each actual preceding final glyph as supplied. This is a
conditional mean comparison, with no full-line likelihood or count
prediction. Its null predicts no average residual.

Use the original cohort and support, 3,108 ZL and 6,808 IT differing
targets, with 2,137 lines and 86 witness-specific physical groups.
Primary residual is observed minus expected bits per differing glyph,
equal physical group weight among groups with differing targets.
Use 2,000 paired draws and seeds 1217000/1. Positive or negative
residual requires mean beyond ±.005 and a range excluding zero in the
same direction in both views. Equivalence requires both full ranges
within ±.005. Otherwise UNRESOLVED. Retain observed, expected and
residual, all-tail denominators, and all signed results. The endpoint
does not isolate a unique missing mechanism or identify a language.

One pass per phase per exact E1165 TRAIN frame and respective E1193,
E1198 and E1213 numeric scores. Reconcile prior identities and roles
with their completed receipts. Frame hash lookups missed the index.
No raw text, protected data, images, documentary stock, new fit, or
source expansion. Preserve physical folds and f2/f7 exclusions.
Test both contractions against exhaustive invented words, including
the impossible double-space row, normalized length-conditioning,
zero effects and target selection. Forecast under one minute per
phase and 16 MiB, caps 600 seconds and 128 MiB. Preserve failures and
retire unused passes without retry.
