_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1381 — The known-writing comparison remains provisional

4 November 2026, cycle 62 block 1. Original audit failed. Producer outcome NATIVE_SUBSTITUTION_GATE_MISSED.

## Plain-language account


The producer found positive Voynich estimates, but both ranges crossed zero. That missed the preset gate for interpreting the historical comparison. The independent audit then stopped in the historical counter because it expected strings and the reader returns tuples of literal codepoints. The producer output and the failed audit are preserved. The study establishes neither a shared historical pattern nor a contrast.

The next candidate uses Voynich TRAIN alone to ask whether related words cluster on lines even if the exact pair never appeared together on a fitting line. This would distinguish recurrence of familiar pairs from a pattern that extends to new pairings.

## Provisional producer results

Observed minus group-pool expectation per 1,000 matched same-length pairs, with 95% group resampling ranges.

| Reading | Matched pairs | Provisional residual |
|---|---:|---:|
| Voynich ZL | 1,533 | +23.812 [−8.937, 81.346] |
| Voynich IT | 1,550 | +28.110 [−6.879, 89.039] |
| Wormianus facsimile form | 13,771 | −3.766 [−10.794, 4.286] |
| Wormianus diplomatic form | 19,624 | −5.890 [−11.190, .926] |

All 19 common cells pass the producer's support checks. The provisional Voynich-minus-historical contrast is +30.789 [−3.604, 90.004] per 1,000. The historical runs stop at recorded boundaries and differ from Voynich lines. Both readings within each manuscript are related.

## Audit and closure

The historical reader preserves words as tuples of codepoints. The producer's masked-signature method accepts both tuples and strings. The audit called a string-only alphabet operation on those tuples and stopped before historical results could be compared. This case was absent from the source-free fixtures. The exact producer hash, original failure, and eight consumed passes are closed under freeze `d0482144f4`. No replay or additional historical input was used. No language evidence or intermediate breakthrough follows.
