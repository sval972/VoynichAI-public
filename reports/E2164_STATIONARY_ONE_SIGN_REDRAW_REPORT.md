# E2164. One-sign redraw improves on matched exact copying and still misses the joint target

## In plain language

We compared copying the last spelling of a shape
with keeping all but one of its signs and drawing
a new sign from the same spelling law. Both models
gave the same total probability to copying or ending
up one sign away. They differed in how they divided
that probability. Shape here means typed length,
opening q and terminal y.

One-sign redraw predicted the actual spellings better
than spending the entire matched probability on exact
copies. It moved rates closer to the observed one-sign
relatives. It still produced too many exact returns.
The two redraw versions also predicted unfamiliar IT
spellings worse than the original lower-rate recall
model. There is no joint winner.

The result separates problems with spelling inside
a shape from persistence of the shape itself. The next
question is whether a page keeps stable shape preferences
while also favoring the shape of its latest word. Those
actions predict different shape rates at longer distances.

## Frozen complete forecasts

**OPEN_OR_MIXED**. The exact group-specific word
marginals, q/y and width masses, original roles and
three/one/one fit, calibration and held rotations are
shared. The combined arm allocates the common active
weight between exact copying and normalized one-site
redraw. All target shapes and memberships are unknown to
the complete forecasts. The primary MULTIVISIT roster
selects actual cases with at least two earlier visits to
their shape. Those visits are used only to filter the
already formed complete scores.

One fitted union weight touches t in ZL. Exact copy
weight is zero in two of five ZL allocation fits and
three of five IT fits. Both are valid frozen boundary
decisions. All geometry and rate supports pass. Latest-
donor and older-event rosters reproduce E2163.

Equal physical-group bits per complete word. Paired 2,000
group ranges, .02 margin and all deletion checks.

| View and roster | Targets / groups | Redraw − index | Redraw − exact | Redraw − shape | Combined − index | Combined − exact | Combined − shape | Combined − redraw |
| --- | ---: | --- | --- | --- | --- | --- | --- | --- |
| ZL FULL | 5,000 / 43 | 0.00128 [-0.01713, 0.02001] OPEN | 0.03606 [0.02138, 0.05202] POSITIVE | 0.03699 [0.00544, 0.06900] POSITIVE | -0.00563 [-0.02248, 0.01082] OPEN | 0.02915 [0.01670, 0.04248] POSITIVE | 0.03007 [-0.00195, 0.06313] OPEN | -0.00692 [-0.01356, -0.00187] EQUIVALENT |
| ZL UNFAMILIAR | 1,452 / 43 | 0.00874 [-0.04041, 0.06170] OPEN | 0.06853 [0.02747, 0.12612] POSITIVE | -0.00333 [-0.06745, 0.06437] OPEN | -0.00043 [-0.04665, 0.05646] OPEN | 0.05936 [0.01964, 0.11733] POSITIVE | -0.01250 [-0.07951, 0.05706] OPEN | -0.00917 [-0.01787, -0.00246] EQUIVALENT |
| ZL MULTIVISIT | 2,172 / 37 | 0.03713 [-0.02754, 0.09717] OPEN | 0.09967 [0.05028, 0.15197] POSITIVE | 0.09544 [-0.06772, 0.31244] OPEN | 0.01030 [-0.04488, 0.06629] OPEN | 0.07285 [0.02935, 0.11754] POSITIVE | 0.06861 [-0.08324, 0.26630] OPEN | -0.02683 [-0.04935, -0.00916] OPEN |
| IT FULL | 12,676 / 45 | -0.01820 [-0.04025, 0.00312] OPEN | 0.05742 [0.04444, 0.07132] POSITIVE | -0.00834 [-0.03698, 0.02344] OPEN | -0.01920 [-0.04208, 0.00239] OPEN | 0.05643 [0.04342, 0.07038] POSITIVE | -0.00933 [-0.03917, 0.02191] OPEN | -0.00099 [-0.00152, -0.00054] EQUIVALENT |
| IT UNFAMILIAR | 2,877 / 45 | -0.08762 [-0.13559, -0.04235] NEGATIVE | 0.05178 [0.03170, 0.07428] POSITIVE | -0.13770 [-0.19229, -0.08384] NEGATIVE | -0.08870 [-0.13739, -0.04445] NEGATIVE | 0.05070 [0.03121, 0.07645] POSITIVE | -0.13878 [-0.19677, -0.08654] NEGATIVE | -0.00108 [-0.00178, -0.00048] EQUIVALENT |
| IT MULTIVISIT | 7,960 / 43 | 0.01013 [-0.04650, 0.07618] OPEN | 0.12177 [0.07404, 0.18835] POSITIVE | 0.01757 [-0.05872, 0.10391] OPEN | 0.00834 [-0.04891, 0.07758] OPEN | 0.11998 [0.07162, 0.18261] POSITIVE | 0.01578 [-0.06049, 0.09587] OPEN | -0.00179 [-0.00305, -0.00083] EQUIVALENT |

## Absolute conditioned rates

Actual percentages and observed-minus-forecast percentage points.
The diagnostic supplies the actual shape, its own causal history
and, for KNOWN, the original eligible known-neighbor anchor.

