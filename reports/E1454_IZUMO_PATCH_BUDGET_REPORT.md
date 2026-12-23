# The best small patch leaves about one third of first failures

4 November 2026. Cycle 76 block 5. E1454 frozen at `0877011c37`.
SMALL_PATCH_INSUFFICIENT, AUDIT_PASS.

## Plain-language account

The previous study found that covering every first failure in
the published shelf would require hundreds of new tablets. We
asked whether a much smaller patch could address nearly all
failures by targeting the most common ones. We allowed 60
additional tablets, ten percent of the original main stock.
Each tablet could be placed at any eligible compartment and
use any threshold that helped cover a recorded first failure.

Even the best 60-tablet allocation could cover only about
two thirds of those failures in either transcription. It
would take at least 225 additions in ZL or 260 in IT to
cover 90%. Covering the first failure can still leave a
later failure in the same word, so these figures are upper
bounds on how many affected words a small patch could fix.

## Observations

| Witness | Saved first failures | Best coverage with 60 | Minimum for 50% | Minimum for 90% | Minimum for all |
|---|---:|---:|---:|---:|---:|
| ZL | 3,093 | 2,085 (67.41%) | 25 | 225 | 481 |
| IT | 7,477 | 4,866 (65.08%) | 28 | 260 | 722 |

The producer calculated how many failures the best first
and second additions could cover at each address and sign.
Because one threshold can cover every stop or every
continuation demand there, the second tablet never adds
more coverage than the first. The independent audit
calculated the full optimum by considering all costs for
every cell with dynamic programming. Both methods matched
exhaustive owned cases and agreed at every saved budget.
The final point reproduced E1453's exact minimum. The
certificate specifies counts and coverage, with no new
inventory or weights. Two numeric TRAIN passes closed.

## Inference and next decision

The failed paths are not explained solely by a rare tail
that can be ignored under a small additive budget. The
optimum is in-sample and favors the most frequent saved
contradictions. It gives no out-of-sample guarantee or
historical interpretation. The witnesses share one
manuscript, and no intermediate breakthrough is established.

Close the exact repair scope. At review, consider whether
the incompatibility persists where the witnesses record
the same entire grouped word and preceding terminal sign.
Use saved E1452 statuses and exact TRAIN frames, with the
alignment and support rules frozen. Do not treat shared
readings as independent confirmation.
