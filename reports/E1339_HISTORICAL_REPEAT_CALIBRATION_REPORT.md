_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._


4 November 2026. Cycle 53 block 4. Freeze `4e7fe3b89e`.
Outcome `HISTORICAL_SHORTFALL_WITHIN_ZERO_MARGIN`. Independent `AUDIT_PASS`.

## Plain-language account

We asked whether a spelling model that predicts too few immediate word
repeats in Voynich also does so in known writing. We used the same model
reading. We compared opportunities with the same word length and similar
predicted chances of repeating the previous word.

Across those opportunities, both Voynich readings had about six to seven
more repeats per hundred pairs than the model predicted. Both Wormianus
readings had about a quarter of a repeat fewer per hundred pairs than
predicted. Their uncertainty ranges stayed inside the preset margin of
one repeat per hundred pairs in either direction. E1338 found that adding
a small word-reuse chance can improve overall spelling prediction in both
manuscripts. This comparison isolates the narrower question of whether
the model miscounts immediate exact repeats.

The historical control is a single edition represented at two levels of
transcription. Its archived sequences stop at punctuation, ambiguous
material and other recorded boundaries and can be shorter than original
lines. Results apply to the admitted sequences and this spelling model.
They establish a difference in this comparison. They establish no
particular copying rule, reading or intermediate breakthrough.

Next, screen whether the difference is concentrated at immediate neighbors
by comparing one-back and two-back matches at the same targets with both
donors of the required length. E1208 found shortfalls at both distances in
Voynich under a different model and left the difference unresolved. A
matched historical comparison would test whether the E1339 contrast extends
to the farther distance, provided both manuscripts have enough comparable
opportunities.

## Frozen results

The residual is observed minus predicted exact repeats per matched
same-length pair. Standardization weights eight common length and probability
cells equally. The ranges are central 95% group-resampling intervals.

| Reading | Matched pairs | Groups or pages | Unmatched same-length pairs | Observed | Predicted | Residual and range |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Voynich ZL | 503 | 41 | 374 | .068875 | .005201 | .063673 [.032502, .099517] |
| Voynich IT | 516 | 41 | 387 | .072685 | .004990 | .067695 [.036781, .105940] |
| Wormianus FAC | 4,468 | 123 | 1,156 | .000334 | .002363 | −.002029 [−.002482, −.001422] |
| Wormianus DIPL | 4,549 | 123 | 697 | .000633 | .003564 | −.002931 [−.003650, −.002106] |

The difference between the two corpus means was .068164 [.039988, .104606],
with readings equally weighted within each corpus. The readings of each
manuscript shared physical-group resamples.

Before matching, Voynich ZL/IT recorded 49/48 repeats in 4,289/4,344 visible
adjacent pairs, of which 877/903 had equal lengths. This reproduces E1334's
observed counts. Wormianus FAC/DIPL recorded 2/3 repeats in 38,191 visible
adjacent pairs each, with 5,624/5,246 of equal length. The E1339 architecture
gives pooled expected counts of 2.526/2.497 and 26.369/18.055, respectively.
E1334's more detailed choice law gives a separate Voynich forecast of about
24 repeats per reading.

## Verification and closure

All 69 source-free checks passed. The independent audit reproduced the
aggregate and matched support, eight-cell standardization and group
resampling. Both packets matched their recorded checksums. Producer and
audit took 6.59 and 4.85 seconds. The two compressed aggregate packets total
948,770 bytes. Four derived TRAIN passes and four historical archive passes
are closed. No raw, protected or newly retrieved sources were used. Weekly
allowance measured 50% used and 50% remaining. The secondary window was
unavailable.
