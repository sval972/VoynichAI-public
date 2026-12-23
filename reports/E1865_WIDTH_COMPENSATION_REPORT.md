# E1865 - Final widths tend to compensate without a reliable held forecast

## In plain language

We paired lines from the same page with the same number of recorded
words. The question was whether the shorter final word tends to go with
the longer remainder. That assignment makes the two lines more similar
in total written sign count. We asked the same question at the
penultimate word, on exactly the same pairs. Both transcriptions and
two ways to count signs were kept separate.

The last word compensated more than half the time in all four views.
But forecasts learned on other manuscript groups did not reliably
outperform chance by the agreed margin. The study also did not find
a reliable advantage for the last word over the penultimate word.
This is evidence of a tendency in the matched sample, with limited
predictive support. It does not show that a writer used a fixed
physical margin. Next test a separate width mechanism based on
the lengths of the individual pieces being joined.

## Frozen evidence

**WIDTH_COMPENSATION_OPEN**. ZL kept 254 jointly informative pairs
on 41 pages in 24 physical groups. IT kept 1,486 on 62 pages in
33 groups. The common masks excluded 492 ZL and 2,686 IT pairs
with ties in at least one role or representation. Pairs are averaged
first within page and then within group. Resampling uses groups.

| View | Final minus half [range] | Penultimate minus half [range] | Final minus penultimate [range] | Held final gain over chance [bits] |
|---|---:|---:|---:|---:|
| ZL EVA | +.17544 [.05779,.28064] | +.12218 [-.00712,.24490] | +.05325 [-.02028,.15515] | +.06846 [-.02572,.15919] |
| ZL STA1 | +.13116 [.02623,.23212] | +.12055 [.00905,.23071] | +.01061 [-.06822,.09162] | +.03356 [-.03759,.10003] |
| IT EVA | +.13602 [.05138,.21518] | +.05159 [-.03029,.12986] | +.08444 [.02187,.14044] | +.03429 [-.02882,.09044] |
| IT STA1 | +.08250 [.00397,.16365] | +.04502 [-.04185,.13767] | +.03748 [-.02263,.09274] | +.00234 [-.03512,.03735] |

The final fraction clears its threshold in all four views, including
each group deletion. All four held-score intervals cross zero and IT
STA1 also misses the point threshold. Penultimate forecasts fail the
joint rule. Separate role forecasts do not reliably beat a common
probability. Direction alone does not meet the registered decision.
The common no-tie mask defines the population for this inference.

## Audit and closure

The independent audit used direct squared differences and matched
the compressed result byte for byte. Producer 1.61 seconds and
auditor 1.91 seconds. The first invented run used a witness-inclusive
index as a sign-map column offset. Its failure is preserved, and both
invented phases passed after the one-line correction before freeze.
Both exact E008 derived TRAIN passes are closed. No protected, raw,
image, historical or outside access.
[Protocol](../experiments/E1865_WIDTH_COMPENSATION_PROTOCOL.md) and
closure.
