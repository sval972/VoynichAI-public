# E1414 — Same-side word endings add information, with locality unresolved

4 November 2026. Cycle 68 block 4. Freeze `f351d22c17`.
UNRESOLVED. Independent AUDIT_PASS.

## Plain-language account

We tested whether endings from other lines on the same folio side
help predict a word's final glyph. Each forecast knew the word
length and the two glyphs before the ending. The same-side forecast
and its comparison used equal numbers of examples. The comparison
drew from other manuscript groups in the same fold. Neither used
words with the same complete prefix as the target.

The same-side forecast beat the common baseline in both
transcriptions, but its advantage over the equally sized nonlocal
sample was small and uncertain. Examples from elsewhere also
improved on the baseline. This leaves open whether the improvement
depends on the folio side or mainly corrects a limitation of the
common forecast. A next test can use a fixed common fallback for
rare contexts to separate those explanations.

## Evidence

Scores are equal-physical-group bits per eligible word, with paired
resampling ranges. The scoring denominator includes all fallbacks.

| Witness | Eligible / matched | Same side minus base | Nonlocal minus base | Same side minus nonlocal |
|---|---:|---:|---:|---:|
| ZL | 3,170 / 1,559 | +.021062 [.009679, .033926] | +.016504 [.006831, .029749] | +.004558 [−.014730, .022542] |
| IT | 8,110 / 5,148 | +.012259 [.002669, .021763] | +.006527 [.000633, .013088] | +.005732 [−.002692, .014327] |

The donor laws differed at 368 targets in 27 ZL groups and 2,116
targets in 39 IT groups. Both support gates passed. The joint gain
criterion failed against the nonlocal donor forecast. Neither
comparison range establishes a gap inside the small-effect band.
The selected examples use only one fixed ranking and a cap of
eight donors per forecast. The control matches donor count and
context but does not separately match Currier, layout or vocabulary.
The experiment falls short of an intermediate breakthrough.

## Verification

Sorted donor pools agreed with bounded heap selection. The two
arithmetic paths verified equal counts, exact fold separation,
probability normalization, and the baseline fallback. They
retained all 2,257 line identities and 11,280 eligible events.
Four derived TRAIN frame passes are closed.
