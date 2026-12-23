# E1204 — Does the position advantage survive hidden tail boundaries?

Cycle 27 block 4. Registered before implementation and new TRAIN or archive reads.

E1198 and E1199 gave the models the positions of the spaces. If the position
gain mainly improves reproduction of the supplied annotation, it may disappear
when spaces must be inferred. E1178 hid spaces for a different spelling-profile
comparison. E1180/E1181 changed count visibility for those profiles. This test
uses their observation principle for the fixed E1198 position mechanism.
Select a boundary-marginal comparison over another clock or spelling mask.

Use the two E1165 TRAIN frames and each phase's exact E1193 and E1198 TRAIN
numeric outputs for those views. One pass per file in each applicable phase.
Frame hash lookups missed the index. Manual review establishes E1165/E1182
roles and E1193/E1198 numeric archives, including their prior E1194/E1199 uses.
All older scopes remain closed. No protected data, manuscript images, raw text,
new model settings or historical sources. Same physical folds, grouped units,
whole-line exclusions and f2/f7 exclusions. For each line check the original
event hash and supplied count against the archived line results.

Keep the E1198 POOLED_SEP, POOLED_FULL and AGE_SEP models exactly. Recover the
pooled tables and common stop counts from E1193 and the exact-age fitting
counts from E1198. Reconstruct the same separable position fits without
parameter choice. Supply the first word and total number K of later words.
Observe only the concatenated sequence of those later grouped glyphs. Preserve
the original glyph grouping, which may retain information from annotation.
Hide the internal spaces and do not condition on the observed tail length.
Each model stops the line once K nonempty words have been generated.

Sum over every allocation of K words to the glyph sequence. A state before
emitting a glyph tracks the number of completed words and the age within the
current word. The preceding glyphs and the state determine its address.
Use E1198 emissions, E1182 common stopping and forced stop after the 65th
glyph. The finite law is normalized over all possible tail lengths and
glyphs given the supplied first word and K. Audit with a separately directed
backward recurrence. Verify against exhaustive small placements, forced stop
and nonempty-word fixtures. Check each true-boundary score against E1198
and verify that its probability does not exceed the marginalized probability.

All eligible lines are included. The primary effect is AGE_SEP minus
POOLED_FULL on unspaced tails, bits per all observed grouped glyphs, then
equal leaf weights. Use 2,000 paired draws, seed 1204000 plus view index.
`POSITION_ADVANTAGE_WITH_SPACES_HIDDEN` requires mean >.005 with lower bound
above zero in both witnesses. Otherwise report `MISSED`. Keep AGE_SEP minus
POOLED_SEP, the observed-boundary contrast and its posterior boundary-mask
component as diagnostics. No alternative score if the primary misses.

Qualify state/address indexing, exhaustive enumeration, forward/backward
agreement, common stops, numerical scaling and exact line identity. Forecast
under 90 s per phase and 16 MiB output, hard caps 600 s and 128 MiB. Preserve
partials and close consumed or retired passes without retries. A positive
result supports a predictive position law under this observation, with the
word count and grouped glyphs still supplied. It does not identify actual
word boundaries or language.
