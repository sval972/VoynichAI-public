# Excluding repeated word frames did not reduce the observed wrapped advantage

4 November 2026. Cycle 73 block 1. E1436 frozen at `673acc3895`.
UNRESOLVED, AUDIT_PASS.

## Plain-language account

Wrapped gallows had more predictable neighbors than a model learned
from standalone benches and gallows, even after matching their
position and word length. We tested whether repeated word frames
could account for that advantage. To define a frame we hid the
gallows and the neighbor being predicted, then compared the
remaining characters. The two forecasts in the new test used
equally many training examples. One allowed examples with the
same frame and the other excluded them.

The wrapped model still beat the component forecast after the
exclusion in both transcriptions. Its lead was larger in the point
estimates. However, the comparison before exclusion was too
uncertain in ZL to pass the registered rule. The result is therefore
unresolved for the paired attribution question. A next test can
ask whether the remaining context cue carries across different
gallows letters or is tied to each letter.

## Observations

Equal-group bits per retained side opportunity with paired 95%
resampling intervals.

| Contrast | ZL | IT |
|---|---:|---:|
| Unrestricted wrapped minus composition | .175 [−.077, .431] | .264 [.087, .452] |
| Excluded wrapped minus composition | .297 [.101, .497] | .404 [.238, .573] |
| Excluded wrapped minus background | .388 [.241, .526] | .318 [.097, .505] |
| Unrestricted gap minus excluded gap | −.121 [−.254, .004] | −.140 [−.248, −.038] |

| Witness | Left retained (groups) | Right retained (groups) | Retained sides using a same-frame wrapped donor before exclusion (groups) |
|---|---:|---:|---:|
| ZL | 69 / 218 (25) | 161 / 294 (31) | 173 (27) |
| IT | 204 / 488 (30) | 438 / 681 (39) | 529 (37) |

All support gates passed. In the unrestricted matched samples,
ZL used 93 bench, 291 plain gallows and 585 wrapped donor slots
with the same frame, summed over targets. IT used 783, 1,591
and 3,812. The excluded arm replaced every such slot. These are
reusable donor slots rather than counts of distinct manuscript
locations. All 1,681 E1435 target identities and exact-shape pool
sizes agreed in both phases. Six exact derived TRAIN passes closed.

## Inference and next decision

The registered exclusion contrast fails to show the predicted
reduction from removing recurrent frames. The positive exclusion
scores describe a form-specific cue on common support, even when
the three form-specific pools omit the target frame. The ZL
unrestricted interval crosses zero, so the study earns neither
substantive label. The shared background can still reflect
repetition. Related frames and spelling conventions remain
possible explanations. This falls below the intermediate
breakthrough standard and provides no reading or physical
segmentation.

Close the exact exclusion test. Next screen transfer of the
wrapped-to-plain context adjustment across gallows identities.
An identity-general adjustment predicts transfer to a different
gallows letter after conditioning on its plain context. A
letter-specific context model predicts an advantage for matching
the letter. Verify that fair donor support is feasible before
claiming the distinction.