| View and event | Targets / groups | Hits | Actual % | SHAPE | INDEX | EXACT | REDRAW | COMBINED |
| --- | ---: | ---: | ---: | --- | --- | --- | --- | --- |
| ZL RECENT | 2,172 / 37 | 318 | 13.254 | 6.382 [1.800, 11.248] POSITIVE | -3.483 [-7.687, 1.198] OPEN | -12.689 [-17.434, -8.256] NEGATIVE | -6.472 [-10.459, -2.024] NEGATIVE | -7.792 [-11.772, -3.411] NEGATIVE |
| ZL KNOWN | 1,671 / 35 | 366 | 20.538 | 6.554 [1.532, 12.252] POSITIVE | 8.022 [2.891, 14.220] POSITIVE | 9.523 [4.450, 15.748] POSITIVE | 5.210 [-0.055, 10.983] OPEN | 6.197 [1.137, 12.150] POSITIVE |
| ZL ANY | 2,172 / 37 | 410 | 18.656 | 6.439 [1.478, 11.684] POSITIVE | 7.768 [3.036, 12.873] POSITIVE | 9.220 [4.721, 14.539] POSITIVE | 3.003 [-2.027, 8.707] OPEN | 4.323 [-0.799, 9.688] OPEN |
| ZL UNFAMILIAR_VARIANT | 2,172 / 37 | 27 | 0.995 | 0.293 [-0.290, 0.961] EQUIVALENT | 0.367 [-0.206, 1.068] EQUIVALENT | 0.432 [-0.143, 1.164] EQUIVALENT | -1.540 [-2.407, -0.668] OPEN | -1.055 [-1.990, -0.182] EQUIVALENT |
| ZL OLDER_NOT_LAST | 1,385 / 29 | 129 | 8.472 | 3.863 [0.039, 9.021] OPEN | 4.336 [0.489, 9.297] OPEN | 4.708 [0.922, 9.404] POSITIVE | 4.388 [0.617, 9.580] OPEN | 4.454 [0.702, 9.292] OPEN |
| IT RECENT | 7,960 / 43 | 1,103 | 13.043 | 6.443 [4.013, 9.514] POSITIVE | -1.955 [-4.462, 0.825] OPEN | -13.815 [-17.081, -10.349] NEGATIVE | -7.247 [-10.129, -4.486] NEGATIVE | -7.466 [-10.153, -4.558] NEGATIVE |
| IT KNOWN | 6,449 / 43 | 1,223 | 16.302 | 2.681 [-0.179, 5.582] OPEN | 3.959 [1.190, 6.615] POSITIVE | 5.869 [3.147, 8.638] POSITIVE | 0.869 [-1.759, 3.543] OPEN | 1.030 [-1.786, 3.457] OPEN |
| IT ANY | 7,960 / 43 | 1,349 | 15.673 | 3.936 [1.427, 6.470] POSITIVE | 5.034 [2.475, 7.418] POSITIVE | 6.740 [4.118, 9.260] POSITIVE | 0.171 [-2.193, 2.693] OPEN | 0.390 [-2.172, 2.840] OPEN |
| IT UNFAMILIAR_VARIANT | 7,960 / 43 | 74 | 1.349 | 0.886 [0.277, 1.572] EQUIVALENT | 0.933 [0.364, 1.610] EQUIVALENT | 1.003 [0.425, 1.685] EQUIVALENT | -0.882 [-1.552, -0.119] EQUIVALENT | -0.812 [-1.490, -0.040] EQUIVALENT |
| IT OLDER_NOT_LAST | 5,923 / 42 | 519 | 9.503 | 4.897 [1.674, 8.545] POSITIVE | 5.320 [2.293, 9.048] POSITIVE | 5.937 [2.868, 9.474] POSITIVE | 5.505 [2.321, 9.281] POSITIVE | 5.521 [2.428, 9.382] POSITIVE |

All exact-or-variant matched laws overpredict exact
returns in the two views. Redraw brings all-variant
rates closer, but the shortfalls or equivalence remain
open. The unfamiliar-variant event is uncommon and is
a different measure from the proper unfamiliar word score.
All arms underpredict the older distinct anchor in IT.
The original shape recurrence deficit is shared and
unresolved. Fixed-fit ranges omit refitting and selection
uncertainty, and witnesses share the adaptive TRAIN source.
No certified intermediate breakthrough or reading follows.

## Verification and closure

Freeze `8c8bd90a3246ada9a0b347764f6534c9b0773475`. Producer
SHA256 `b767bdc18f2d367673c1ea6ec71f05b793eb4cb5fd21a4a15998e774337fe811`.
Maximum independent numeric discrepancy
1.8190e-12.
Both held group receipts, equal union probabilities,
shape normalization and event summaries pass. Producer
35.177 s and auditor 32.666 s, below 171 MiB.
Decoded result 420,478 bytes.
The initial isolated test word and missing summarizer
are preserved, as are both output archives from an
invented audit with cancellation for very low probabilities.
The final calculation evaluates the same model without
that cancellation. Both exact strict TRAIN passes are
consumed and closed. No protected, raw, image, external
or historical passes.

[Protocol](../experiments/E2164_STATIONARY_ONE_SIGN_REDRAW_PROTOCOL.md) |
Closure
