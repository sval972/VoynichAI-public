# E2163. Same-shape page counts and serial recall leave a one-sign shortfall

## In plain language

We compared two ways of using spellings from earlier in
a page. One gives extra weight to the latest spelling
of the same shape. The other gives weight to all earlier
spellings of that shape in proportion to their counts.
A third model resets after shape changes. All three
predict the same probabilities for shape and for adjacent
word pairs before the rest of their history is supplied.

The full forecast comparison after several visits leaves
the choice open. The page-count model predicts unfamiliar
spellings worse than both alternatives in both readings.
On the separate target where the third prior spelling
differs from the latest, the reset and serial models miss
exact repeats of the older word in IT. The page-count model
comes closer on this check. All three give too little
probability to known spellings one sign away from the
latest spelling. This shortfall occurs in both readings.

The next test should compare explicit one-sign changes
with exact reuse, with the marginal word law fixed.
A useful result has to improve the relative allocation
without a new failure for exact returns or unfamiliar words.

## Complete held forecasts

**OPEN_OR_MIXED**. Physical groups for fitting, calibration
and held assessment are disjoint within each rotation.
The original exact and shape calibration is retained.
The fully normalized complete-word forecasts predict
shape rather than receiving the actual one. MULTIVISIT
scores the realized subset with at least two earlier
slots of the actual shape. This assesses already formed
complete probabilities. The two longer-memory models
agree up through the second visit to that shape.

Equal-group bits per complete word, with 2,000 paired
group resamples, the .02 margin and all deletions.

| Witness and cohort | Targets / groups | Page − index | Page − local | Index − local |
| --- | ---: | ---: | ---: | ---: |
| ZL FULL | 5,000 / 43 | -0.01442 [-0.03080, 0.00196] OPEN | 0.00648 [-0.02658, 0.04048] OPEN | 0.02090 [-0.00195, 0.04890] OPEN |
| ZL UNFAMILIAR | 1,452 / 43 | -0.04947 [-0.06900, -0.03201] NEGATIVE | -0.06837 [-0.11005, -0.02253] NEGATIVE | -0.01891 [-0.04553, 0.02140] OPEN |
| ZL MULTIVISIT | 2,172 / 37 | -0.02832 [-0.12664, 0.12174] OPEN | 0.01892 [-0.13681, 0.21247] OPEN | 0.04724 [-0.04740, 0.20895] OPEN |
| IT FULL | 12,676 / 45 | -0.02650 [-0.05164, -0.00377] NEGATIVE | -0.02408 [-0.05921, 0.00896] OPEN | 0.00242 [-0.01088, 0.01675] EQUIVALENT |
| IT UNFAMILIAR | 2,877 / 45 | -0.13131 [-0.18450, -0.08519] NEGATIVE | -0.17666 [-0.23844, -0.11082] NEGATIVE | -0.04535 [-0.06828, -0.01969] NEGATIVE |
| IT MULTIVISIT | 7,960 / 43 | -0.03060 [-0.08671, 0.03008] OPEN | -0.02248 [-0.10230, 0.05891] OPEN | 0.00812 [-0.02411, 0.04846] OPEN |

The ZL first, second, third and subsequent visit counts
are 1,944, 884, 530 and 1,642. IT has 2,992, 1,724,
1,158 and 6,802. LOCAL and INDEX full and unfamiliar
point contrasts reproduce E2161. Every support gate passes.

## Absolute conditioned diagnostics

For the first three panels the actual shape and causal
history are supplied. The last two supply the actual
shape path and only one designated anchor spelling at
the visit lag. The two last panels use the same targets.
Observed rates are group-average percentages. Residuals
are actual minus expected, in percentage points.

