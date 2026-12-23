# E1271 — Too few matched contexts to test a line-break spelling effect

## Plain language

We asked whether knowing that a word starts a line helps predict
its second glyph. For every eligible line we used two words, the
first after the verified line break and the second after an
ordinary space. The models already knew the word's first glyph,
length category, and whether the immediately preceding word
ended in y. Both used the same smoothed spelling distributions.
Only one knew which of the two positions it was predicting.

For a fair comparison we required some examples from both
positions in other folios for each context being tested. This
left 51 pairs in ZL and 695 in IT. The preset minimum was 100
pairs in each transcription. We stopped before scoring either
transcription. This leaves the line-break effect unresolved.
The next question shifts to ordinary spaces and tests whether
remembering two glyphs from the preceding word adds information
beyond its final glyph.

## Readiness and verification

E1270 initially refused its registration at freeze `d309209fd7`.
The cycle review was bound as a runtime file outside the approved
metadata locations. No source pass started. The original refusal
and eight unopened slots are closed. E1271 checked both real
preflight paths with the corrected registration. Freeze
`c1a4d0eeb8` retained the E1270 scientific design, implementation,
source digests, and thresholds.

| Readiness measure | ZL | IT |
| --- | ---: | ---: |
| Verified joined links | 221 | 1,059 |
| Pairs with two eligible glyphs | 219 | 1,033 |
| Pairs with both off-fold role contexts supported | 51 | 695 |
| Physical groups after overlap gate | 22 | 43 |
| Retained pairs with differing prediction vectors | 51 | 695 |

`UNASSESSABLE_BREAK_SUPPORT`, independent `AUDIT_PASS`.
ZL missed both the 100-pair and 60-varying-pair requirements.
No effect scores or bootstrap aggregates were produced. IT remains
in the disposition ledger and is not a substitute for the joint
comparison. Four owned checks passed. Eight new derived TRAIN
passes closed. Producer 1.34 seconds, auditor 1.57 seconds.
No interpretation of language, physical paragraph boundaries,
or an intermediate breakthrough follows.

See the [scientific protocol](../experiments/E1270_BREAK_CONDITIONAL_SECOND_GLYPH_PROTOCOL.md),
[correction](../experiments/E1271_BREAK_PREFLIGHT_CORRECTION.md)
and closure.
