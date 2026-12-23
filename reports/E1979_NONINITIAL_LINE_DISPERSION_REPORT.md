_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1979 - Noninitial line totals are less dispersed than matched width stocks predict

## In plain language

We asked whether line lengths reflect how words of different
lengths are combined. We removed each first word and compared
equally worded lines on the same page. The reference redistributes
the observed lengths within interior or final slots, keeping
the number of words and each role's stock fixed. The actual totals
were more alike than the reference in both transcriptions.
Longer words may be partly offset by shorter words on the same
line. Physical margins, individual positions and other processes
could produce the pattern. Next check whether the effect persists
inside the line after separating the last word and matching every
original position.

## Frozen evidence

**LOWER_DISPERSION**, exact audit. Positive-expectation strata
cover 489 ZL and 1,357 IT lines. There are 193 and 218 singleton
strata, which remain in the ledger. The full admitted inventory
remains 682/1,575 lines with 5,000/12,676 noninitial slots.

| Witness | Informative lines / groups | Fraction of null dispersion added | Fixed 95% group range | Single-group deletion range | Conditional rank |
| --- | ---: | ---: | ---: | ---: | ---: |
| ZL EVA | 489 / 34 | −.25090 | [−.42159,−.06722] | [−.29939,−.22842] | .022 |
| IT EVA | 1,357 / 40 | −.32920 | [−.44331,−.22084] | [−.35421,−.31229] | .001 |

Each row passes the lower direction with the .10 point and
deletion rule, the fixed group range and the conditional rank.
Among 1,999 draws, 21 ZL and zero IT were at or below the
observed value, with no ties. The archives retain exact
within-stratum variances, group aggregates and randomization hashes.
The inherited `effect.passes` field records the older positive-only
convention. This study's explicit negative flag and rank determine
the registered lower outcome.

## Verification and limitations

Initial freeze dd7f6e151a stopped at a missing import before the
correction are retained. At execution freeze 18b72889f5,
the dispatch check passed and exactly one producer and one
auditor started and consumed the E008 TRAIN payload. Both
archives agree byte for byte. The producer and auditor used
23.29 and 29.34 seconds and about 99 MiB peak. Installed input
shape, source identity, both receipts and every result stratum
were verified without reopening either source pass. No other
manuscript role, external source or image was read.

The stock null matches page, original word count and the last
versus interior roles. It can mix separate interior positions.
Both transcriptions are related recordings of the same text.
Codepoint length is a typed measurement. Selection, layout,
word position and a written production constraint remain
possible influences. This is adaptive TRAIN evidence with no
authenticated physical measurement or decipherment.

[Protocol](../experiments/E1979_NONINITIAL_LINE_DISPERSION_PROTOCOL.md) |
[Pre-access correction](../experiments/E1979_PREACCESS_CORRECTION.md) |
Closure
