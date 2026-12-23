# E1863 - Freely joined familiar words predict endings but make them too long

## In plain language

Joining familiar words helped forecast unfamiliar Voynich line endings
when their written widths were given. Here every model had to predict the
width and spelling together. One joining model learned typical ending
widths separately. Another drew two or three familiar words directly
and got its width from the length of their concatenation. A third could
only join word sequences already seen together.

Free joining improved the forecast over plain spelling and the
sequence model in both transcriptions. Learning widths separately gave
a substantially better forecast. Free joining also produced endings
about four tenths of an EVA sign too long on average and too few
unfamiliar endings. A plausible production rule would need to control
which lengths it joins or how it chooses them. The favorable spelling
pattern alone leaves the original boundaries unknown. The next test
asks whether preceding words in the same line explain the candidate
pieces better than a global word stock.

## Frozen evidence

**FUSION_WIDTH_OPEN**. Both witnesses meet support. Scores are bits per
original ending, weighted equally by physical group. Novel-final counts
are 258 across 40 ZL groups and 492 across 44 IT groups.

| Contrast | ZL [group range] | IT [group range] |
|---|---:|---:|
| Forward FUSE minus BASE, novel final | +.64092 [.38567,.91721] | +1.05071 [.66350,1.48154] |
| Forward FUSE minus SEQUENCE, novel final | +.64092 [.39296,.91470] | +1.05071 [.67219,1.46344] |
| Forward minus conditional FUSE, novel final | -.93940 [-1.43075,-.51275] | -1.06064 [-1.63600,-.64596] |
| Forward minus conditional FUSE, all-final width only | -.05689 [-.07352,-.03350] | -.04759 [-.06483,-.02361] |
| Forward minus conditional FUSE, all-final spelling given width | -.31328 [-.63252,-.06600] | -.26102 [-.39036,-.14308] |

Both forward gains over the two fixed rivals pass every deletion.
Forward SEQUENCE selected zero mixture weight in every fold, so its
forecast equals BASE. Forward FUSE chose .0625 throughout, lower than
conditional FUSE at .125 or .25. The all-final width and spelling
terms sum exactly to the complete-score contrast. The loss relative to
conditional FUSE includes weaker spelling even after widths are known,
consistent with the different width-specific mixture weights. The
preset noninferiority criteria fail in both views.

| Witness | Diagnostic | Observed | Conditional FUSE median | Forward FUSE median | Forward pass |
|---|---|---:|---:|---:|---|
| ZL | Mean final width | 4.7447 | 4.8104 | 5.2032 | no |
| IT | Mean final width | 4.7248 | 4.6325 | 5.1339 | no |
| ZL | Final width at least eight | .07488 | .06857 | .11080 | no |
| IT | Final width at least eight | .09048 | .05626 | .11568 | yes |
| ZL | Novel final | .38458 | .37537 | .30783 | no |
| IT | Novel final | .31138 | .26971 | .24421 | no |

Conditional FUSE matches the ZL width and novelty diagnostics here,
and misses their IT simulation screens. E1859 used actual slot widths
for those simulations. All models miss adjacent edits in both views.
The models receive the number and roles of noninitial slots, with no
word or total line widths. The comparison tests free empirical draws
of the tested piece counts. Other length controls remain possible.

## Audit and scope

Independent AUDIT_PASS, maximum difference 3.55e-15. Producer 50.0
seconds and auditor 49.1 seconds. Two exact E008 derived TRAIN passes
closed. No raw, images, protected, historical or outside access.
[Protocol](../experiments/E1863_FUSION_PREDICTS_WIDTH_PROTOCOL.md)
and closure.
