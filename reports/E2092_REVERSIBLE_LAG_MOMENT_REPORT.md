# E2092 — Lag agreement leaves stationary reversible sequence models open

## In plain language

We compared each word's shape with the shapes of
six previous words in the same line role on its
page. Every lag comparison used the same target
words. For a stationary process whose order can
be reversed without changing its probabilities,
agreement three steps back cannot exceed the
average of agreement two and four steps back.
This holds even when the process has hidden
states or different preferences on each page.

The combined length and q/y shape gives a small
peak in one transcription and a trough in the
other by the point estimates. The ranges allow
both directions. Neither result rules out the
reversible models. Two other comparisons had
definite negative values, which do not violate
their bounds. Next compare the direction of
width changes next to exact repetitions.

## Observable and result

**OPEN**, exact AUDIT_PASS. Eligible same-role
noninitial observations at six lags on the same
literal pages. No fitted model or copy rate. The
target roster stays the same across lags and
projections. These are equal-group matches on
typed width, initial q and final y jointly.

| Witness | Targets / groups | Lag 1 | Lag 2 | Lag 3 | Lag 4 | Lag 5 | Lag 6 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| ZL | 3,785 / 39 | 12.438% | 8.619% | 9.526% | 8.574% | 9.961% | 6.618% |
| IT | 11,186 / 43 | 9.371% | 9.000% | 8.298% | 8.963% | 8.616% | 8.529% |

Signed differences are percentage points with
2,000 paired group resamples and all deletions.
Positive departures above .5 points across both
views would violate the primary necessary bound.
The primary practical-equivalence rule also
misses. Signed target mobility is 821 observations in 33 physical groups and
2,558 observations in 43, respectively.

| Projection | Difference | ZL [range] | IT [range] |
| --- | --- | ---: | ---: |
| Width and markers | Lag-three peak | +1.859 [−6.032, +9.675] OPEN | −1.367 [−4.663, +1.546] OPEN |
| Width and markers | Lag four − lag two | −0.045 [−3.721, +4.229] OPEN | −0.037 [−1.740, +1.975] OPEN |
| Width and markers | Even peak | +1.912 [−4.891, +11.681] OPEN | +0.397 [−2.948, +4.365] OPEN |

## Companion evidence

| Projection | Difference | ZL [range] | IT [range] |
| --- | --- | ---: | ---: |
| Typed width | Lag-three peak | +5.878 [−4.910, +16.807] OPEN | −0.672 [−4.275, +3.007] OPEN |
| Typed width | Lag four − lag two | −0.400 [−7.878, +7.991] OPEN | +0.114 [−1.608, +2.137] OPEN |
| Typed width | Even peak | +5.420 [−7.024, +20.943] OPEN | +0.709 [−2.517, +4.617] OPEN |
| Initial q and final y | Lag-three peak | −2.662 [−11.808, +7.892] OPEN | −0.639 [−4.757, +3.186] OPEN |
| Initial q and final y | Lag four − lag two | −5.646 [−10.655, −1.372] NEGATIVE | +0.222 [−3.033, +3.680] OPEN |
| Initial q and final y | Even peak | −6.644 [−15.389, +1.524] OPEN | +2.328 [−2.751, +8.187] OPEN |
| Both widths and markers | Lag-three peak | −0.219 [−3.384, +3.046] OPEN | −2.282 [−4.524, −0.316] NEGATIVE |
| Both widths and markers | Lag four − lag two | +0.078 [−2.795, +3.106] OPEN | −0.599 [−1.850, +0.775] OPEN |
| Both widths and markers | Even peak | +0.608 [−4.192, +6.300] OPEN | −0.424 [−2.645, +1.947] OPEN |
| Exact typed spelling | Lag-three peak | +1.708 [−0.032, +4.071] OPEN | −0.367 [−1.120, +0.382] OPEN |
| Exact typed spelling | Lag four − lag two | UNASSESSABLE (72 changes) | −0.526 [−1.146, +0.045] OPEN |
| Exact typed spelling | Even peak | UNASSESSABLE (99 changes) | −0.612 [−1.486, +0.201] OPEN |

Practical gates leave two ZL exact-word even-lag
panels unassessable. The ZL exact-word peak
has a +1.708-point estimate and an interval
touching negative values. Its IT counterpart
is also open with a negative estimate. No
positive violation qualifies. The strongly
negative ZL marker monotonicity and IT joint
dual-width peak are compatible with their
conditions. They provide no independent proof
of reversible memory.

The theorem covers time-stable emissions and
stationary reversible latent dynamics under a
fixed or exogenous eligible roster. A process
whose state progresses outside this clock can
satisfy or violate these tests. Shape, repeated
spelling and stationarity supply no language,
meaning, physical unit or historical direction.
No certified intermediate breakthrough.

## Verification and closure

Freeze `493994e10e6bb9468ebea696de72be3e6947e7e0`. Producer and auditor
are byte-identical at SHA256 `50588e120e6071f667c43a78cbe204eae3c60b933d2102af5cef2980cc4a5604`.
Exact rational stationary controls include nonuniform
reversible kernels, noisy emissions, and directed
period-three and period-four cycles. An independent
roll and direct-index calculation agree on every
mask in the full-size invented and exact strict
runs. Output-only reconstruction reproduces all
support, group rates, masks and intervals.
Producer 2.259 s and auditor 2.617 s, under 103 MiB,
596,597 decoded result bytes. Both exact strict
E008 phases close. No old result body, raw,
images, protected or outside data entered.

[Protocol](../experiments/E2092_REVERSIBLE_LAG_MOMENT_PROTOCOL.md) |
Closure
