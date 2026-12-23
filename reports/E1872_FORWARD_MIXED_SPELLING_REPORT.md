# E1872 - The mixed forecast improves joint width and spelling prediction

## In plain language

The earlier mixed model forecast unfamiliar endings when it was
given their width. This time it had to predict the width and the
spelling together. We compared three models that all choose widths
the same way. One used complete words, one used fragments, and
one used both. A fourth model learned typical ending widths
separately, while still predicting the complete ending.

The mixed model beat plain spelling and both single-source models
in both transcriptions. It still trailed the model that learns
widths separately. The generated endings were too long in ZL
and had too few possible whole-word splits in both. The IT model
also produced too few unfamiliar endings under the agreed screen.
Next test whether the joint forecast gain carries to the exact
previously used EVA pages under the standing scope.

## Frozen evidence

**FORWARD_MIX_FORECAST_ONLY**. Both views pass support. Scores use
equal physical-group means and 2,000 group draws. None of these
forecasts receives the actual width. COND learns a separate
width prior and predicts spelling conditional on the latent
width selected under that prior.

| Novel-final contrast | ZL bits per ending [range] | IT bits per ending [range] |
|---|---:|---:|
| MIX minus BASE | +1.53236 [.93948,2.15772] | +1.65608 [1.20172,2.17560] |
| MIX minus WHOLE | +.71591 [.22584,1.31672] | +.43491 [.24137,.66057] |
| MIX minus EDGE | +.32761 [.09322,.59101] | +.45008 [.26445,.65762] |
| MIX minus COND | -.40571 [-.64082,-.19982] | -.22084 [-.33952,-.10865] |

All required deletions pass for the three forecast wins. The
three forward laws choose .125 at every fold, and COND .25.
MIX and both forward rivals have identical width probabilities
at every held target. Width-only MIX minus COND is -.01833
[-.04463,.01003] and -.00122 [-.02849,.03169], passing
noninferiority at that endpoint. Complete novel-final score
does not pass it. All-final gains over BASE are +.53183 and
+.49960. The score decomposition was checked exactly to tolerance.

| Witness | Diagnostic | Observed | MIX median | Pass |
|---|---|---:|---:|---|
| ZL | Mean width | 4.74470 | 5.00416 | no |
| IT | Mean width | 4.72482 | 4.89923 | yes |
| ZL | Width at least eight | .07488 | .10884 | no |
| IT | Width at least eight | .09048 | .10025 | yes |
| ZL | Novel final | .38458 | .34104 | yes |
| IT | Novel final | .31138 | .27089 | no |
| ZL | Complete split among novel finals | .48653 | .36166 | no |
| IT | Complete split among novel finals | .59705 | .47794 | no |

Both short-tail checks pass. IT novelty is outside the simulated
extreme range despite a median distance below .05. Both split
rates miss by more than .05. Predicting final widths and spelling
together is a stronger forecast task. The joint generation result
still leaves critical structure unexplained.

## Audit and scope

Independent AUDIT_PASS, maximum difference 3.55e-15. Producer
23.8 seconds and auditor 22.9. Both exact E008 derived TRAIN
passes closed. No protected, raw, historical, images or outside
access. Roles were supplied. No original cuts or meanings are
established. [Protocol](../experiments/E1872_FORWARD_MIXED_SPELLING_PROTOCOL.md)
and closure.
