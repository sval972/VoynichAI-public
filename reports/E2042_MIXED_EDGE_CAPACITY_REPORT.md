# E2042 — Edge templates have room for the total edge rate

## In plain language

We tested whether words on separate lines could share a
beginning or an ending often enough to make the observed
number of edge replacements. We allowed each page part
its own mix of rules and increased sharing as far as the
original spelling probabilities permit. The calculation
leaves room for the observed edge count in both transcriptions
and both ways of counting units. The independent calculation reached its time limit, so this is a producer-only result.
The next comparison asks whether the same mechanism can reach
that rate without predicting too many exact repeats.

## Frozen observations

The producer returns **OPEN** for exclusion by the scalar rate.
All coverage gates pass, with 30,633 opportunities across 30
groups in ZL and 220,169 across 42 groups in IT. Rates per thousand
original opportunities weight physical groups equally.

| Witness and units | Edge pairs | Independent rate | Observed rate | Maximum mixture rate | Observed minus maximum [95% range] |
|---|---:|---:|---:|---:|---:|
| ZL typed | 614 | 13.40 | 26.67 | 56.27 | -29.60 [-40.53, -17.36] |
| ZL canonical | 864 | 19.57 | 36.28 | 73.54 | -37.26 [-48.88, -24.79] |
| IT typed | 4,144 | 13.86 | 29.38 | 52.33 | -22.95 [-29.96, -12.67] |
| IT canonical | 5,644 | 20.38 | 43.15 | 68.39 | -25.25 [-34.83, -11.57] |

The maxima retain both the positive site term and the opposing
site term for each template. Each held part can choose its own
legal rule and activity. The largest local mixed rate for a
single linear count equals the largest achievable component
rate. The independent reference lies below observation in all
four panels, and the allowed maximum lies above it. This shows
enough rate capacity for the full-sample aggregate. Separate
first- and last-site maxima also exceed their individual
observations and do not give a simultaneous fit. The result
leaves the full spelling law and historical process open.

## Verification and limits

Freeze `9b31e27b142eea9d085a02b9663feeafa8772185`. The producer archive has SHA256
`09175e8f16ef7d9b2e1d3b51587df4947fef3d6bc471166485260d32b5c4044e`. Output-only checks reconstruct geometry, opposite-site
bounds, conservative arithmetic, all deletions, and seeded ranges.
Production used 369.61 s and 138.18 MiB.
The original audit reached the 960-second cap at 960.39 s
and used 134.51 MiB. It checkpointed
43 ZL and 32 IT groups as processed.
Its progress messages agree with the corresponding producer prefix.
It did not deliver completed audited rate estimates. The original
partial and failure receipt remain, with no retry.
Both exact E008 strict TRAIN passes consumed and closed.
No prior result body, raw transcription, image, protected data
or outside source entered.

This is a conditional result on adaptive TRAIN. It supplies no
language, physical writing operation or independently confirmed
intermediate breakthrough. The next study compares the combined
edge and exact recurrence constraint with a specified disjoint-pair
law at the same complete word marginals.

[Protocol](../experiments/E2042_MIXED_EDGE_CAPACITY_PROTOCOL.md) |
Closure
