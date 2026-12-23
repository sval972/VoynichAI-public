# E1278 — Recover an agreed cut at fixed count and length inventory

4 November 2026. Cycle 41 block 3 decision and protocol.

Select a prediction about the agreed recorded mask, with one
constructed alternative at a time. E1277 found that short gap
context recovers much of WORD's extra-cut preference, leaving
the residual unresolved. Here neither candidate inserts a word.
A local boundary law predicts GAP4 is sufficient once the
lengths are fixed. A word-level spelling and stopping law can
use additional sequence information when the same glyphs form
different candidate words. E1235 shuffled training cuts and
E1236/E1238 predicted complete masks. E1273 found no naturally
relocated cut among the exact-string disagreements. This study
keeps fits on agreed masks and constructs a single eligible
relocation at a time within those masks. No additional disputed
cut variant or physical view follows from this comparison.

Use the exact E1165 EVA TRAIN frames, one producer and one auditor
pass per view. Both hash lookups miss bounded coverage. Manually
reconcile E1182, E1237 and E1277. Rebuild all 470 same-glyph pairs
and use the 418 with identical recorded masks. Retain all source
identities and dispositions. No raw, image, protected, archival
result body or external access.

Within each agreed line consider each adjacent interior pair
whose lengths differ. Compare the agreed cut with the cut obtained
by swapping just the lengths of that pair. Both candidates keep
the glyph stream, count, first and last words, all other cuts,
and the entire unordered length inventory. Equal-length pairs
have no alternative and remain in the disposition counts. Keep
all differing pairs, including overlapping ones. The observational
target is transcription agreement in a constructed candidate
pair, with no claim that the alternative is impossible or false.

Refit the exact E1275 pooled stopped-word law and E1277 GAP4
hierarchy on agreed lines outside the target physical fold.
The two candidate masks have the same count, so the count law
and same-count normalizers cancel. WORD gives the pair relative
weights equal to their full-mask spelling probabilities. LOCAL
uses the ratio of cut odds from GAP4 at the recorded and moved
positions. The E1276 independent interior length weights cancel
exactly because the same two lengths are used. UNIFORM gives
probability one-half to each. Normalize over the two masks and
score log probability of the agreed choice. Use the same laws
for every pair with no relocation-distance or gap-score tuning.

Require 150 differing pairs on at least 100 lines across at least
15 groups, and 100 fitting lines per fold. Otherwise report
UNASSESSABLE_RELOCATION_SUPPORT with no fit or score. Give each
line equal weight within its physical group by averaging all
its pair scores. Average groups equally, with 2,000 paired
whole-group draws and seed 1278000. Primary WORD minus LOCAL
above .02 bits and positive lower range gives WORD_RELOCATION_GAIN.
Below −.02 and negative upper range gives LOCAL_RELOCATION_GAIN.
A range entirely within ±.02 gives SIMILAR_AT_MARGIN. Otherwise
UNRESOLVED. Report both laws versus UNIFORM, ties and accuracy as
diagnostics. A WORD gain constrains the fixed local competitor,
with no proof of a universal context order or reading.

Check exact relocation geometry, complementary probabilities,
length cancellation, nested line/group weighting and both
receipt paths on owned examples. Audit reconstructs candidates
from the cut positions and computes independent full-mask factors.
Run both real metadata preflights before freeze. Expected under
45 seconds and 16 MiB per phase, caps 300 seconds and 16 MiB.
Preserve partials and retire unused passes on failure.
