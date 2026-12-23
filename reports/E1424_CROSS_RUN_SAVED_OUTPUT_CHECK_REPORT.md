# E1424 — Saved cross-run scores reproduce in independent arithmetic

4 November 2026. Cycle 70 block 4. Freeze `0305e0ab38`.
SAVED_ARITHMETIC_PASS. The E1423 audit remains failed.

## Plain-language account

The previous experiment suggested that separate runs on a folio
side share a tendency in their `q) counts. Its audit stopped at
a mismatch between two ways of storing a pair of numbers. We
checked the saved output separately, using 60-digit decimal
arithmetic and a new implementation of the group resampling.
We did not reopen the inputs from the failed audit.

The check reproduced every side score, both uncertainty ranges
and the producer's decision. This verifies the arithmetic from
the saved line factors and run partition. It does not verify
that the producer extracted those factors and runs correctly
from its inputs. The result therefore remains narrower than a
complete audit and falls short of an intermediate breakthrough.

## Reproduced results

Scores compare one shared side state with separate run states,
in equal-group bits per additional run. The complete individual
run forecasts are identical in both models.

| Witness | Informative sides / groups | Additional runs | Side minus run [range] |
|---|---:|---:|---:|
| ZL | 56 / 32 | 354 | +.020492 [.005781, .035925] |
| IT | 64 / 37 | 260 | +.064824 [.013398, .130148] |

All 2,257 saved lines were used exactly once in their recorded
run partition, with the recorded group and side. The check
reconstructed every conditional run pair, the 146 linked-side
scores, the 1,439 verified-link count, the support gates, and
the original group intervals. Numerical agreement was within
the registered tolerance. One sealed saved-output pass is closed.

## Next decision

Currier A/B can influence the overall rate of `q` openings.
The next comparison can ask whether supplying the annotation
to the common forecast weakens the shared-side gain. Match the
annotated line populations and reconstruct count factors and run
identities from separately audited inputs. This would test
whether the gain mainly reflects the cohort mix rather than
another stable property of folio sides.
