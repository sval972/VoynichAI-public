# Cycle 33 — Do recorded interior cuts account for the word-model gain?

E1231 removed differences in line-length prediction. E1232 showed
that a word-free model also favors reverse scoring, and E1233
attributed part of that effect to line-edge frequencies. E1234
supplies both endpoint pairs and leaves a reverse gain in the
word model. The word-free control's remaining gain is smaller.
The question is whether that extra gain depends on where the
recorded interior cuts fall, or whether the model learns it from
the glyph stream and word-length schedule with other plausible
interior cuts.

| Candidate | Distinguishing predictions | Decision |
| --- | --- | --- |
| Keep glyphs and per-line word-length inventories, permute internal length order only in fitting | A gain tied to the actual placement of interior cuts should shrink under the control. A gain from line-edge, count or glyph-stream properties that survive the intervention should persist. | Select. The query stays fixed and unspaced. Neither model receives actual query cuts. |
| Mask more endpoint glyphs | A longer supplied prefix and suffix may account for the remaining gain. | Defer. This removes more of the prediction target without isolating the information in the word annotation. |
| Test an unrelated language corpus | A directional statistic could be common in natural writing. | Park until a concrete mechanism predicts which directional effect the control should reproduce. |

For each admitted line, keep the grouped glyph sequence, word
count, first and last word lengths, and multiset of interior word
lengths. Order the interior lengths by a fixed source-identity
hash of their original indices. Use the same transformed cuts
under reflection. Freeze the seed and tie convention before any
study body access. Keep the original fit folds, normalizers,
opening recipe, endpoint event and E1205 count prior. Only the
fitting annotations differ. Fit both directional control models
and compare their reverse-minus-forward conditional gain with
the frozen E1234 gain. Also report each direction's absolute
effect on prediction of the unseen glyphs. Keep unchanged
lines and folds in the cohort. Check support from changed cuts
before fitting. The use of one deterministic shuffle tests one
explicit control and cannot establish physical word boundaries.

Prior checks distinguish this from E1152's transcription gap
alternatives, E1209's inventory-preserving word-order comparison,
and E1234's endpoint conditioning. Feasibility depends on
reusing the exact endpoint kernels and verifying the corresponding
unrestricted query probability for the new fit. Qualify each
mutation, its reflection and off-fold scope on invented lines.
Freeze minimum support, outcome margins, passes and resources
before access. This packet opens no payload.
