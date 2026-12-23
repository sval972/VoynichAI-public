# E1366 — The boundary count prediction did not clear the generation gate

4 November 2026, cycle 59 block 1. Original audit failed. Producer outcome UNRESOLVED, provisional.

## Plain-language account

Earlier analysis found that the number of words explains much of the shortening at documented breaks. Here we asked whether knowing the break category helps a model predict the number of words on the final and preceding lines in manuscript groups it did not fit. The two models used the same count distributions. One received the category and the other averaged over the two categories.

The producer found a gain in ZL and almost none in IT. The audit computed its separate result but stopped when comparing fold keys. The calculation used numeric keys in memory while JSON stored those keys as text. The audit never completed, and the reported estimates remain provisional. The production estimates also missed the preset gate for proceeding to a generation test.

Keep boundary-conditioned generation parked. The next comparison can ask whether preserving the counts of neighboring glyphs, which retained the excess of exact repeats in E1355, also retains the excess of related words that differ by one edit.

## Provisional producer results

Equal-group means and 95% group bootstrap ranges. Positive favors the model supplied with the break label.

| Quantity | ZL | IT |
|---|---:|---:|
| Pair count gain, bits per pair | +.096237 [.040620, .156522] | +.001287 [−.018746, .018187] |
| Final count gain, bits per line | +.098720 [.042199, .160141] | −.008847 [−.029592, .010298] |
| Model's marked-minus-gap expected count drop, words | +2.796 [+2.667, +2.949] | +1.564 [+1.518, +1.617] |

All 61 ZL and 276 IT matched endpoint pairs remain in the producer artifact. Both support gates passed. The independent audit halted at `views.ZL_EVA.fits` during its comparison with the producer artifact. The freeze `44d36d220f`, two consumed input passes, original failure record and producer result are preserved. The producer digest and receipt agree. No recurrence cohorts were produced.

The supplied category is derived from transcription metadata and may be influenced by line appearance. The fixed count laws and adaptive TRAIN comparison give no historical mechanism or language evidence. No intermediate breakthrough follows.