| Witness and event | Targets / groups | Hits | Actual % | LOCAL residual | INDEX residual | PAGE residual |
| --- | ---: | ---: | ---: | --- | --- | --- |
| ZL RECENT | 2,172 / 37 | 318 | 13.254 | 3.711 [-0.688, 8.519] OPEN | -3.483 [-7.723, 1.330] OPEN | -2.359 [-6.711, 2.426] OPEN |
| ZL OLDER_NOT_LAST | 1,385 / 29 | 129 | 8.472 | 3.977 [0.063, 9.013] OPEN | 4.336 [0.388, 9.166] OPEN | -3.517 [-7.424, 1.294] OPEN |
| ZL VARIANT | 1,671 / 35 | 366 | 20.538 | 6.902 [1.985, 12.687] POSITIVE | 8.022 [2.784, 14.435] POSITIVE | 7.188 [2.354, 13.117] POSITIVE |
| ZL VISIT1 | 1,642 / 29 | 247 | 9.366 | 0.072 [-3.308, 3.335] OPEN | -7.446 [-10.392, -4.189] NEGATIVE | -7.446 [-10.327, -4.312] NEGATIVE |
| ZL VISIT3 | 1,642 / 29 | 229 | 11.023 | 4.961 [0.957, 9.669] POSITIVE | 4.830 [1.026, 9.862] POSITIVE | -4.781 [-9.083, 0.270] OPEN |
| IT RECENT | 7,960 / 43 | 1,103 | 13.043 | 4.990 [2.409, 7.869] POSITIVE | -1.955 [-4.598, 0.908] OPEN | -1.109 [-3.702, 1.561] OPEN |
| IT OLDER_NOT_LAST | 5,923 / 42 | 519 | 9.503 | 4.962 [1.738, 8.840] POSITIVE | 5.320 [2.022, 8.782] POSITIVE | -1.485 [-4.579, 2.293] OPEN |
| IT VARIANT | 6,449 / 43 | 1,223 | 16.302 | 2.878 [0.054, 5.629] POSITIVE | 3.959 [1.171, 6.708] POSITIVE | 2.930 [0.430, 5.746] POSITIVE |
| IT VISIT1 | 6,802 / 42 | 938 | 13.245 | 5.355 [2.373, 8.672] POSITIVE | -1.331 [-4.682, 2.061] OPEN | -1.331 [-4.558, 2.240] OPEN |
| IT VISIT3 | 6,802 / 42 | 869 | 12.087 | 6.277 [3.480, 9.738] POSITIVE | 6.181 [3.293, 9.492] POSITIVE | -2.061 [-5.095, 1.421] OPEN |

At the first earlier visit INDEX and PAGE have exactly
the same probabilities. At the third, the serial and
reset models predict too few exact repeats in both
readings and PAGE remains open. The ample one-sign
panel gives positive residuals for every law in both
readings. The diagnostic fixes the shape and its actual
earlier occurrences, so resolving the independent
question of shape persistence cannot account for this
conditional shortage. Distinct variants here are finite
and fitting-known. There are no implications for unknown
variants without their own assessment. Layout, word
segmentation and roles are supplied. The two views share
source exposures, and fixed-fit ranges omit refitting
and selection uncertainty. There is no certified
intermediate breakthrough, established language or reading.

## Verification and closure

Freeze `6ec25574aa81cacc51becfaaba11515710b4528a`.
Producer SHA256
`707fe46e61c11760cb0b11c91ac7b8f911c4727dad8f78634930c42d7229b6dd`.
Maximum difference 1.8190e-12. Both exact source journals,
group geometry, and replay of the complete probabilities
and rates agree. Producer 20.976 s and auditor 22.141 s,
below 155 MiB, with 358,500 decoded bytes.
The initial independent verifier used a witness variable
for a temporary loop and failed on the invented output.
The corrected verification and the full original owned
producer and auditor runs pass. Original verifier and
failure are preserved. Both precise native TRAIN passes
are consumed and closed.

[Protocol](../experiments/E2163_PAGE_VERSUS_VISIT_MEMORY_PROTOCOL.md) |
Closure
