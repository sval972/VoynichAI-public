_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1623 — Grouped pieces reproduce the literal i pattern without their original order

## In plain language

We compared two ways to scramble each word. The first moved
the grouped pieces as intact blocks. The second moved the same
typed signs one by one. Both kept the signs, their counts, and
the word's location. Only the first kept the contents of each
grouped piece together.

Shuffling the grouped pieces preserved the unusual `i` run
statistic almost exactly in both readings, including on shared
lines. Shuffling individual signs produced much smaller values.
That isolates the contribution of the grouped inventory for
this comparison. We did not need the original order of the
grouped pieces to recover the pattern. The smaller `e` statistic
was within the frozen tolerance for both references.

The grouped reference was given the actual pieces from each word.
It therefore cannot explain why the manuscript contains those
pieces, whether they correspond to physical signs, or what any
word means. The next test can learn candidate pieces on other
training groups and ask whether they reproduce the run pattern
without being supplied for each word.

## Frozen evidence

`SHUFFLE_REFERENCE_DECISIONS`, exact `AUDIT_PASS`, freeze
`ded81ff2152a0063125c131431be610d58e03078`. The statistic is
E1621's D=S2²−S3 using equal physical group weighting. The
following are native values and medians of 39 fixed cohorts.

| Sign and cohort | Native | Grouped shuffle | Literal shuffle |
| --- | ---: | ---: | ---: |
| i, ZL all | .480067 | .480067 | .031537 |
| i, IT all | .485540 | .485540 | .037774 |
| i, ZL shared | .527279 | .527279 | .042965 |
| i, IT shared | .527279 | .527279 | .039560 |
| e, ZL all | .037596 | .036185 | .001102 |
| e, IT all | .030975 | .031614 | .002478 |
| e, ZL shared | .027937 | .027706 | .001841 |
| e, IT shared | .027937 | .027381 | .001071 |

For i, all four grouped medians exactly equal native. Every grouped
reference is also identical for the two shared sets and the full ZL
set. Full IT ranges from .485493 to .489537. Native i exceeds all
39 literal references in each cohort by large margins. Literal
median gaps are .447765–.487719. The i decision is
`GROUPED_INVENTORY_SUFFICIENT_AT_MARGIN`. The e median gaps from
literal shuffling are .026096–.036494, within the frozen .05 margin
despite native exceeding all literal draws. This distinction gives
`LITERAL_INVENTORY_SUFFICIENT_AT_MARGIN` for e. Neither result
establishes statistical equivalence or a historical production rule.

The references retain original word boundaries and sign composition.
Rearranged pieces need not re-encode into the same units. The map
contains existing manuscript-informed conventions. No new claim
about physical units, language, meaning or certified intermediate
breakthrough.

Complete outputs byte-identical, SHA256
`9a04796368d4cf41c50d1b4237d25b597c235c699d45b5adbf10d57e43cb383f`.
All 156 cohort hashes and exact group moments agree. Producer 10.28 s
and auditor 9.81 s, under 115 MB. Two exact TRAIN passes closed.
