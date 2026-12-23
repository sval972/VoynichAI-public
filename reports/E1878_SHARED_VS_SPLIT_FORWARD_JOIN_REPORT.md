# E1878 - Shared and source-specific join rules forecast almost equally

## In plain language

The mixed forecast draws some pieces from whole words and some
from the ends of longer words. We tested whether the signs where
those pieces touch should follow the same rule. One version used
within-word sign associations for both sources. Another used
between-word associations for whole words and within-word ones
for fragments. Every version predicted the width and spelling.

Both association rules improved the forecast by a small amount.
Neither reliably beat the other. The generated endings remained
too long and the models still missed parts of the split and novelty
checks. There is no evidence here that whole-word and fragment
branches need different rules at their joins. Next check whether
the separate body-word orientation result survives alternative
recorded readings.

## Frozen evidence

**FORWARD_JOIN_OPEN**. Support passes in both views. Scores are
bits per novel final with equal physical-group weighting and 2,000
group draws. Both association gains over FLAT pass every deletion.

| Contrast | ZL [range] | IT [range] |
|---|---:|---:|
| FLAT minus BASE | +1.77957 [1.11272,2.50471] | +1.80972 [1.30930,2.36629] |
| SHARED minus FLAT | +.04780 [.02556,.07047] | +.03779 [.01442,.05935] |
| SPLIT minus FLAT | +.04710 [.02727,.06878] | +.03635 [.01398,.05712] |
| SPLIT minus SHARED | -.00070 [-.00759,.00593] | -.00144 [-.01161,.00839] |

The width-only contrasts between the three forward laws are
exactly zero at every target. Their common mix rate is .25
in every ZL fold and four IT folds, with .125 in the remaining
IT fold. The fit pools the three forward competitors, so FLAT
uses a different mixture rate from E1872's forward MIX.
The centered factors keep the individual pieces' probabilities
fixed at each proposed cut.

All three forward laws pass novel-final frequency in both views.
All miss mean width and the long-width tail. In IT the observed
whole-cut rate among novel finals is .59705, versus medians .51208,
.51586 and .50113 for FLAT, SHARED and SPLIT. In ZL the observed
rate is .48653 and medians .46480, .43254 and .44960. FLAT and
SPLIT pass that ZL screen. No model passes jointly in both views.
The comparison leaves the origin and meaning of the pieces open.

## Audit and closure

Independent AUDIT_PASS at maximum difference 1.78e-15. Producer
28.7 seconds and auditor 27.4. Both exact E008 TRAIN passes
closed. No raw, historical, protected, image or outside data.
[Protocol](../experiments/E1878_SHARED_VS_SPLIT_FORWARD_JOIN_PROTOCOL.md)
and closure.
