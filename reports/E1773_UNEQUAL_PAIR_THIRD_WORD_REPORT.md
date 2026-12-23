# E1773 — Hidden third words when the two visible words differ

## In plain language

We tested the same copy and anchor models on the cases left
out of the equal-context study. The two visible words now
differ. Each model had to predict the actual third spelling
on another line. The models still agreed exactly on all
two-word probabilities.

All three dependent models predicted the overall frequency
of repeats within tolerance. The one-anchor model had a
small point advantage in actual spelling prediction, but
its ranges overlap the other dependent laws. This differs
from its clear equal-context failure. Across the two tests,
only the diffuse anchor model passes both rate checks in
both views. No model wins the spelling scores jointly.
Next check whether the focused model's equal-context failure
also occurs in a known historical text under a common design.

## Evidence and limits

Both views share 36 physical groups, 4,386,264 unequal
contexts and 186,432 third words matching one of the
visible words. The equal-group observed rate is .044939.
Expected ZL/IT rates are IID .013116/.015157, COPY
.048981/.050922, FOCUSED .042622/.044581, and DIFFUSE
.047733/.049678. COPY, FOCUSED and DIFFUSE meet the frozen
.015 tolerance in both full views and every deletion. IID
misses it in both.

| Complete conditional bits per target | ZL | IT |
| --- | ---: | ---: |
| COPY − IID | +.05991 [−.00462,+.13170] | +.04426 [−.01058,+.11049] |
| FOCUSED − COPY | +.00306 [−.00217,+.00884] | +.00339 [−.00177,+.00906] |
| DIFFUSE − COPY | +.00088 [−.00022,+.00219] | +.00092 [−.00019,+.00224] |
| FOCUSED − DIFFUSE | +.00218 [−.00199,+.00670] | +.00246 [−.00168,+.00693] |

No model clears the frozen .005-bit margin and positive
ranges against every rival in both views. Log score
differences use exact target spellings relative to IID.
The two models' calibration results are conditional on
supplied context spellings, membership and layout, and give
no inference about writing order, language or meaning.

AUDIT_PASS, maximum arithmetic delta 7.28e−12. Four exact
derived and authored TRAIN-related passes closed. Producer
12.15 s and auditor 11.61 s, under 119 MB. No protected,
raw, image or outside access. The three checksum-only
preparation checks are recorded separately in registration.
[Protocol](../experiments/E1773_UNEQUAL_PAIR_THIRD_WORD_PROTOCOL.md)
and closure.
