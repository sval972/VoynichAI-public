# E1672 — Better individual spelling forecasts still miss recurrence and near neighbors

## In plain language

We kept each admitted word's line position, length and first and
last signs. Four models then generated the entire interior without
seeing the original spelling. We compared how often they introduced
unfamiliar spellings, repeated words and placed one-edit relatives
close together in the same line.

Every model generated too many unfamiliar forms, too few repeats
and too few adjacent one-edit neighbors in both transcriptions.
Some reproduced the rate two positions apart. A good spelling
score can therefore coexist with a substantially wrong vocabulary
and a wrong pattern of near neighbors. The test supplies lengths,
endpoints and layout. Next we will hold the observed vocabulary
fixed to see whether an adjacency residual survives.

## Frozen evidence

NO_JOINT_CONDITIONAL_ADEQUACY, exact AUDIT_PASS. Freeze
4875504c29bffbe4e89aeb7a04a3e77b466bb2d2. All 3,047 ZL and
7,704 IT admitted positions reproduce. Adjacent opportunities
1,776/4,614 and distance-two 1,456/3,737. Both gates pass.
Forty-nine simulations for each of four laws in each view
give 392 exact audited hashes and group-count records.

| Per 1,000 | ZL observed | ZL range of model means | IT observed | IT range of model means |
|---|---:|---:|---:|---:|
| Novel | 329.435 | 561.409–629.015 | 301.847 | 488.803–550.059 |
| Repeated occurrence | 176.189 | 83.475–102.471 | 235.328 | 138.721–167.741 |
| Adjacent one-edit | 32.044 | 19.189–25.234 | 31.457 | 14.315–18.797 |
| Distance-two one-edit | 27.983 | 16.762–23.053 | 21.837 | 15.767–21.349 |
| Adjacent minus distance-two | 5.663 | 3.386–6.881 | 11.084 | −1.804 to −.474 |

No model passes all endpoints in either view. Some distance-two
checks pass, and all ZL difference checks pass. None passes the
IT difference. The rates average equally over eligible physical
groups. Monte Carlo envelopes and the frozen five-per-1,000
margin are diagnostic. These independent interior draws cannot
establish any historical order, copying event or language.

Complete artifacts byte-identical, SHA256
09cb5c4fe0f3fd53f8d04a1ca129291d5bcf32e0ba56675387bf4e9b62fcd224.
Producer 30.67 s and auditor 36.08 s, under 186 MB. Two exact
E008 derived TRAIN passes closed. No raw, protected, images,
outside access, earlier result payload or retry.
