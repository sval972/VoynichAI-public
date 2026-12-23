# E1220 — The context-side change remains uncertain on reused leaves

## Plain language

The training comparison found that the word-end advantage shrank
when the predictor saw following glyphs. We tested that change on
previously evaluated validation groups, keeping the earlier
preceding-glyph scores and freezing the following-glyph models
using training records only. The two comparisons used the same
target glyphs and knew the same word lengths.

The end advantage was smaller with following glyphs in both
transcriptions, as in training. This time the uncertainty ranges
for the change included zero in both views. The transport therefore
missed the preset joint criterion. This leaves open how much the
effect depends on context side across groups. A different question
is whether distance from either edge still helps when glyphs on
both sides are known at once.

## Frozen outcome

Registration `9b71d95d4a`, model and authority seal `f55a770726`.
Outcome `UNRESOLVED`, independent `AUDIT_PASS`. Both support gates
passed on 307/668 known-tail lines, 1,528/3,262 differing targets
and all 17 authorized groups per view. Bits per differing glyph,
equal group weight and paired ranges.

| Witness | END over START with preceding glyphs | END over START with following glyphs | Change, preceding minus following |
| --- | ---: | ---: | ---: |
| ZL | .092125 [.022853, .154310] | .019179 [−.023788, .063845] | .072946 [−.008292, .145199] |
| IT | .100459 [.053865, .147678] | .035453 [−.009809, .078850] | .065006 [−.000033, .136627] |

The IT lower bound is negative before rounding. The small positive
right-context means differ in sign from the corresponding TRAIN
estimates. Neither right-context direction is established. This
comparison uses previously evaluated leaves and related witnesses.
It leaves the earlier E1215 left-context result intact and does not
establish a reading direction, morphology, or language.

Eight invented-data checks passed. The model phases took 2.93 and
3.84 s, validation phases 5.04 and 6.20 s. Eight TRAIN archive,
four validation numeric reference, and four exact standing-scope
reused-VAL passes closed. Every line join was checked before
aggregation. Stored outputs include identities and scores without
validation spellings. See the
[protocol](../experiments/E1220_WORD_EDGE_CONTEXT_TRANSPORT_PROTOCOL.md),
results and closure.
