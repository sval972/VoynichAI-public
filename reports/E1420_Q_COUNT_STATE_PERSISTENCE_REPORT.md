# E1420 — Neighboring lines favor a persistent q-count state

4 November 2026. Cycle 69 block 5. Freeze `32bc765551`.
PERSIST_GAIN. Independent AUDIT_PASS.

## Plain-language account

We asked whether a state that changes the number of `q` openings
on one line tends to carry over to its verified neighbor. All
three forecasts gave each line the same count distribution when
considered alone. One favored retaining the state, one reset it,
and one favored switching it. They all received the same word
lengths, local contexts, and line links.

The persistence forecast beat both alternatives in both
transcriptions. The result identifies information in neighboring
line counts that the reset and switching models missed. A stable
tendency across a whole folio side could also give neighboring
lines similar counts. The next test should compare a single state
for the whole side with the order-sensitive model and check whether
the verified order adds information.

## Evidence

Equal-physical-group means are in bits per verified link with
paired resampling ranges.

| Witness | Verified / informative links | Persistence minus reset | Switching minus reset | Persistence minus switching |
|---|---:|---:|---:|---:|
| ZL | 226 / 191 | +.021184 [.003000, .042799] | −.026656 [−.049426, −.007625] | +.047840 [.011323, .091303] |
| IT | 1,213 / 1,118 | +.029802 [.014200, .047229] | −.025702 [−.042518, −.010526] | +.055505 [.024840, .089422] |

Both witnesses passed all support and gain gates. Informative
links covered 30 ZL and 43 IT groups. All 2,257 line identities,
10,971 target positions and 1,439 original links were retained.
No-event lines stayed in their runs with neutral emissions.
The fixed stay probabilities were 3/4, 1/2 and 1/4. All three
begin each run with equally probable states.

The gain narrows the tested count dependence models. It leaves
stable side-level differences, layout, vocabulary, and
transcription effects open. The two witnesses share a manuscript,
and the result comes from adaptively reused training folios.
It falls short of an intermediate breakthrough and supplies no
reading evidence.

## Verification

Forward probability propagation agreed with exact backward
weights. Owned fixtures verified normalized run probabilities,
identical single-line marginals and no-event lines. Both paths
reproduced the E1419 per-line count gains and checked every
geometry join against glyph extent and locus. Eight sealed TRAIN
passes are closed.
