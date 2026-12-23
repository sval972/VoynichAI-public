# E2103 — Relative repeat enrichment persists but its change across lags stays open

## In plain language

We asked whether the repeat preference found in strict
training fades quickly. For each earlier word we kept
the same starting odds for exact repeats and one-sign
variants. We then looked at the first and third later
word in the same page and role. A stable page preference
gives the same effect at both distances. A transient
retention rule can make the effect stronger close to
the earlier word.

Exact repeats gain more than variants at the third
later position under both reference spelling models
and both transcriptions. The first-to-third change
is uncertain in all four comparisons. The timing
test leaves both proposed mechanisms possible.
Next ask whether the variants that were absent from
fitting can be explained by the ordinary spelling
model after their width and edge markers are fixed.

## Frozen strict TRAIN result

**OPEN**. Compare the same fitting-known anchor at
both lags, using precisely the same finite known
one-sign variant set and the same fitted ratio.
The primary difference rejects neither the unchanged
stable page prediction nor the nonnegative change
of the tested transient fixed-partition class.
Both original witnesses and both E2090 baseline
spelling models remain separate.

Effects are residuals per 1,000 eligible anchors,
with equal physical-group weights, 2,000 paired
resamples and the .002 deletion and point margin.
A negative level means exact repeats gain more
than variants. A positive change means that relative
repeat advantage weakens at lag three.

| Witness and estimate | Typed context | Grouped context |
| --- | ---: | ---: |
| ZL Lag 3 − lag 1 | +1.324 [−14.736, +17.205] OPEN | −0.121 [−14.922, +14.926] OPEN |
| ZL Lag 1 | −8.359 [−22.843, +3.795] OPEN | −6.946 [−20.291, +5.554] OPEN |
| ZL Lag 3 | −7.034 [−12.789, −2.073] NEGATIVE | −7.066 [−12.921, −1.850] NEGATIVE |
| IT Lag 3 − lag 1 | +1.802 [−2.990, +6.335] OPEN | +1.773 [−3.108, +6.246] OPEN |
| IT Lag 1 | −5.927 [−9.510, −2.453] NEGATIVE | −5.625 [−9.054, −2.089] NEGATIVE |
| IT Lag 3 | −4.125 [−6.481, −1.806] NEGATIVE | −3.852 [−6.168, −1.477] NEGATIVE |

The primary support and both companions pass,
with 3,170/9,392 shared anchors in 41/43 groups.
There are 4,310/11,868 original same-role windows
before masking. Unfamiliar anchors account for
1,092/2,369 exclusions and anchors with no fitting
variant for 48/107. Difference rows pool event
counts from both targets per anchor.

| Witness and scope | Anchors | Groups | Repeats | Variants | Event groups |
| --- | ---: | ---: | ---: | ---: | ---: |
| ZL Lag 3 − lag 1 | 3170 | 41 | 111 | 112 | 32 |
| ZL Lag 1 | 3170 | 41 | 56 | 50 | 28 |
| ZL Lag 3 | 3170 | 41 | 55 | 62 | 25 |
| IT Lag 3 − lag 1 | 9392 | 43 | 271 | 268 | 41 |
| IT Lag 1 | 9392 | 43 | 142 | 144 | 39 |
| IT Lag 3 | 9392 | 43 | 129 | 124 | 33 |

The companion result at lag three supports relative
exact-repeat enrichment on these original positions.
The ZL lag-one subset differs from E2101's full
roster and remains open. The results do not show
that the effect strengthens with distance. The
primary difference is the direct timing comparison.
None of these observations establishes a complete
production mechanism, language or decipherment.
The old reused evaluation is excluded from training
design and inputs.

## Verification and closure

Freeze `0c97ff07d445ae28a7d58d5953cba503d5cba418`. Producer SHA256
`d65243411a89a06801148af663692325b4afcd2f30e1b67a39282b4efca8f793`. Finite rational controls verify
the exact powers, the stable page conditional law
and a directed opposite case. Independent original
page and role tapes and both full invented paths
pass. The actual numeric-only check reconstructs
all phase receipts, group support and estimates.
Delta 2.665e−15. Producer 17.384 s, auditor 18.003 s,
less than 147 MiB, 159,729 decoded bytes.
Both strict TRAIN passes close. No older result
body, raw, image, external or protected access.

[Protocol](../experiments/E2103_RELATIVE_REUSE_LAG_PROTOCOL.md) |
Closure
