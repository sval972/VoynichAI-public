# E1329 — Adding IT training lines from the same faces restored a continuation gain

4 November 2026. Cycle 51 block 4. Freeze `5271a37887`.
Outcome `SAME_FACE_ADDITION_INCREASES_CONTINUATION`. Independent `AUDIT_PASS`.

## Plain-language account

Replacing most training lines at fixed face counts left the earlier
continuation advantage unresolved. This time we kept the shared fitting
lines and added every eligible IT line from those same manuscript faces.
The class labels and the 679 held-out line locations stayed fixed.

Adding 877 lines increased the continuation gain by .368 bits per line
under ZL and .330 under IT. Both intervals were positive and both means
exceeded the preset margin. This shows that enlarging the fitting pool on
the same faces is sufficient to produce a gain in this comparison.

The fits saw about 2.39–2.44 times as many sign, space and ending events.
They also saw different text. The next test should match that increase in
the weight of the observed counts while retaining the original patterns
and locations. This would check whether the weaker relative influence
of the model's smoothing rules can explain the gain. No historical cause,
reading or intermediate breakthrough is established.

## Frozen results

Effects are enlarged minus common-location IT-fit continuation gain,
in bits per line with equal physical-group weight.

| Observations | Mean | Central 95% group-resampling range | Pooled | Negative groups |
| --- | ---: | ---: | ---: | ---: |
| ZL | .367874 | [.047413, .657403] | .261682 | 12 |
| IT | .330015 | [.022446, .604804] | .251186 | 12 |

Continuation minus onset under the enlarged fit was .277094 and .139817,
versus −.090780 and −.190198 in the common fit. The increase is close
descriptively to E1326's original fitted-family difference of .381127
and .367203. E1328's fixed-count substitution had effects .055038 and
−.005117 with intervals crossing zero. These comparisons changed
different aspects of the fitting population.

The enlarged set retained all 679 shared lines and added 877 across 80
faces in 42 groups. It included 1,556 lines on 87 existing faces, leaving
19 eligible IT lines on other faces outside this fit. The queried
locations, exact word lengths, latent first word and class integration
remained the same in all 43 groups.

## Verification and closure

Independent selection, fitting-margin and probability paths reproduced
all identities, scores and paired draws. Forty-two source-free tests
passed. Producer time was 33.60 seconds and audit time 20.61 seconds.
The compressed numeric and identity packets occupy 299,280 bytes.

All ten exact derived TRAIN passes are closed. No original annotations,
raw or protected material, images or external sources were used. Weekly
allowance measured 48% used and 52% remaining. The secondary window was
unavailable.
