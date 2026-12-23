# E1278 — Word scores improve modestly when one interior cut moves

## Plain language

We tested lines where both transcriptions agree on the spelling
and spaces. For each eligible interior space, we made a second
version by exchanging the lengths of the two adjacent words.
This moved just that space. The glyph string, word count, first
and last words, and set of word lengths all stayed fixed.

Both the short-gap and whole-word models chose the agreed cut
in nearly 99% of the comparisons. The whole-word model gave the
agreed cut a slightly better probability score on average. It
selected the agreed option 1,627 times, compared with 1,625
for the short-gap model. The score difference meets the frozen
criterion, while the choice counts show little separation.
The alternative cuts were constructed for this test. Success
here does not tell us how often either model can resolve real
spacing disagreements.

## Frozen evidence

Freeze `118910f775`. `WORD_RELOCATION_GAIN`, independent
`AUDIT_PASS`. Of 418 agreed lines, 383 supplied 1,646 differing
interior pairs across 41 physical groups. Another 409 pairs had
equal lengths and therefore no alternative. Each fitting fold
used 291–361 agreed lines outside its target fold. Pair scores
were averaged within each line, then within physical groups.

| Comparison | Equal-group gain [95% group range], bits |
| --- | ---: |
| WORD minus LOCAL | +.03151 [+.01129, +.05296] |
| LOCAL minus equal choice | +.91414 [+.88563, +.93841] |
| WORD minus equal choice | +.94565 [+.91706, +.96703] |

WORD minus LOCAL clears the .02-bit and sign rule. Nine
groups favor LOCAL. The line-pooled gain is +.02197 bits.
Both laws choose the agreed cut in 1,617 pairs. WORD alone
chooses it in ten and LOCAL alone in eight. Both prefer the
moved cut in nine. LOCAL ties in two where WORD chooses the
moved cut. These decision totals are descriptive pair counts.

The evidence supports a small advantage for this fixed
whole-word probability score over the short-gap score on
constructed alternatives to consensus annotations. A different
spread of model confidence could contribute to the difference.
The next test will fit each model's confidence scale on
predictions from inner folds that exclude the scored outer
fold. It will keep the two-way choice rule symmetric and
preserve the original recorded and alternative masks. No
physical space, reading, language or intermediate breakthrough
is certified.

Four owned checks and both actual metadata preflights passed.
Four derived TRAIN frame passes closed. Producer 2.77 seconds,
auditor 3.60 seconds. See
[protocol](../experiments/E1278_MATCHED_CUT_RELOCATION_PROTOCOL.md)
and closure.
