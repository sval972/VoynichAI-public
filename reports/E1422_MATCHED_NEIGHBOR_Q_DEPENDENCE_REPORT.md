# E1422 — Constant dependence remains viable at matched neighboring counts

4 November 2026. Cycle 70 block 2. Freeze `28386eac6e`.
UNRESOLVED. Independent AUDIT_PASS.

## Plain-language account

We compared two forecasts that agree on all counts for pairs
of neighboring lines. The first lets their shared state weaken
as lines get farther apart. The second keeps the same degree of
dependence at every distance within a verified run.

The constant-dependence forecast beat line reset in both
transcriptions. It also beat the distance-decay forecast in
IT, but the difference in ZL was smaller and uncertain. The
test missed its joint criterion. Together with the prior order
control, it leaves an order-independent explanation viable.
This falls short of an intermediate breakthrough.

The next comparison can hold each run's full forecast fixed and
ask whether separate runs on the same folio side still share
predictive information. This would test a side-level tendency
without changing the amount of dependence inside a run.

## Evidence

Equal-group means in bits per verified link with paired
resampling ranges:

| Witness | Informative links / groups | Decay minus constant | Constant minus reset | Decay minus reset |
|---|---:|---:|---:|---:|
| ZL | 106 / 21 | −.002345 [−.005581, .000648] | +.023529 [.003672, .046512] | +.021184 [.003052, .042014] |
| IT | 1,110 / 39 | −.010632 [−.017265, −.004014] | +.040434 [.021111, .062584] | +.029802 [.013892, .046742] |

All 1,439 links and 2,257 line identities were retained.
Informative runs include at least two lines with distinguishable
state emissions separated by two or more links. Both gates passed.
The constant model mixes complete probabilities from a run-wide
state and an independent state. It agrees with decay at adjacent
pairs but differs at longer distances and higher orders. This
test does not isolate those two differences or identify a physical
writing mechanism. It uses related transcriptions of reused TRAIN
folios.

## Verification

Forward propagation and complete-run mixture scoring agreed with
backward propagation and an independent component sum. The two
paths reproduced every original decay-versus-reset run gain.
Owned fixtures verified normalization, adjacent pair equality
and different probabilities for longer runs. Two sealed TRAIN
passes are closed.
