# E2174. Earlier local vocabulary versus one-symbol redraw

## Frozen question and input

E2172 found an excess of different one-symbol spellings at a
return after one shape change. E2173 found open residuals when
a retrospective comparison was supplied the complete four-line
spelling counts. To tell whether an earlier stock has predictive
value, score it against changing the actual anchor. Both models
forecast complete spellings given the returned shape and that
the outcome differs from the anchor. They make different
predictions when the older stock and anchor neighborhood differ.

Use exact strict E008 derived TRAIN only, independently once per
phase, SHA256 b25d5ac56490cfa4645d89bf4ed66074f52ea0c6a8ad2d49cc8ca75be4a2bbd8.
Use the original 5,000/12,676 slots, original page/role tapes and
exact E2172 shape geometry. Keep source identities and original
word order. See [history and prior studies](20261118_E2174_CANDIDATE_DECISION.md).
No reused, raw, image, external, historical or earlier precise
scope. No new merges or alternative-word adjudication.

Fit the exact E2160 Q and E2164 shape and mask laws using the
three original off-fold fits from E2172. Hold a full physical
group fold for scoring and the next original fold in reserve.
No fitted mixture or other predictive adjustment. Validate
finite one-symbol masses against direct sums, separately by fold
and witness. Both original transcriptions stay separate.

## Forecasts

At two slots after the anchor, test a return only when the
first and third shapes match and the middle shape differs.
At a nonexact return with anchor u, let B be the Q mass of
this shape. The fresh comparator is P0(v)=Q(v)/(B−Q(u)) over
all different same-shape words v. Enter no score for exact
returns. Reproduce their census and all other original triples.

The STOCK component draws uniformly over eligible earlier word
occurrences. Admit the same literal page, original role and
exact shape. Use only occurrences strictly before the anchor,
in its original admitted line or the three preceding admitted
lines. Exclude every occurrence of the anchor spelling. Keep
multiplicities and no simulated query. Require m older eligible
occurrences for a nonzero mixing weight of m/(m+4).
The recorded geometry determines m and excludes all later donors.
The additive four is a fixed smoothing constant, not fitted.

The REDRAW component selects a typed site uniformly and draws
that site's sign with the E2164 shape- and rest-conditioned Q,
then conditions the result on a different word. For changed
site j of u, Q(v)/(width × D_j) is its unnormalized whole-word
probability, where D_j is the exact same-shape one-hole mass.
Normalize with the sum of the probabilities of changing a sign.
This gives a complete nonexact distribution on all one-symbol
variants, including fitting-unfamiliar forms. Both arms use
the same P0 and the same per-window weight above. With m=0 both
arms are exactly P0. With a one-symbol event, STOCK predicts
the fraction of such earlier occurrences and REDRAW assigns
it probability one in its active component.

## Outcome and support

Score log probability of the actual nonexact word. ACTIVE
has m>0 and is primary. FULL contains every nonexact return.
WITHIN_LINE and UNFAMILIAR restrict active targets by original
line geometry or absence from the fitting vocabulary. The
respective minimums are 60/12, 180/20, 35/10 and 35/10 scored
slots/physical groups in each view. Use equal group means,
2,000 fixed group resamples and all group deletions. A model
has a joint win if it beats both the other arm and FRESH by
0.02 bit under the frozen group decision in both views.
Keep all null/mixed/failed support outcomes and separate
actual-minus-expected near-word rates with a .02 event margin.
This is a forecast conditional on the realized shape and
nonexact status. It makes no whole-text or historical causal
claim, and the fits share the adaptive TRAIN scope.

Verify the delayed streaming stock against explicit prefix
enumeration. Use exact finite normalized controls, both full
invented runs, independent output checks and scientific
regressions. Cap phases at 240 seconds cooperative, 768 MiB,
8 MiB uncompressed output, and 32 MiB total package artifacts.
Expect under a minute of local analysis compute across both
phases, checkpointing by physical group. Preserve original
partials and retire remaining exact passes on failure.

Recheck outputs with
`python -B -m results.E2174.preparation.verify_outputs`.
Use `--owned RUN_ID` for an existing invented rehearsal.
