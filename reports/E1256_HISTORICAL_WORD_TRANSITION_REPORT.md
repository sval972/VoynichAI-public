_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1256 — Recorded historical spellings recur at fixed word transitions

4 November 2026. Cycle 37 block 2. Freeze `4c55061ac9`.
`HISTORICAL_FORM_GAIN`, independent `AUDIT_PASS`.

## Plain-language account

The Voynich test found only a small, uncertain preference for recorded
spellings over alternatives with the same adjacent glyph counts and
the same first and last glyphs. We applied the same test to an aligned
and the other expands them. We scored the same occurrences in both
readings whenever both spellings admitted at least one alternative.

The recorded spellings recurred substantially more often than the
uniform reference predicted. The gain was about 18 percentage points
in the abbreviated reading and 20 in the expanded reading. Both passed
the frozen threshold. The test can therefore detect a preference for
recorded whole forms in this edition, even with each word's adjacent
glyph counts supplied. The native comparison remains unresolved.

The next question is whether the historical advantage persists when
we compare classes with the same number of alternatives and the same
number already attested elsewhere. The present result alone leaves
those opportunities, vocabularies and units different between corpora.

## Frozen results

| Measure | FAC, marks retained | DIPL, marks expanded |
| --- | ---: | ---: |
| Common eligible occurrences | 765 | 765 |
| Contributing transition classes | 544 | 540 |
| Contributing page events | 121 | 121 |
| Equal-page attestation excess | .180441 | .200216 |
| 95% page resampling range | [.152762, .208885] | [.172057, .229940] |
| Prefer-attested log₂ gain | +.152977 | +.170364 |
| Avoid-attested log₂ gain | −.207057 | −.229041 |

The paired FAC-minus-DIPL excess is −.019775 [−.030693, −.010080].
The paired estimate describes these readings and the selected
occurrences. It does not isolate a causal effect of abbreviation.
Of 47,811 noninitial run targets, 11 had alternatives only in FAC,
422 only in DIPL, and 46,613 in neither. No transition class hit the
computational cap. All 59,158 accepted pairs, 4,068 exclusions and
11,347 conservative runs were retained in the population accounting.

The audit reconstructed alignment and membership, enumerated alternatives
using backward queues, rebuilt off-fold vocabulary counts and reproduced
the common page resampling. Both receipts and output hashes were checked.
Floating-point rounding accounts for the different hashes. Four exact
derived historical archive passes are closed.

The result concerns one scholarly edition and its codepoints and
vocabulary. It does not identify a Voynich language, equate its units
with the historical codepoints, or establish an intermediate decipherment
breakthrough.
