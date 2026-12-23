# E1361 — Neighboring line lengths at fixed run inventories

4 November 2026, cycle 58 block 1. UNRESOLVED. Independent audit passed.

## Plain-language account

We asked whether neighboring Voynich lines have more similar lengths than we would expect from the lengths of the other lines in the same run. We kept the actual line lengths in each verified run and calculated how far neighboring lengths would differ if those lines were put in random order. The calculation uses glyphs in the transcription, excluding spaces.

Actual neighbors were closer in length in both transcriptions. ZL's estimated difference was about 0.84 glyphs per link, below the preset one-glyph threshold. IT's was about 2.07 glyphs per link. The joint result is unresolved under the preset rule. ZL and IT contribute very different sets of links, so the next question is whether the gap persists when both use the same verified runs and group weights.

## Frozen results

Differences and 95% group bootstrap ranges use equal weight for each linked physical group. Positive means actual neighbors are closer in length than expected from uniform order.

| Measure | ZL | IT |
|---|---:|---:|
| Admitted lines / groups | 682 / 43 | 1,575 / 45 |
| Verified links / linked groups | 226 / 35 | 1,213 / 43 |
| Order-informative links / groups | 122 / 25 | 1,151 / 42 |
| Actual difference, glyphs per link | 6.213 | 5.614 |
| Exchangeable expectation | 7.055 | 7.681 |
| Expected minus actual | +.842 [.420, 1.432] | +2.067 [1.713, 2.404] |
| Pooled difference | +.903 | +2.517 |

Both support gates passed. Two linked groups in each view showed the opposite direction. All admitted identities and chain inventories are retained, including singleton and two-line runs.

## Verification and limits

In a uniform ordering of labeled lines every unordered pair has the same chance of being adjacent. The expected total over links is therefore twice the sum of all pair distances divided by run size. The producer summed pairs directly and the auditor used sorted prefix sums. Both independently rebuilt the archived chains and checked the expectation against exhaustive labeled permutations, including tied lengths. All 1,439 view-specific links were preserved. The protocol and four numeric archive passes are frozen and closed under `60b4e1b541`.

The comparison holds each run's inventory fixed. An ordering effect could come from gradual page-layout changes or other local dependence. Glyph counts do not measure ink width, the related transcriptions have different coverage, and the distance is invariant to reading direction. This is an adaptive TRAIN result below the intermediate-breakthrough standard.
