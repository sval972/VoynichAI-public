# Cycle 33 — Do two transcriptions teach different cut preferences on identical glyph strings?

E1235 showed that recorded cut placement helps glyph prediction
relative to a length-preserving control. E1236 asks whether it
also helps predict the recorded cuts. Each model is still fitted
and evaluated within one transcription. The manuscript-relevant
uncertainty is whether the learned break preferences are shared
across transcriptions or depend on the annotations used for fitting.

| Candidate | Distinguishing predictions | Decision |
| --- | --- | --- |
| Cross-score the two recorded masks on exact shared glyph strings | An annotation-specific fit predicts a larger relative score for its own transcription's mask. A shared constraint predicts a small interaction once glyphs, loci, fitting cohort and folds are held fixed. | Select, subject to a prospective support gate. A paired same-string comparison can separate a source effect from differences in glyph readings and training cohorts. |
| Decode the single best mask under the original fits | An increase in the recorded mask's probability could still leave it behind the alternatives. | Defer. E1227 has already shown this distinction in a related model. Source dependence is the more important constraint before interpreting another decoder. |
| Use uncertain spacing decisions from one witness | A robust model may handle alternative cuts of the same underlying text. | Park the E1152 scope. This comparison needs independently recorded masks from the two retained witnesses rather than a policy switch in one witness. |

Join by exact page, locus, group and original physical fold.
Require the same complete sequence of grouped glyphs without cuts.
Retain both original masks, counts, source indices and exclusions.
Exclude unresolved identity matches and report every rejection.
Use the matched strings for training in each view and hold out
physical folds, keeping only the masks different between the two
fits. For the test score the two recorded masks on the same
held-out unspaced string, each conditional on its own recorded
count. The contrast is the difference between the two fits in
their relative score for the ZL and IT masks. Conditioning on each
mask's count removes the count prior from this placement diagnostic.
The primary contrast is not a probability ratio across counts.

Freeze exact matching, support, margins, compute limits and source
identities before accessing derived TRAIN frames. The support gate
must pass before fitting. Preserve same-mask pairs for fitting and
keep different glyph readings separate. A difference shows dependence
on which annotation trained this model. Equivalence does not show
that either witness reads the ink correctly. Neither outcome selects
a language, historical reading or physical space. This packet opens
no payload.
