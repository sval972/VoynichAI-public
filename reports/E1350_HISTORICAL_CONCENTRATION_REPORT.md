_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1350 — Voynich line concentration survives common opportunity matching

4 November 2026. Cycle 55 block 5. Freeze `b4ab70d2bd`.
Outcome `UNRESOLVED`. Independent `AUDIT_PASS`.

## Plain-language account

We asked whether repeated spellings are more concentrated on a
single Voynich line than the physical group's vocabulary would
The comparison matched pairs by word length, sequence size and
the expected chance of a repeat from the group word pool.

Both Voynich readings showed about 15 additional repeats per
1,000 matched same-length pairs. The Wormianus estimates were
smaller. Their uncertainty ranges were too wide to establish a
positive excess or to say that the excess was practically zero.
The estimated difference between manuscripts also had a range
that includes zero. This supports the Voynich observation within
the matched sample and leaves its specificity unresolved.

The comparison covers one historical edition. Its conservative
runs stop at punctuation, exclusions and other recorded boundaries.
They are not equivalent to complete Voynich lines. Both Voynich
readings are related and the reference uses their actual group
vocabularies. This is a conditional constraint, with no physical
production rule, reading or intermediate breakthrough established.

Next cycle, screen a genuinely paired segmentation comparison.
Ask whether the excess concentration survives both predefined
readings of uncertain spaces at the same loci. Check E188's
different cohorts and the existing paired gap studies before
registering. Park the comparison if it cannot add a distinct
measurement or meet a prospective support gate.

## Frozen evidence

Observed and expected proportions and their difference per matched
same-length pair, equally weighted over 21 common cells.

| Reading | All same-length pairs | Matched pairs / groups | Observed | Expected | Residual and central 95% range |
| --- | ---: | ---: | ---: | ---: | ---: |
| Voynich ZL | 3,472 | 2,823 / 38 | .061791 | .045941 | .015851 [.003646, .032141] |
| Voynich IT | 3,609 | 2,852 / 38 | .060683 | .045790 | .014893 [.000383, .034074] |
| Wormianus FAC | 30,634 | 23,491 / 121 | .036602 | .034472 | .002130 [−.009744, .014081] |
| Wormianus DIPL | 29,575 | 25,975 / 121 | .047492 | .040199 | .007293 [−.002629, .019237] |

All gates passed. The equally weighted Voynich-minus-Wormianus
difference was .010660 [−.007397, .030274]. The two readings
within each corpus used shared group resamples. Before matching,
the all-pair opportunities including unequal lengths were
18,108/18,494 in Voynich and 186,152 in each historical reading.
All unmatched and original cohort totals were retained.

## Verification and closure

All 70 focused checks passed. The audit reproduced exact group
match probabilities, all common-cell totals, group weights and
resampled estimates. Producer and audit took 3.08 and 2.78 seconds.
Both compressed packets total 66,001 bytes. Four derived TRAIN
was 50% used and 50% remaining. The secondary window was unavailable.
