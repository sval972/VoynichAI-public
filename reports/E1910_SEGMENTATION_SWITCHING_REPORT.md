# E1910 - Two sharing rules can match the same three manuscript summaries

## In plain language

One spacing model uses the sign before each possible break.
The other uses spelling. Each makes different errors in how
many words are unfamiliar or repeated. We tested two ways of
switching between them, drawing a rule independently for each
line or drawing once for an entire physical group. Both can
match the recorded word counts, unfamiliar words and repeats
at the same setting. The two models make identical predictions
for a single line, and the three summaries do not choose
between them. The line-by-line model gives stronger complete
probabilities at the selected setting. Next choose that
setting using other groups and test whether the probability
gain and the three matches hold together.

## Frozen evidence

**SEGMENTATION_SWITCHING_CAPACITY_CAPACITY**, freeze
`db7a9dabeeb5ff3266051f29c1e081f2eb2cc1c6`. Both models
meet the three point margins and every physical-group deletion
at a probability of .25 for BEFORE and .75 for SPELL. This is
one witness of capacity, selected using the same TRAIN
summary targets. The search terminates upon finding a witness.

| Difference from the recorded values | ZL LINE | IT LINE | ZL GROUP | IT GROUP |
|---|---:|---:|---:|---:|
| Mean words per line | +.137 | +.049 | +.137 | +.049 |
| Unfamiliar words, percentage points | -1.107 | -1.217 | -1.107 | -1.217 |
| Repeats per 1,000 cross-line pairs | -.691 | -.707 | -.510 | -.563 |

Every single-group deletion keeps the recurrence differences
within one repeat per thousand. LINE's largest absolute
deletions are .877 and .778. The two one-line measures
agree exactly at the common weight. Differences in the paired
recurrence numerators and opportunities are retained.

| Complete partition score, bits per recorded word | ZL | IT |
|---|---:|---:|
| LINE | -.72760 | -.73895 |
| GROUP | -.79301 | -.80627 |
| BEFORE | -.81495 | -.89766 |
| SPELL | -1.04044 | -.98295 |

These are proper group-level partition probabilities at the
capacity witness, with each group first normalized by its
total recorded words and then given equal weight. LINE
exceeds GROUP by .06541 and .06733 bits on this description.
The two estimates do not include out-of-group selection of
the weight. This study supplies ordered letter strings, which
limits any claim to the conditional division task. Actual
historical word structure and meanings remain open. The
result falls below the intermediate-breakthrough standard.

## Verification and closure

AUDIT_PASS, maximum difference 6.09e-12. Same-law moments,
original observed counts, geometry and fitting opportunities
reproduce E1908 exactly by group. Verified the marked mixed
products, source journals and output hashes. Producer 65.3
seconds, auditor 74.1, both below 151 MiB. Both exact E008
TRAIN passes closed.
[Protocol](../experiments/E1910_SEGMENTATION_SWITCHING_PROTOCOL.md) |
Closure
