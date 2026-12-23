# E1396 — Too few matched cases to test joint recurrence of both neighbors

Cycle 65 block 1. `UNASSESSABLE_SUPPORT`. Independent audit passed.

## Plain-language account

We asked whether a word that recurs on different lines tends to keep both
neighbors together. We matched the middle word, the two neighbors' lengths,
their line roles, and the manuscript group. The reference preserves how often
each neighbor recurs on its own. It can therefore test whether the two recur
together more often than those separate rates predict.

Too few matched cases had any variation on both sides. ZL had two informative
cells in one group, and IT had eight in four groups. The test stopped before
counting actual joint repeats. The next study should test a different aspect
of word order with broader support. It can compare adjacent word lengths
while keeping the lengths available on each line and their broad positions
fixed. That can distinguish a local sequencing constraint from a preference
for shorter or longer words in particular parts of the line.

## Frozen support

| Measure | ZL | IT | Minimum per witness |
| --- | ---: | ---: | ---: |
| Informative cells | 2 | 8 | 12 |
| Physical groups | 1 | 4 | 10 |
| Informative pairs | 6 | 61 | 60 |
| Expected joint matches | 2/3 | 233/105 | 3 |

The audit preserved all 4,207 ZL and 10,560 IT cells and all 2,257 line
identities, including deterministic cells and the 12 omitted later
same-line occurrences. Both views failed the joint gate. The scope supplies
no result on coordinated recurrence, no reading and no intermediate
breakthrough.

## Verification and closure

The producer counted duplicate spellings from multiplicities. The auditor
compared individual pairs and independently selected the first occurrence
on each line. Their support ledgers agree exactly. No joint counts or effect
summaries were produced. Four derived TRAIN passes closed under `a2f8bb29a3`.
