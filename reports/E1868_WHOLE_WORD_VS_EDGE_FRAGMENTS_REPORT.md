# E1868 - Whole words and edge fragments forecast different unfamiliar endings

## In plain language

An unfamiliar ending can resemble a join of complete familiar
words or a join of beginnings and endings taken from longer
words. We gave both models the same possible cut widths. We
then compared how well they forecast the complete ending.

Both beat plain spelling. The complete-word model forecasts
better where a split into familiar words is possible. The
fragment model forecasts better where there is no such split.
Neither wins overall in both transcriptions. In generation,
the fragment model gets the frequency of unfamiliar endings
right but produces too few endings that split into familiar
words. The complete-word model does better on that split rate.
Next test whether a fixed mixture of the two can get both
patterns without knowing which type of ending it is predicting.

## Frozen evidence

**WHOLE_EDGE_FUSION_OPEN**. Both views meet support. The cut
law has edge support for 256/258 ZL and 492/492 IT novel
final widths. The score uses equal group means and 2,000
group draws, in bits per original ending.

| Contrast | ZL [range] | IT [range] |
|---|---:|---:|
| WHOLE minus BASE, all novel finals | +1.18927 [.66612,1.76165] | +1.40967 [.97452,1.86830] |
| EDGE minus BASE, all novel finals | +1.64742 [.99109,2.46876] | +1.51628 [1.16489,1.89083] |
| EDGE minus WHOLE, all novel finals | +.45815 [-.21949,1.31275] | +.10662 [-.26793,.47356] |
| WHOLE minus EDGE, novel finals with a complete split | +1.09781 [.50043,1.78036] | +1.13205 [.73362,1.58975] |
| EDGE minus WHOLE, novel finals without a complete split | +1.90321 [1.01636,3.12632] | +1.96277 [1.35722,2.61395] |

There are 134/124 novel finals with/without an exact complete
split in ZL and 310/182 in IT. The strata use the observed
spelling only to classify forecasts after fitting. On the
without-split stratum WHOLE can use only its BASE share when
its branch is available but assigns zero to the target.
The EDGE gain over BASE itself is +1.71790 and +1.77012
there, with positive ranges and all deletions. On the
with-split stratum both models improve on BASE.

| Witness | Diagnostic | Observed | WHOLE median | EDGE median |
|---|---|---:|---:|---:|
| ZL | Novel final | .38458 | .34963 | .38805 |
| IT | Novel final | .31138 | .27732 | .31675 |
| ZL | Complete split among novel finals | .48653 | .47591 | .25918 |
| IT | Complete split among novel finals | .59705 | .57396 | .37084 |

WHOLE passes the split screen in both witnesses and the
novelty screen in ZL only. EDGE passes novelty in both
and fails the split screen in both. Both laws retain the
same supplied width and latent cut probabilities. The
recorded sign sequences do not identify historical cuts
or the meanings of the pieces.

## Audit and scope

Independent AUDIT_PASS with maximum difference 1.78e-15.
Producer 19.7 seconds and auditor 18.1. Both exact E008
TRAIN passes closed. No protected, historical, raw, image
or outside data. [Protocol](../experiments/E1868_WHOLE_WORD_VS_EDGE_FRAGMENTS_PROTOCOL.md)
and closure.
