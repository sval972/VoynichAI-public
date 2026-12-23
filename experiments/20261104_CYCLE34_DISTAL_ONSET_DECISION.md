# Cycle 34 — Test whether the interior predicts the first glyph beyond a local window

E1240 left the matched native exchange unresolved. E1241
qualified the attestation diagnostic in a known historical
text, and E1242 excluded one fixed coarsening as an explanation
for that historical gain. The native pairs were a small,
special subset. They do not establish whether longer-range
information is useful in prediction across leaves.

| Candidate | Distinguishing predictions | Decision |
| --- | --- | --- |
| Predict the first glyph given the same local context, with or without the later interior | Under the common short-context law, the later interior adds no information once the following two glyphs, previous word end, total length, and last glyph are fixed. A longer dependency can improve prediction even after giving the baseline the fourth glyph. | Select. Uses every eligible word rather than another pairing of the unresolved orbit. |
| Re-pair native exchanges at new lengths and cut positions | Some positions might retain a stronger association. | Park. The fixed exchange was unresolved, and a new exchange grid does not give a prospective predictive comparison. |
| Increase historical coarsening until the exchange signal falls | A more lossy mapping might erase the signal. | Park. E1242 addressed the documented mapping. A more aggressive sweep lacks a manuscript-grounded observation model. |

Use noninitial words of at least six grouped glyphs from the
same TRAIN frames. The target is the first glyph. All models
receive previous-final glyph, word length, the second and third
glyphs, last glyph, and terminal role. The intermediate predictor
also sees the fourth glyph. The full predictor sees every remaining
interior glyph. Fit an explicit nested empirical model on other
physical folds. Back off smoothly to the shared local predictor
when an added key has little fitting support. Freeze smoothing
and support before reading data.

The main test compares full interior with fourth glyph only.
Report fourth glyph versus the local model as a secondary
contrast. A gain would show a constraint beyond this local
window under supplied boundaries and length. It would not
identify a process, lexical meaning, or historical direction.
Keep the witnesses separate and protected scopes closed.
No data open with this decision.
