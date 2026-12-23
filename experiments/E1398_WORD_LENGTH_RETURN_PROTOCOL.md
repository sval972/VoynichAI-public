# E1398 — Does a word length return more often than pair counts predict?

Cycle 65 block 3. Freeze before new reads of the E1397 numeric archives.

## Decision

E1397 found only small differences in neighboring lengths at fixed inventories.
A rule that compensates for a length change over the following word could
still favor patterns such as 4, 6, 4. A stationary first-order length process
gives equal probability to orders with the same initial length and exact
directed transition counts. Select an exact comparison on that class. E1361
and E1397 supplied length inventories. E1355 supplied glyph and space counts
for a spelling and recurrence endpoint. Neither tested a second-step return
at fixed word-length transition counts. Park other lags and length metrics.

## Frozen comparison

Use the literal and grouped length ledgers of E1397. Preserve all exclusions
and line identities. Omit the first, second and last words, as E1397 did. Use
the resulting whole interior sequence, without splitting it into halves.
Fix its first and last lengths and exact multiset of directed adjacent length
pairs. Enumerate every distinct compatible sequence with equal weight. This
keeps the word-length multiset and the full first-order path likelihood fixed
for any stationary transition matrix. The statistic is the count of triples
with equal outer lengths and a different middle length. Compare the observed
count to the exact uniform mean. Constant classes supply support information
only. No line crossing, new segmentation or fitted parameters.

Before enumeration cap both the outgoing and incoming products of multiset
queue sizes at 4,096. These are bounds on the number of distinct sequences.
Retain over-cap lines separately. Require 24 lines with a varying statistic,
ten physical groups and 100 triple opportunities per witness. Apply each
representation's joint two-witness support gate separately. A failed gate
produces support only for that representation. Score equal-group mean excess
per 1,000 triples on the varying lines, with 2,000 paired group resamples,
seeds 1398000/1 literal and 1398002/3 grouped. RETURN_EXCESS requires both
means >5 and both lower endpoints >0. Mirror for deficit. SMALL_RESIDUAL
requires both ranges within [-5,5]. Otherwise unresolved. Literal is primary.
The inference concerns this conditional return statistic and selected classes.
Finer position effects can also produce nonexchangeability.

## Verification and scope

One pass on the corresponding sealed E1397 numeric archive per phase, two
total. Reuse E1255's exact forward and reverse transition-class enumerators.
Verify the full path count, score histogram, original endpoints and directed
counts. Qualify on invented unique, variable, repeated-edge and capped
examples with exhaustive permutation comparisons. Keep numeric line identities
and exact histogram counts. Cap each phase at 90 seconds and 4 MiB per decoded
input/output. Preserve original partials and retire unused passes. No original
frames, raw or protected data, images, external access or old verifier runs.
