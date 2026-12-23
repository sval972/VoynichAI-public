# E1419 — The shared q state's point gains came from count prediction

4 November 2026. Cycle 69 block 4. Freeze `6675602a6e`.
UNRESOLVED under the joint attribution rule. Independent AUDIT_PASS.

## Plain-language account

We split the earlier shared-state forecast into two questions.
How many later words start with `q` on the line? Given that
number, which words start with `q`? We kept the models and words
fixed. For each possible count, we added the probabilities of
all arrangements with that count.

The shared state improved the count forecast on average in
both transcriptions. Its point scores for placement went down.
The count contribution was larger than the placement contribution
in both views, but its own uncertainty range included zero in
ZL. The comparison therefore missed the prespecified attribution
rule. It suggests that the modest gain is associated with count
prediction. It falls short of an intermediate breakthrough.

A next test can ask whether a state that affects the count
persists across verified neighboring lines, compared with a model
that resets on each line and has the same individual count
distributions.

## Evidence

Each entry is SHARED minus IID in equal-physical-group bits per
target, with paired resampling ranges.

| Witness | Joint | Count | Placement given count | Count minus placement |
|---|---:|---:|---:|---:|
| ZL | +.002453 [−.001008, .005924] | +.003267 [−.000167, .006680] | −.000814 [−.001852, .000209] | +.004081 [.000403, .007770] |
| IT | +.003805 [.001587, .006080] | +.004362 [.002209, .006638] | −.000556 [−.001148, .000003] | +.004918 [.002592, .007184] |

The positive count-minus-placement ranges meet that part of the
rule. The ZL count range fails its own positive lower bound.
Joint point gains reproduce E1417 exactly within audit tolerance.
Their ranges use the newly registered resampling seeds.
The alternating law's count components were −.001621 ZL and
−.001364 IT, with negative ranges in both. Its conditional
placement points were +.001482 and −.000334. These are
descriptive. This decomposition does not revise E1417's original
outcome. Both models receive actual local contexts, word lengths
and positions, and the witnesses share the same manuscript.

## Verification

The producer propagated count probabilities forward. The auditor
used exact integer polynomial coefficients. They verified the
observed counts, exact normalization on owned cases, every frozen
joint score and the additive decomposition. All 2,257 line
identities and 10,971 targets were retained. Six sealed TRAIN
passes are closed.
