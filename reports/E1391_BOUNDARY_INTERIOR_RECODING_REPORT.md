# E1391 — Boundary-selected glyph swaps fail to improve word interiors

Cycle 64 block 1. `UNRESOLVED` under the registered transfer outcomes.
Independent audit passed.

## Plain-language account

We tested whether one swap of glyph names could help connect Currier A and
B. Each fit could exchange two well-supported glyph labels or keep them as
recorded. It chose using only word-boundary examples from the fitting groups.
We then used its choice to predict boundaries and letters strictly inside
words in different manuscript groups.

The chosen swaps varied across fits and gave no clear boundary improvement
on the excluded groups. Inside words they made predictions worse in both
transcriptions. This limits the tested single-swap approach. A next test can
use features that any one-to-one glyph renaming preserves. For instance, two
positions in a word still match each other after both labels are renamed.
If those patterns predict the cohort at the same length and line role, a
simple relabeling alone cannot explain that difference.

## Frozen evidence

Each fold used A boundary counts and B choice scores from the other folds.
The selected swap was applied to both axes of the A model. For interior
prediction both rivals had the same B marginals learned outside the query
fold. Ranges are equal-physical-group resampling ranges. Positive means the
selected map improves on unchanged glyph identity.

| Endpoint | ZL [range] | IT [range] |
| --- | ---: | ---: |
| Boundary log gain, bits per choice | -.014774 [-.081463, .049577] | +.000422 [-.014151, .014291] |
| Interior log gain, bits per pair | -.088839 [-.138484, -.043099] | -.113048 [-.192659, -.045730] |
| Boundary choices / groups | 851 / 15 | 2,401 / 16 |
| Interior pairs / groups | 9,434 / 15 | 23,199 / 16 |

ZL selected q/y, d/k, c/s, d/k and d/k in fold order. IT selected q/t,
identity, k/q, identity and identity. No common nonidentity swap met the
four-of-five stability rule. The losses inside words do not isolate which
differences between cohorts caused the poor transfer. The outcome provides
no supported mapping, reading or intermediate breakthrough.

## Verification and closure

Both phases matched the exact boundary events and source identities and
reconstructed all off-fold counts. The audit extracted strict interior
pairs by a separate index calculation and calibrated the competing models
with the column-weight method. Every candidate fitting score and all
2,257 line identities remain in the output. Six derived TRAIN passes closed
under freeze `2c7793b9fb`.
