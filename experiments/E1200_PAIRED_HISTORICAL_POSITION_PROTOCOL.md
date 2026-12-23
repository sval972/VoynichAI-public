# E1200 — Does documented abbreviation change the positional prediction signature?

Cycle 26 block 5. Registered before implementation and new historical archive access.

E1198/E1199 found that exact within-word position substantially improves
prediction in Voynich. Test whether that pattern occurs in an already aligned
historical abbreviation intervention. E013 compared entropy and word edges,
E014 reassigned observed variants, E017 compared boundary prediction, and
E267/E274 evaluated explicit expansion and contextual recovery. None tests the
same position-aware and joint interior emissions. Select this paired control
over another native VAL variant or source acquisition.

Use one producer and one audit pass on only the E013 archived aligned record
file, SHA256 `3d3d6105a13b3292b78e3bbbcc7cbc29cf49b2fe352dd9365ed57cad0a8f1d8d`.
Exact hash history lookup missed the index. E013 and E274 establish identity,
previous use, and the frozen transcription edition. Read no TEI, raw sources,
other historical corpora or manuscript/protected text. Preserve all original
63,226 record IDs and decisions, including 59,158 accepted, 21,275 changed and
37,883 unchanged. Use the existing E267 page-event hash folds. Historical
page events are sampling groups in one edition. They are not separate manuscripts.

For each fold map the 22 most frequent exact Unicode codepoints in the pooled
fitting FAC/DIPL words to 22 separate indices, resolving ties by codepoint.
Use one further index for all others. The map is common across readings and
uses no evaluation letters. No case folding, mark removal, normalization or
new grouping. Retain alphabet and coverage. Each form fits separately and
predicts within its own observed word, conditioned on its prefix and length
observation. Fit E1198's pooled and exact-position 3–7 glyph models with the
same half-count and four separable prior visits per address. Compare all four
on the same full accepted paired word set, with differences zero outside
positions 3–7. The predictive endpoint concerns emission factors only.

Require each fold to have at least ten evaluation page events and each
reading to have at least 500 target glyphs in each fold before fitting. For
each page and form compute A = AGE_SEP minus POOLED_FULL and J = POOLED_FULL
minus POOLED_SEP, in bits per all typed codepoints. Keep AGE_FULL minus AGE_SEP
as a secondary control. Average pages equally. The primary paired effect is
FAC minus DIPL for A. Classify `FAC_LARGER` if gain > .005 and the paired lower
bound exceeds zero, or `DIPL_LARGER` if gain < −.005 and upper bound is below
zero. Otherwise `UNRESOLVED`. Use 2,000 whole-page draws with seed 1200000.
Also report each form's component ranges and the paired change in J.

For a separate descriptive check, compare A on identical triples lying fully
inside one unchanged alignment chunk and at positions 3–7 in both readings.
Separate triples whose numeric position shifted from those that stayed fixed.
Use the original pairing and existing predictions. This controls observed
target glyphs and predecessor glyphs but not changes to the fitting histories.
Keep coverage even if sparse. Do not select a favorable form, group or subset.

A directional result shows what explicit expansion changes in this one
historical edition. Similarity to Voynich does not identify an abbreviation
mechanism or establish language evidence. A miss gives no basis for broad
exclusion. Qualify exact alignment, causal position scoring, shared
fold-specific alphabet, invariance of unchanged case paths, and paired draws.
Audit independent event construction and count fits, opposite scaling order,
and scalar scoring and resampling. Forecast under 90 seconds per phase and
16 MiB output, hard caps 600 s, 192 MiB decoded and 128 MiB output per phase.
Preserve all partials and close consumed or retired passes without retries.
