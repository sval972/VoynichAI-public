# E1859 — Independent familiar-word fusion improves held final spelling

## In plain language

Many unfamiliar endings admit possible splits into
familiar words. We asked whether those possibilities
actually improve predictions. Each model had to give
a probability to a whole word before seeing it. All
knew the word length and role. One model added likely
joins of independent familiar words. Another used
only complete sequences seen together in fitting.

The independent model clearly improved predictions
of unfamiliar endings in both readings. It also
generated a realistic unfamiliar-ending rate. It
still produced too few neighboring one-edit pairs and
cross-role repeats. It is a useful predictor at this
scope, with no evidence yet that the manuscript
actually lost spaces. Next test whether the scores
recover spaces deliberately removed from known text.

## Frozen evidence

**COMPLETE_FUSION_FUSE**, joint generation inadequate.
Novel final support is 258 words in 40 ZL groups and
492 in 44 IT groups.

| Witness | FUSE − BASE, novel finals | FUSE − SEQUENCE, novel finals | FUSE − BASE, all finals |
| --- | ---: | ---: | ---: |
| ZL | +1.5803 [+1.0012,+2.1715] | +1.5803 [+1.0242,+2.1652] | +.5752 |
| IT | +2.1113 [+1.3774,+2.9988] | +2.0653 [+1.3738,+2.8709] | +.5894 |

The gains are equal-group bits per whole literal
word at supplied length and role. They pass in all
deletions. FUSE also improves the all-word score
by .1155 and .0854 bits. Its weights are .125 or
.25, chosen on inner folds. SEQUENCE selects zero
throughout ZL, and zero or .0625 in IT. This leaves
component compatibility different from actual sequence
reuse.

| Witness / measure | Observed | BASE median | FUSE median | SEQUENCE median |
| --- | ---: | ---: | ---: | ---: |
| ZL novel finals | .38458 | .28390 | .38006 | .27680 |
| IT novel finals | .31138 | .21382 | .28986 | .23586 |
| ZL adjacent edits | .04470 | .02283 | .02096 | .02255 |
| IT adjacent edits | .04531 | .02289 | .02310 | .02468 |
| ZL cross-role exact | .00536 | .00328 | .00286 | .00375 |
| IT cross-role exact | .00695 | .00399 | .00323 | .00351 |

Only FUSE passes both final novelty calibrations.
It misses adjacent edits and cross-role exact equality
in both witnesses. No law passes the joint panel.
The forecast supplies original layout, roles and literal
word widths. It does not predict those structures,
explain actual word boundaries or establish language.

## Audit and closure

AUDIT_PASS, maximum delta 1.78e-15. All simulated
cohort fingerprints agree. Producer 40.96 seconds,
auditor 36.91, under 164 MB. An invented missing-family
check initially chose an attested pair and was corrected
before freeze. Original retained. Both exact E008 TRAIN
passes closed. No raw, protected, images, historical
or outside source. Freeze
61ae436e593571d9442ac309b145f692fc3c3f83.
[Protocol](../experiments/E1859_COMPLETE_FUSION_FORECAST_PROTOCOL.md)
and closure.
