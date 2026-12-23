# E1277 — Short gap context recovers much of the insertion preference

## Plain language

We tested whether the glyphs close to a disputed space can
explain the earlier spelling model's preference for adding
it. The new model learns the two glyphs on each side of every
gap and also learns typical word lengths. It uses the same
word-count probabilities as the length and whole-word models.

The short-context model favored insertion in 37 of 50 cases,
compared with 25 for length alone and 38 for the whole-word
model. Adding the gap context shifted the odds toward insertion
by 1.69 bits on average. The whole-word model added another
0.31 bits on average, with uncertainty in both directions.
The study supports a contribution from short context and
leaves open whether the whole-word model adds a further gain.

The cases were already selected for transcription disagreement.
Eleven choices differ between the short-context and whole-word
models even though their overall insertion counts are similar.
Neither choice is a verified reading of the ink.

## Frozen evidence

Freeze `72bc82e3aa`. Primary `UNRESOLVED`. Diagnostic
`LOCAL_OVER_LENGTH`. Independent `AUDIT_PASS`. All 470 exact
matched lines, 50 single-cut targets and 21 scored groups
matched E1276. Four derived TRAIN frame passes and two archived
numeric passes are closed. Both length models used the same
role weights, count posterior and admissible segment lengths.
The local law used only two grouped glyphs on each side of a cut
and the E1120 smoothing scheme. All candidate masks at each
count were included in the normalization.

| Contrast, bits per dispute | Equal-group mean [95% group range] |
| --- | ---: |
| WORD minus LOCAL insertion odds | +.31260 [−.43796, +.97372] |
| LOCAL minus LENGTH insertion odds | +1.68602 [+.87222, +2.42305] |
| WORD minus LENGTH insertion odds | +1.99862 [+.66614, +2.96815] |
| WORD insert minus omit | +2.28442 [+1.05899, +3.54386] |
| LOCAL insert minus omit | +1.97182 [+.61202, +3.26425] |
| LENGTH insert minus omit | +.28580 [−1.02247, +1.65635] |

The LOCAL increment over LENGTH meets the .25-bit margin and
sign rule. The primary range crosses zero and exceeds the
equivalence bounds. By direction, descriptive LOCAL minus
LENGTH is +1.92943 bits in the nine ZL-extra cases and +1.70897
in the 41 IT-extra cases. WORD minus LOCAL is +.98443 and
+.02473 in those directions. Related TRAIN material, small
directional groups, and the selected nested-disagreement
population limit generalization. No physical space, language,
reading or intermediate breakthrough follows.

Five owned checks and both actual metadata preflights passed.
Producer 2.20 seconds, auditor 2.72. Next consider a distinct
test on agreed recorded masks. Keep count and interior length
inventory fixed while moving one interior cut by exchanging
two adjacent unequal lengths. This would test whether word
information helps recover the recorded choice over the local
gap law when insertion and count cannot drive the result.
See [protocol](../experiments/E1277_LOCAL_GAP_CUT_ODDS_PROTOCOL.md)
and closure.
