# E1417 — A shared q state shows a small gain with unresolved joint evidence

4 November 2026. Cycle 69 block 2. Freeze `d7e9ed5957`.
UNRESOLVED. Independent AUDIT_PASS.

## Plain-language account

The earlier test found that the first word's ending did not help
predict later `q` openings. An unobserved state could still affect
later words. We compared three forecasts that gave every word
the same individual chance of starting with `q`. They differed
in whether those chances varied together along a line, alternated,
or were independent. The score covered each line's complete
sequence of openings.

The shared state improved average predictions in both
transcriptions, but both point gains were below the prespecified
margin. The range was above zero only in IT. The alternating
state did not improve on the independent forecast on average.
The result leaves a shared effect unresolved and falls short of
an intermediate breakthrough.

The next candidate can distinguish a line-wide shift in how common
`q` is from attraction between nearby `q) openings. If every
slot's odds are multiplied by the same number, that change cancels
when the line's `q` count is supplied. A preference for adjacent
`q` openings can still change the predicted arrangement.

## Evidence

Equal-physical-group gains are in bits per target with paired
resampling ranges.

| Witness | Targets | Shared minus independent | Alternating minus independent | Shared minus alternating |
|---|---:|---:|---:|---:|
| ZL | 2,979 | +.002453 [−.000964, .005881] | −.000140 [−.002546, .002536] | +.002593 [−.002564, .007851] |
| IT | 7,992 | +.003805 [.001647, .006039] | −.001697 [−.003234, −.000052] | +.005503 [.002517, .008404] |

Both support gates passed. There were 545 multi-target lines in
40 ZL groups and 1,357 in 43 IT groups. The model-implied average
variance of the count on nonempty lines was .693062 ZL and .693593
IT under independence, .815702 and .815206 under the shared law,
and .669997 and .671312 under alternation. These are model
predictions rather than calibrated variance estimates from the
manuscript. The shared gaps meet neither the gain rule nor the
small-gap rule.

All forecasts received actual word lengths, position and previous
terminal glyphs. The comparison does not model how those inputs
arose. Only one state strength and alternating pattern were tested.
The results do not identify a historical line state.

## Verification

The producer summed the complete probabilities under both state
values. The auditor updated exact state odds after every target.
They agreed on normalization, individual slot probabilities,
word-count variance on invented cases and the manuscript scores.
All 2,257 line identities and 10,971 targets are retained.
Six sealed derived TRAIN passes are closed.
