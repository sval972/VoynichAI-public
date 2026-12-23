# E1428 — Side-level q-count transport is unresolved on reused validation

4 November 2026. Cycle 71 block 3. TRAIN freeze `08e2c38d9a`.
Validation freeze `4673fd705d`. UNRESOLVED. Independent AUDIT_PASS.

## Plain-language account

On training folios, sharing a state across lines on the same side
improved predictions of how many later words start with `q`.
We froze the training forecast and tried it on the two reused
validation transcriptions covered by standing authorization.
Both forecasts gave individual lines the same count probabilities.
The only difference was whether they shared a state across a side
or selected one independently for each line.

The shared forecast scored better on average in both
transcriptions when each physical group received equal weight.
Both uncertainty ranges included zero, and the IT point gain
was below the registered margin. The result did not establish
transport. It also did not establish that the effect is small.
These validation groups have been used before and the two
transcriptions share one manuscript.

## Evidence

Scores are equal-physical-group bits per additional line with
paired resampling ranges.

| Witness | Lines | Scored opening targets | Additional lines | Side minus reset |
|---|---:|---:|---:|---:|
| ZL | 307 | 1,119 | 275 | +.039941 [−.007565, .092591] |
| IT | 702 | 3,047 | 669 | +.005196 [−.024648, .035086] |

All 17 groups entered both analyses. There were 28 informative
ZL sides and 31 IT sides, passing both support gates. Pooling
lines rather than weighting groups equally gave +.017332 ZL
and −.018736 IT. The comparison supplies local context, length,
and position, and uses no run graph or first-word spelling.
The result leaves the training evidence intact, supplies no
new reading evidence, and falls short of an intermediate
breakthrough.

## Verification and next step

Two independent training fits agreed exactly before validation
access. The two validation readers, floating and exact count
calculations, and independent side mixtures agreed. One producer
and one auditor pass per authorized ledger were consumed and
closed. Four earlier TRAIN fit passes are closed separately.
The records retain numeric identities and predictions without
spellings. FINAL, provider TEST and all other source scopes
remain closed.

Park further versions of this validation comparison. A distinct
training question is whether the side gain persists when the
forecast knows a word's spelling after removing its opening
`q`. Requiring that this information first improve line-count
prediction would help separate a shared side tendency from the
different words available on each side.
