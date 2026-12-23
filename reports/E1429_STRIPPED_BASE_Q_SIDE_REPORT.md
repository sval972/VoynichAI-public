# E1429 — Exact stripped spelling improves q counts and leaves a side gain

4 November 2026. Cycle 71 block 4. Freeze `fe4b8a1e25`.
QUALIFIED_UNRESOLVED attenuation, SIDE_GAIN residual.
Independent AUDIT_PASS.

## Plain-language account

We asked whether a word's spelling after removing an initial
`q` accounts for the tendency of lines on the same folio side
to have related `q` counts. Both forecasts knew the length of
that stripped spelling, the local junction, and broad position.
One also received the exact stripped spelling. Using the original
word length as well would have revealed whether `q` was removed.

The exact spelling improved independent-line count predictions
in both transcriptions. Sharing a state across a folio side still
improved the forecast after that change. The test did not show
that exact spelling reduced the gain from sharing. This narrows
the tested explanation, but base-specific behavior may still
vary by side.

The next candidate can divide stripped spellings into two disjoint
sets and test whether a side state helps across both. That would
check whether the predictive information extends between different
spellings without letting any one spelling occur in both sets.

## Evidence

Equal-physical-group bits per additional line with paired
resampling ranges:

| Witness | Lexical minus pooled independent lines | Lexical side minus reset | Reduction in side gain |
|---|---:|---:|---:|
| ZL | +.063746 [.027821, .101200] | +.041031 [.004077, .078326] | −.005750 [−.022388, .010689] |
| IT | +.091618 [.049342, .136433] | +.079400 [.038983, .124803] | −.005247 [−.019245, .009690] |

The lexical baseline passed qualification. The residual side
gain passed its criterion in both views. Attenuation did not.
All 10,971 targets and 2,257 line identities were retained.
Exact base/context cells were available outside the query fold
for 1,485 ZL and 4,748 IT targets. No target used the deterministic
fallback. This pooled baseline uses stripped length, so its
side gain is a different forecast from E1427. The experiment
uses related transcriptions and reused training folios and
falls short of an intermediate breakthrough.

## Verification

Direct and subtractive fitting, floating and exact count
coefficients, and complete versus sequential side mixtures
agreed. Owned fixtures covered forced bases and fold isolation.
No spellings were retained in the outputs. Six sealed TRAIN
passes are closed. No validation file was accessed.
